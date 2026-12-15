/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Where the backend is. `/api` uses the dev proxy in vite.config.ts. Unset: the in-memory mock. */
  readonly VITE_API_BASE_URL?: string
  /** A seeded staff token (python -m app.seed ...). Demo only: login is out of scope. */
  readonly VITE_STAFF_TOKEN?: string
  /** Experiment ablations only (src/offline/ablations.ts). A production build never sets these. */
  readonly VITE_ABLATE_IDEMPOTENCY?: string
  readonly VITE_ABLATE_CALL_THIS_TICKET?: string
  readonly VITE_ABLATE_OCCURRED_AT?: string
  readonly VITE_ABLATE_TEXT_HOLD?: string
  readonly VITE_ABLATE_ONLINE_ONLY?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
