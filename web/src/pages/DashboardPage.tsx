import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api, JobTimeoutError, KedbArticulo, Solucion } from "../api";
import { useFeature } from "../featureFlags";
import { formatPorcentaje, mensajeDeError } from "../lib/operador";
import {
  EVALUACION_MEDIDA,
  explicarEvidencia,
  FILTROS_VACIOS,
  FiltrosTablero,
  hayFiltros,
  OBJETIVO_F1,
  OBJETIVO_RECALL5,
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
const MESES_VISIBLES = 6;
const MUESTRA_MINIMA = 30; // por debajo de esto, una distribución no se lee como representativa
const MAX_ESPERA_EVALUACION_MS = 5 * 60_000;

/** C9: etiqueta de evidencia cuya explicación se abre con clic, toque o teclado. */
function Evidencia({ tipo, explicacion }: { tipo: string; explicacion: string }) {
  return (
    <details className="dropdown dropdown-end">
      <summary className="btn btn-xs btn-outline list-none" aria-label={`Dato ${tipo}: ver qué significa`}>
        {tipo} ?
      </summary>
      <div className="dropdown-content z-10 mt-1 w-60 rounded-lg border border-base-300 bg-base-100 p-3 text-xs shadow">
        {explicacion}
      </div>
    </details>
  );
}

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
  const jobRun = useJobRun();
  const [recalculado, setRecalculado] = useState("");
  // El error del recálculo vive en la tarjeta de métricas, junto al botón que lo provocó.
  const [recalcError, setRecalcError] = useState<{ mensaje: string; reintentar: "calcular" | "leer" } | null>(null);
  const [dejoDeEsperar, setDejoDeEsperar] = useState(false);
  const [segundos, setSegundos] = useState(0);

  // HU15: el borrador del formulario se aplica al pulsar "Aplicar", no en cada tecla.
  const [borrador, setBorrador] = useState<FiltrosTablero>(FILTROS_VACIOS);
  // `filtros` son los que corresponden a los datos en pantalla: solo cambian si la carga tiene éxito.
  const [filtros, setFiltros] = useState<FiltrosTablero>(FILTROS_VACIOS);
  const intento = useRef<FiltrosTablero>(FILTROS_VACIOS);
  const secuencia = useRef(0);
  const errorRango = validarRango(borrador.desde, borrador.hasta);

  // HU16
  const [searchQ, setSearchQ] = useState("");
  const [searchResults, setSearchResults] = useState<Solucion[] | null>(null);
  const [searchError, setSearchError] = useState("");
  const [buscando, setBuscando] = useState(false);
  const [terminoBuscado, setTerminoBuscado] = useState("");

  const [catalogo, setCatalogo] = useState<string[]>([]);
  const [catalogoError, setCatalogoError] = useState(false);
  const [todosLosMeses, setTodosLosMeses] = useState(false);

  const categorias = useMemo(
    () => [...new Set([...catalogo, ...articulos.map((a) => a.categoria)])].sort((a, b) => a.localeCompare(b)),
    [catalogo, articulos]
  );

  const cargarCatalogo = async () => {
    try {
      setCatalogo(await api.categorias());
      setCatalogoError(false);
    } catch {
      setCatalogoError(true);
    }
  };

  const leerEvaluacion = async () => {
    try {
      setEvaluacion(await api.getEvaluacion());
      setEvalError("");
      return true;
    } catch (e) {
      setEvalError(mensajeDeError(e));
      return false;
    }
  };

  const refresh = async (aplicados: FiltrosTablero = filtros) => {
    const id = ++secuencia.current;
    intento.current = aplicados;
    setCargando(true);
    const [dash, evalMetrics, arts] = await Promise.allSettled([
      tableroOn ? api.getDashboard(queryDeFiltros(aplicados)) : Promise.resolve(null),
      tableroOn ? api.getEvaluacion() : Promise.resolve(null),
      cicloVidaOn || tableroOn ? api.listArticulos() : Promise.resolve([] as KedbArticulo[]),
    ]);
    if (id !== secuencia.current) return; // llegó tarde: ya hay una carga más reciente
    if (dash.status === "fulfilled") {
      setDashboard(dash.value);
      setFiltros(aplicados);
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

  const reintentar = () => {
    if (catalogoError) void cargarCatalogo();
    void refresh(intento.current);
  };

  useEffect(() => {
    void refresh();
    if (tableroOn) void cargarCatalogo();
    return () => jobRun.cancel();
    // Se recarga cuando llegan los flags del servidor (ADR-0011).
  }, [tableroOn, cicloVidaOn]);

  useEffect(() => {
    if (!jobRun.busy) return;
    const inicio = Date.now();
    setSegundos(0);
    const reloj = setInterval(() => setSegundos(Math.round((Date.now() - inicio) / 1000)), 1000);
    return () => clearInterval(reloj);
  }, [jobRun.busy]);

  const aplicarFiltros = async () => {
    if (errorRango) return; // CA3: no se envía un rango inválido
    await refresh(borrador);
  };

  const limpiarFiltros = async () => {
    setBorrador(FILTROS_VACIOS);
    await refresh(FILTROS_VACIOS);
  };

  const mostrarResultado = async () => {
    setRecalcError(null);
    if (await leerEvaluacion()) {
      setDejoDeEsperar(false);
      return true;
    }
    return false;
  };

  const anunciarRecalculo = () =>
    setRecalculado(`Métricas recalculadas a las ${new Date().toLocaleTimeString("es-PE", { timeStyle: "short" })}`);

  const handleRecompute = async () => {
    setRecalcError(null);
    setRecalculado("");
    setDejoDeEsperar(false);
    try {
      const done = await jobRun.run(() => api.enqueueEvaluacion(), "Encolando evaluación…", {
        maxMs: MAX_ESPERA_EVALUACION_MS,
      });
      if (!done) return; // cancelled by a newer run or unmount
      if (done.success === false) {
        throw new Error(done.error || "La evaluación falló en el worker");
      }
    } catch (e) {
      // Tras agotar la espera el trabajo puede seguir vivo: se ofrece leer, no encolar otro.
      setRecalcError(
        e instanceof JobTimeoutError
          ? { mensaje: e.message, reintentar: "leer" }
          : { mensaje: `No se pudo recalcular: ${mensajeDeError(e)}`, reintentar: "calcular" }
      );
      return;
    }
    if (await mostrarResultado()) anunciarRecalculo();
    else setRecalcError({ mensaje: "El cálculo terminó, pero no se pudo leer el resultado.", reintentar: "leer" });
  };

  const verUltimoResultado = async () => {
    if (await mostrarResultado()) setRecalculado("Se muestra el último resultado disponible.");
    else setRecalcError({ mensaje: "No se pudo leer el resultado.", reintentar: "leer" });
  };

  const dejarDeEsperar = () => {
    jobRun.cancel();
    setDejoDeEsperar(true);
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
  const meses = [...(tendencia?.serie ?? [])].reverse();
  const mesesVisibles = todosLosMeses ? meses : meses.slice(0, MESES_VISIBLES);
  // La evaluación sobre tickets_eval busca el mismo ticket: no es el indicador del proyecto (PI-57).
  const recallExacto = String(evaluacion?.dataset ?? "") === "tickets_eval";
  const retirados = cobertura
    ? Math.max(
        0,
        Number(cobertura.total_articulos ?? 0) - Number(cobertura.borradores ?? 0) - Number(cobertura.validados ?? 0)
      )
    : 0;

  return (
    <div className="max-w-5xl mx-auto p-4">
      <div className="navbar page-header page-header-coordinador rounded-lg mb-4 px-4 shadow">
        <h1 className="text-lg font-bold">
          {tableroOn ? "Tablero del Coordinador" : "Gestión de conocimiento KEDB"}
        </h1>
      </div>

      {tableroOn && (
        <>
          {dashError && (
            <div role="alert" className="alert alert-error mb-4 text-sm flex-wrap">
              <span>
                {dashboard
                  ? `No se pudo actualizar el tablero: ${dashError} Se siguen mostrando los datos anteriores (${filtroActivo ? `filtro: ${filtroActivo}` : "sin filtro"}).`
                  : `No se pudo cargar el tablero: ${dashError}`}
              </span>
              <button className="btn btn-xs" onClick={reintentar} disabled={cargando}>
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
                {ie3 && <Evidencia tipo={ie3Tipo} explicacion={explicarEvidencia(ie3Tipo)} />}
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
                      solo se cuentan los tickets cargados en la plataforma, y uno es recurrente si un título
                      equivalente ya había aparecido antes.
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
                  Afectan al ciclo, las prioridades y la recurrencia. Cada sección indica qué fecha usa.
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
                  {catalogoError && (
                    <span className="text-xs mt-1">
                      No se pudo cargar el catálogo: solo aparecen categorías con artículos.
                    </span>
                  )}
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
                {cargando ? "Actualizando los datos…" : sinAplicar ? "Hay cambios sin aplicar." : filtroActivo ? `Filtro activo: ${filtroActivo}.` : ""}
              </p>
              <div className="flex gap-2">
                <button type="submit" className="btn btn-sm btn-primary" disabled={Boolean(errorRango) || cargando}>
                  {cargando && <span className="loading loading-spinner loading-xs" aria-hidden="true" />}
                  {cargando ? "Actualizando…" : "Aplicar"}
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
                <p className="font-semibold">Sin artículos KEDB para estos filtros</p>
                <p className="text-sm opacity-80">
                  Ningún artículo cumple la categoría y las fechas de generación elegidas. Las prioridades y la
                  recurrencia se muestran aparte.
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
              <div className="card-body gap-3 p-4 !flex-none">
                <div>
                  <h2 id="ciclo-kedb-titulo" className="card-title text-sm">
                    Del ticket resuelto a la sugerencia
                  </h2>
                  <p className="text-xs opacity-80 m-0">Artículos según su fecha de generación.</p>
                </div>
                <ol className="grid grid-cols-1 sm:grid-cols-3 gap-3 list-none p-0 m-0">
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">1 · Tickets resueltos cargados</p>
                    <p className="text-2xl font-bold m-0">
                      {ie3Universo?.tickets_procesados != null
                        ? Number(ie3Universo.tickets_procesados).toLocaleString("es-PE")
                        : "—"}
                    </p>
                    <p className="text-xs opacity-80 m-0">Materia prima de los artículos; no cambia con los filtros</p>
                  </li>
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">2 · Artículos generados</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.total_articulos as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">
                      {cobertura
                        ? `${Number(cobertura.borradores ?? 0)} por validar${retirados > 0 ? ` · ${retirados} retirados` : ""}`
                        : cargando
                          ? "Cargando…"
                          : "No disponible"}
                    </p>
                    <Link className="link text-xs inline-block py-1" to="/experto">
                      Abrir la cola de validación
                    </Link>
                  </li>
                  <li className="rounded-lg border border-base-300 p-3">
                    <p className="text-xs opacity-80 m-0">3 · Validados por el Experto</p>
                    <p className="text-2xl font-bold m-0">{(cobertura?.validados as number) ?? "—"}</p>
                    <p className="text-xs opacity-80 m-0">
                      {!cobertura
                        ? cargando
                          ? "Cargando…"
                          : "No disponible"
                        : Number(cobertura.validados ?? 0) === 0
                          ? "Aún ninguno: nada se sugiere todavía"
                          : "Pueden sugerirse al Operador"}
                    </p>
                  </li>
                </ol>
                <p className="text-xs opacity-80 m-0">Cuántas veces se reutiliza una sugerencia todavía no se mide.</p>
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
              <div className="card-body gap-3 p-4 !flex-none">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 id="prioridades-titulo" className="card-title text-sm">
                      Distribución de prioridades
                    </h2>
                    <p className="text-xs opacity-80 m-0">Según la fecha de atención.</p>
                  </div>
                  {prioridades && (
                    <Evidencia tipo={prioridades.tipo_evidencia} explicacion={explicarEvidencia(prioridades.tipo_evidencia)} />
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
                    {prioridades.total < MUESTRA_MINIMA && (
                      <p className="alert alert-warning text-xs py-2 m-0">
                        Muestra pequeña: solo {prioridades.total.toLocaleString("es-PE")} tickets atendidos. No representa
                        la distribución real.
                      </p>
                    )}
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
                      Prioridad asignada por el sistema a {prioridades.total.toLocaleString("es-PE")} tickets atendidos.
                    </p>
                  </>
                )}
              </div>
            </section>

            <section className="card bg-base-100 shadow" aria-labelledby="tendencia-titulo" aria-busy={cargando}>
              <div className="card-body gap-3 p-4 !flex-none">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div>
                    <h2 id="tendencia-titulo" className="card-title text-sm">
                      Recurrencia por mes
                    </h2>
                    <p className="text-xs opacity-80 m-0">Según la fecha de apertura del ticket.</p>
                  </div>
                  {tendencia && (
                    <Evidencia tipo={tendencia.tipo_evidencia} explicacion={explicarEvidencia(tendencia.tipo_evidencia)} />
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
                    <div className="overflow-x-auto">
                      <table className="table table-xs">
                        <caption className="sr-only">Tickets y porcentaje de recurrencia por mes, del más reciente al más antiguo</caption>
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
                          {mesesVisibles.map((p) => (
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
                    {meses.length > MESES_VISIBLES && (
                      <button
                        type="button"
                        className="btn btn-xs btn-ghost self-start"
                        aria-expanded={todosLosMeses}
                        onClick={() => setTodosLosMeses((v) => !v)}
                      >
                        {todosLosMeses ? `Ver solo los últimos ${MESES_VISIBLES} meses` : `Ver los ${meses.length} meses`}
                      </button>
                    )}
                    <p className="text-xs opacity-80 m-0">
                      Un ticket es recurrente si el mismo título ya apareció antes en el histórico, la misma regla que
                      la cobertura.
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
              <p className="text-xs opacity-80 m-0">
                Recalcular evalúa de nuevo una muestra de tickets y reemplaza el resultado anterior.
              </p>
              <div className="flex flex-wrap items-center gap-2 text-sm">
                <p role="status" className="m-0">
                  {jobRun.busy
                    ? jobRun.status
                    : dejoDeEsperar
                      ? "Dejaste de esperar. El cálculo sigue en segundo plano."
                      : recalculado}
                </p>
                {jobRun.busy && (
                  <>
                    <span className="tabular-nums" aria-hidden="true">
                      {segundos} s
                    </span>
                    <button type="button" className="btn btn-xs btn-ghost" onClick={dejarDeEsperar}>
                      Dejar de esperar
                    </button>
                  </>
                )}
                {!jobRun.busy && dejoDeEsperar && (
                  <button type="button" className="btn btn-xs btn-outline" onClick={() => void verUltimoResultado()}>
                    Ver el último resultado
                  </button>
                )}
              </div>
              {recalcError && (
                <div role="alert" className="alert alert-error text-sm py-2 flex-wrap">
                  <span>{recalcError.mensaje}</span>
                  <button
                    type="button"
                    className="btn btn-xs"
                    onClick={() => void (recalcError.reintentar === "calcular" ? handleRecompute() : verUltimoResultado())}
                  >
                    Reintentar
                  </button>
                </div>
              )}
              {evalError && !recalcError && (
                <div role="alert" className="alert alert-warning text-sm py-2 flex-wrap">
                  <span>No se pudieron cargar las métricas: {evalError}</span>
                  <button type="button" className="btn btn-xs" onClick={() => void leerEvaluacion()}>
                    Reintentar
                  </button>
                </div>
              )}
              {evaluacion ? (
                <div className="space-y-2 text-sm">
                  <dl className="grid grid-cols-1 sm:grid-cols-2 gap-3 m-0">
                    <div>
                      <dt>Acierto del clasificador (F1 macro)</dt>
                      <dd className="m-0 text-xl font-bold">{evaluacion.f1_macro as number}</dd>
                      <dd className="m-0 text-xs opacity-80">Objetivo (meta, no medición): {OBJETIVO_F1} o más.</dd>
                    </div>
                    <div>
                      <dt>{recallExacto ? "Mismo ticket entre las 5 primeras (Recall@5 exacto)" : "Acierto entre las 5 primeras (Recall@5)"}</dt>
                      <dd className="m-0 text-xl font-bold">{evaluacion.recall_at_5 as number}</dd>
                      <dd className="m-0 text-xs opacity-80">
                        {recallExacto
                          ? `Solo informativo. El indicador del proyecto se mide por categoría (objetivo ${OBJETIVO_RECALL5} o más) y no se compara con esta cifra.`
                          : `Objetivo (meta, no medición): ${OBJETIVO_RECALL5} o más.`}
                      </dd>
                    </div>
                  </dl>
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <span>Muestra: {evaluacion.muestra_tickets as number} tickets</span>
                    <Evidencia tipo={tipoEvidencia} explicacion={explicacionEvaluacion} />
                  </div>
                  <details className="text-xs">
                    <summary className="cursor-pointer py-1">Cómo se calcula</summary>
                    <div className="space-y-1 opacity-80">
                      <p className="m-0">F1 macro: acierto promedio del clasificador por categoría.</p>
                      <p className="m-0">
                        Recall@5: proporción de consultas que recuperan lo esperado entre las 5 primeras sugerencias.
                      </p>
                      <p className="m-0">Ambas van de 0 a 1; más alto es mejor.</p>
                      <p className="m-0">
                        Detalle técnico: {evaluacion.metodo ? `${String(evaluacion.metodo)}; ` : ""}conjunto{" "}
                        {String(evaluacion.dataset ?? "desconocido")}
                        {evaluacion.fecha_calculo
                          ? `; calculado el ${new Date(String(evaluacion.fecha_calculo)).toLocaleDateString("es-PE", { dateStyle: "medium" })}`
                          : ""}
                        .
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
              Búsqueda directa en la KEDB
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
                <button className="btn btn-xs" onClick={reintentar}>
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
