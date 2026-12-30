import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "react-router-dom";
import { registerSW } from "virtual:pwa-register";
import { Providers } from "./app/providers";
import { router } from "./app/router";
import "./styles/index.css";

// Solo en producción: guarda la interfaz para abrir más rápido. Los datos de la API nunca se guardan.
registerSW({ immediate: true });

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <Providers>
      <RouterProvider router={router} />
    </Providers>
  </StrictMode>,
);
