"""Validación de la KEDB por el experto: planilla ordenada por cobertura e importación de decisiones.

La planilla lista los borradores de mayor a menor número de tickets recurrentes cubiertos (D2, ver
`pi_core.services.ie3`). El experto llena solo las columnas amarillas; `importar_decisiones` aplica
Validar → validado y Rechazar → obsoleto por la transición de ciclo de vida (`KedbLifecycle`), e
ignora «Sin revisar». Este módulo nunca decide por el experto: la planilla se genera sin decisiones.
"""

import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from pi_core.schemas import KedbArticulo, KedbArticuloUpdate, KedbEstado
from pi_core.services.ie3 import calcular_ie3, titulos_cubiertos, universo_recurrentes
from pi_core.services.kedb_lifecycle import KedbLifecycle
from pi_core.storage.kedb_store.store import KedbStore

VALIDACION_DIR = "kedb_validacion"
PLANILLA_FILE = "validacion_experto.xlsx"
HOJA = "Validación"
HOJA_INSTRUCCIONES = "Instrucciones"

VALIDAR, RECHAZAR, SIN_REVISAR = "Validar", "Rechazar", "Sin revisar"
DECISIONES = (VALIDAR, RECHAZAR, SIN_REVISAR)
MARCA_MUESTRA = "Sí"
TAMANO_MUESTRA = 10
RESUMEN_MAX = 400

COLUMNS = [
    "orden",
    "articulo_id",
    "titulo",
    "categoria",
    "resumen_solucion",
    "recurrentes_cubiertos",
    "cobertura_acumulada_pct",
    "muestra_calidad",
    "decision",
    "observaciones",
    "calificacion",
]
_COL = {name: i for i, name in enumerate(COLUMNS, start=1)}

_YELLOW = PatternFill("solid", start_color="FFF2CC", end_color="FFF2CC")
_GRAY = PatternFill("solid", start_color="EDEDED", end_color="EDEDED")
_HEADER_FILL = PatternFill("solid", start_color="D9E1F2", end_color="D9E1F2")

_INSTRUCCIONES = [
    "Validación de borradores de la KEDB — instrucciones para el experto",
    "",
    "1. Los artículos están ordenados de mayor a menor número de tickets recurrentes que cubren: revise de arriba hacia abajo",
    "   y deténgase donde le alcance el tiempo. Lo que quede «Sin revisar» no cambia.",
    "2. En la columna amarilla «decision» elija Validar, Rechazar o Sin revisar (lista desplegable).",
    "3. «observaciones» (amarilla) es libre y opcional; úsela sobre todo al rechazar.",
    "4. Los artículos con «Sí» en «muestra_calidad» (10) también se califican en «calificacion» (1 a 5)",
    "   según la calidad del contenido; la calificación es independiente de la decisión.",
    "5. «cobertura_acumulada_pct» es el porcentaje de recurrentes (sobre {universo}) cubierto por ese artículo y los anteriores,",
    "   sin contar dos veces un mismo ticket.",
    "6. No modifique las demás columnas ni reordene filas. Guarde el archivo en formato .xlsx.",
]


@dataclass
class FilaPlanilla:
    orden: int
    articulo_id: str
    titulo: str
    categoria: str
    resumen_solucion: str
    recurrentes_cubiertos: int
    cobertura_acumulada_pct: float
    muestra_calidad: bool = False


def resumir(texto: str, limite: int = RESUMEN_MAX) -> str:
    plano = " ".join(texto.split())
    return plano if len(plano) <= limite else plano[: limite - 1].rstrip() + "…"


def ordenar_por_cobertura(
    articulos: list[KedbArticulo], tickets: list[dict[str, Any]]
) -> tuple[list[FilaPlanilla], int]:
    """Filas ordenadas por recurrentes cubiertos (D2) y el total de recurrentes del universo.

    La cobertura acumulada une los tickets cubiertos: dos artículos que comparten un título no
    suman dos veces. Empates: por articulo_id, para que el orden sea reproducible.
    """
    id_a_titulo, recurrentes = universo_recurrentes(tickets)
    total = len(recurrentes)
    por_titulo: dict[str, int] = defaultdict(int)
    for _, titulo in recurrentes:
        por_titulo[titulo] += 1

    cubiertos = {a.articulo_id: titulos_cubiertos(a, id_a_titulo) for a in articulos}
    conteo = {aid: sum(por_titulo[t] for t in ts) for aid, ts in cubiertos.items()}
    ordenados = sorted(articulos, key=lambda a: (-conteo[a.articulo_id], a.articulo_id))

    filas: list[FilaPlanilla] = []
    acumulados: set[str] = set()
    for i, a in enumerate(ordenados, start=1):
        acumulados |= cubiertos[a.articulo_id]
        cubierto_acum = sum(por_titulo[t] for t in acumulados)
        filas.append(
            FilaPlanilla(
                orden=i,
                articulo_id=a.articulo_id,
                titulo=a.titulo,
                categoria=a.categoria,
                resumen_solucion=resumir(a.solucion),
                recurrentes_cubiertos=conteo[a.articulo_id],
                cobertura_acumulada_pct=round(100 * cubierto_acum / total, 2) if total else 0.0,
            )
        )
    return filas, total


def marcar_muestra(filas: list[FilaPlanilla], n: int = TAMANO_MUESTRA) -> list[FilaPlanilla]:
    """Marca n filas de la muestra de calidad, repartidas entre categorías.

    Determinista y sin azar: primero el artículo de mayor cobertura de cada categoría (así el
    experto llega a la muestra aunque revise pocos artículos), por orden de aparición; si hay
    menos categorías que n, se completa con la siguiente ronda (el segundo de mayor cobertura de
    cada categoría, de mayor a menor cobertura) hasta llegar a n.
    """
    por_categoria: dict[str, list[FilaPlanilla]] = defaultdict(list)
    for f in filas:
        por_categoria[f.categoria].append(f)
    categorias = sorted(por_categoria, key=lambda c: (-len(por_categoria[c]), por_categoria[c][0].orden))
    elegidas: list[FilaPlanilla] = []
    ronda = 0
    while len(elegidas) < min(n, len(filas)):
        tomadas = [por_categoria[c][ronda] for c in categorias if len(por_categoria[c]) > ronda]
        if not tomadas:
            break
        tomadas.sort(key=lambda f: f.orden)
        elegidas.extend(tomadas[: n - len(elegidas)])
        ronda += 1
    for f in elegidas:
        f.muestra_calidad = True
    return filas


def construir_planilla(filas: list[FilaPlanilla], total_recurrentes: int) -> Workbook:
    wb = Workbook()
    instr = wb.active
    instr.title = HOJA_INSTRUCCIONES
    for linea in _INSTRUCCIONES:
        instr.append([linea.format(universo=f"{total_recurrentes:,}".replace(",", " "))])
    instr["A1"].font = Font(bold=True, size=13)
    instr.column_dimensions["A"].width = 125

    ws = wb.create_sheet(HOJA)
    ws.append(COLUMNS)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = _HEADER_FILL
    for f in filas:
        ws.append(
            [
                f.orden,
                f.articulo_id,
                f.titulo,
                f.categoria,
                f.resumen_solucion,
                f.recurrentes_cubiertos,
                f.cobertura_acumulada_pct,
                MARCA_MUESTRA if f.muestra_calidad else None,
                SIN_REVISAR,
                None,
                None,
            ]
        )
    ultima = len(filas) + 1

    dv_decision = DataValidation(
        type="list",
        formula1=f'"{",".join(DECISIONES)}"',
        allow_blank=False,
        showErrorMessage=True,
    )
    dv_decision.error = "Elija Validar, Rechazar o Sin revisar"
    dv_decision.errorTitle = "Decisión no permitida"
    dv_nota = DataValidation(
        type="list",
        formula1='"1,2,3,4,5"',
        allow_blank=True,
        showErrorMessage=True,
    )
    dv_nota.error = "La calificación es un entero de 1 a 5"
    dv_nota.errorTitle = "Calificación no permitida"
    ws.add_data_validation(dv_decision)
    ws.add_data_validation(dv_nota)

    for i, f in enumerate(filas, start=2):
        ws.cell(row=i, column=_COL["decision"]).fill = _YELLOW
        ws.cell(row=i, column=_COL["observaciones"]).fill = _YELLOW
        dv_decision.add(ws.cell(row=i, column=_COL["decision"]).coordinate)
        celda_nota = ws.cell(row=i, column=_COL["calificacion"])
        if f.muestra_calidad:
            celda_nota.fill = _YELLOW
            dv_nota.add(celda_nota.coordinate)
        else:
            celda_nota.fill = _GRAY

    anchos = (8, 18, 50, 34, 70, 14, 16, 12, 14, 40, 13)
    for col, ancho in zip("ABCDEFGHIJK", anchos, strict=True):
        ws.column_dimensions[col].width = ancho
    for row in ws.iter_rows(min_row=2, max_row=ultima, max_col=len(COLUMNS)):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    wb.active = wb.sheetnames.index(HOJA_INSTRUCCIONES)
    return wb


def ruta_planilla(processed: Path) -> Path:
    return processed / VALIDACION_DIR / PLANILLA_FILE


def tiene_decisiones(path: Path) -> bool:
    """True si la planilla ya tiene decisiones, observaciones o calificaciones del experto."""
    if not path.exists():
        return False
    return any(
        (f["decision"] not in (None, SIN_REVISAR)) or f["observaciones"] or f["calificacion"] is not None
        for f in _leer_hoja(path)
    )


def exportar_planilla(
    store: KedbStore, tickets: list[dict[str, Any]], processed: Path, *, force: bool = False
) -> tuple[Path, list[FilaPlanilla], int]:
    out = ruta_planilla(processed)
    if tiene_decisiones(out) and not force:
        raise FileExistsError(f"{out} ya tiene decisiones del experto; no se sobrescribe (use force=True)")
    borradores = store.list_all(estado=KedbEstado.BORRADOR)
    if not borradores:
        raise ValueError("No hay borradores en la KEDB; no se escribió nada")
    filas, total = ordenar_por_cobertura(borradores, tickets)
    marcar_muestra(filas)
    out.parent.mkdir(parents=True, exist_ok=True)
    construir_planilla(filas, total).save(out)
    return out, filas, total


def _leer_hoja(path: Path) -> list[dict[str, Any]]:
    wb = load_workbook(path, data_only=True)
    ws = wb[HOJA] if HOJA in wb.sheetnames else wb.active
    it = ws.iter_rows(values_only=True)
    header = list(next(it))
    if header[: len(COLUMNS)] != COLUMNS:
        raise ValueError(f"{path}: encabezados inesperados {header}")
    filas = []
    for raw in it:
        if raw[1] is None:
            continue
        fila = dict(zip(COLUMNS, raw, strict=False))
        fila["articulo_id"] = str(fila["articulo_id"]).strip()
        dec = str(fila["decision"]).strip() if fila["decision"] is not None else ""
        fila["decision"] = dec or None
        obs = str(fila["observaciones"]).strip() if fila["observaciones"] is not None else ""
        fila["observaciones"] = obs or None
        filas.append(fila)
    return filas


def _parsear_calificacion(valor: Any) -> int | None:
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"calificación no numérica: {valor!r}") from None
    if numero != int(numero) or not 1 <= int(numero) <= 5:
        raise ValueError(f"calificación fuera de 1–5: {valor!r}")
    return int(numero)


@dataclass
class ResultadoImportacion:
    total: int = 0
    validados: list[str] = field(default_factory=list)
    rechazados: list[str] = field(default_factory=list)
    sin_revisar: int = 0
    ya_procesados: list[str] = field(default_factory=list)
    calificaciones: dict[str, dict[str, Any]] = field(default_factory=dict)
    promedio: float | None = None
    ie3: dict[str, Any] = field(default_factory=dict)
    escrito: bool = False
    evidencia: Path | None = None


def _ie3_resultante(
    articulos: list[KedbArticulo], cambios: dict[str, KedbEstado], tickets: list[dict[str, Any]]
) -> dict[str, Any]:
    proyectados = [a.model_copy(update={"estado": cambios.get(a.articulo_id, a.estado)}) for a in articulos]
    return calcular_ie3(tickets, proyectados, fuente="tickets_all.json")


def importar_decisiones(
    store: KedbStore,
    tickets: list[dict[str, Any]],
    processed: Path,
    *,
    lifecycle: KedbLifecycle | None = None,
    evidencia_dir: Path | None = None,
    dry_run: bool = False,
) -> ResultadoImportacion:
    """Aplica Validar → validado y Rechazar → obsoleto; «Sin revisar» (o vacío) no cambia nada.

    Todo se valida antes de escribir: un id desconocido, una decisión inválida o una calificación
    fuera de 1–5 aborta sin tocar la KEDB. Solo transiciona borradores; un artículo que ya salió de
    borrador se reporta en `ya_procesados` y no se toca (idempotente). Con `dry_run` no escribe nada.
    """
    path = ruta_planilla(processed)
    if not path.exists():
        raise FileNotFoundError(f"No existe la planilla {path}; genérela con el comando export")
    filas = _leer_hoja(path)
    articulos = store.list_all()
    por_id = {a.articulo_id: a for a in articulos}

    res = ResultadoImportacion(total=len(filas))
    errores: list[str] = []
    cambios: dict[str, KedbEstado] = {}
    notas: dict[str, tuple[int, str]] = {}

    for fila in filas:
        aid = fila["articulo_id"]
        articulo = por_id.get(aid)
        if articulo is None:
            errores.append(f"{aid}: no existe en la KEDB")
            continue
        decision = fila["decision"] or SIN_REVISAR
        if decision not in DECISIONES:
            errores.append(f"{aid}: decisión no válida {fila['decision']!r}")
            continue
        try:
            nota = _parsear_calificacion(fila["calificacion"])
        except ValueError as exc:
            errores.append(f"{aid}: {exc}")
            continue
        if nota is not None:
            if fila["muestra_calidad"] != MARCA_MUESTRA:
                errores.append(f"{aid}: tiene calificación pero no pertenece a la muestra de calidad")
                continue
            notas[aid] = (nota, articulo.titulo)
        if decision == SIN_REVISAR:
            res.sin_revisar += 1
        elif articulo.estado != KedbEstado.BORRADOR:
            res.ya_procesados.append(aid)
        else:
            cambios[aid] = KedbEstado.VALIDADO if decision == VALIDAR else KedbEstado.OBSOLETO
            (res.validados if decision == VALIDAR else res.rechazados).append(aid)
    if errores:
        raise ValueError("Planilla inválida; no se aplicó nada:\n  " + "\n  ".join(errores))

    res.ie3 = _ie3_resultante(articulos, cambios, tickets)
    res.calificaciones = {
        aid: {"calificacion": nota, "titulo": titulo} for aid, (nota, titulo) in notas.items()
    }
    if notas:
        res.promedio = round(sum(n for n, _ in notas.values()) / len(notas), 2)
    if dry_run:
        return res

    if lifecycle is None:
        raise ValueError("Se requiere un KedbLifecycle (con publicador) para aplicar las decisiones")
    for aid, estado in cambios.items():
        lifecycle.update(aid, KedbArticuloUpdate(estado=estado))
    res.escrito = True
    res.ie3 = calcular_ie3(tickets, store.list_all(), fuente="tickets_all.json")

    if notas and evidencia_dir is not None:
        res.evidencia = _guardar_evidencia(res, evidencia_dir)
    return res


def _guardar_evidencia(res: ResultadoImportacion, directorio: Path) -> Path:
    directorio.mkdir(parents=True, exist_ok=True)
    ahora = datetime.now(UTC)
    destino = directorio / f"calificaciones_muestra_{ahora.date().isoformat()}.json"
    destino.write_text(
        json.dumps(
            {
                "fecha": ahora.isoformat(),
                "escala": "1 a 5",
                "n": len(res.calificaciones),
                "promedio": res.promedio,
                "calificaciones": res.calificaciones,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return destino
