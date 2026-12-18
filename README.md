# WarmRoute

WarmRoute (Blanket Run) coordinates winter donations from registration through volunteer pickup and shelter-confirmed receipt. It tracks available, reserved, in-transit and delivered quantities through simultaneous claims and changing shelter demand.

Rith (V. Nagarithwik) owns the backend, DynamoDB, Cognito, AWS SAM, integration and submission. MNSS owns the frontend. RVVK owns allocation recommendations, maps, weather and demo data.

The planned backend uses Python 3.12 on Lambda, API Gateway HTTP API, Cognito access tokens and transactional writes to DynamoDB. Review the [draft API](openapi.yaml), [demo guide](docs/DEMO.md), [Rith workstream](Rithvik.md) and [phase progress](PROGRESS.md).

Run the draft contract and Lambda handler tests from the repo root after provisioning the Python 3.12 environment:

```powershell
& D:/tools_for_aws/venvs/warmroute/bin/python.exe -m pytest -p no:cacheprovider -q backend/tests
```

The MSYS2 Python used here puts the executable in `bin`. Standard Windows Python uses `Scripts` under the environment directory.

## Local SAM scaffold

Run `sam build --template-file template.yaml --no-cached` and `sam validate --lint --template-file template.yaml` using the local SAM CLI. The build packages `backend/app/` only. Authorization uses the Lambda runtime's boto3. Local dependencies are pinned in `backend/requirements.txt`.

## Authorization

Use the public Cognito client with SRP and send the access token in the Authorization header. The template allows browser requests from `http://localhost:5173`. The Amplify origin needs confirmation in R3.

Lambda reads the subject, token use and group from the gateway's verified claims. A missing or invalid access-token identity returns 401. Exactly one recognized group must match the role of the active user record. Role, volunteer or shelter-scope denials return 403. Live login and gateway behavior require R3 verification.

The board, registration of bundles and requests, claim, pickup and cancellation run locally. Demand changes, reallocation and receipt still return 501 after authorization. Send an Idempotency-Key on writes. Retry a transient 503 with the same key and payload. For a 409, refresh the board and review versions before submitting a new intent with a fresh key. See the [R5 review](docs/R5_REVIEW.md).

## DynamoDB Local

Tests start and stop an isolated in-memory DynamoDB Local 3.3.1 server. Set DYNAMODB_LOCAL_DIR to the folder containing the JAR if needed. To inspect a separate demo, start the server in its own terminal:

```powershell
$dbDir = 'D:/tools_for_aws/dynamodb-local-2026-07-31'
java "-Djava.library.path=$dbDir/DynamoDBLocal_lib" -jar "$dbDir/DynamoDBLocal.jar" -inMemory -sharedDb -disableTelemetry -port 8000
```

From the repository root in a second terminal:

```powershell
$python = 'D:/tools_for_aws/venvs/warmroute/bin/python.exe'
& $python -m scripts.setup_local_db --environment local
& $python -m scripts.seed_demo --environment local
```

Both scripts accept loopback endpoints and warmroute-demo- table names only. Defaults are http://127.0.0.1:8000 and warmroute-demo-local. The fictional seed is atomic. Reruns preserve existing state and reject missing or conflicting fixture identities. Use a separate demo table for a fresh run.

R3 will use a private file outside the repository named `*.cognito-users.json`, keyed by Cognito subject with a role and shelterIds list per entry. The mapping adapter builds USER records. Live loading and destructive reset require separate approval.

### Storage conventions

Primary records use `pk=<TYPE>#<id>` and `sk=META`. Active links share a request partition with `sk=ACTIVE#<assignmentId>`. Receipts share an assignment partition with `sk=RECEIPT#<receiptId>`. The application checks the seven-day replay deadline. TTL on expiresAt cleans up expired records.

| Event action | Single owner partition |
|---|---|
| donate | `EVENT#BUNDLE#<bundleId>` |
| create_request, change_need | `EVENT#REQUEST#<requestId>` |
| claim, pickup, cancel, reallocate, receive | `EVENT#ASSIGNMENT#<assignmentId>` |

Event sort keys are `<UTC timestamp>#<eventId>`. Include related IDs, quantities and before/after versions in the same immutable event as part of the state-change transaction.

BOARD#DEMO tracks place, bundle and request membership. The reader discovers assignments via bundle pointers, then reads the user, directory and records together. It retries if directory membership or pointers change. The caller must filter the snapshot by role. Reserving one assignment slot per bundle bounds the snapshot at 80 board records plus user and directory. This reduces usable capacity when few bundles are active but avoids shared writes on claim, cancellation and completion.

Write helpers cap serialized records at 32 KiB, affected request and assignment keys at 30 each, and transactions at 100 unique keys and 4 MiB. R5 and R6 must include ownership, versions and all affected destinations in the transaction plans.
