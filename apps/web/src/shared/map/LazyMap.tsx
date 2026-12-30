import { lazy, Suspense, type ComponentProps } from "react";

// El mapa (Leaflet) pesa bastante: se descarga solo en las pantallas que lo muestran.
const Inner = lazy(() => import("./LeafletMap").then((m) => ({ default: m.LeafletMap })));

export function LazyMap(props: ComponentProps<typeof Inner>) {
  return (
    <Suspense fallback={<div className="map" role="status">Cargando mapa…</div>}>
      <Inner {...props} />
    </Suspense>
  );
}
