/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** URL de base de l'API (par défaut : /api, servi sous le même domaine) */
  readonly VITE_API_BASE?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
