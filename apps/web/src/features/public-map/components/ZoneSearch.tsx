import { useId, useState } from "react";
import type { ZoneSummary } from "@contracts";
import { Loading, Notice } from "@/shared/ui";
import { useDebounced, useZoneSearch } from "../hooks/useZones";

export function ZoneSearch({ onSelect, onCancel }: { onSelect: (zone: ZoneSummary) => void; onCancel?: () => void }) {
  const [text, setText] = useState("");
  const query = useDebounced(text.trim(), 250);
  const results = useZoneSearch(query, true);
  const listId = useId();

  return (
    <div className="zone-search">
      <label htmlFor={`${listId}-input`}>Busca tu colonia o zona</label>
      <input
        id={`${listId}-input`}
        type="search"
        autoComplete="off"
        placeholder="Por ejemplo: Centro"
        value={text}
        onChange={(e) => setText(e.target.value)}
        aria-controls={listId}
        autoFocus
      />
      <div id={listId} aria-live="polite">
        {results.isPending && <Loading />}
        {results.isError && <Notice tone="error">{results.error.message}</Notice>}
        {results.data && results.data.length === 0 && (
          <Notice>No encontramos esa colonia. Prueba con otra parte del nombre.</Notice>
        )}
        {results.data && results.data.length > 0 && (
          <ul className="zone-list">
            {results.data.map((zone) => (
              <li key={zone.id}>
                <button type="button" onClick={() => onSelect(zone)}>{zone.name}</button>
              </li>
            ))}
          </ul>
        )}
      </div>
      {onCancel && (
        <button type="button" className="link-button" onClick={onCancel}>Cancelar</button>
      )}
    </div>
  );
}
