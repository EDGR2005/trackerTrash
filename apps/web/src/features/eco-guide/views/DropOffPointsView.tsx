import { Link } from "react-router-dom";
import { Card } from "@/shared/ui";
import { QueryState } from "@/shared/ui/QueryState";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useDropOffPoints } from "../hooks/useContent";

export function DropOffPointsView() {
  useDocumentTitle("Puntos de acopio");
  const points = useDropOffPoints();

  return (
    <div className="page">
      <h1>Puntos de acopio</h1>
      <p className="muted">Lugares para llevar pilas, aceite usado, medicinas y aparatos electrónicos.</p>

      <QueryState query={points}>
        {(list) =>
          list.length === 0 ? (
            <p className="muted">Todavía no hay puntos de acopio registrados.</p>
          ) : (
            <ul className="point-list">
              {list.map((p) => (
                <li key={p.id}>
                  <Card>
                    <h2>{p.name}</h2>
                    <p>{p.address}</p>
                    <p className="muted">Recibe: {p.accepts}</p>
                    {p.lat !== null && p.lng !== null && (
                      <a href={`https://www.openstreetmap.org/?mlat=${p.lat}&mlon=${p.lng}#map=17/${p.lat}/${p.lng}`}
                         target="_blank" rel="noopener noreferrer">
                        Ver en el mapa
                      </a>
                    )}
                  </Card>
                </li>
              ))}
            </ul>
          )
        }
      </QueryState>
      <p><Link to="/separar">← Cómo separar tu basura</Link></p>
    </div>
  );
}
