RECONSTRUCTED DRAFT - not the original team kit - needs MNSS and RVVK review

# WarmRoute demo

All people, places and inventory are fictional. Use the `board` field in [board.json](../examples/board.json) as the mock response. The [demo sequence](../examples/demo_sequence.json) starts after the donation and shelter requests exist. Capture the winning volunteer and generated assignment ID from the successful claim.

1. Show the campus donation and each shelter's initial demand.
2. Send two claims concurrently. Expect one HTTP 200 and one HTTP 409. Refresh both sessions.
3. Confirm pickup as the winning volunteer. Lower Shelter A's demand as its manager and show the review flag and unchanged in-transit total.
4. Approve the split as coordinator. Confirm each receipt with the manager of the receiving shelter using the latest version.
5. Show the final inventory and both receipts. In the approved live demo, show sanitized logs and DynamoDB evidence.

The [zero-target fixture](../examples/zero_target.json) is a separate scenario. A manager can update a request to zero before delivery. Creation requires a positive target, and updates cannot reduce the target below delivered quantity.

## Message for MNSS and RVVK

> I reconstructed WarmRoute's draft API and fictional fixtures from the master plan. MNSS, please review request and response fields, board visibility, idempotency headers and how the UI refreshes after a 409. RVVK, please check IDs, item and quantity fields, request versions, inventory counts and redistribution stops against the planner. We approved a zero-target correction. Creation still requires at least one unit. Updates and returned requests allow zero, and an update below the amount already delivered returns 400. Please flag contract changes before we freeze the draft.
