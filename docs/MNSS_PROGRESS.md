# MNSS Frontend Progress

Working branch: `mnss`.
Teammate baselines inspected: `rith@073e955`, `RVVK@2a35a65`, `main@eb605f0`.

## M0 — VERIFIED
Inspected `main`, `mnss`, `rith`, and `RVVK`. Kept `mnss` as the sole frontend branch; no teammate branches modified and no independent edits to `openapi.yaml`.

## M1 — APPROVED
Miniature winter-world direction (`Direction B` hybrid with atmospheric lighting and Scene 6 network transition) and eight-scene storyboard documented in `docs/MNSS_DESIGN_RESEARCH.md` and `docs/DESIGN_SYSTEM.md`; moodboard in `assets/warmroute-m1-moodboard-triptych.png`.

## M2 — VERIFIED
Verified baseline `npm install`, `npm run typecheck`, `npm run lint`, and `npm run build` on `mnss`. Upgraded `vite.config.ts` dev host to `localhost:5173` to match Rith's CORS allowlist (`http://localhost:5173`).

## M3 — IMPLEMENTED & UNIT/COMPONENT VERIFIED (Live local R7 joint run pending)
* Typed OpenAPI contracts (`src/contracts/api.ts`) and centralized API client (`src/services/api.ts`) for all 9 routes: `GET /board`, `POST /bundles`, `POST /requests`, `PATCH /requests/{id}`, `POST /bundles/{id}/claim`, `POST /assignments/{id}/pickup`, `POST /assignments/{id}/cancel`, `POST /assignments/{id}/reallocate`, `POST /assignments/{id}/receive`.
* Auth & identity isolation (`src/services/auth.ts`, `src/app/SessionContext.tsx`): strict local `X-Demo-User` (5 identities) vs production in-memory Cognito `Authorization: Bearer` separation; role switches cancel queries and clear the TanStack Query cache.
* Idempotency attempt registry (`src/services/idempotency.ts`, `UncertainAttemptsBar`) preserving exact keys across `503`/timeout retries.
* Three role workspaces: Coordinator (`OverviewPage`, `InventoryPage`, `RedistributionPage`), Volunteer (`AssignmentsPage`), Shelter Manager (`SheltersPage` with persistent confirmed receipt log).

## M4 — IMPLEMENTED & UNIT/COMPONENT VERIFIED (Loopback HTTP planner adapter BLOCKED/PENDING teammate agreement)
* Typed RVVK planner contract & validation (`src/contracts/planner.ts`, `src/services/planner.ts`), enforcing Phase 4a `INVALID_PROPOSAL` checks.
* `RedistributionPage` supports pasting real `python -B -m backend.algorithms.cli redistribute` JSON output, optional loopback-only `VITE_PLANNER_BASE_URL` preview adapter (if Rith/Vamsi agree later), and explicitly labelled RVVK example fixtures for offline UI verification.
* Enforces `Preview — nothing changed yet`, blocks approval on `INSUFFICIENT_CAPACITY` (exact shortage shown), `LIMIT_EXCEEDED` (distinguished from shortage), and `STALE_SNAPSHOT`, and performs a fresh coordinator `GET /board` check including removed destinations before committing `POST /assignments/{id}/reallocate`.

## M5 — IMPLEMENTED & FALLBACK VERIFIED (Live GPU WebGL frame-rate check UNVERIFIED)
* Route-split, lazy-loaded 8-scene winter world at `/` (`src/experience/LandingPage.tsx`, `src/experience/scenes/WinterWorldCanvas.tsx`, `src/experience/fallback/ExperienceFallback.tsx`).
* Procedural low-poly alpine mountains, instanced pine forest & snowfall, warm-lit depot, Catmull-Rom valley road & relief vehicle, frost-to-amber shelters, and Scene 6 luminous route network transformation.
* Persistent **Skip to Mission Control** link, reversible GSAP ScrollTrigger progression, explicit Three.js geometry/material disposal, hidden-tab pause, adaptive DPR, and automatic 2D SVG diorama fallback for unsupported WebGL / context loss / `prefers-reduced-motion`.

## M6 — IMPLEMENTED
* Bundled locally hosted open-source typography (`@fontsource/space-grotesk`, `@fontsource/inter`, `@fontsource/ibm-plex-mono`) matching `docs/DESIGN_SYSTEM.md`.
* Recharts authoritative snapshot analytics (`OverviewPage`), abstract network SVG (explicitly noting `Place` has no coordinates), accessible focus rings, skip links, ARIA live announcements, and responsive mobile drawer layout.

## M7 — IMPLEMENTED (Live end-to-end Rith + RVVK recording UNVERIFIED / pending joint R7)
* `DemoEvidencePage` (`/app/demo`): live simultaneous volunteer claim runner (`demo-volunteer-1` vs `demo-volunteer-2` in parallel), scripted 50-blanket conservation table vs observed board totals, idempotent receipt replay tester, and honest intended AWS vs local DynamoDB Local architecture boundary.

## M8 — VERIFIED (Automated suite); Live browser/Lighthouse UNVERIFIED
* `npm run typecheck` — PASSED (0 errors)
* `npm run lint` — PASSED (0 errors, 0 warnings)
* `npm run test` — PASSED (15/15 Vitest + React Testing Library tests)
* `npm run build` — PASSED (isolated `cinematic-3d` lazy chunk confirmed)

## M9 — IMPLEMENTED
* Updated `docs/FRONTEND_ARCHITECTURE.md`, `docs/FRONTEND_TEST_MATRIX.md`, `docs/MNSS_PROGRESS.md`, and added `docs/FRONTEND_HANDOFF.md` and `docs/ASSET_LICENSES.md`.
* Ready for Rith's merge review on `mnss`; no teammate branches touched and no AWS resources provisioned.
