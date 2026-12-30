import { Link } from "react-router-dom";
import { formatLength } from "@/shared/geo";
import { Badge, Card } from "@/shared/ui";
import { QueryState } from "@/shared/ui/QueryState";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useRoutes } from "../hooks/useRoutes";

export function RoutesView() {
  useDocumentTitle("Rutas y trazados");
  const routes = useRoutes();

  return (
    <div className="page page-wide">
      <p><Link to="/tablero">← Tablero</Link></p>
      <h1>Rutas y trazados</h1>
      <p className="muted">
        El trazado es el camino por las calles que sigue el camión. Se muestra a la ciudadanía en el mapa. Las zonas y los horarios
        se editan en el panel de administración.
      </p>
      <QueryState query={routes}>
        {(list) => (
          <Card className="table-card">
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Ruta</th><th>Zonas</th><th>Trazado</th><th><span className="sr-only">Acciones</span></th></tr>
                </thead>
                <tbody>
                  {list.map((r) => (
                    <tr key={r.id}>
                      <td>{r.name}{!r.is_active && <> <Badge tone="muted">Inactiva</Badge></>}</td>
                      <td>{r.zones_count}</td>
                      <td>
                        {r.path_points > 0 ? (
                          <>
                            <Badge tone="ok">Con trazado</Badge> <span className="muted small">{r.path_points} puntos · {formatLength(r.path_length_m)}</span>
                          </>
                        ) : (
                          <Badge tone="warn">Sin trazado</Badge>
                        )}
                      </td>
                      <td><Link to={`/tablero/rutas/${r.id}`}>{r.path_points > 0 ? "Editar trazado" : "Dibujar trazado"}</Link></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </QueryState>
    </div>
  );
}
