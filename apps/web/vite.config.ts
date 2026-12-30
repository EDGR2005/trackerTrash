import { fileURLToPath, URL } from "node:url";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";

// En desarrollo, la interfaz y la API se sirven desde el mismo origen (el proxy reenvía /api y /admin),
// así que no hace falta CORS. En producción, el servidor web hace lo mismo con una sola raíz.
const api = process.env.VITE_API_TARGET ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      includeAssets: ["favicon.svg", "icons/apple-touch-icon.png"],
      manifest: {
        name: "Camión Recolector",
        short_name: "Camión",
        description: "Sigue el camión de la basura y aprende a separar tus residuos.",
        lang: "es-MX",
        start_url: "/",
        scope: "/",
        display: "standalone",
        background_color: "#F7EEE5",
        theme_color: "#744450",
        icons: [
          { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
          { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
          { src: "/icons/icon-512-maskable.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
        ],
      },
      workbox: {
        // Solo se guarda la interfaz. Los datos de la API nunca se sirven desde la caché:
        // una posición vieja no debe presentarse como vigente.
        globPatterns: ["**/*.{js,css,html,svg,png,webmanifest}"],
        // El mapa, el operador y el tablero se guardan al usarlos, no en la primera visita: quien tiene datos
        // limitados no debe descargarlos de entrada.
        globIgnores: ["**/config-*", "**/TripControlView-*", "**/ActiveTripsView-*", "**/RoutesView-*", "**/RouteEditorView-*", "**/LeafletMap-*", "**/useRoutes-*", "**/geo-*"],
        runtimeCaching: [
          {
            urlPattern: ({ url, sameOrigin }: { url: URL; sameOrigin: boolean }) => sameOrigin && url.pathname.startsWith("/assets/"),
            handler: "CacheFirst",
            options: { cacheName: "assets-diferidos", expiration: { maxEntries: 40 } },
          },
        ],
        navigateFallbackDenylist: [/^\/api\//, /^\/admin\//, /^\/static\//],
        cleanupOutdatedCaches: true,
      },
    }),
  ],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
      "@contracts": fileURLToPath(new URL("../../packages/contracts/src/index.ts", import.meta.url)),
    },
  },
  server: {
    port: 5173,
    fs: { allow: ["../.."] },
    proxy: { "/api": api, "/admin": api, "/static": api },
  },
});
