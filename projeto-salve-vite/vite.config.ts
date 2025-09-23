import path from "path"
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

export default defineConfig({
  plugins: [react()],
  // A seção abaixo ensina o Vite o que o atalho "@" significa
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
})