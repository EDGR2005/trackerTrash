import { useMutation } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import { Link, Navigate, useNavigate } from "react-router-dom";
import { Button, Notice } from "@/shared/ui";
import { setSession, useSession } from "@/shared/session";
import { useDocumentTitle } from "@/shared/useDocumentTitle";
import { login } from "../api/auth";
import { homeFor } from "../home";

export function LoginView() {
  useDocumentTitle("Iniciar sesión");
  const navigate = useNavigate();
  const session = useSession();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const mutation = useMutation({
    mutationFn: login,
    onSuccess: (newSession) => {
      setSession(newSession);
      navigate(homeFor(newSession), { replace: true });
    },
  });

  if (session) return <Navigate to={homeFor(session)} replace />;

  function submit(event: FormEvent) {
    event.preventDefault();
    mutation.mutate({ username: username.trim(), password });
  }

  return (
    <main className="auth-page">
      <form className="card auth-card" onSubmit={submit}>
        <h1>Personal del municipio</h1>
        <p className="muted">Inicia sesión para operar un recorrido o ver el tablero.</p>

        <label htmlFor="username">Usuario</label>
        <input id="username" autoComplete="username" autoCapitalize="none" required value={username}
               onChange={(e) => setUsername(e.target.value)} />

        <label htmlFor="password">Contraseña</label>
        <input id="password" type="password" autoComplete="current-password" required value={password}
               onChange={(e) => setPassword(e.target.value)} />

        {mutation.isError && <Notice tone="error">{mutation.error.message}</Notice>}

        <Button type="submit" loading={mutation.isPending}>Entrar</Button>
        <Link to="/" className="muted back-link">← Volver al mapa del camión</Link>
      </form>
    </main>
  );
}
