# WarmRoute progress

## Current phase

R0 — Workspace and shared contracts. Local deliverables complete. The shared-contract gate is pending MNSS and RVVK review. Rith confirmed GPT-6.2 Sol, Medium, for R0. Inspection preceded R0 and was read-only.

## Decisions

- Rith approved WarmRoute as the project name and Rith (V. Nagarithwik) as the display name.
- Rith authorized reconstruction of the missing team kit. The API, response shapes and fictional fixtures remain drafts for MNSS and RVVK review. The paste-ready review note is in [the demo guide](docs/DEMO.md).
- Rith approved whole-bundle claims and the zero-target correction. Creation requires a positive target. Updates and returned request targets allow zero. Updates below delivered quantity return 400.
- Order is R0 → R1 → R2 → R4 → R5 → R6 → R3 → R7 → final audit → submission. Live AWS work requires Rith's written approval.

## Verification on 2026-12-18

- Passed locally via Python 3.12 `runpy`: all three draft tests in `backend/tests/test_draft_contract.py`. They check the nine-route count and write idempotency headers, zero-target schema and fixture expectations, and the demo fixture ledger.
- Passed locally: `D:/tools_for_aws/venvs/warmroute/bin/python.exe -m pip --disable-pip-version-check check` returned "No broken requirements found." The same interpreter ran `-m pytest -q backend/tests` with 3 passed in 0.02s.
- Passed locally in the workspace sandbox: `D:/tools_for_aws/venvs/warmroute/bin/python.exe -B -m pytest -p no:cacheprovider -q backend/tests` returned 3 passed in 0.01s. A run with pytest's cache enabled also passed, with a cache write warning.
- Passed locally using the SAM runtime's PyYAML and jsonschema: OpenAPI loads as YAML, the board and legal zero-target fixtures validate against their schemas, and a zero-target creation body fails the creation schema.
- Passed locally: `java -Djava.library.path=<DynamoDBLocal_lib> -jar DynamoDBLocal.jar -version` returned `3.3.1`. An ad hoc boto3 check started the JAR with `-inMemory -sharedDb -disableTelemetry -port <local-port>`, committed a conditional write and verified with a consistent read that a failed two-item transaction left no partial write. The initial check timed out during startup; the retry waited for readiness and passed. Java 25 warned about native access but completed the check.
- Passed locally: `git diff --cached --check` for the draft contract commit. `git check-ignore` matched `.env`, `.aws/config`, `.aws-sam/build/example.db`, `node_modules/demo` and `.venv/demo`.
- Unverified: team agreement, live AWS, and application behavior. The API handler and transaction implementation belong to later phases. The zero-target runtime check belongs to R6.

## Local toolchain

- Existing MSYS2 Python 3.12.12 at `C:/msys64/ucrt64/bin/python3.12.exe`. The external WarmRoute environment is under `D:/tools_for_aws/venvs/warmroute` and uses `bin/python.exe`.
- The environment has pip 25.0.1, boto3 1.42.0 and pytest 9.0.2. All installed Python dependencies and wheel hashes are recorded in [backend/requirements.txt](backend/requirements.txt). The wheels were verified and installed from `D:/tools_for_aws/downloads/warmroute-wheels` with `--no-index --no-cache-dir --require-hashes`.
- Existing Java 25.0.1 passed `java -version`. No JDK installation was needed.
- DynamoDB Local 3.3.1 is at `D:/tools_for_aws/dynamodb-local-2026-07-31/DynamoDBLocal.jar`. The dated archive matched Amazon's published SHA-256 checksum.
- AWS CLI 2.32.0 is at `D:/tools_for_aws/aws-cli-2.32.0/Amazon/AWSCLIV2/aws.exe`. The MSI's Amazon Authenticode signature was valid. Administrative extraction with `msiexec.exe /a` unpacked files to the approved directory without requesting elevation. `aws.exe --version` reported `aws-cli/2.32.0 Python/3.13.9 Windows/11 exe/AMD64`.
- SAM CLI 1.150.0 is at `D:/tools_for_aws/sam-cli-1.150.0/PFiles64/Amazon/AWSSAMCLI/bin/sam.cmd`. The MSI matched the published SHA-256 and was unpacked with `msiexec.exe /a`. Running that launcher with `--version` and telemetry disabled reported `SAM CLI, version 1.150.0`.
- No cloud commands, credential configuration, global PATH changes, Docker changes or admin elevation.

## Open decisions and phase handoff

- R1: Review the SAM scaffold and the package boundary that excludes test-only auth helpers.
- R2: Decide Cognito role and shelter membership authority with Rith.
- R4: Review table access patterns, idempotency retention and seed permissions.
- R5: Decide how coordinators handle abandoned reservations and demand reductions before pickup.
- R6: Confirm the planner interface, how MNSS receives suggestions and the minimum audit evidence.
- R3: Confirm account, region, credits and permissions. Get written approval before the cloud change-set preview and deployment.

## Branch and next step

R0 work is local on `rith`. Commit `ea14914` contains the draft contract, fixtures, tests and docs. Ask MNSS and RVVK to review the draft. After Rith confirms the R1 model, scaffold the Python handler and SAM template, then verify both locally.
