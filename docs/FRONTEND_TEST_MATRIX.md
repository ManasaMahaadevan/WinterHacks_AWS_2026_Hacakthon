# Frontend Test Matrix — M2 through M8

| Check | Status | Command / Evidence |
|---|---|---|
| TypeScript strict typecheck (`tsc -b`) | **VERIFIED** | `npm run typecheck` — passed (0 errors) |
| ESLint (`eslint .`) | **VERIFIED** | `npm run lint` — passed (0 errors, 0 warnings) |
| Unit & component tests (Vitest + RTL) | **VERIFIED** | `npm run test` — 15/15 tests passed across 3 test files |
| Production build & chunk isolation | **VERIFIED** | `npm run build` — passed; `cinematic-3d` (941 kB / 268 kB gz) strictly isolated from core app (`index` 186 kB / 50 kB gz) |
| Auth header separation (local vs production) | **VERIFIED** | `src/tests/authAndIdempotency.test.ts` — confirms `X-Demo-User` never leaks in production mode and Bearer token never leaks in local mode |
| Role switch cache clearing | **VERIFIED** | `src/tests/missionControl.test.tsx` — verifies `X-Demo-User` switch clears cache and refetches `/board` |
| Idempotent retry key preservation | **VERIFIED** | `src/tests/authAndIdempotency.test.ts` — verifies 503/uncertain retries preserve exact `Idempotency-Key`, identity, and payload |
| RVVK planner validation & approval guards | **VERIFIED** | `src/tests/planner.test.ts` & `missionControl.test.tsx` — blocks `INSUFFICIENT_CAPACITY`, `LIMIT_EXCEEDED`, `STALE_SNAPSHOT`, removed-destination drift, and Phase 4a `INVALID_PROPOSAL` |
| Volunteer `needsReview` pickup block | **VERIFIED** | `src/tests/missionControl.test.tsx` — pickup button disabled when `needsReview === true` |
| Shelter receipt cap & confirmation retention | **VERIFIED** | `src/tests/missionControl.test.tsx` — blocks exceeding outstanding quantity and retains confirmed receipt log |
| Landing page WebGL fallback & skip CTA | **VERIFIED** | `src/tests/missionControl.test.tsx` — verifies 2D fallback and `/app` skip link in non-WebGL jsdom |
| Live Windows local backend integration (Rith `.\scripts\run_local.ps1`) | **UNVERIFIED (joint R7)** | Requires running Rith's local server + DynamoDB Local alongside `http://localhost:5173` on Windows |
| Live Playwright responsive visual & Lighthouse audit (360–1920 px) | **UNVERIFIED** | Deferred to local desktop browser session with GPU/WebGL + live backend |
| Live AWS Cognito / API Gateway / Amplify deployment | **UNVERIFIED** | Cloud deployment retired for hackathon local scope per `rith/docs/R3_PLAN.md` |
