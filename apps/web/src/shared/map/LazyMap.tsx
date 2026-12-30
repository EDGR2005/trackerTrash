import { Component, lazy, Suspense, type ComponentProps, type ReactNode } from "react";

// El mapa (Leaflet) pesa bastante: se descarga solo en las pantallas que lo muestran.
const Inner = lazy(() => import("./LeafletMap").then((m) => ({ default: m.LeafletMap })));

/** Sin conexión y sin el mapa guardado, la descarga falla: se avisa en lugar de dejar la pantalla rota. */
class MapBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="map" role="status">
        <p className="loading">No se pudo cargar el mapa. Revisa tu conexión o usa «Ahorrar datos (sin mapa)».</p>
      </div>
    );
  }
}

export function LazyMap(props: ComponentProps<typeof Inner>) {
  return (
    <MapBoundary>
      <Suspense fallback={<div className="map" role="status">Cargando mapa…</div>}>
        <Inner {...props} />
      </Suspense>
    </MapBoundary>
  );
}
