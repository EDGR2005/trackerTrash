import { Link } from "react-router-dom";
import { CATEGORY_ICON } from "@/shared/labels";
import { Card } from "@/shared/ui";
import { QueryState } from "@/shared/ui/QueryState";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useGuide } from "../hooks/useContent";

export function SeparationGuideView() {
  useDocumentTitle("Cómo separar tu basura");
  const guide = useGuide();

  return (
    <div className="page">
      <h1>¿Cómo separar tu basura?</h1>
      <p className="muted">Separar en casa hace más fácil reciclar y evita que todo termine en el mismo lugar.</p>

      <QueryState query={guide}>
        {(categories) => (
          <div className="category-grid">
            {categories.map((c) => (
              <Card key={c.id} className={`category category-${c.color}`}>
                <span className="category-icon" aria-hidden="true">{CATEGORY_ICON[c.slug] ?? "♻"}</span>
                <h2>{c.name}</h2>
                <p>{c.description}</p>
                {c.examples.length > 0 && (
                  <ul className="examples">{c.examples.map((e) => <li key={e}>{e}</li>)}</ul>
                )}
              </Card>
            ))}
          </div>
        )}
      </QueryState>

      <Card className="callout">
        <p>
          <strong>¿Pilas, aceite o aparatos viejos?</strong> No van en la basura común.{" "}
          <Link to="/acopio">Ver puntos de acopio</Link> · <Link to="/tips">Más consejos</Link>
        </p>
      </Card>
    </div>
  );
}
