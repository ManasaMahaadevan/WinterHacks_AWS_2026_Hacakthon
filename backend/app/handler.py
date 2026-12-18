"""Dispatch API Gateway HTTP API payload format 2.0 events."""

import json
import re

if __package__:
    from . import api, auth, database
else:
    import api, auth, database  # SAM packages backend/app as the Lambda root.


ROUTES = (
    (re.compile(r"/board"), "GET", "board"),
    (re.compile(r"/bundles"), "POST", "donate"),
    (re.compile(r"/requests"), "POST", "create_request"),
    (re.compile(r"/requests/([^/]+)"), "PATCH", "change_need"),
    (re.compile(r"/bundles/([^/]+)/claim"), "POST", "claim"),
    (re.compile(r"/assignments/([^/]+)/pickup"), "POST", "pickup"),
    (re.compile(r"/assignments/([^/]+)/cancel"), "POST", "cancel"),
    (re.compile(r"/assignments/([^/]+)/reallocate"), "POST", "reallocate"),
    (re.compile(r"/assignments/([^/]+)/receive"), "POST", "receive"),
)


def error_response(status, code, message, headers=None):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json", **(headers or {})},
        "body": json.dumps({"code": code, "message": message}),
    }


def success(body):
    return {"statusCode": 200, "headers": {"Content-Type": "application/json"},
            "body": json.dumps(body)}


def handler(event, _context):
    context = event.get("requestContext") if isinstance(event, dict) else None
    http = context.get("http") if isinstance(context, dict) else None
    method = http.get("method") if isinstance(http, dict) else None
    path = event.get("rawPath") if isinstance(event, dict) else None
    if not isinstance(method, str) or not isinstance(path, str):
        return error_response(400, "invalid_request", "The HTTP request event is invalid.")

    for pattern, allowed, action in ROUTES:
        match = pattern.fullmatch(path)
        if not match:
            continue
        if method != allowed:
            return error_response(405, "method_not_allowed", "Method not allowed.", {"Allow": allowed})
        resource_id = match.group(1) if match.lastindex else None
        try:
            user = auth.authorize(context, action, resource_id, event.get("body"))
            if action == "board":
                return success(api.board(database.default_store(), user))
        except database.Capacity:
            return error_response(409, "capacity", "Board limit reached. Refresh and contact a coordinator.")
        except auth.Unauthenticated:
            return error_response(401, "unauthorized", "A valid access token is required.")
        except auth.Forbidden:
            return error_response(403, "forbidden", "Permission denied.")
        except ValueError:
            return error_response(400, "invalid_request", "Expected a JSON object.")
        except Exception:
            return error_response(503, "unavailable", "Authorization temporarily unavailable.")
        return error_response(501, "not_implemented", "This operation is not implemented yet.")
    return error_response(404, "not_found", "The requested route was not found.")
