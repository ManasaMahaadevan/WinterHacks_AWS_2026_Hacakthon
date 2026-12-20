# WarmRoute Frontend Architecture

M2 foundation draft. React + Vite + strict TypeScript. `frontend/src/App.tsx` owns routes and shell; `api.ts` is a thin transport only. Endpoint paths, payloads, auth headers and response types must follow Rith's current `openapi.yaml` and approved integration notes. No browser-side recreation of backend business rules.

Authentication and planner transport are intentionally not implemented until owners confirm exact flows. Do not store credentials or tokens in Vite environment files. Dashboard placeholders do not invent stock, shelter or route data. Cinematic 3D will be isolated and lazy-loaded in a later phase.
