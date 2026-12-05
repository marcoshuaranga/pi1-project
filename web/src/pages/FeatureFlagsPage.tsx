import { useState } from "react";
import { api } from "../api";
import { FLAG_INFO, useFlags, useSetFlags, type FeatureName } from "../featureFlags";

export default function FeatureFlagsPage() {
  const flags = useFlags();
  const publish = useSetFlags();
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState("");

  const run = async (key: string, action: () => Promise<Parameters<typeof publish>[0]>) => {
    setBusy(key);
    setError("");
    try {
      publish(await action());
    } catch (e) {
      setError(e instanceof Error ? e.message : "No se pudo actualizar el flag.");
    } finally {
      setBusy(null);
    }
  };

  const names = Object.keys(FLAG_INFO) as FeatureName[];

  return (
    <div>
      <div className="navbar page-header bg-accent text-accent-content rounded-lg mb-4 px-4 shadow">
        <div className="page-header-title">
          <span className="text-lg font-semibold">Feature flags</span>
        </div>
        <div className="page-header-actions">
          <button
            type="button"
            className="btn btn-sm btn-neutral"
            disabled={busy !== null}
            onClick={() => run("reset", api.resetFeatureFlags)}
          >
            Restablecer valores del entorno
          </button>
        </div>
      </div>

      {error && <div className="alert alert-error mb-4">{error}</div>}

      <div className="card bg-base-100 shadow">
        <ul className="divide-y divide-base-300">
          {names.map((name) => {
            const info = FLAG_INFO[name];
            return (
              <li key={name} className="flex items-center gap-4 p-4">
                <div className="flex-1 min-w-0">
                  <p className="font-medium">
                    {info.titulo} <span className="badge badge-ghost badge-sm">{info.hu}</span>
                  </p>
                  <p className="text-sm opacity-70">{info.descripcion}</p>
                  <code className="text-xs opacity-60">{name}</code>
                </div>
                <label className="flex items-center gap-2">
                  <span className="text-sm">{flags[name] ? "Habilitado" : "Deshabilitado"}</span>
                  <input
                    type="checkbox"
                    className="toggle toggle-success"
                    checked={flags[name]}
                    disabled={busy !== null}
                    aria-label={`${info.titulo}: ${flags[name] ? "deshabilitar" : "habilitar"}`}
                    onChange={(e) => run(name, () => api.setFeatureFlag(name, e.target.checked))}
                  />
                </label>
              </li>
            );
          })}
        </ul>
      </div>
      <p className="text-sm opacity-70 mt-3">
        Los cambios se aplican al instante, sin reiniciar. Se pierden al reiniciar la API (rige el entorno).
      </p>
    </div>
  );
}
