import { useMutation } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ApiError } from "@/shared/api-client";
import { Button, Notice } from "@/shared/ui";
import { setSession, useSession } from "@/shared/session";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { changePassword, logout } from "../api/auth";
import { homeFor } from "../home";

export function ChangePasswordView() {
  useDocumentTitle("Cambiar contraseña");
  const navigate = useNavigate();
  const session = useSession();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [confirm, setConfirm] = useState("");
  const [mismatch, setMismatch] = useState(false);
  const forced = session?.must_change_password ?? false;

  const mutation = useMutation({
    mutationFn: changePassword,
    onSuccess: (newSession) => {
      setSession(newSession); // el cambio cierra las demás sesiones y entrega un token nuevo
      navigate(homeFor(newSession), { replace: true });
    },
  });

  function submit(event: FormEvent) {
    event.preventDefault();
    if (next !== confirm) {
      setMismatch(true);
      return;
    }
    setMismatch(false);
    mutation.mutate({ current_password: current, new_password: next });
  }

  const rules = mutation.error instanceof ApiError ? (mutation.error.fields.new_password ?? []) : [];

  return (
    <main className="auth-page">
      <form className="card auth-card" onSubmit={submit}>
        <h1>{forced ? "Elige tu contraseña" : "Cambiar contraseña"}</h1>
        {forced ? (
          <Notice tone="warn">Debes cambiar tu contraseña antes de continuar. Usa la temporal que te dieron como contraseña actual.</Notice>
        ) : (
          <p className="muted">Al cambiarla se cerrarán tus otras sesiones.</p>
        )}

        <label htmlFor="current">Contraseña actual</label>
        <input id="current" type="password" autoComplete="current-password" required value={current}
               onChange={(e) => setCurrent(e.target.value)} />

        <label htmlFor="new">Contraseña nueva</label>
        <input id="new" type="password" autoComplete="new-password" required minLength={10} value={next}
               onChange={(e) => setNext(e.target.value)} aria-describedby="rules" />
        <p id="rules" className="hint">Al menos 10 caracteres. No uses contraseñas comunes ni solo números.</p>

        <label htmlFor="confirm">Repite la contraseña nueva</label>
        <input id="confirm" type="password" autoComplete="new-password" required value={confirm}
               onChange={(e) => setConfirm(e.target.value)} />

        {mismatch && <Notice tone="error">Las dos contraseñas nuevas no coinciden.</Notice>}
        {mutation.isError && (
          <Notice tone="error">
            {rules.length > 0 ? (
              <ul className="plain-list">{rules.map((r) => <li key={r}>{r}</li>)}</ul>
            ) : (
              mutation.error.message
            )}
          </Notice>
        )}

        <Button type="submit" loading={mutation.isPending}>Guardar contraseña</Button>
        {forced ? (
          <button type="button" className="link-button" onClick={() => void logout()}>Salir</button>
        ) : (
          <Link to={homeFor(session)} className="muted back-link">← Cancelar</Link>
        )}
      </form>
    </main>
  );
}
