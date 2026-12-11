"""El export sintético debe atravesar la extracción y la compuerta de privacidad sin datos reales."""

from collections import Counter

import pytest

from pi_core.anonymize.anonymizer import validate_anonymized_texts
from pi_core.constants import TOP9_CATEGORIES
from pi_pipeline.ingest.normalize import (
    assign_split,
    clean_html,
    extract_sample,
    load_glpi_excel,
    normalize_category,
)
from pi_pipeline.synthetic import COLUMNS, generate_synthetic_glpi, write_synthetic_glpi


def test_es_determinista_por_semilla():
    a = generate_synthetic_glpi(n=120, seed=7)
    b = generate_synthetic_glpi(n=120, seed=7)
    c = generate_synthetic_glpi(n=120, seed=8)
    assert a.equals(b)
    assert not a.equals(c)


def test_columnas_y_categorias_top9():
    df = generate_synthetic_glpi(n=300)
    assert list(df.columns) == COLUMNS
    assert set(df["Categoría"]) <= set(TOP9_CATEGORIES)
    # Cada categoría se normaliza a sí misma: el clasificador del pipeline las reconoce.
    for cat in df["Categoría"].unique():
        assert normalize_category(cat) == cat


def test_atraviesa_extract_sample_sin_perder_tickets(tmp_path):
    path = write_synthetic_glpi(tmp_path / "Tickets_Consolidados.xlsx", n=300)
    sample = extract_sample(load_glpi_excel(str(path)))
    assert len(sample) == 300
    assert sample["_ticket_id"].is_unique


def test_cubre_los_tres_splits_y_la_politica_de_solucion_rica():
    df = generate_synthetic_glpi(n=600)
    splits = Counter(assign_split(f.to_pydatetime()) for f in df["Fecha de apertura"])
    assert None not in splits
    assert all(splits[s] > 0 for s in ("train", "eval", "holdout"))
    # RAG_MIN_SOLUCION_CHARS por defecto es 80
    assert all(len(clean_html(s)) >= 80 for s in df["Solución"])


def test_hay_familias_de_titulos_recurrentes_para_la_generacion_kedb():
    df = generate_synthetic_glpi(n=600)
    titulos = Counter(t.strip().lower() for t in df["Título"])
    assert sum(1 for c in titulos.values() if c >= 5) >= 5


def test_pasa_la_compuerta_de_privacidad():
    df = generate_synthetic_glpi(n=600)
    validate_anonymized_texts(
        [clean_html(t) for t in df["Título"]] + [clean_html(s) for s in df["Solución"]]
    )


def test_no_sobrescribe_un_archivo_existente(tmp_path):
    destino = tmp_path / "Tickets_Consolidados.xlsx"
    destino.write_bytes(b"export real")
    with pytest.raises(FileExistsError):
        write_synthetic_glpi(destino, n=10)
    assert destino.read_bytes() == b"export real"
    write_synthetic_glpi(destino, n=10, force=True)
    assert len(load_glpi_excel(str(destino))) == 10
