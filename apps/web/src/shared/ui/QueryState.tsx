import type { UseQueryResult } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { Loading, Notice } from ".";

/** Carga, error con reintento y contenido, para no repetirlo en cada pantalla. */
export function QueryState<T>({
  query,
  children,
}: {
  query: UseQueryResult<T>;
  children: (data: T) => ReactNode;
}) {
  if (query.isPending) return <Loading />;
  if (query.isError) {
    return (
      <Notice tone="error">
        {query.error.message}{" "}
        <button type="button" className="link-button" onClick={() => void query.refetch()}>
          Reintentar
        </button>
      </Notice>
    );
  }
  return <>{children(query.data)}</>;
}
