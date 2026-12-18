import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest

from backend.app import database as db
from backend.app.handler import handler
from backend.app.inventory import reconcile, revised
from scripts.seed_demo import seed


def snapshot(store):
    rows = {}
    pages = store.client.get_paginator("scan").paginate(TableName=store.table, ConsistentRead=True)
    for page in pages:
        for raw in page["Items"]:
            row = db.decode(raw)
            rows[row["pk"], row["sk"]] = row
    reconcile(list(rows.values()))
    return rows


def invoke(actor, path, body=None, key=None):
    role = "volunteer"
    if actor == "demo-coordinator":
        role = "coordinator"
    if actor.startswith("demo-manager-"):
        role = "shelter_manager"
    context = {"http": {"method": "GET" if path == "/board" else "POST"},
               "authorizer": {"jwt": {"claims": {"sub": actor, "token_use": "access",
                                                  "cognito:groups": [role]}}}}
    result = handler({"requestContext": context, "rawPath": path, "body": json.dumps(body),
                      "headers": {"idempotency-key": str(uuid4()) if key is None else key}}, None)
    return result["statusCode"], json.loads(result["body"])


def call(store, *args, status=200):
    before = snapshot(store)
    code, body = invoke(*args)
    after = snapshot(store)
    if code != 200 or args[1] == "/board":
        assert after == before
    assert code == status, body
    return body


@pytest.fixture
def demo(store, monkeypatch):
    seed(store)
    monkeypatch.setattr(db, "default_store", lambda: store)
    return store


def test_board(demo):
    coordinator = call(demo, "demo-coordinator", "/board")
    assert len(coordinator["requests"]) == 2
    assert coordinator["inventory"][0]["available"] == 50
    assert "pk" not in coordinator["bundles"][0]
    shelter = call(demo, "demo-manager-A", "/board")
    assert [r["shelterId"] for r in shelter["requests"]] == ["A"]
    assert not shelter["bundles"]
    assert call(demo, "demo-v1", "/board")["assignments"] == []


def test_donation(demo):
    args = ("demo-coordinator", "/bundles")
    body = {"pointId": "C1", "item": "jacket", "quantity": 7}
    row = call(demo, *args, body, "register")
    assert row == {**body, "id": row["id"], "status": "available", "version": 1}
    before = snapshot(demo)
    assert call(demo, *args, body, "register") == row
    assert snapshot(demo) == before
    assert len(list(demo.query("EVENT#BUNDLE#" + row["id"]))) == 1
    for invalid in (False, 0, -1, 1.2, "5"):
        call(demo, *args, dict(body, quantity=invalid), status=400)
    call(demo, *args, dict(body, pointId="missing"), status=404)
    call(demo, *args, dict(body, pointId="A"), status=400)
    call(demo, *args, body, "", status=400)
    point = demo.get("PLACE#C1")
    demo.transact([db.put(revised(point, 1, active=False), point)])
    call(demo, *args, body, status=400)


def test_request(demo):
    args = ("demo-manager-A", "/requests")
    body = {"shelterId": "A", "item": "jacket", "target": 9, "urgency": "critical"}
    row = call(demo, *args, body, "register")
    assert row == {**body, "id": row["id"], "allocated": 0, "delivered": 0, "version": 1}
    assert row in call(demo, "demo-manager-A", "/board")["requests"]
    assert len(list(demo.query("EVENT#REQUEST#" + row["id"]))) == 1
    call(demo, *args, dict(body, target=0), status=400)
    call(demo, *args, dict(body, urgency="bad"), status=400)
    call(demo, *args, dict(body, shelterId="B"), status=403)
    directory = demo.get(db.DIRECTORY)
    full = revised(directory, 2, requestIds=[str(i) for i in range(75)])
    demo.transact([db.put(full, directory)])
    call(demo, *args, body, status=409)
