# WarmRoute

WarmRoute (Blanket Run) coordinates winter donations from registration through volunteer pickup and shelter-confirmed receipt. It tracks available, reserved, in-transit and delivered quantities through simultaneous claims and changing shelter demand.

Rith (V. Nagarithwik) owns the backend, DynamoDB, Cognito, AWS SAM, integration and submission. MNSS owns the frontend. RVVK owns allocation recommendations, maps, weather and demo data.

The planned backend uses Python 3.12 on Lambda, API Gateway HTTP API, Cognito access tokens and transactional writes to DynamoDB. Review the [draft API](openapi.yaml), [demo guide](docs/DEMO.md), [Rith workstream](Rithvik.md) and [phase progress](PROGRESS.md).

Run the draft contract checks from the repo root after provisioning the Python 3.12 environment:

```powershell
& D:/tools_for_aws/venvs/warmroute/bin/python.exe -m pytest -p no:cacheprovider -q backend/tests
```

The MSYS2 Python used here puts the executable in `bin`. Standard Windows Python uses `Scripts` under the environment directory.
