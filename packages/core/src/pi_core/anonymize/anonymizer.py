"""C1 — Anonymization pipeline (regex + spaCy NER)."""

import re
from dataclasses import dataclass, field
from functools import lru_cache

import spacy

# MTC public entities — do not anonymize
MTC_ENTITIES = {
    "mtc",
    "ministerio de transportes y comunicaciones",
    "oitsi",
    "glpi",
    "globalprotect",
    "kyocera",
    "taskalfa",
}

PII_PATTERNS: list[tuple[str, str]] = [
    (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[CORREO]"),
    (r"\b\d{8}\b", "[DNI]"),
    (r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[IP]"),
    (r"\b(?:\+?51\s?)?(?:9\d{2}|\d{2})\s?\d{3}\s?\d{4}\b", "[TELEFONO]"),
    (r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{3}\b", "[TELEFONO]"),
]

# Credenciales en claro ("Clave: abc123"): se conserva la etiqueta y se reemplaza el valor.
CREDENCIAL_RE = re.compile(r"\b((?:clave|contraseña|password|passwd|pwd)\s*[:=]\s*)(?!\[)\S{3,}", re.IGNORECASE)
# Usuarios de red: dominio MTC\usuario y cuentas de proveedor (usuario-prov).
USUARIO_RE = re.compile(r"\bMTC\\[\w.\-]+|\b[a-z][a-z0-9]{2,}-prov\b", re.IGNORECASE)

# Nombres tras un tratamiento ("la Srta. Isabel Del Carmen Neyra"): el NER no los marca de forma fiable.
_TRATAMIENTO_RE = re.compile(
    r"\b(?P<trat>srta|sra|sr|dra|dr|ing|lic|arq|abog|mg|don|doña)\b\.?[ \t]+", re.IGNORECASE
)
_TRATAMIENTOS_LIBRES = {"srta", "sra", "sr", "don", "doña"}  # admiten un nombre en minúscula
_PALABRA_RE = re.compile(r"[^\W\d_][\w'’\-]*")
_CONECTORES = {"de", "del", "la", "las", "los", "y"}
_NO_NOMBRE = {
    "de", "del", "la", "el", "los", "las", "que", "quien", "se", "su", "en", "con", "y", "a", "para", "por",
    "usuario", "usuaria", "cliente", "director", "directora", "jefe", "jefa", "coordinador", "coordinadora",
    "tecnico", "técnico", "ingeniero", "analista", "operador", "operadora", "area", "área", "oficina",
}
_TOKEN_NOMBRE = "[NOMBRE]"
_MAX_PALABRAS_NOMBRE = 6


def _nombre_tras_tratamiento(texto: str, inicio: int, libre: bool) -> int | None:
    """Fin del nombre que empieza en `inicio`, o None si lo que sigue no parece un nombre."""
    pos = inicio
    fin: int | None = None
    palabras = 0
    while palabras < _MAX_PALABRAS_NOMBRE:
        if texto.startswith(_TOKEN_NOMBRE, pos):
            return pos + len(_TOKEN_NOMBRE)
        m = _PALABRA_RE.match(texto, pos)
        if not m:
            break
        palabra = m.group()
        minuscula = palabra.lower()
        capitalizada = palabra[0].isupper()
        if palabras == 0:
            if minuscula in _NO_NOMBRE or not (capitalizada or (libre and len(palabra) >= 3)):
                return None
        elif minuscula in _CONECTORES:
            siguiente = _PALABRA_RE.match(texto, m.end() + 1) if texto[m.end() : m.end() + 1] == " " else None
            if not (siguiente and siguiente.group()[0].isupper()) and not texto.startswith(
                _TOKEN_NOMBRE, m.end() + 1
            ):
                break
        elif not capitalizada or minuscula in _NO_NOMBRE:
            break
        fin = m.end()
        palabras += 1
        if texto[fin : fin + 1] != " ":
            break
        pos = fin + 1
    return fin


def _tratamientos(texto: str) -> list[tuple[int, int]]:
    """Rangos (inicio, fin) de los nombres que siguen a un tratamiento."""
    rangos: list[tuple[int, int]] = []
    for m in _TRATAMIENTO_RE.finditer(texto):
        if m.start() < (rangos[-1][1] if rangos else 0):
            continue
        fin = _nombre_tras_tratamiento(texto, m.end(), m.group("trat").lower() in _TRATAMIENTOS_LIBRES)
        if fin is not None and texto[m.end() : fin] != _TOKEN_NOMBRE:
            rangos.append((m.end(), fin))
    return rangos


@dataclass
class AnonymizationResult:
    text: str
    replacements: list[dict[str, str]] = field(default_factory=list)


def find_residual_pii(texts: list[str]) -> list[dict[str, str | int]]:
    """Return structured PII matches that remain after anonymization."""
    residual: list[dict[str, str | int]] = []
    for index, text in enumerate(texts):
        for pattern, token in PII_PATTERNS:
            for match in re.finditer(pattern, text):
                residual.append({"index": index, "match": match.group(), "token": token})
        for match in CREDENCIAL_RE.finditer(text):
            residual.append({"index": index, "match": match.group(), "token": "[CREDENCIAL]"})
        for match in USUARIO_RE.finditer(text):
            residual.append({"index": index, "match": match.group(), "token": "[USUARIO]"})
        for inicio, fin in _tratamientos(text):
            residual.append({"index": index, "match": text[inicio:fin], "token": _TOKEN_NOMBRE})
    return residual


def validate_anonymized_texts(texts: list[str]) -> None:
    """Block downstream processing when structured PII remains in processed text.

    Re-applies the same regex patterns the anonymizer uses, so it catches
    non-idempotent or bypassed anonymization, not names missed by the NER model.
    """
    residual = find_residual_pii(texts)
    if residual:
        raise ValueError(f"PII residual encontrado: {len(residual)} coincidencias")


class Anonymizer:
    def __init__(self, nlp=None, *, load_model: bool = True):
        if nlp is not None:
            self.nlp = nlp
        elif load_model:
            try:
                self.nlp = spacy.load("es_core_news_lg")
            except OSError:
                self.nlp = None
        else:
            self.nlp = None

    def _is_mtc_entity(self, text: str) -> bool:
        return text.lower().strip() in MTC_ENTITIES

    def anonymize(self, text: str) -> AnonymizationResult:
        if not text:
            return AnonymizationResult(text="")
        result = text
        replacements: list[dict[str, str]] = []

        for pattern, token in PII_PATTERNS:
            for match in re.finditer(pattern, result):
                replacements.append({"original": match.group(), "token": token, "type": "regex"})
            result = re.sub(pattern, token, result)

        for regla, token in ((CREDENCIAL_RE, "[CREDENCIAL]"), (USUARIO_RE, "[USUARIO]")):
            for match in regla.finditer(result):
                original = match.group()
                replacements.append({"original": original, "token": token, "type": "regex"})
            if regla is CREDENCIAL_RE:
                result = regla.sub(lambda m: m.group(1) + "[CREDENCIAL]", result)
            else:
                result = regla.sub(token, result)

        for inicio, fin in sorted(_tratamientos(result), reverse=True):
            replacements.append({"original": result[inicio:fin], "token": _TOKEN_NOMBRE, "type": "tratamiento"})
            result = result[:inicio] + _TOKEN_NOMBRE + result[fin:]

        if self.nlp:
            doc = self.nlp(result)
            spans = []
            for ent in doc.ents:
                if ent.label_ == "PER" and not self._is_mtc_entity(ent.text):
                    spans.append((ent.start_char, ent.end_char, "[NOMBRE]"))
            for start, end, token in sorted(spans, reverse=True):
                original = result[start:end]
                replacements.append({"original": original, "token": token, "type": "ner"})
                result = result[:start] + token + result[end:]

        return AnonymizationResult(text=result, replacements=replacements)


@lru_cache
def get_anonymizer() -> Anonymizer:
    """Process-wide singleton — spaCy lg is heavy; do not reload per Orchestrator."""
    return Anonymizer()
