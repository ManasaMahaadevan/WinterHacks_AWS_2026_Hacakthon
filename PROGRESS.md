# WarmRoute progress

## Current phase

R6 checkpoint 1. Rith approved the design and confirmed GPT-6.3 Astra, Medium. The reconstructed API is provisionally frozen pending MNSS and RVVK review.

## Decisions

- Rith approved WarmRoute as the project name and Rith (V. Nagarithwik) as the display name.
- Rith authorized reconstruction of the missing team kit. The API, response shapes and fictional fixtures remain drafts for MNSS and RVVK review. The paste-ready review note is in [the demo guide](docs/DEMO.md).
- Rith approved whole-bundle claims and the zero-target correction. Creation requires a positive target. Updates and returned request targets allow zero. Updates below delivered quantity return 400.
- Order is R0 → R1 → R2 → R4 → R5 → R6 → R3 → R7 → final audit → submission. Live AWS work requires Rith's written approval.

## R0 verification on 2026-12-18

- Passed locally via Python 3.12 `runpy`: all three draft tests in `backend/tests/test_draft_contract.py`. They check the nine-route count and write idempotency headers, zero-target schema and fixture expectations, and the demo fixture ledger.
- Passed locally: `D:/tools_for_aws/venvs/warmroute/bin/python.exe -m pip --disable-pip-version-check check` returned "No broken requirements found." The same interpreter ran `-m pytest -q backend/tests` with 3 passed in 0.02s.
- Passed locally in the workspace sandbox: `D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q backend/tests` returned 3 passed in 0.01s. A run with pytest's cache enabled also passed, with a cache write warning.
- Passed locally using the SAM runtime's PyYAML and jsonschema: OpenAPI loads as YAML, the board and legal zero-target fixtures validate against their schemas, and a zero-target creation body fails the creation schema.
- Passed locally: `java -Djava.library.path=<DynamoDBLocal_lib> -jar DynamoDBLocal.jar -version` returned `3.3.1`. An ad hoc boto3 check started the JAR with `-inMemory -sharedDb -disableTelemetry -port <local-port>`, committed a conditional write and verified with a consistent read that a failed two-item transaction left no partial write. The initial check timed out during startup; the retry waited for readiness and passed. Java 25 warned about native access but completed the check.
- Passed locally: `git diff --cached --check` for the draft contract commit. `git check-ignore` matched `.env`, `.aws/config`, `.aws-sam/build/example.db`, `node_modules/demo` and `.venv/demo`.
- Unverified in R0: team agreement, live AWS, and application behavior. The zero-target runtime check belongs to R6.

## R1 verification on 2026-12-18

| Check | Command and local result |
|---|---|
| Handler and draft tests | `D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q backend/tests` → 26 passed. All nine routes were exercised as side-effect-free 501 stubs. Tests also checked 404, 405 plus `Allow`, JSON shape and a malformed event. |
| Package build | `sam build --template-file template.yaml --no-cached` → Build Succeeded. SAM copied source without runtime dependencies and generated `.aws-sam/build/template.yaml`. |
| SAM lint | `sam validate --lint --template-file template.yaml` → valid SAM Template. |
| Artifact inspection | Compared the nine SAM method/path pairs with the draft and checked authorizer inheritance. `.aws-sam/build/WarmRouteFunction` contained exactly the nine app modules. Imported its handler directly and confirmed `GET /board` returned 501. |

The first SAM run passed build and lint but could not write its update metadata to the Windows profile. The rerun redirected SAM's CLI cache to the ignored `.aws-sam/sam-cli-cache` directory, seeded the version-check timestamp to skip the PyPI update lookup, and disabled telemetry and EC2 metadata lookup. It passed without the profile warning. No AWS account, deployment or API calls were used.

The draft fixes the nine method/path pairs and JSON error fields `code` and `message` for the scaffold. Changes to methods or paths require coordinated edits to `openapi.yaml`, the handler dispatch, SAM events and tests. Changes to the error envelope affect the handler, tests and MNSS client. Business payload changes affect the eventual MNSS client and RVVK planner integration. The R1 handler only uses the event path and method.

Unverified: live Cognito sign-in, gateway JWT enforcement and gateway responses, business authorization and browser CORS, IAM behavior on AWS, and all application inventory transactions. The Lambda role permits logging to its own seven-day log group. DynamoDB permissions and the table key design are pending R4.

## R2 verification on 2026-12-18

- Rith approved identity from verified access-token claims, one recognized Cognito group matching an active server record, and record-based shelter membership. Authorization runs before all nine stubs. The handler checks assignment ownership and looks up receipt destinations through stored stops and requests.
- Current record assumptions for R4 review are `pk`, `USER#<sub>` with Boolean `active`, `role` and a `shelterIds` list, `REQUEST#<id>` with `shelterId`, and `ASSIGNMENT#<id>` with `volunteerId` and `stops[].requestId`. The execution role can read only these key prefixes using GetItem. Later writes must recheck mutable authorization and resource state in their transactions.
- Local `D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q backend/tests` returned 96 passed in 0.46s with simulated gateway claims and an in-memory table double. Coverage includes the role matrix, claim formats, identity spoofing, ownership, and redaction on failure.
- Local `sam build --template-file template.yaml --no-cached` returned Build Succeeded. The package uses runtime boto3. Local `sam validate --lint --template-file template.yaml` returned valid SAM Template. The artifact contained nine application modules, matched all nine JWT-protected routes, and returned 401 without claims.
- Open for MNSS confirmation: public SRP login, access tokens with one-hour lifetime, default refresh lifetime, localhost port 5173 and the eventual exact Amplify origin. RVVK's planner interface remains deferred.
- UNVERIFIED until R3: live Cognito login and group representation, gateway client_id matching, IAM and browser preflight. No live commands or test-user creation. Board filtering and inventory operations remain stubs.

## Local toolchain

- Existing MSYS2 Python 3.12.12 at `C:/msys64/ucrt64/bin/python3.12.exe`. The external WarmRoute environment is under `D:/tools_for_aws/venvs/warmroute` and uses `bin/python.exe`.
- The environment has pip 25.0.1, boto3 1.42.0 and pytest 9.0.2. All installed Python dependencies and wheel hashes are recorded in [backend/requirements.txt](backend/requirements.txt). The wheels were verified and installed from `D:/tools_for_aws/downloads/warmroute-wheels` with `--no-index --no-cache-dir --require-hashes`.
- Existing Java 25.0.1 passed `java -version`. No JDK installation was needed.
- DynamoDB Local 3.3.1 is at `D:/tools_for_aws/dynamodb-local-2026-07-31/DynamoDBLocal.jar`. The dated archive matched Amazon's published SHA-256 checksum.
- AWS CLI 2.32.0 is at `D:/tools_for_aws/aws-cli-2.32.0/Amazon/AWSCLIV2/aws.exe`. The MSI's Amazon Authenticode signature was valid. Administrative extraction with `msiexec.exe /a` unpacked files to the approved directory without requesting elevation. `aws.exe --version` reported `aws-cli/2.32.0 Python/3.13.9 Windows/11 exe/AMD64`.
- SAM CLI 1.150.0 is at `D:/tools_for_aws/sam-cli-1.150.0/PFiles64/Amazon/AWSSAMCLI/bin/sam.cmd`. The MSI matched the published SHA-256 and was unpacked with `msiexec.exe /a`. Running that launcher with `--version` and telemetry disabled reported `SAM CLI, version 1.150.0`.
- No cloud commands, credential configuration, global PATH changes, Docker changes or admin elevation.

## R4 verification on 2026-12-18

Rith approved the composite-key design, bounded transactions, seven-day expiry, private R3 user mapping, local seed and immutable events for all eight writes. README.md documents the membership-only directory and event partitions.

- Local `D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q backend/tests -s --tb=short` reported `116 passed in 16.18s`. DynamoDB Local reported 3.3.1, in memory, port 64904. Command tests printed `scripts.setup_local_db Local demo table ready`, `scripts.seed_demo created`, then `scripts.seed_demo preserved`. A separate test changed stock before reseeding and verified preservation.
- Database tests exercised conditional rollback and 409, a missing table returning a safe 503, concurrent independent reservations, same-key replay, authenticated replay after state changes, expiry, receipts, events and active links. These are test-only write sets. Authorized API calls still reach 501 stubs.
- Local `sam build --template-file template.yaml --no-cached` returned Build Succeeded. `sam validate --lint --template-file template.yaml` returned valid SAM Template. The package check printed `PASS: nine protected SAM events, nine packaged modules, missing claims return 401`.
- Initial regression failure from a test double missing TableName was fixed. The Java launcher left three child servers running. All were stopped and the fixture now launches the JVM directly. No Java processes remained after the final run. Java 25 emitted a native-access warning.
- UNVERIFIED: native TransactionConflict reproduction (retry and exhaustion tested with injected reasons), physical TTL cleanup, API-level races, deployed IAM, Cognito, live AWS and browser behavior.

## R5 local verification on 2026-12-18

Local commits on `rith` cover board reads (304ad30), registration (cf2c71d), transitions (259130e) and adversarial verification (669ae8b). See the [guard review and commands](docs/R5_REVIEW.md).

```text
Port: 62793
InMemory: true
Version: 3.3.1
50 two-volunteer races: one 200 and one 409 each
Observed cancellation codes: ['ConditionalCheckFailed', 'None']
140 passed in 43.18s
All seven scratch copies removed. Application source is byte-identical.
requirements.txt file not found. Continuing the build without dependencies.
Build Succeeded
D:\BlanketRun\template.yaml is a valid SAM Template
PASS: nine protected SAM events, ten packaged modules, missing claims return 401
```

Java warned about native access. SAM packages app sources only and relies on runtime boto3. Native TransactionConflict, deployed IAM, runtime dependencies, physical TTL cleanup, browser and live AWS behavior remain UNVERIFIED. No AWS operations or push.

## R6 checkpoint 1 on 2026-12-19

Started on rith at 7c17a3f6e1698ab20cf9fc16fa206a059c1f5995. The local origin/rith before and after git fetch origin matched FETCH_HEAD at 3751e6b10dd0d2be7f2d63e1cac3d1826c54f9c2. Rith attributed the earlier pushes to himself or his IDE. No push during R6.

Local `& D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q --tb=short backend/tests -s` ran against DynamoDB Local 3.3.1 on port 59277. Selected output follows.

```text
50 two-volunteer races: one 200 and one 409 each
Observed cancellation codes: ['ConditionalCheckFailed', 'None']
153 passed in 51.67s
```

The success matrix verifies all allowed role/route pairs. The IAM comparison observes actual local API parameters and maps transaction operations to enclosed IAM actions. No UpdateItem or BatchGetItem was used. Transactional replacements use PutItem.

| Handler | Read calls at 1 / 10 / 30 | Items in its single TransactGetItems at 1 / 10 / 30 |
| --- | --- | --- |
| Change demand | 7 / 7 / 7 | 1 / 10 / 30 |
| Reallocate | 5 / 5 / 5 | 3 / 21 / 61 |
| Receive | 7 / 7 / 7 | 3 / 12 / 32 |

Counts include authorization and idempotency reads for first attempts and one Query page for demand changes. Retries and extra pages add calls. At 31 linked assignments demand changes were rejected before the transaction read.

Local SAM 1.150.0 `build --template-file template.yaml --no-cached`, `validate --lint --template-file template.yaml` and artifact comparison returned the following output.

```text
requirements.txt file not found. Continuing the build without dependencies.
Build Succeeded
D:\BlanketRun\template.yaml is a valid SAM Template
PASS: application files only, nine routes
```

Runtime boto3 remains a deployment dependency. Java warned about native access. No AWS service calls or deployment. UNVERIFIED pending later checkpoints are R6 cross-operation races, randomized reference ledger, demo and individual mutations. True cloud concurrency isolation, native TransactionConflict, deployed IAM, runtime latency, TTL cleanup, Cognito and browser behavior remain UNVERIFIED until R3.

## Decisions and open items

- Reviewed reservations stay blocked until authorized cancellation and reclaim. No automatic expiration. Reservation time stays internal. Failed plans preserve state. The API has no new fields.
- MNSS must keep the original Idempotency-Key and unchanged payload until a receipt outcome is known. A fresh key with a fresh version can legitimately record another partial receipt. Refresh after conflicts before a new intent. Confirm field names, zero targets, review controls, partial receipt UI, scoped board and receipt responses, volunteer redaction, SRP, access tokens and the Amplify origin.
- MNSS open item (seed 32 step 69 regression trace in `backend/tests/fixtures/seed32_step69_trace.json`): Overlapping demand changes on requests that share assignments can return a legitimate 409; the client should refresh and retry with the same idempotency key.
- RVVK and MNSS should confirm planner handoff, units, remaining load, retained delivered history, partial stops, shortages, and **versions for removed requests in the planner snapshot**. Backend conditions protect removed requests from changes after the strong read. Earlier planner staleness is undetectable without a contract change. No deadline or agreement inferred.
- Await continue for checkpoint 2. R3 requires separate written approval, account type, region, credits and hackathon service requirements.
