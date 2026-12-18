# Rith (V. Nagarithwik) — WarmRoute workstream

Branch `rith` · Winter Hacks 2026

- Define the nine routes with MNSS and RVVK. Hand off draft schemas and fictional fixtures.
- Build Cognito access-token authorization and enforce roles, shelter scope and assignment ownership in Lambda.
- Design the DynamoDB model. Implement versioned, idempotent and atomic donation, demand, whole-bundle claim, pickup, cancellation, redistribution and receipt operations.
- Validate RVVK's proposed allocations and commit coordinator-approved splits while preserving outstanding and delivered stock.
- Author SAM infrastructure, run the fictional seed, verify the approved AWS deployment and collect sanitized evidence.
- Integrate reviewed teammate changes once authorized, verify the browser flow with MNSS and prepare the submission.

```text
backend/
  app/
    handler.py       Route dispatch and responses
    auth.py          Role, shelter and assignment checks
    database.py      DynamoDB reads and transactions
    inventory.py     Inventory rules
    donations.py     Donation registration
    requests.py      Shelter requests and demand changes
    claims.py        Claim, pickup and cancellation
    delivery.py      Redistribution and receipts
  requirements.txt   Pinned local dependencies
  tests/             Backend unit and integration coverage
docs/DEMO.md         Demo guide
examples/            Shared fictional fixtures
template.yaml        AWS SAM infrastructure
openapi.yaml         Shared API contract
README.md            Project setup and usage
PROGRESS.md          Phase handoff and evidence
.env.example         Local configuration placeholders
.gitignore           Local artifact exclusions
```

Approved sequence is R0 → R1 → R2 → R4 → R5 → R6 → R3 → R7 → final audit → submission.
