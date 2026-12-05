import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, KedbArticulo, Solucion } from "../api";
import { useFeature } from "../featureFlags";
import { formatPorcentaje, mensajeDeError } from "../lib/operador";
import {
  explicarEvidencia,
  FILTROS_VACIOS,
  FiltrosTablero,
  hayFiltros,
  queryDeFiltros,
  validarRango,
} from "../lib/tablero";
import { useJobRun } from "../useJobRun";

const MIN_BUSQUEDA = 2; // HU16 CA3: debe coincidir con `min_length` de GET /kedb/buscar
const formatIe3Porcentaje = (valor: number) =>
  new Intl.NumberFormat("es-PE", {
    style: "percent",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(valor);

export default function DashboardPage() {
  const tableroOn = useFeature("e05_tablero_coordinador"); // HU15
  const busquedaOn = useFeature("e02_busqueda_kedb"); // HU16
  const cicloVidaOn = useFeature("e03_ciclo_vida"); // HU17
  const [dashboard, setDashboard] = useState<Record<string, unknown> | null>(null);
  const [evaluacion, setEvaluacion] = useState<Record<string, unknown> | null>(null);
  const [articulos, setArticulos] = useState<KedbArticulo[]>([]);
  // Errores de carga por sección: un fallo ya no se disfraza de "—" (HU15 CA2).
  const [dashError, setDashError] = useState("");
  const [evalError, setEvalError] = useState("");
  const [artError, setArtError] = useState("");
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const jobRun = useJobRun();

  // HU15: el borrador del formulario se aplica al pulsar "Aplicar", no en cada tecla.
  const [borrador, setBorrador] = useState<FiltrosTablero>(FILTROS_VACIOS);
  const [filtros, setFiltros] = useState<FiltrosTablero>(FILTROS_VACIOS);
  const errorRango = validarRango(borrador.desde, borrador.hasta);

  // HU16
  const [searchQ, setSearchQ] = useState("");
  const [searchResults, setSearchResults] = useState<Solucion[] | null>(null);
  const [searchError, setSearchError] = useState("");
  const [buscando, setBuscando] = useState(false);

  const categorias = useMemo(
    () => [...new Set(articulos.map((a) => a.categoria))].sort((a, b) => a.localeCompare(b)),
    [articulos]
  );

  const refresh = async (aplicados: FiltrosTablero = filtros) => {
    setCargando(true);
    const [dash, evalMetrics, arts] = await Promise.allSettled([
      tableroOn ? api.getDashboard(queryDeFiltros(aplicados)) : Promise.resolve(null),
      tableroOn ? api.getEvaluacion() : Promise.resolve(null),
      cicloVidaOn || tableroOn ? api.listArticulos() : Promise.resolve([] as KedbArticulo[]),
    ]);
    if (dash.status === "fulfilled") {
      setDashboard(dash.value);
      setDashError("");
    } else {
      setDashError(mensajeDeError(dash.reason));
    }
    if (evalMetrics.status === "fulfilled") {
      setEvaluacion(evalMetrics.value);
      setEvalError("");
    } else {
      setEvalError(mensajeDeError(evalMetrics.reason));
    }
    if (arts.status === "fulfilled") {
      setArticulos(arts.value);
      setArtError("");
    } else {
      setArtError(mensajeDeError(arts.reason));
    }
    setCargando(false);
  };

  useEffect(() => {
    refresh();
    return () => jobRun.cancel();
    // Se recarga cuando llegan los flags del servidor (ADR-0011).
  }, [tableroOn, cicloVidaOn]);

  const aplicarFiltros = async () => {
    if (errorRango) return; // CA3: no se envía un rango inválido
    setFiltros(borrador);
    await refresh(borrador);
  };

  const limpiarFiltros = async () => {
    setBorrador(FILTROS_VACIOS);
    setFiltros(FILTROS_VACIOS);
    await refresh(FILTROS_VACIOS);
  };

  const handleRecompute = async () => {
    setError("");
    try {
      const done = await jobRun.run(() => api.enqueueEvaluacion(), "Encolando evaluación…");
      if (!done) return; // cancelled by a newer run or unmount
      if (done.success === false) {
        throw new Error(done.error || "La evaluación falló en el worker");
      }
      await refresh();
    } catch (e) {
      setError(mensajeDeError(e));
    }
  };

  const termino = searchQ.trim();
  const busquedaInvalida = termino.length < MIN_BUSQUEDA;

  const handleSearch = async () => {
    if (busquedaInvalida) {
      // HU16 CA3: se pide un término válido antes de ejecutar la búsqueda.
      setSearchError(`Escribe al menos ${MIN_BUSQUEDA} caracteres para buscar.`);
      setSearchResults(null);
      return;
    }
    setSearchError("");
    setBuscando(true);
    try {
      const res = await api.searchKedb(termino);
      setSearchResults(res.results);
    } catch (e) {
      setSearchResults(null);
      setSearchError(mensajeDeError(e));
    } finally {
      setBuscando(false);
    }
  };

  const cobertura = dashboard?.cobertura_kedb as Record<string, unknown> | undefined;
  const sinDatos = dashboard?.sin_datos === true;
  const ie3 = dashboard?.ie3_cobertura_recurrentes as Record<string, unknown> | undefined;
  const ie3Borradores = ie3?.con_borradores as Record<string, unknown> | undefined;
  const ie3Universo = ie3?.universo as Record<string, unknown> | undefined;
  const tipoEvidencia = String(evaluacion?.tipo_evidencia ?? "proxy");
  const ie3Calculado = typeof ie3?.valor === "number";
  const ie3Tipo = String(ie3?.tipo_evidencia ?? "medido");
  const ie3Den = Number(ie3?.denominador ?? 0);
  const ie3Num = Number(ie3?.numerador ?? 0);
  const ie3Archivo = ie3Universo?.archivo ? String(ie3Universo.archivo) : null;
  const porEstado = (e: string) => articulos.filter((a) => a.estado === e).length;

  return (
    <div className="max-w-5xl mx-auto p-4">
      <div className="navbar page-header page-header-coordinador rounded-lg mb-4 px-4 shadow">
        <h1 className="text-lg font-bold">
          {tableroOn ? "Tablero del Coordinador (HU15)" : "Gestión de conocimiento KEDB"}
        </h1>
      </div>

      <div aria-live="polite" role="status">
        {jobRun.status && (
          <div className="alert alert-info mb-4 text-sm">
            <span>{jobRun.status}</span>
          </div>
        )}
      </div>
      {error && (
        <div role="alert" className="alert alert-error mb-4 text-sm">
          <span>{error}</span>
        </div>
      )}

      {tableroOn && (
        <>
          {dashError && (
            <div role="alert" className="alert alert-error mb-4 text-sm flex-wrap">
              <span>No se pudo cargar el tablero: {dashError}</span>
              <button className="btn btn-xs" onClick={() => void refresh()}>
                Reintentar
              </button>
            </div>
          )}

          <section className="card bg-base-100 shadow mb-4" aria-labelledby="ie3-titulo" aria-busy={cargando}>
            <div className="card-body gap-3 p-4 !flex-none">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 id="ie3-titulo" className="card-title text-base">
                  Cobertura de la KEDB sobre incidencias recurrentes
                </h2>
                {ie3 && (
                  <span
                    className={`badge badge-sm ${ie3Tipo === "medido" ? "badge-success" : "badge-warning"}`}
                    title={explicarEvidencia(ie3Tipo)}
                  >
                    {ie3Tipo}
                  </span>
                )}
              </div>
              {!dashboard ? (
                cargando ? (
                  <div role="status" aria-label="Cargando cobertura" className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="skeleton h-20" />
                    <div className="skeleton h-20" />
                  </div>
                ) : (
                  <p className="text-sm opacity-80 m-0">Cobertura no disponible.</p>
                )
              ) : (
                <>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm m-0">Solo artículos validados</p>
                      <p className="text-4xl font-bold m-0 text-primary">
                        {ie3Calculado
                          ? formatIe3Porcentaje(ie3.valor as number)
                          : ie3Den > 0
                            ? formatIe3Porcentaje(0)
                            : "Sin datos"}
                      </p>
                      <p className="text-xs opacity-80 m-0">
                        {ie3Num.toLocaleString("es-PE")} de {ie3Den.toLocaleString("es-PE")} recurrentes
                        {!ie3Calculado && ie3Den > 0 ? " · aún no hay artículos validados" : ""}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm m-0">Validados + borradores</p>
                      <p className="text-4xl font-bold m-0">
                        {typeof ie3Borradores?.valor === "number"
                          ? formatIe3Porcentaje(ie3Borradores.valor)
                          : "Sin datos"}
                      </p>
                      <p className="text-xs opacity-80 m-0">
                        {typeof ie3Borradores?.valor === "number"
                          ? `${Number(ie3Borradores.numerador).toLocaleString("es-PE")} de ${Number(ie3Borradores.denominador).toLocaleString("es-PE")} recurrentes · potencial si se validan los borradores`
                          : "Sin artículos generados"}
                      </p>
                    </div>
                  </div>
                  <p className="text-xs opacity-80 m-0">
                    Alcance: {Number(ie3Universo?.recurrentes ?? 0).toLocaleString("es-PE")} recurrentes entre los{" "}
                    {Number(ie3Universo?.tickets_procesados ?? 0).toLocaleString("es-PE")} tickets procesados
                    cargados en esta instancia{ie3Archivo ? ` (${ie3Archivo})` : ""}
                    {typeof ie3Universo?.recurrencia === "number"
                      ? `, recurrencia ${formatPorcentaje(ie3Universo.recurrencia)}`
                      : ""}
                    . No cambia con los filtros.
                  </p>
                </>
              )}
            </div>
          </section>

          <form
            className="card bg-base-100 shadow mb-4"
            aria-labelledby="filtros-titulo"
            onSubmit={(e) => {
              e.preventDefault();
              void aplicarFiltros();
            }}
          >
            <div className="card-body gap-3 p-4 !flex-none">
              <h2 id="filtros-titulo" className="card-title text-sm">
                Filtros
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <label className="form-control">
                  <span className="label-text text-xs mb-1">Categoría</span>
                  <select
                    className="select select-sm select-bordered"
                    aria-label="Filtrar por categoría"
                    value={borrador.categoria}
                    onChange={(e) => setBorrador({ ...borrador, categoria: e.target.value })}
                  >
                    <option value="">Todas</option>
                    {categorias.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="form-control">
                  <span className="label-text text-xs mb-1">Desde</span>
                  <input
                    type="date"
                    aria-label="Fecha de inicio"
                    className="input input-sm input-bordered"
                    value={borrador.desde}
                    max={borrador.hasta || undefined}
                    aria-invalid={errorRango ? true : undefined}
                    aria-describedby={errorRango ? "rango-error" : undefined}
                    onChange={(e) => setBorrador({ ...borrador, desde: e.target.value })}
                  />
                </label>
                <label className="form-control">
                  <span className="label-text text-xs mb-1">Hasta</span>
                  <input
                    type="date"
                    aria-label="Fecha de fin"
                    className="input input-sm input-bordered"
                    value={borrador.hasta}
                    min={borrador.desde || undefined}
                    aria-invalid={errorRango ? true : undefined}
                    aria-describedby={errorRango ? "rango-error" : undefined}
                    onChange={(e) => setBorrador({ ...borrador, hasta: e.target.value })}
                  />
                </label>
              </div>
              {errorRango && (
                <p id="rango-error" role="alert" className="text-xs text-error">
                  {errorRango}
                </p>
              )}
              <div className="flex gap-2">
                <button type="submit" className="btn btn-sm btn-primary" disabled={Boolean(errorRango) || cargando}>
                  Aplicar
                </button>
                {(hayFiltros(borrador) || hayFiltros(filtros)) && (
                  <button type="button" className="btn btn-sm btn-ghost" onClick={() => void limpiarFiltros()}>
                    Limpiar
                  </button>
                )}
              </div>
            </div>
          </form>

          {sinDatos ? (
            <div className="card bg-base-100 shadow mb-4" role="status">
              <div className="card-body items-center text-center gap-2 p-6">
                <p className="font-semibold">Sin datos para estos filtros</p>
                <p className="text-sm opacity-80">
                  No hay artículos KEDB que cumplan la categoría y el rango de fechas elegidos.
                </p>
                <button className="btn btn-sm btn-outline" onClick={() => void limpiarFiltros()}>
                  Limpiar filtros
                </button>
              </div>
            </div>
          ) : (
            <section
              className="card bg-base-100 shadow mb-4"
              aria-labelledby="ciclo-kedb-titulo"
              aria-busy={cargando}
            >
              <div className={`card-body gap-3 p-4 !flex-none ${cargando ? "opacity-60" : ""}`}>
                <h2 id="ciclo-kedb-titulo" className="card-title text-sm">
                  Del borrador a la sugerencia
                </h2>
                <ol className="grid grid-cols-1 sm:grid-cols-3 gap-3 list-none p-0 m-0">
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">1 · Generados desde tickets resueltos</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.total_articulos as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">
                      {cobertura ? `${Number(cobertura.borradores ?? 0)} por validar` : "Sin cargar"}
                    </p>
                  </li>
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">2 · Validados por el Experto</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.validados as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">
                      {!cobertura ? "Sin cargar" : Number(cobertura.validados ?? 0) === 0 ? "Aún ninguno" : "Listos para publicar"}
                    </p>
                  </li>
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">3 · Reaparecen como solución sugerida</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.validados as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">Solo los artículos validados</p>
                  </li>
                </ol>
              </div>
            </section>
          )}

          <section className="card bg-base-100 shadow mb-4" aria-labelledby="evaluacion-titulo">
            <div className="card-body gap-3 p-4 !flex-none">
              <div className="flex items-center justify-between gap-2 flex-wrap">
                <h2 id="evaluacion-titulo" className="card-title text-sm">
                  Métricas de evaluación
                </h2>
                <button className="btn btn-sm btn-outline" onClick={handleRecompute} disabled={jobRun.busy}>
                  {jobRun.busy ? (
                    <>
                      <span className="loading loading-spinner loading-xs" />
                      Recalculando…
                    </>
                  ) : (
                    "Recalcular métricas"
                  )}
                </button>
              </div>
              {evalError && (
                <div role="alert" className="alert alert-warning text-sm py-2">
                  <span>No se pudieron cargar las métricas: {evalError}</span>
                </div>
              )}
              {evaluacion ? (
                <div className="space-y-2 text-sm">
                  <div className="flex flex-wrap items-center gap-x-6 gap-y-2">
                    <span>
                      F1 macro: <strong>{evaluacion.f1_macro as number}</strong>
                    </span>
                    <span>
                      Recall@5: <strong>{evaluacion.recall_at_5 as number}</strong>
                    </span>
                    <span>Muestra: {evaluacion.muestra_tickets as number} tickets</span>
                    <span
                      className={`badge badge-sm ${tipoEvidencia === "medido" ? "badge-success" : "badge-warning"}`}
                      title={explicarEvidencia(tipoEvidencia)}
                    >
                      {tipoEvidencia}
                    </span>
                  </div>
                  <p className="text-xs opacity-80">
                    F1 macro: acierto promedio del clasificador por categoría. Recall@5: proporción de consultas con
                    una solución útil entre las 5 primeras sugeridas. Ambas van de 0 a 1; más alto es mejor.
                  </p>
                  <p className="text-xs opacity-80">{explicarEvidencia(tipoEvidencia)}</p>
                  <p className="text-xs opacity-80">
                    Dataset: {String(evaluacion.dataset ?? "desconocido")}
                    {evaluacion.metodo ? ` · ${String(evaluacion.metodo)}` : ""}
                    {evaluacion.fecha_calculo
                      ? ` · calculado el ${new Date(String(evaluacion.fecha_calculo)).toLocaleDateString("es-PE", { dateStyle: "medium" })}`
                      : ""}
                  </p>
                </div>
              ) : (
                !evalError && (
                  <p className="text-sm opacity-80">
                    {cargando ? "Cargando métricas…" : "Aún no hay métricas calculadas. Pulsa «Recalcular métricas»."}
                  </p>
                )
              )}
            </div>
          </section>
        </>
      )}

      {busquedaOn && (
        <section className="card bg-base-100 shadow mb-4" aria-labelledby="busqueda-titulo">
          <div className="card-body gap-3 p-4 !flex-none">
            <h2 id="busqueda-titulo" className="card-title text-sm">
              Búsqueda directa KEDB (HU16)
            </h2>
            <form
              className="flex gap-2 flex-wrap"
              role="search"
              onSubmit={(e) => {
                e.preventDefault();
                void handleSearch();
              }}
            >
              <input
                type="search"
                className="input input-bordered flex-1 min-w-[12rem]"
                value={searchQ}
                onChange={(e) => setSearchQ(e.target.value)}
                placeholder="Buscar en KEDB..."
                aria-label="Término de búsqueda en la KEDB"
                aria-invalid={searchError ? true : undefined}
                aria-describedby={searchError ? "busqueda-error" : undefined}
              />
              <button type="submit" className="btn btn-primary" disabled={buscando}>
                {buscando ? <span className="loading loading-spinner loading-xs" /> : "Buscar"}
              </button>
            </form>
            <div aria-live="polite">
              {searchError && (
                <p id="busqueda-error" role="alert" className="text-xs text-error">
                  {searchError}
                </p>
              )}
              {searchResults !== null && searchResults.length === 0 && (
                <p className="text-sm opacity-80">No se encontraron resultados para «{termino}».</p>
              )}
              {searchResults !== null && searchResults.length > 0 && (
                <ul className="mt-1 space-y-2 text-sm" aria-label="Resultados de la búsqueda">
                  {searchResults.map((r) => (
                    <li key={r.articulo_o_ticket_id} className="border-b pb-2">
                      {r.titulo || r.articulo_o_ticket_id} — similitud {formatPorcentaje(r.score)}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </section>
      )}

      {(cicloVidaOn || tableroOn) && (
        <section className="card bg-base-100 shadow" aria-labelledby="cola-titulo">
          <div className="card-body gap-3 p-4 !flex-none">
            <h2 id="cola-titulo" className="card-title text-sm">
              Cola de validación
            </h2>
            {artError && (
              <div role="alert" className="alert alert-error text-sm flex-wrap">
                <span>No se pudo cargar el listado: {artError}</span>
                <button className="btn btn-xs" onClick={() => void refresh()}>
                  Reintentar
                </button>
              </div>
            )}
            {!artError && cargando && articulos.length === 0 && (
              <p className="text-sm m-0">Cargando artículos…</p>
            )}
            {!artError && !(cargando && articulos.length === 0) && (
              <p className="text-sm m-0">
                {porEstado("borrador")} borradores por validar · {porEstado("validado")} validados ·{" "}
                {porEstado("obsoleto") + porEstado("archivado")} obsoletos o archivados.
              </p>
            )}
            <div>
              <Link className="btn btn-sm btn-outline" to="/experto">
                Ir a validar en la pantalla del Experto
              </Link>
            </div>
          </div>
        </section>
      )}
    </div>
  );
}
