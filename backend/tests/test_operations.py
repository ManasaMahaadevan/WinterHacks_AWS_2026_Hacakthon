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
