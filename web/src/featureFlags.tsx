import { createContext, useContext, type ReactNode } from "react";

/** Espejo de `pi_core.feature_flags.FeatureFlags` (ADR-0011); el servidor es la fuente de verdad. */
export type FeatureFlags = {
  e02_busqueda_kedb: boolean;
  e03_generacion_kedb: boolean;
  e03_ciclo_vida: boolean;
  e04_nueva_solucion: boolean;
  e05_tablero_coordinador: boolean;
};

export type FeatureName = keyof FeatureFlags;

/** Mismos defaults que el backend (todo encendido): si `/config/features` falla, la UI no se rompe. */
export const DEFAULT_FLAGS: FeatureFlags = {
  e02_busqueda_kedb: true,
  e03_generacion_kedb: true,
  e03_ciclo_vida: true,
  e04_nueva_solucion: true,
  e05_tablero_coordinador: true,
};

/** Etiquetas para la página de administración. */
export const FLAG_INFO: Record<FeatureName, { hu: string; titulo: string; descripcion: string }> = {
  e02_busqueda_kedb: { hu: "HU16", titulo: "Búsqueda directa en la KEDB", descripcion: "Buscador de artículos en el tablero." },
  e03_generacion_kedb: { hu: "HU08", titulo: "Generación de borradores KEDB", descripcion: "Botón y endpoint que generan borradores con el LLM." },
  e03_ciclo_vida: { hu: "HU17", titulo: "Ciclo de vida de artículos", descripcion: "Cambio de estado de artículos desde la pantalla del Experto." },
  e04_nueva_solucion: { hu: "HU12", titulo: "Registro de nueva solución", descripcion: "Registrar una solución como candidata a la KEDB." },
  e05_tablero_coordinador: { hu: "HU15", titulo: "Tablero del coordinador", descripcion: "Métricas del coordinador." },
};

const FeatureFlagsContext = createContext<FeatureFlags>(DEFAULT_FLAGS);

const SetFlagsContext = createContext<(flags: FeatureFlags) => void>(() => {});

export function FeatureFlagsProvider({
  flags,
  onChange,
  children,
}: {
  flags: FeatureFlags;
  onChange?: (flags: FeatureFlags) => void;
  children: ReactNode;
}) {
  return (
    <SetFlagsContext.Provider value={onChange ?? (() => {})}>
      <FeatureFlagsContext.Provider value={flags}>{children}</FeatureFlagsContext.Provider>
    </SetFlagsContext.Provider>
  );
}

export function useFlags(): FeatureFlags {
  return useContext(FeatureFlagsContext);
}

/** Publica el estado vigente (tras editar un flag) para que menú y páginas reaccionen sin recargar. */
export function useSetFlags() {
  return useContext(SetFlagsContext);
}

export function useFeature(name: FeatureName): boolean {
  return useContext(FeatureFlagsContext)[name];
}

/** Para la navegación: el tablero agrupa HU15/HU16/HU17, así que `/dashboard` solo se oculta si los tres están apagados. */
export function useDashboardEnabled(): boolean {
  const flags = useContext(FeatureFlagsContext);
  return flags.e05_tablero_coordinador || flags.e02_busqueda_kedb || flags.e03_ciclo_vida;
}
