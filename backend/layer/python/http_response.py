import json
from config import CORS_ALLOW_ORIGIN

_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": CORS_ALLOW_ORIGIN,
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
    "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
}


def ok(body, status=200):
    return {
        "statusCode": status,
        "headers": _HEADERS,
        "body": json.dumps(body, ensure_ascii=False),
    }


def error(message, status=400, code="ERR_VALIDATION", extra=None):
    payload = {"responseCode": "98", "errorCode": code, "errorMsg": message}
    if extra:
        payload.update(extra)
    return {
        "statusCode": status,
        "headers": _HEADERS,
        "body": json.dumps(payload, ensure_ascii=False),
    }


def parse_body(event):
    raw = event.get("body")
    if not raw:
        return {}
    if isinstance(raw, dict):
        return raw
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def path_param(event, name):
    params = event.get("pathParameters") or {}
    return params.get(name)


def query_param(event, name, default=None):
    params = event.get("queryStringParameters") or {}
    return params.get(name, default)
