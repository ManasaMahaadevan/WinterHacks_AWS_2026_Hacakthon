# R3 Live AWS Deployment Plan

> **STATUS: PLAN ONLY — NOT DEPLOYED.** No AWS commands have been executed, no credentials are configured, and no cloud resources exist. **Every AWS-touching command (including `sam deploy --no-execute-changeset`, which creates a real CloudFormation change set) requires Rith's explicit written approval in chat.**

---

## 1. Prerequisites Rith Must Provide Before Any AWS Command

1. **AWS account type:** personal account vs. hackathon-provided sandbox.
2. **Target AWS Region:** single approved region for the dev stack (e.g., `ap-south-1` or `us-east-1`).
3. **Credits & expiry:** whether hackathon AWS credits are active, eligible services, and expiry date (currently unverified).
4. **Hackathon AWS requirements:** any mandatory AWS services, naming conventions, or evidence rules required by Winter Hacks 2026.
5. **Billing budget alert:** confirmation that a billing budget/alarm is set on the account (internal spend target is **under \$20**; note that billing alerts notify only and do not automatically halt charges).
6. **Local named AWS CLI profile:** configured locally by Rith using IAM Identity Center (preferred) or a least-privilege IAM user — **never root keys, and never paste credentials into chat**.

---

## 2. Planned Resources in `template.yaml` & Cost Drivers (Demo Scale)

No EC2/GPU instances, NAT Gateways, always-on relational databases, SMS, or paid third-party APIs are provisioned.

| Logical Resource (`template.yaml`) | AWS Type | Configuration | Demo-Scale Cost Driver |
|---|---|---|---|
| `WarmRouteApi` | `AWS::Serverless::HttpApi` | `$default` stage, CORS, `CognitoJwt` default authorizer, 9 routes | HTTP API per-million requests (negligible at demo volume; Free Tier eligible if applicable) |
| `WarmRouteFunction` | `AWS::Serverless::Function` | Python 3.12, `128 MB` RAM, `5s` timeout, runtime `boto3` | Invocations + GB-seconds (negligible at demo volume) |
| `WarmRouteFunctionLogs` | `AWS::Logs::LogGroup` | `/aws/lambda/${AWS::StackName}-warmroute`, `RetentionInDays: 7` | Log ingestion & short 7-day storage (negligible at demo volume) |
| `WarmRouteFunctionRole` | `AWS::IAM::Role` | Least-privilege inline DynamoDB (`LeadingKeys`) + own LogGroup policy | Free (IAM) |
| `WarmRouteTable` | `AWS::DynamoDB::Table` | `PAY_PER_REQUEST` (on-demand), `pk`/`sk` String keys, TTL on `expiresAt` | On-demand WRU/RRU (transactional writes = 2× WCU, transactional reads = 2× RCU) + tiny storage (< 1 MB) |
| `WarmRouteUserPool` | `AWS::Cognito::UserPool` | `AllowAdminCreateUserOnly: true` | Free within Cognito MAU free tier (~5–10 demo users) |
| `WarmRouteAppClient` | `AWS::Cognito::UserPoolClient` | Public SRP + refresh client (`GenerateSecret: false`), 1h access token | Included with User Pool |
| `CoordinatorGroup`, `VolunteerGroup`, `ShelterManagerGroup` | `AWS::Cognito::UserPoolGroup` (×3) | `coordinator`, `volunteer`, `shelter_manager` | Included with User Pool |

**Stack outputs to share privately/publicly with MNSS (public config only, zero secrets):** `ApiUrl`, `Region`, `UserPoolId`, `UserPoolClientId` (keep `TableName` backend-internal).

---

## 3. Lambda Concurrency & API Gateway Throttling (Master Plan Gap)

The master plan (Section 5, R3) notes choosing Lambda concurrency and API request throttling for the demo. **`template.yaml` does NOT currently configure either setting** (left unedited until Rith approves):

- **Proposed API Gateway default-stage throttling (to protect budget without breaking concurrent race demos):**
  - `ThrottlingRateLimit: 10` requests/sec
  - `ThrottlingBurstLimit: 25` concurrent burst requests (comfortably supports 2–8 simultaneous demo claim requests and 5-second board polling for 3–5 browsers)
- **Proposed Lambda concurrency cap:**
  - `ReservedConcurrentExecutions: 10` on `WarmRouteFunction` (bounds worst-case runaway invocation spend; check account unreserved concurrency minimum before applying, as AWS requires >= 10 unreserved concurrency remaining in the account).

Do not add these to `template.yaml` until Rith approves exact numbers in R3.

---

## 4. IAM & CORS Review Items for R3

- **IAM (`WarmRouteFunctionRole`):** Local tests (`backend/tests/test_inventory_iam.py`) verified that observed `botocore` operations match `template.yaml`'s exact `dynamodb:LeadingKeys` grants across all 8 prefixes (`ASSIGNMENT#*`, `BOARD#DEMO`, `BUNDLE#*`, `EVENT#*`, `IDEMP#*`, `PLACE#*`, `REQUEST#*`, `USER#*`). Live AWS must verify that DynamoDB `TransactGetItems` and `TransactWriteItems` succeed under these exact `LeadingKeys` conditions (especially `ConditionCheckItem`, `DeleteItem`, and `Query` on `REQUEST#*`).
- **CORS (`WarmRouteApi.CorsConfiguration`):** Currently allows `http://localhost:5173`, headers `Authorization`, `Content-Type`, `Idempotency-Key`, methods `GET`, `POST`, `PATCH`. Before Amplify integration, add the **exact approved Amplify HTTPS origin** (never `*`) to `AllowOrigins`. Remember: CORS is browser UX only, never authorization.

---

## 5. Proposed Optional Additive Contract Gap (NOT Implemented Yet)

- **Gap:** `WarmRoute_Master_Project_Plan.docx` expects place coordinates on `PLACE` records (used by RVVK for Haversine distance and interactive map layers). The reconstructed draft `openapi.yaml`, `examples/board.json`, and `backend/app/api.py` currently expose only `id`, `name`, `role` on `Place`.
- **Proposal (OPTIONAL additive fields — do NOT add without Rith + MNSS + RVVK agreement):** add optional numeric fields `latitude` (`-90..90`) and `longitude` (`-180..180`) to `Place` (preserving backward compatibility if omitted).
- **Exact files touched if approved:**
  1. `openapi.yaml` (`components.schemas.Place`)
  2. `examples/board.json` (fictional coordinates for `C1`, `A`, `B`)
  3. `backend/app/api.py` (`FIELDS["PLACE"]` / optional inclusion in `project()`)
  4. `scripts/seed_demo.py` (`initial_records` persisting `latitude`/`longitude` on `PLACE#` items)
  5. `backend/tests/test_draft_contract.py`, `backend/tests/test_success.py` (fixture/projection expectations)
- **Estimated cost:** **Low** (additive wire fields only; zero impact on inventory semantics, versions, idempotency, or transactions). Left unimplemented so Rith can decide and confirm with MNSS and RVVK.

---

## 6. Deployment & Seeding Sequence (Only After Written Approval)

1. Run local `sam build --template-file template.yaml --no-cached` and `sam validate --lint --template-file template.yaml`.
2. Preview changes (requires written approval because it creates a CloudFormation change set): `sam deploy --profile <profile> --region <region> --stack-name warmroute-dev --no-execute-changeset ...` and review every resource with Rith.
3. Execute approved deploy; capture public outputs (`ApiUrl`, `Region`, `UserPoolId`, `UserPoolClientId`).
4. Create demo Cognito users per role (`coordinator`, `volunteer` ×2, `shelter_manager` ×2) via admin CLI (temporary/permanent passwords never committed or logged) and assign each user to exactly one Cognito group.
5. Record the real Cognito `sub`s in a **private, uncommitted** file outside the repo (or gitignored `*.cognito-users.json`) and run the R3 seeding step (never commit real Cognito `sub`s or emails).

---

## 7. Exact Live Verification Checks for R3

Every item below is currently **UNVERIFIED** and must be executed against the live dev stack and recorded with sanitized evidence:

1. **Real Cognito SRP sign-in & access-token claims:** Inspect decoded access token claims (`sub`, `token_use == "access"`, `client_id`, `cognito:groups` exact format as forwarded by HTTP API v2.0).
2. **JWT authorizer audience (`client_id` vs `aud`):** Verify whether API Gateway HTTP API's `JwtConfiguration.audience: [!Ref WarmRouteAppClient]` accepts Cognito **access tokens** (which carry `client_id` rather than `aud` — API Gateway HTTP API supports Cognito `client_id` matching, but this **must** be verified live!).
3. **Real `401` and `403` enforcement:**
   - Missing header, malformed token, and Cognito **ID token** (`token_use == "id"`) → `401`.
   - Valid access token for wrong role, wrong shelter, or deactivated `USER#<sub>` → `403`.
4. **Live IAM enforcement:** Exercise all 9 routes end-to-end against live DynamoDB to confirm zero `AccessDeniedException` under `WarmRouteFunctionRole`.
5. **Browser CORS preflight:** Verify `OPTIONS` preflight and authenticated `GET`/`POST`/`PATCH` from `http://localhost:5173` (and approved Amplify HTTPS origin when ready).
6. **Live two-volunteer claim race & receipt flow on real DynamoDB:** Run simultaneous claims on one bundle (expect one `200`, one `409`), pickup, demand reduction (`needsReview=true`), coordinator split reallocation, both shelter receipts, and duplicate final-receipt replay; verify final DynamoDB items and sanitized CloudWatch logs.
7. **Native AWS `TransactionConflict`:** Observe whether simultaneous writes trigger native `TransactionConflict` and confirm retry/backoff handling (`database.py:classify` / `transact`).
8. **Lambda latency & timeout budget:** Measure cold start and warm p50/p95 durations for `GET /board`, `claim`, `change_need`, `reallocate`, and `receive` against the `5s` timeout (`128 MB` memory — assess whether `256 MB` is warranted if cold starts approach 5s).
9. **DynamoDB TTL configuration:** Confirm `describe-time-to-live` reports `ENABLED` on `expiresAt` (physical expiration is asynchronous; 7-day code enforcement remains primary).

---

## 8. Teardown Plan

When the hackathon demo/judging period ends (and only on Rith's instruction):
1. Delete the stack: `sam delete --stack-name warmroute-dev --region <region> --profile <profile>`.
2. Confirm deletion of: CloudFormation stack, `WarmRouteTable` (DynamoDB), `WarmRouteFunction` (Lambda), `WarmRouteApi` (HTTP API), `WarmRouteUserPool` (Cognito), `WarmRouteFunctionRole` (IAM), `WarmRouteFunctionLogs` (CloudWatch LogGroup — verify no retained log streams), and any SAM S3 deployment artifacts.
3. Separately inspect and clean up any Amplify Hosting app/branch if deployed by MNSS/Rith.
