import { useState } from "react";
import type { TipTopic } from "@contracts";
import { TIP_TOPICS } from "@/shared/labels";
import { Card } from "@/shared/ui";
import { QueryState } from "@/shared/ui/QueryState";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { useTips } from "../hooks/useContent";

export function TipsView() {
  useDocumentTitle("Tips ambientales");
  const [topic, setTopic] = useState<TipTopic | "all">("all");
  const tips = useTips(topic);

  return (
    <div className="page">
      <h1>Tips ambientales</h1>

      <QueryState query={tips}>
        {(data) => (
          <>
            {topic === "all" && data.tip_of_the_day && (
              <Card className="tip-hero">
                <span className="eyebrow">Tip del día</span>
                <p className="tip-hero-text">{data.tip_of_the_day.body}</p>
              </Card>
            )}

            <div className="chips" role="group" aria-label="Filtrar por tema">
              {TIP_TOPICS.map((t) => (
                <button key={t.value} type="button" className={t.value === topic ? "chip chip-on" : "chip"}
                        aria-pressed={t.value === topic} onClick={() => setTopic(t.value)}>
                  {t.label}
                </button>
              ))}
            </div>

            {data.tips.length === 0 ? (
              <p className="muted">Todavía no hay consejos en este tema.</p>
            ) : (
              <ul className="tip-list">
                {data.tips.map((tip) => (
                  <li key={tip.id} className="tip">
                    <span className="tip-icon" aria-hidden="true">{tip.icon || "💡"}</span>
                    <div>
                      <strong>{tip.title}</strong>
                      <p>{tip.body}</p>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </QueryState>
    </div>
  );
}
