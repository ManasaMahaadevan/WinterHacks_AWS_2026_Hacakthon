# WarmRoute

WarmRoute (Blanket Run) coordinates winter donations from registration through volunteer pickup, coordinator-approved redistribution when shelter demand changes, and shelter-confirmed receipt. It maintains one authoritative inventory per item type (`blanket`, `jacket`) across simultaneous claims and demand updates.

- **Rith (V. Nagarithwik)** (`rith`): backend, DynamoDB, Cognito, AWS SAM, integration and submission.
- **MNSS** (`mnss`): frontend, role dashboards, browser integration and analytics.
- **RVVK** (`RVVK`): allocation/redistribution algorithms, distance, weather, maps and fixtures.

> **Deployment status: NOT DEPLOYED TO AWS YET.** All nine backend routes are implemented and verified **locally** against DynamoDB Local 3.3.1. No AWS account resources have been provisioned. See [docs/R3_PLAN.md](docs/R3_PLAN.md) for the planned R3 deployment and verification steps.

## Architecture & Documentation

- Python 3.12 on AWS Lambda (`backend/app/`), API Gateway HTTP API, Cognito access tokens, and transactional single-table DynamoDB writes (`template.yaml`).
- Key docs: [draft API contract](openapi.yaml), [demo guide](docs/DEMO.md), [Rith workstream](Rithvik.md), [phase progress](PROGRESS.md), [R5 review](docs/R5_REVIEW.md), [R6 review](docs/R6_REVIEW.md), [master-plan deviations](docs/DEVIATIONS.md), and [R3 live plan](docs/R3_PLAN.md).

## Nine Implemented Routes (Locally Verified)

| Method & Path | Role | Behavior |
|---|---|---|
| `GET /board` | All authenticated | Role- and shelter-scoped board snapshot and inventory totals |
| `POST /bundles` | `coordinator` | Register donation bundle at an active collection point |
| `POST /requests` | `shelter_manager` | Create shelter demand request (`target >= 1`) for assigned shelter |
| `PATCH /requests/{id}` | `shelter_manager` | Update target (`>= 0`, `>= delivered`); flags affected assignments `needsReview=true` without deleting stock |
| `POST /bundles/{id}/claim` | `volunteer` | Atomic whole-bundle claim (`200` winner, `409` loser on contention) |
| `POST /assignments/{id}/pickup` | Assigned `volunteer` | Move `reserved` → `in_transit` (blocked with `409` while `needsReview=true`) |
| `POST /assignments/{id}/cancel` | Assigned `volunteer` or `coordinator` | Release `reserved` assignment back to `available` before pickup (allowed while `needsReview=true`) |
| `POST /assignments/{id}/reallocate` | `coordinator` | Atomically redistribute full outstanding `in_transit` load, retain delivered history, clear `needsReview` |
| `POST /assignments/{id}/receive` | Receiving `shelter_manager` | Record immutable partial/final receipt, update accounting, complete bundle/assignment once; returns own stops only with `volunteerId: "redacted"` |

Send an `Idempotency-Key` header on all eight writes. Retry transient `503` failures (and uncertain receipt retries) with the **same** key and unchanged payload. On `409` conflicts—including legitimate `409`s from overlapping demand changes on requests that share assignments—refresh the board/versions and retry (keep the same key when retrying the same unresolved intent, or use a fresh key for a new intent).

## Local Tests (Windows / DynamoDB Local)

Tests start and stop an isolated in-memory DynamoDB Local 3.3.1 JVM directly (set `DYNAMODB_LOCAL_DIR` if not at `D:/tools_for_aws/dynamodb-local-2026-07-31`).

**Important Windows `--basetemp` requirement:** On this workstation, pytest's default `%TEMP%\pytest-of-*` folder can fail `tmp_path` fixture setup with `WinError 5` (Access is denied). Always pass a dedicated, empty `--basetemp` folder (pytest wipes it each run, so never point it at a folder with other files):

```powershell
# Full test suite (unit, auth, DynamoDB Local transactions, races, demo scenarios, 50 randomized seeds)
& D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q --tb=short --basetemp=D:/tools_for_aws/pytest-tmp backend/tests -s

# R5 mutation runner (7 isolated scratch mutations)
& D:/tools_for_aws/venvs/warmroute/bin/python.exe -B backend/tests/check_mutations.py

# R6 data-driven mutation runner (70 isolated scratch mutations outside repo)
& D:/tools_for_aws/venvs/warmroute/bin/python.exe -B backend/tests/check_r6_mutations.py
```

The MSYS2 Python venv puts the executable under `bin/python.exe`; standard Windows Python uses `Scripts/python.exe`. Local pinned dependencies are in `backend/requirements.txt`.

## Local SAM Build & Lint

```powershell
sam build --template-file template.yaml --no-cached
sam validate --lint --template-file template.yaml
```

The build packages `backend/app/` only (10 Python modules) and relies on the Lambda Python 3.12 runtime's `boto3`. Do **not** run `sam deploy` (including `--no-execute-changeset`) without explicit written approval and configured R3 prerequisites.

## Running DynamoDB Local & Seed Scripts Manually

Terminal 1 (start in-memory DynamoDB Local):

```powershell
$dbDir = 'D:/tools_for_aws/dynamodb-local-2026-07-31'
java "-Djava.library.path=$dbDir/DynamoDBLocal_lib" -jar "$dbDir/DynamoDBLocal.jar" -inMemory -sharedDb -disableTelemetry -port 8000
```

Terminal 2 (from repository root):

```powershell
$python = 'D:/tools_for_aws/venvs/warmroute/bin/python.exe'
& $python -m scripts.setup_local_db --environment local
& $python -m scripts.seed_demo --environment local
```

Both scripts accept loopback endpoints and `warmroute-demo-` table names only (defaults: `http://127.0.0.1:8000`, `warmroute-demo-local`). The fictional seed is atomic; reruns preserve existing stock/progress and reject conflicting fixture identities.

## Authorization & Storage Conventions

- **Authorization:** Public Cognito client with SRP (`ALLOW_USER_SRP_AUTH`, `ALLOW_REFRESH_TOKEN_AUTH`); send the Cognito **access token** in `Authorization`. Lambda verifies `token_use == "access"`, non-empty `sub`, and exactly one recognized group (`coordinator`, `volunteer`, `shelter_manager`) matching the active `USER#<sub>` record (`role` and `shelterIds`), and re-checks the `USER#<sub>` version inside every write transaction.
- **Storage layout:** Primary records use `pk=<TYPE>#<id>`, `sk=META`. Commitment links live at `pk=REQUEST#<id>`, `sk=ACTIVE#<assignmentId>`. Immutable receipts live at `pk=ASSIGNMENT#<id>`, `sk=RECEIPT#<receiptId>`. Idempotency records use `pk=IDEMP#<actor>#<action>`, `sk=sha256([resource, key])` with 7-day retention checked in code and DynamoDB TTL (`expiresAt`) for cleanup. `BOARD#DEMO` tracks place/bundle/request membership only (never touched on claim/pickup/cancel/reallocate/receive). Write helpers cap records at 32 KiB, affected requests/assignments at 30 each, board snapshots at 80 records, and transactions at 100 actions / 4 MiB.
- **Event partitions (`sk = <UTC timestamp>#<eventId>`):** `donate` → `EVENT#BUNDLE#<bundleId>`; `create_request`, `change_need` → `EVENT#REQUEST#<requestId>`; `claim`, `pickup`, `cancel`, `reallocate`, `receive` → `EVENT#ASSIGNMENT#<assignmentId>`.

## Planned Deployment (R3) & What Remains UNVERIFIED

When Rith provides AWS prerequisites and written approval, R3 will deploy a dedicated dev stack via SAM (`docs/R3_PLAN.md`), seed real Cognito users from a private uncommitted `*.cognito-users.json` mapping, add the approved Amplify origin to CORS, and run live smoke/race checks.

**UNVERIFIED until R3 / team sign-off:**
- Live AWS deployment, CloudFormation change set, and `sam delete` teardown
- Real Cognito SRP sign-in, access-token claim shapes, and API Gateway JWT `client_id` vs `aud` matching
- Real API Gateway `401`/`403` responses, deployed IAM `dynamodb:LeadingKeys` enforcement, and browser CORS preflight
- True cloud concurrency isolation and native AWS `TransactionConflict` retry behavior
- Lambda cold/warm latency and 5-second timeout budget under real AWS networking
- Physical DynamoDB TTL deletion
- Amplify frontend integration, browser/mobile UX, and MNSS/RVVK agreement on the provisional API contract
