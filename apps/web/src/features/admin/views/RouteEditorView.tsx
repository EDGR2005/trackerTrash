import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import type { RouteDetail } from "@contracts";
import { formatLength, pathLengthM, type LatLng } from "@/shared/geo";
import { Button, Card, Notice } from "@/shared/ui";
import { QueryState } from "@/shared/ui/QueryState";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { saveRoutePath } from "../api/routes";
import { RouteEditorMap } from "../components/RouteEditorMap";
import { parseRouteGeoJson, toLineString } from "../geojson";
import { useRoute } from "../hooks/useRoutes";

const fromRoute = (route: RouteDetail): LatLng[] => (route.path?.coordinates ?? []).map(([lng, lat]) => [lat!, lng!]);
const snapshot = (points: LatLng[]) => JSON.stringify(points);

export function RouteEditorView() {
  const params = useParams();
  const routeId = Number(params.routeId);
  const route = useRoute(routeId);
  useDocumentTitle("Trazado de la ruta");

  return (
    <div className="page page-wide">
      <p><Link to="/tablero/rutas">← Rutas y trazados</Link></p>
      <QueryState query={route}>{(data) => <Editor key={data.id} route={data} />}</QueryState>
    </div>
  );
}

function Editor({ route }: { route: RouteDetail }) {
  const client = useQueryClient();
  const [points, setPoints] = useState<LatLng[]>(() => fromRoute(route));
  const [saved, setSaved] = useState(() => snapshot(fromRoute(route)));
  const [selected, setSelected] = useState<number | null>(null);
  const [importOpen, setImportOpen] = useState(false);
  const [importText, setImportText] = useState("");
  const [importError, setImportError] = useState<string | null>(null);
  const [justSaved, setJustSaved] = useState(false);
  const [fitKey, setFitKey] = useState(0);

  const dirty = snapshot(points) !== saved;
  const length = pathLengthM(points);

  useEffect(() => {
    if (!dirty) return;
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, [dirty]);

  const save = useMutation({
    mutationFn: () => saveRoutePath(route.id, points.length >= 2 ? toLineString(points) : null),
    onSuccess: (updated) => {
      const next = fromRoute(updated);
      setPoints(next);
      setSaved(snapshot(next));
      setSelected(null);
      setJustSaved(true);
      void client.invalidateQueries({ queryKey: ["admin", "routes"] });
      void client.invalidateQueries({ queryKey: ["admin", "route", route.id] });
      void client.invalidateQueries({ queryKey: ["routes", "path", route.id] });
    },
  });

  const edit = (next: LatLng[]) => {
    setJustSaved(false);
    save.reset();
    setPoints(next);
  };

  function loadImport() {
    try {
      const imported = parseRouteGeoJson(importText);
      edit(imported);
      setSelected(null);
      setFitKey((k) => k + 1);
      setImportError(null);
      setImportOpen(false);
      setImportText("");
    } catch (error) {
      setImportError(error instanceof Error ? error.message : "No se pudo leer el archivo.");
    }
  }

  function readFile(file: File | undefined) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setImportText(String(reader.result ?? ""));
    reader.readAsText(file);
  }

  function download() {
    const blob = new Blob([JSON.stringify(toLineString(points), null, 2)], { type: "application/geo+json" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = `trazado-${route.name.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.geojson`;
    link.click();
    URL.revokeObjectURL(link.href);
  }

  const canSave = dirty && (points.length >= 2 || points.length === 0);

  return (
    <>
      <h1>Trazado: {route.name}</h1>
      <div className="editor">
        <div className="editor-map-wrap">
          <RouteEditorMap
            zones={route.zones}
            points={points}
            selected={selected}
            onAdd={(p) => { edit([...points, p]); setSelected(null); }}
            onMove={(i, p) => edit(points.map((q, k) => (k === i ? p : q)))}
            onSelect={setSelected}
            fitKey={fitKey}
          />
        </div>

        <aside className="editor-side">
          <Card>
            <p className="muted small">
              Haz clic en el mapa para agregar puntos al final del trazado, siguiendo las calles. Arrastra un punto para moverlo.
              Haz clic en un punto para seleccionarlo. Los números son las zonas de la ruta.
            </p>
            <p className="editor-stats" aria-live="polite">
              <strong>{points.length}</strong> puntos{points.length >= 2 && <> · <strong>{formatLength(length)}</strong></>}
              {dirty && <span className="badge badge-warn">Sin guardar</span>}
            </p>
            <div className="button-col">
              <Button variant="secondary" disabled={points.length === 0} onClick={() => { edit(points.slice(0, -1)); setSelected(null); }}>
                Deshacer el último punto
              </Button>
              <Button variant="secondary" disabled={selected === null}
                      onClick={() => { edit(points.filter((_, i) => i !== selected)); setSelected(null); }}>
                Eliminar el punto seleccionado
              </Button>
              <Button variant="secondary" disabled={points.length === 0} onClick={() => { edit([]); setSelected(null); }}>
                Borrar todo el trazado
              </Button>
            </div>
          </Card>

          <Card>
            <Button className="btn-big" loading={save.isPending} disabled={!canSave} onClick={() => save.mutate()}>
              {points.length === 0 && dirty ? "Guardar (borra el trazado)" : "Guardar trazado"}
            </Button>
            {points.length === 1 && <p className="muted small">Se necesitan al menos 2 puntos para guardar.</p>}
            {justSaved && <Notice>Trazado guardado. La ciudadanía lo verá en unos minutos.</Notice>}
            {save.isError && <Notice tone="error">{save.error.message}</Notice>}
          </Card>

          <Card>
            <h2>Importar o exportar</h2>
            <p className="muted small">
              Si ya tienes el trazado en otra herramienta (geojson.io, QGIS), pega o carga el archivo GeoJSON. Debe ser una sola línea.
            </p>
            <div className="button-col">
              <Button variant="secondary" onClick={() => setImportOpen((v) => !v)}>
                {importOpen ? "Cerrar importación" : "Importar un GeoJSON"}
              </Button>
              <Button variant="secondary" disabled={points.length < 2} onClick={download}>Descargar el trazado (GeoJSON)</Button>
            </div>
            {importOpen && (
              <div className="import-box">
                <label htmlFor="geojson-file">Archivo</label>
                <input id="geojson-file" type="file" accept=".geojson,.json,application/geo+json,application/json"
                       onChange={(e) => readFile(e.target.files?.[0])} />
                <label htmlFor="geojson-text">O pega el contenido</label>
                <textarea id="geojson-text" rows={6} value={importText} onChange={(e) => setImportText(e.target.value)}
                          placeholder='{"type":"LineString","coordinates":[[-100.39,20.588],[-100.388,20.592]]}' />
                {importError && <Notice tone="error">{importError}</Notice>}
                <Button disabled={!importText.trim()} onClick={loadImport}>Cargar en el mapa</Button>
                <p className="muted small">Reemplaza lo que hay dibujado. No se guarda hasta que pulses &laquo;Guardar trazado&raquo;.</p>
              </div>
            )}
          </Card>
        </aside>
      </div>
    </>
  );
}
