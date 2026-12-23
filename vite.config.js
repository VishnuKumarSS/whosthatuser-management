import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// The Flask API and the pages share some addresses (/allusers, /login), so the kind of request decides.
const isForApi = ({ method, url, headers }) => {
  if (method !== "GET" && method !== "HEAD") return true;
  if (headers.accept?.includes("text/html")) return false; // someone opening a page
  return /^\/[^/@._][^/@.]*$/.test(url.split("?")[0]); // not a source file, an image or one of Vite's own files
};

const proxy = {
  "/": {
    target: "http://127.0.0.1:5000",
    changeOrigin: true,
    bypass: (request) => (isForApi(request) ? undefined : request.url),
  },
};

export default defineConfig({
  plugins: [react()],
  server: { port: 3000, open: true, proxy },
  preview: { port: 3000, proxy },
  build: {
    outDir: "build",
    rolldownOptions: {
      // Google's own script, inside gapi-script, uses eval. Nothing here can change that.
      onwarn: (warning, warn) => (warning.code === "EVAL" && /gapi-script/.test(warning.id ?? warning.message) ? undefined : warn(warning)),
    },
  },
  test: { environment: "happy-dom", setupFiles: "src/setupTests.js", passWithNoTests: true },
});
