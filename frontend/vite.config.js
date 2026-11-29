import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { VitePWA } from "vite-plugin-pwa";

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    VitePWA({
      registerType: "autoUpdate",
      includeAssets: ["offline.html", "logo-symbole.svg", "icons/icon-192.png", "icons/icon-512.png"],
      manifest: {
        name: "AgriElevage Ambam",
        short_name: "AgriElevage",
        description: "Vente directe de produits agricoles et d'élevage à Ambam",
        lang: "fr",
        start_url: "/",
        display: "standalone",
        background_color: "#faf7f0",
        theme_color: "#1f5c3a",
        icons: [
          { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
          { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
          { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
        ],
      },
      workbox: {
        navigateFallback: "/index.html",
        navigateFallbackDenylist: [/^\/api\//],
        runtimeCaching: [
          {
            // Already viewed catalogue and product pages: stale-while-revalidate.
            urlPattern: ({ url }) => url.pathname.startsWith("/api/v1/products") || url.pathname.startsWith("/api/v1/categories"),
            handler: "StaleWhileRevalidate",
            options: {
              cacheName: "api-catalog",
              expiration: { maxEntries: 64, maxAgeSeconds: 60 * 60 * 24 },
            },
          },
          {
            urlPattern: ({ request }) => request.destination === "image",
            handler: "CacheFirst",
            options: {
              cacheName: "images",
              expiration: { maxEntries: 80, maxAgeSeconds: 60 * 60 * 24 * 7 },
            },
          },
        ],
      },
      devOptions: { enabled: false },
    }),
  ],
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/tests/setup.js",
  },
});
