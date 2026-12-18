"""Dispatch API Gateway HTTP API payload format 2.0 events."""

import json
import re


# One dispatch entry per path in the draft OpenAPI contract.
ROUTES = (
    (re.compile(r"/board"), ("GET",)),
    (re.compile(r"/bundles"), ("POST",)),
    (re.compile(r"/requests"), ("POST",)),
    (re.compile(r"/requests/[^/]+"), ("PATCH",)),
    (re.compile(r"/bundles/[^/]+/claim"), ("POST",)),
    (re.compile(r"/assignments/[^/]+/pickup"), ("POST",)),
    (re.compile(r"/assignments/[^/]+/cancel"), ("POST",)),
    (re.compile(r"/assignments/[^/]+/reallocate"), ("POST",)),
    (re.compile(r"/assignments/[^/]+/receive"), ("POST",)),
)


def error_response(status, code, message, headers=None):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json", **(headers or {})},
        "body": json.dumps({"code": code, "message": message}),
    }


def handler(event, _context):
    if isinstance(event, dict):
        request_context = event.get("requestContext")
        http = request_context.get("http") if isinstance(request_context, dict) else None
        method = http.get("method") if isinstance(http, dict) else None
        path = event.get("rawPath")
        if isinstance(method, str) and isinstance(path, str):
            for pattern, methods in ROUTES:
                if pattern.fullmatch(path):
                    if method not in methods:
                        return error_response(
                            405,
                            "method_not_allowed",
                            "This method is not allowed for the requested route.",
                            {"Allow": ", ".join(methods)},
                        )
                    return error_response(
                        501,
                        "not_implemented",
                        "This operation is not implemented yet.",
                    )
            return error_response(404, "not_found", "The requested route was not found.")
    return error_response(400, "invalid_request", "The HTTP request event is invalid.")
