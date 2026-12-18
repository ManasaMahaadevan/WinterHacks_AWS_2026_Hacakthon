import copy
import json
import socket
from pathlib import Path

import pytest

from backend.app.handler import handler


ROOT = Path(__file__).resolve().parents[2]
DRAFT = json.loads((ROOT / "openapi.yaml").read_text(encoding="utf-8").split("\n", 1)[1])
OPERATIONS = [
    (method.upper(), path.replace("{id}", "example-id"))
    for path, methods in DRAFT["paths"].items()
    for method in methods
]


def event_for(method, path):
    return {
        "version": "2.0",
        "rawPath": path,
        "requestContext": {"http": {"method": method, "path": path}},
        "body": '{"draftPayload": true}',
    }


@pytest.fixture(autouse=True)
def deny_network(monkeypatch):
    def unexpected_connection(*_args, **_kwargs):
        pytest.fail("A stub attempted a network connection")

    monkeypatch.setattr(socket.socket, "connect", unexpected_connection)
    monkeypatch.setattr(socket.socket, "connect_ex", unexpected_connection)


def assert_error(response, status, code):
    assert response["statusCode"] == status
    assert response["headers"]["Content-Type"] == "application/json"
    body = json.loads(response["body"])
    assert body.keys() == {"code", "message"}
    assert body["code"] == code
    assert isinstance(body["message"], str) and body["message"]


@pytest.mark.parametrize(("method", "path"), OPERATIONS)
def test_draft_route_is_a_side_effect_free_stub(method, path, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    event = event_for(method, path)
    original = copy.deepcopy(event)
    assert_error(handler(event, None), 501, "not_implemented")
    assert event == original
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(("allowed_method", "path"), OPERATIONS)
def test_known_path_with_wrong_method_returns_allow_header(allowed_method, path):
    response = handler(event_for("DELETE", path), None)
    assert_error(response, 405, "method_not_allowed")
    assert response["headers"]["Allow"] == allowed_method


@pytest.mark.parametrize("path", ["/health", "/requests/", "/assignments//pickup", "/board/extra"])
def test_unknown_path_returns_404(path):
    assert_error(handler(event_for("GET", path), None), 404, "not_found")


def test_malformed_event_returns_safe_json():
    assert_error(handler({"requestContext": {"http": None}}, None), 400, "invalid_request")
