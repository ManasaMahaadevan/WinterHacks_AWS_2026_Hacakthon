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

Lambda reads the subject, token use and group from the gateway's verified claims. A missing or invalid access-token identity returns 401. Exactly one recognized group must match the role of the active user record. Role, volunteer or shelter-scope denials return 403. Authorized requests reach a 501 stub until business operations are implemented. The local tests simulate claims and table reads. Live login and gateway behavior require R3 verification.
