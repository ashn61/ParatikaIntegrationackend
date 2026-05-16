"""Standalone dev server for the Paratika Lambda handlers.

Runs all 14 handlers behind a single HTTP server without needing AWS SAM.
Routes mirror template.yaml exactly. Pure stdlib — no pip install required.

Usage:
    python run_local.py
"""
import importlib
import importlib.util
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).parent
LAYER_DIR = ROOT / "layer" / "python"
FUNCTIONS_DIR = ROOT / "functions"

# Make shared layer importable
sys.path.insert(0, str(LAYER_DIR))

# Force mock mode for local dev unless explicitly overridden
os.environ.setdefault("MOCK_MODE", "true")
os.environ.setdefault("CORS_ALLOW_ORIGIN", "*")


def _load_handler(module_name: str):
    """Load functions/<module_name>/handler.py as a module."""
    handler_path = FUNCTIONS_DIR / module_name / "handler.py"
    spec = importlib.util.spec_from_file_location(f"{module_name}_handler", handler_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.lambda_handler


# (method, path_pattern_regex, path_param_names, lambda)
ROUTES = [
    ("POST",   r"^/session$",                       [],            "session_token"),
    ("POST",   r"^/cards$",                         [],            "add_card"),
    ("GET",    r"^/cards$",                         [],            "query_customer"),
    ("GET",    r"^/cards/(?P<cardToken>[^/]+)$",    ["cardToken"], "query_card"),
    ("DELETE", r"^/cards/(?P<cardToken>[^/]+)$",    ["cardToken"], "delete_card"),
    ("POST",   r"^/payments/auth3d$",               [],            "auth_3d"),
    ("POST",   r"^/payments/sale$",                 [],            "sale"),
    ("POST",   r"^/payments/3dcallback$",           [],            "sale_3d_callback"),
    ("POST",   r"^/installments$",                  [],            "query_installment"),
    ("GET",    r"^/bin/(?P<bin>[^/]+)$",            ["bin"],       "query_bin"),
    ("GET",    r"^/transactions/(?P<pgTranId>[^/]+)$", ["pgTranId"], "query_transaction"),
    ("POST",   r"^/transactions/refund$",           [],            "refund"),
    ("POST",   r"^/transactions/void$",             [],            "void"),
    ("GET",    r"^/payment-systems$",               [],            "query_payment_systems"),
]

# Preload all handlers at startup
HANDLERS = {name: _load_handler(name) for *_, name in ROUTES}


def match_route(method, path):
    for m, pattern, _params, name in ROUTES:
        if m != method:
            continue
        match = re.match(pattern, path)
        if match:
            return name, match.groupdict()
    return None, None


class LambdaProxy(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")

    def _dispatch(self, method):
        parsed = urlparse(self.path)
        name, path_params = match_route(method, parsed.path)

        if not name:
            self._respond(404, {"error": f"No route for {method} {parsed.path}"})
            return

        body = b""
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length:
            body = self.rfile.read(length)

        query = {k: v[-1] for k, v in parse_qs(parsed.query).items()}

        event = {
            "httpMethod": method,
            "path": parsed.path,
            "pathParameters": path_params or None,
            "queryStringParameters": query or None,
            "headers": {k: v for k, v in self.headers.items()},
            "body": body.decode("utf-8") if body else None,
        }

        try:
            result = HANDLERS[name](event, None)
        except Exception as exc:
            sys.stderr.write(f"!! handler {name} raised: {exc!r}\n")
            self._respond(500, {"error": "Internal error", "detail": str(exc)})
            return

        status = result.get("statusCode", 200)
        headers = result.get("headers", {})
        out_body = result.get("body") or ""
        self.send_response(status)
        for hk, hv in headers.items():
            self.send_header(hk, hv)
        if "Content-Length" not in headers:
            self.send_header("Content-Length", str(len(out_body.encode("utf-8"))))
        self.end_headers()
        self.wfile.write(out_body.encode("utf-8"))

    def _respond(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):    self._dispatch("GET")
    def do_POST(self):   self._dispatch("POST")
    def do_DELETE(self): self._dispatch("DELETE")

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,DELETE,OPTIONS")
        self.end_headers()


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer((host, port), LambdaProxy)
    print(f"Paratika mock API running on http://{host}:{port}")
    print(f"MOCK_MODE = {os.environ.get('MOCK_MODE')}")
    print("Routes:")
    for m, p, _params, name in ROUTES:
        print(f"  {m:6s} {p:40s} -> {name}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")


if __name__ == "__main__":
    main()
