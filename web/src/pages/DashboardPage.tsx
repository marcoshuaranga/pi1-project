import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, KedbArticulo, Solucion } from "../api";
import { useFeature } from "../featureFlags";
import { formatPorcentaje, mensajeDeError } from "../lib/operador";
import {
  EVALUACION_MEDIDA,
  explicarEvidencia,
  FILTROS_VACIOS,
  FiltrosTablero,
  hayFiltros,
  queryDeFiltros,
  validarRango,
} from "../lib/tablero";
import { useJobRun } from "../useJobRun";

interface DistribucionPrioridades {
  total: number;
  por_prioridad: Record<string, number>;
  porcentajes: Record<string, number> | null;
  tipo_evidencia: string;
  sin_datos: boolean;
}

interface TendenciaRecurrencia {
  periodicidad: string;
  serie: { periodo: string; tickets: number; recurrentes: number; recurrencia: number }[];
  tipo_evidencia: string;
  sin_datos: boolean;
}

const CLASE_BARRA_PRIORIDAD: Record<string, string> = {
  Baja: "bg-info",
  Media: "bg-success",
  Alta: "bg-warning",
  Crítica: "bg-error",
};

/** "2026-04" → "abr. 2026" (mes del periodo AAAA-MM que devuelve la API). */
const formatMes = (periodo: string) => {
  const [anio, mes] = periodo.split("-").map(Number);
  return new Date(anio, mes - 1, 1).toLocaleDateString("es-PE", { month: "short", year: "numeric" });
};

const MIN_BUSQUEDA = 2; // HU16 CA3: debe coincidir con `min_length` de GET /kedb/buscar
const formatIe3Porcentaje = (valor: number) =>
  new Intl.NumberFormat("es-PE", {
    style: "percent",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(valor);

const MAX_FUENTES = 10;

/** HU16: cada resultado se abre para leer la solución y ver de qué tickets salió (trazabilidad N:1). */
function ResultadoKedb({ resultado, articulo }: { resultado: Solucion; articulo?: KedbArticulo }) {
  const solucion = resultado.solucion || articulo?.solucion;
  const fuentes = articulo?.tickets_fuente ?? [];
  return (
    <details>
      <summary className="cursor-pointer py-2">
        {resultado.titulo || resultado.articulo_o_ticket_id} — similitud {formatPorcentaje(resultado.score)}
      </summary>
      <div className="space-y-2 pb-1">
        <p className="whitespace-pre-line m-0">{solucion || "Este artículo no trae texto de solución."}</p>
        <p className="text-xs opacity-80 m-0 break-words">
          {fuentes.length > 0
            ? `${fuentes.length.toLocaleString("es-PE")} tickets fuente: ${fuentes.slice(0, MAX_FUENTES).join(", ")}${
                fuentes.length > MAX_FUENTES ? ` y ${(fuentes.length - MAX_FUENTES).toLocaleString("es-PE")} más` : ""
              }`
            : "Tickets fuente no disponibles."}
        </p>
      </div>
    </details>
  );
}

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
  const [recalculado, setRecalculado] = useState("");

  // HU15: el borrador del formulario se aplica al pulsar "Aplicar", no en cada tecla.
  const [borrador, setBorrador] = useState<FiltrosTablero>(FILTROS_VACIOS);
  const [filtros, setFiltros] = useState<FiltrosTablero>(FILTROS_VACIOS);
  const errorRango = validarRango(borrador.desde, borrador.hasta);

  // HU16
  const [searchQ, setSearchQ] = useState("");
  const [searchResults, setSearchResults] = useState<Solucion[] | null>(null);
  const [searchError, setSearchError] = useState("");
  const [buscando, setBuscando] = useState(false);
  const [terminoBuscado, setTerminoBuscado] = useState("");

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
    setRecalculado("");
    try {
      const done = await jobRun.run(() => api.enqueueEvaluacion(), "Encolando evaluación…");
      if (!done) return; // cancelled by a newer run or unmount
      if (done.success === false) {
        throw new Error(done.error || "La evaluación falló en el worker");
      }
      await refresh();
      setRecalculado(`Métricas recalculadas a las ${new Date().toLocaleTimeString("es-PE", { timeStyle: "short" })}.`);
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
      setTerminoBuscado(termino);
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
  // F5: la búsqueda solo mira validados; se avisa antes de que el usuario falle.
  const sinValidados = !cargando && !artError && articulos.length > 0 && porEstado("validado") === 0;
  const explicacionEvaluacion = tipoEvidencia === "medido" ? EVALUACION_MEDIDA : explicarEvidencia(tipoEvidencia);
  const prioridades = dashboard?.distribucion_prioridades as DistribucionPrioridades | undefined;
  const tendencia = dashboard?.tendencia_recurrencia as TendenciaRecurrencia | undefined;
  const sinAplicar = JSON.stringify(borrador) !== JSON.stringify(filtros);
  const filtroActivo = [
    filtros.categoria && `categoría ${filtros.categoria}`,
    filtros.desde && `desde ${filtros.desde}`,
    filtros.hasta && `hasta ${filtros.hasta}`,
  ]
    .filter(Boolean)
    .join(", ");
  const porCategoria = Object.entries((cobertura?.por_categoria as Record<string, number>) ?? {}).sort(
    (a, b) => b[1] - a[1]
  );
  const maxPrioridad = Math.max(1, ...Object.values(prioridades?.por_prioridad ?? {}));

  return (
    <div className="max-w-5xl mx-auto p-4">
      <div className="navbar page-header page-header-coordinador rounded-lg mb-4 px-4 shadow">
        <h1 className="text-lg font-bold">
          {tableroOn ? "Tablero del Coordinador (HU15)" : "Gestión de conocimiento KEDB"}
        </h1>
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
                      {porEstado("borrador") > 0 && (
                        <Link className="btn btn-sm btn-primary mt-3" to="/experto">
                          Validar {porEstado("borrador").toLocaleString("es-PE")} borradores
                        </Link>
                      )}
                    </div>
                    <div className="rounded-lg border border-dashed border-base-300 p-3">
                      <p className="text-sm m-0">Potencial, si el Experto aprobara todos los borradores</p>
                      <p className="text-2xl font-bold m-0 opacity-80">
                        {typeof ie3Borradores?.valor === "number"
                          ? formatIe3Porcentaje(ie3Borradores.valor)
                          : "Sin datos"}
                      </p>
                      <p className="text-xs opacity-80 m-0">
                        {typeof ie3Borradores?.valor === "number"
                          ? `${Number(ie3Borradores.numerador).toLocaleString("es-PE")} de ${Number(ie3Borradores.denominador).toLocaleString("es-PE")} recurrentes · aún no es cobertura lograda`
                          : "Sin artículos generados"}
                      </p>
                    </div>
                  </div>
                  <p className="text-xs opacity-80 m-0">
                    Un recurrente está cubierto si un artículo tiene como fuente un ticket con su mismo título. Es un
                    conteo directo, sin etiquetado de expertos.
                  </p>
                  <p className="text-xs opacity-80 m-0">
                    Alcance: {Number(ie3Universo?.recurrentes ?? 0).toLocaleString("es-PE")} recurrentes entre los{" "}
                    {Number(ie3Universo?.tickets_procesados ?? 0).toLocaleString("es-PE")} tickets cargados
                    {typeof ie3Universo?.recurrencia === "number"
                      ? ` (${formatIe3Porcentaje(ie3Universo.recurrencia)})`
                      : ""}
                    . No cambia con los filtros.
                  </p>
                  <details className="text-xs">
                    <summary className="cursor-pointer py-1">Por qué difiere de la cifra del estudio</summary>
                    <p className="opacity-80 m-0">
                      El 82.6 % del estudio se calculó por título exacto sobre los 96,000 tickets del histórico. Aquí
                      solo se cuentan los tickets cargados en esta instancia
                      {ie3Archivo ? ` (${ie3Archivo})` : ""}, y uno es recurrente si su título normalizado ya había
                      aparecido antes.
                    </p>
                  </details>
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
              <div>
                <h2 id="filtros-titulo" className="card-title text-sm">
                  Filtros del ciclo, prioridades y recurrencia
                </h2>
                <p className="text-xs opacity-80 m-0">
                  Afectan a las tres secciones de abajo. La fecha es la de generación del artículo (ciclo), de atención
                  (prioridades) y de apertura del ticket (recurrencia).
                </p>
              </div>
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
              <p className="text-xs m-0" role="status">
                {sinAplicar ? "Hay cambios sin aplicar." : filtroActivo ? `Filtro activo: ${filtroActivo}.` : ""}
              </p>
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
                <ol className="grid grid-cols-1 sm:grid-cols-2 gap-3 list-none p-0 m-0">
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">1 · Generados desde tickets resueltos</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.total_articulos as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">
                      {cobertura ? `${Number(cobertura.borradores ?? 0)} por validar` : "Sin cargar"}
                    </p>
                    <Link className="link text-xs inline-block py-1" to="/experto">
                      Abrir la cola de validación
                    </Link>
                  </li>
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">2 · Validados por el Experto</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.validados as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">
                      {!cobertura ? "Sin cargar" : Number(cobertura.validados ?? 0) === 0 ? "Aún ninguno: nada se sugiere todavía" : "Pueden aparecer como solución sugerida"}
                    </p>
                  </li>
                </ol>
                {porCategoria.length > 0 && (
                  <details className="text-sm">
                    <summary className="cursor-pointer py-1">Artículos por categoría ({porCategoria.length})</summary>
                    <ul className="list-none p-0 m-0 space-y-1">
                      {porCategoria.map(([categoria, n]) => (
                        <li key={categoria} className="flex justify-between gap-3">
                          <span>{categoria}</span>
                          <span className="tabular-nums">{n.toLocaleString("es-PE")}</span>
                        </li>
                      ))}
                    </ul>
                  </details>
                )}
              </div>
            </section>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4 items-start">
            <section className="card bg-base-100 shadow" aria-labelledby="prioridades-titulo" aria-busy={cargando}>
              <div className={`card-body gap-3 p-4 !flex-none ${cargando && dashboard ? "opacity-60" : ""}`}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 id="prioridades-titulo" className="card-title text-sm">
                    Distribución de prioridades
                  </h2>
                  {prioridades && (
                    <span
                      className={`badge badge-sm ${prioridades.tipo_evidencia === "medido" ? "badge-success" : "badge-warning"}`}
                      title={explicarEvidencia(prioridades.tipo_evidencia)}
                    >
                      {prioridades.tipo_evidencia}
                    </span>
                  )}
                </div>
                {!prioridades ? (
                  cargando ? (
                    <div role="status" aria-label="Cargando prioridades" className="skeleton h-28" />
                  ) : (
                    <p className="text-sm opacity-80 m-0">Distribución no disponible.</p>
                  )
                ) : prioridades.sin_datos ? (
                  <p className="text-sm opacity-80 m-0" role="status">
                    No hay tickets atendidos en la categoría y el rango de fechas elegidos.
                  </p>
                ) : (
                  <>
                    <ul className="space-y-2 text-sm list-none p-0 m-0" aria-label="Tickets por prioridad">
                      {Object.entries(prioridades.por_prioridad).map(([prioridad, n]) => (
                        <li key={prioridad} className="grid grid-cols-[4.5rem_1fr_6rem] items-center gap-2">
                          <span>{prioridad}</span>
                          <span className="h-3 rounded bg-base-200" aria-hidden="true">
                            <span
                              className={`block h-3 rounded ${CLASE_BARRA_PRIORIDAD[prioridad] ?? "bg-primary"}`}
                              style={{ width: `${(n / maxPrioridad) * 100}%` }}
                            />
                          </span>
                          <span className="text-right tabular-nums">
                            {n.toLocaleString("es-PE")} ({formatPorcentaje(prioridades.porcentajes?.[prioridad] ?? 0)})
                          </span>
                        </li>
                      ))}
                    </ul>
                    <p className="text-xs opacity-80 m-0">
                      Prioridad asignada por el sistema a {prioridades.total.toLocaleString("es-PE")} tickets atendidos,
                      según la fecha de atención.
                    </p>
                  </>
                )}
              </div>
            </section>

            <section className="card bg-base-100 shadow" aria-labelledby="tendencia-titulo" aria-busy={cargando}>
              <div className={`card-body gap-3 p-4 !flex-none ${cargando && dashboard ? "opacity-60" : ""}`}>
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 id="tendencia-titulo" className="card-title text-sm">
                    Recurrencia por mes
                  </h2>
                  {tendencia && (
                    <span
                      className={`badge badge-sm ${tendencia.tipo_evidencia === "medido" ? "badge-success" : "badge-warning"}`}
                      title={explicarEvidencia(tendencia.tipo_evidencia)}
                    >
                      {tendencia.tipo_evidencia}
                    </span>
                  )}
                </div>
                {!tendencia ? (
                  cargando ? (
                    <div role="status" aria-label="Cargando recurrencia" className="skeleton h-28" />
                  ) : (
                    <p className="text-sm opacity-80 m-0">Recurrencia no disponible.</p>
                  )
                ) : tendencia.sin_datos ? (
                  <p className="text-sm opacity-80 m-0" role="status">
                    No hay tickets del histórico en la categoría y el rango de fechas elegidos.
                  </p>
                ) : (
                  <>
                    <div className="overflow-x-auto max-h-72">
                      <table className="table table-xs">
                        <caption className="sr-only">Tickets y porcentaje de recurrencia por mes</caption>
                        <thead>
                          <tr>
                            <th scope="col">Mes</th>
                            <th scope="col" className="text-right">
                              Tickets
                            </th>
                            <th scope="col" className="text-right">
                              Recurrentes
                            </th>
                            <th scope="col">Recurrencia</th>
                          </tr>
                        </thead>
                        <tbody>
                          {tendencia.serie.map((p) => (
                            <tr key={p.periodo}>
                              <td className="whitespace-nowrap">{formatMes(p.periodo)}</td>
                              <td className="text-right tabular-nums">{p.tickets.toLocaleString("es-PE")}</td>
                              <td className="text-right tabular-nums">{p.recurrentes.toLocaleString("es-PE")}</td>
                              <td>
                                <div className="flex items-center gap-2">
                                  <span className="hidden sm:block h-2 w-20 rounded bg-base-200" aria-hidden="true">
                                    <span
                                      className="block h-2 rounded bg-primary"
                                      style={{ width: `${p.recurrencia * 100}%` }}
                                    />
                                  </span>
                                  <span className="tabular-nums">{formatPorcentaje(p.recurrencia)}</span>
                                </div>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    <p className="text-xs opacity-80 m-0">
                      Un ticket es recurrente si el mismo título ya apareció antes en el histórico, la misma regla que
                      la cobertura. Se agrupa por fecha de apertura.
                    </p>
                  </>
                )}
              </div>
            </section>
          </div>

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
              <div aria-live="polite" role="status" className="text-sm">
                {jobRun.busy ? (
                  <p className="flex flex-wrap items-center gap-2 m-0">
                    <span>{jobRun.status}</span>
                    <button type="button" className="btn btn-xs btn-ghost" onClick={jobRun.cancel}>
                      Dejar de esperar
                    </button>
                  </p>
                ) : (
                  recalculado && <p className="m-0">{recalculado}</p>
                )}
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
                      title={explicacionEvaluacion}
                    >
                      {tipoEvidencia}
                    </span>
                  </div>
                  <p className="text-xs opacity-80">{explicacionEvaluacion}</p>
                  <details className="text-xs">
                    <summary className="cursor-pointer py-1">Cómo se calcula</summary>
                    <div className="space-y-1 opacity-80">
                      <p className="m-0">F1 macro: acierto promedio del clasificador por categoría.</p>
                      <p className="m-0">
                        Recall@5: proporción de consultas que recuperan lo esperado entre las 5 primeras sugerencias.
                        {evaluacion.metodo ? ` Método: ${String(evaluacion.metodo)}.` : ""}
                      </p>
                      <p className="m-0">Ambas van de 0 a 1; más alto es mejor.</p>
                      <p className="m-0">
                        Dataset: {String(evaluacion.dataset ?? "desconocido")}
                        {evaluacion.fecha_calculo
                          ? ` · calculado el ${new Date(String(evaluacion.fecha_calculo)).toLocaleDateString("es-PE", { dateStyle: "medium" })}`
                          : ""}
                      </p>
                    </div>
                  </details>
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
            {sinValidados && (
              <p className="text-sm m-0">
                La búsqueda solo mira artículos validados y todavía no hay ninguno.{" "}
                <Link className="link" to="/experto">
                  Validar borradores
                </Link>
              </p>
            )}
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
                <p className="text-sm opacity-80">No se encontraron resultados para «{terminoBuscado}».</p>
              )}
              {searchResults !== null && searchResults.length > 0 && (
                <ul className="mt-1 space-y-2 text-sm" aria-label="Resultados de la búsqueda">
                  {searchResults.map((r) => (
                    <li key={r.articulo_o_ticket_id} className="border-b border-base-300 pb-2">
                      <ResultadoKedb resultado={r} articulo={articulos.find((a) => a.articulo_id === r.articulo_o_ticket_id)} />
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </section>
      )}

      {((cicloVidaOn && !tableroOn) || (tableroOn && artError)) && (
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
