import { useEffect, useMemo, useState } from "react";
import { api, KedbArticulo } from "../api";
import { mensajeDeError } from "../lib/operador";
import { accionesDe, claseBadgeEstado, confirmacionDe } from "../lib/tablero";

const POR_PAGINA = 10;
// En móvil los controles pasan a 44 px de alto como mínimo.
const TACTIL = "max-md:h-11 max-md:min-h-[2.75rem] max-md:text-sm";

/** HU17: gestión del ciclo de vida de los artículos KEDB (vive en la pantalla del Experto). */
export default function CicloVidaPanel() {
  const [articulos, setArticulos] = useState<KedbArticulo[]>([]);
  const [cargando, setCargando] = useState(true);
  const [error, setError] = useState("");
  const [aviso, setAviso] = useState("");
  const [cambiando, setCambiando] = useState<string | null>(null);
  const [estado, setEstado] = useState("");
  const [pagina, setPagina] = useState(0);

  const cargar = async () => {
    setCargando(true);
    try {
      setArticulos(await api.listArticulos());
      setError("");
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setCargando(false);
    }
  };

  useEffect(() => {
    void cargar();
  }, []);

  const conteo = useMemo(() => {
    const c = new Map<string, number>();
    for (const a of articulos) c.set(a.estado, (c.get(a.estado) ?? 0) + 1);
    return c;
  }, [articulos]);

  const filtrados = useMemo(
    () => (estado ? articulos.filter((a) => a.estado === estado) : articulos),
    [articulos, estado]
  );
  const paginas = Math.max(1, Math.ceil(filtrados.length / POR_PAGINA));
  const paginaActual = Math.min(pagina, paginas - 1);
  const visibles = filtrados.slice(paginaActual * POR_PAGINA, (paginaActual + 1) * POR_PAGINA);

  const cambiarEstado = async (a: KedbArticulo, destino: string) => {
    const mensaje = confirmacionDe(destino, a.titulo);
    if (mensaje && !window.confirm(mensaje)) return;
    setError("");
    setAviso("");
    setCambiando(a.articulo_id);
    try {
      const actualizado = await api.cambiarEstadoArticulo(a.articulo_id, destino);
      setArticulos((lista) => lista.map((x) => (x.articulo_id === a.articulo_id ? actualizado : x)));
      setAviso(`«${a.titulo}» pasó a ${actualizado.estado}.`);
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setCambiando(null);
    }
  };

  const elegirEstado = (e: string) => {
    setEstado(e);
    setPagina(0);
  };

  return (
    <section className="card bg-base-100 shadow mt-4" aria-labelledby="ciclo-titulo">
      <div className="card-body gap-3 p-4 !flex-none">
        <h2 id="ciclo-titulo" className="card-title text-sm">
          Ciclo de vida de los artículos
        </h2>
        <div role="status" aria-live="polite">
          {aviso && <div className="alert alert-success text-sm">{aviso}</div>}
        </div>
        {error && (
          <div role="alert" className="alert alert-error text-sm flex-wrap">
            <span>No se pudo completar la operación: {error}</span>
            <button className={`btn btn-xs ${TACTIL}`} onClick={() => void cargar()}>
              Reintentar
            </button>
          </div>
        )}
        {!error && !cargando && articulos.length === 0 && (
          <p className="text-sm opacity-80">Aún no hay artículos KEDB.</p>
        )}
        {articulos.length > 0 && (
          <>
            <div className="flex flex-wrap gap-2" role="group" aria-label="Filtrar por estado">
              <button
                type="button"
                className={`btn btn-xs ${TACTIL} ${estado === "" ? "btn-primary" : "btn-outline"}`}
                aria-pressed={estado === ""}
                onClick={() => elegirEstado("")}
              >
                Todos ({articulos.length})
              </button>
              {[...conteo.entries()].map(([e, n]) => (
                <button
                  key={e}
                  type="button"
                  className={`btn btn-xs ${TACTIL} ${estado === e ? "btn-primary" : "btn-outline"}`}
                  aria-pressed={estado === e}
                  onClick={() => elegirEstado(e)}
                >
                  {e} ({n})
                </button>
              ))}
            </div>
            <div className="overflow-x-auto">
              {/* En móvil cada fila es una tarjeta; los roles conservan la semántica de tabla. */}
              <table role="table" className="table table-sm max-md:block">
                <caption className="sr-only">
                  Artículos KEDB con su estado y las acciones de ciclo de vida disponibles
                </caption>
                <thead className="max-md:sr-only">
                  <tr>
                    <th scope="col">ID</th>
                    <th scope="col">Título</th>
                    <th scope="col">Estado</th>
                    <th scope="col">Categoría</th>
                    <th scope="col">Acciones</th>
                  </tr>
                </thead>
                <tbody role="rowgroup" className="max-md:block max-md:space-y-3">
                  {visibles.map((a) => (
                    <tr
                      key={a.articulo_id}
                      role="row"
                      className="max-md:flex max-md:flex-wrap max-md:items-center max-md:gap-2 max-md:rounded-lg max-md:border max-md:border-base-300 max-md:p-3"
                    >
                      <td role="cell" className="font-mono text-xs whitespace-nowrap max-md:order-3 max-md:p-0 max-md:opacity-80">{a.articulo_id}</td>
                      <td role="cell" className="md:max-w-[14rem] max-md:order-1 max-md:w-full max-md:p-0 max-md:text-sm max-md:font-semibold">
                        <span className="md:line-clamp-2">{a.titulo}</span>
                      </td>
                      <td role="cell" className="max-md:order-2 max-md:p-0">
                        <span className={`badge badge-sm ${claseBadgeEstado(a.estado)}`}>{a.estado}</span>
                      </td>
                      <td role="cell" className="text-xs md:max-w-[12rem] max-md:order-4 max-md:w-full max-md:p-0">
                        <span className="md:line-clamp-2 whitespace-normal">{a.categoria}</span>
                      </td>
                      <td role="cell" className="max-md:order-5 max-md:w-full max-md:p-0 max-md:has-[div:empty]:hidden">
                        <div className="flex flex-wrap gap-1 max-md:gap-2">
                          {accionesDe(a.estado).map(({ destino, etiqueta }) => (
                            <button
                              key={destino}
                              className={`btn btn-xs btn-outline max-md:flex-1 ${TACTIL}`}
                              disabled={cambiando === a.articulo_id}
                              aria-label={`${etiqueta}: ${a.titulo}`}
                              onClick={() => void cambiarEstado(a, destino)}
                            >
                              {etiqueta}
                            </button>
                          ))}
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {paginas > 1 && (
              <nav className="flex items-center justify-between gap-2 text-sm" aria-label="Paginación de artículos">
                <button
                  type="button"
                  className={`btn btn-xs btn-outline ${TACTIL}`}
                  disabled={paginaActual === 0}
                  onClick={() => setPagina(paginaActual - 1)}
                >
                  Anterior
                </button>
                <span className="text-center">
                  Página {paginaActual + 1} de {paginas} · {filtrados.length} artículos
                </span>
                <button
                  type="button"
                  className={`btn btn-xs btn-outline ${TACTIL}`}
                  disabled={paginaActual >= paginas - 1}
                  onClick={() => setPagina(paginaActual + 1)}
                >
                  Siguiente
                </button>
              </nav>
            )}
          </>
        )}
      </div>
    </section>
  );
}
