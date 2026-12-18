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

Run `sam build --template-file template.yaml --no-cached` and `sam validate --lint --template-file template.yaml` using the local SAM CLI. The build packages `backend/app/` only. The scaffold uses the Python standard library, and `backend/requirements.txt` is the separate local development lockfile.

The nine draft routes return a JSON `501` stub response. The `404` and `405` tests invoke Lambda directly. API Gateway can reject an unmatched request before it invokes Lambda. The Cognito JWT authorizer is defined in the template. Access-token enforcement, role and shelter checks, and agreed browser origins are R2 work.
