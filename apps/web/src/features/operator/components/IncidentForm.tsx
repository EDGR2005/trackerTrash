import { useMutation } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import type { IncidentKind } from "@contracts";
import { INCIDENT_KINDS } from "@/shared/labels";
import { Button, Notice } from "@/shared/ui";
import { reportIncident } from "../api/operator";

export function IncidentForm({ tripId, onDone }: { tripId: number; onDone: () => void }) {
  const [kind, setKind] = useState<IncidentKind>("traffic");
  const [note, setNote] = useState("");
  const mutation = useMutation({ mutationFn: () => reportIncident(tripId, { kind, note }), onSuccess: onDone });

  function submit(event: FormEvent) {
    event.preventDefault();
    mutation.mutate();
  }

  return (
    <form className="card incident-form" onSubmit={submit}>
      <h2>Reportar una incidencia</h2>
      <label htmlFor="kind">¿Qué pasó?</label>
      <select id="kind" value={kind} onChange={(e) => setKind(e.target.value as IncidentKind)}>
        {INCIDENT_KINDS.map((k) => <option key={k.value} value={k.value}>{k.label}</option>)}
      </select>
      <label htmlFor="note">Nota (opcional)</label>
      <textarea id="note" rows={3} maxLength={500} value={note} onChange={(e) => setNote(e.target.value)} />
      {mutation.isError && <Notice tone="error">{mutation.error.message}</Notice>}
      <div className="button-row">
        <Button type="submit" loading={mutation.isPending}>Enviar</Button>
        <Button type="button" variant="secondary" onClick={onDone}>Cancelar</Button>
      </div>
    </form>
  );
}
