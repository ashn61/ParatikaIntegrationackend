"""End-to-end smoke test for the mock Paratika Lambdas.

Runs all 14 handlers in-process (no HTTP) and walks the full payment flow.
No external dependencies required.

Usage:
    python smoke_test.py
"""
import importlib.util
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT / "layer" / "python"))
os.environ.setdefault("MOCK_MODE", "true")

# Reset persisted mock state so the run is reproducible
state_file = Path("/tmp/paratika_mock_state.json") if os.name != "nt" else None
if state_file and state_file.exists():
    state_file.unlink()
# On Windows, /tmp doesn't exist; mock writes go silently into cwd-friendly path
# but mock_responses.py guards with try/except so we just continue.


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "functions" / name / "handler.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.lambda_handler


def call(handler, body=None, path_params=None, query=None):
    event = {
        "body": json.dumps(body) if body is not None else None,
        "pathParameters": path_params,
        "queryStringParameters": query,
    }
    result = handler(event, None)
    parsed = json.loads(result["body"])
    return result["statusCode"], parsed


GREEN, RED, RESET = "\033[92m", "\033[91m", "\033[0m"
if os.name == "nt":
    GREEN = RED = RESET = ""


def step(title, status, payload):
    ok = status < 400 and payload.get("responseCode") == "00"
    tag = f"{GREEN}OK {RESET}" if ok else f"{RED}FAIL{RESET}"
    print(f"[{tag}] {title}  (HTTP {status}, responseCode={payload.get('responseCode')})")
    if not ok:
        print("       " + json.dumps(payload, indent=2, ensure_ascii=False))
    return ok, payload


def main():
    print("=" * 60)
    print("Paratika mock E2E smoke test")
    print("=" * 60)

    session = load("session_token")
    add_card = load("add_card")
    query_customer = load("query_customer")
    query_card = load("query_card")
    delete_card = load("delete_card")
    installments = load("query_installment")
    bin_h = load("query_bin")
    auth3d = load("auth_3d")
    sale = load("sale")
    query_tx = load("query_transaction")
    refund = load("refund")
    void = load("void")
    psystems = load("query_payment_systems")

    passed = 0
    total = 0
    customer = "demo-customer-001"

    # 1. Session
    total += 1
    ok, resp = step("POST /session", *call(session, {
        "amount": "299.90", "currency": "TRY", "customerId": customer
    }))
    passed += ok
    session_token = resp.get("sessionToken")
    merchant_payment_id = resp.get("merchantPaymentId")
    assert session_token, "No sessionToken"

    # 2. List initial cards (will seed 2)
    total += 1
    ok, resp = step("GET  /cards (seed)", *call(query_customer, query={"customerId": customer}))
    passed += ok
    cards = resp.get("cardList") or []
    assert len(cards) >= 2

    # 3. Add a new card
    total += 1
    ok, resp = step("POST /cards (add)", *call(add_card, {
        "customerId": customer,
        "cardPan": "4546711234567894",
        "expiryMonth": "12",
        "expiryYear": "28",
        "nameOnCard": "TEST KULLANICI",
        "cardSaveName": "Smoke Test Kartı",
    }))
    passed += ok
    new_card = resp.get("card") or {}
    new_token = new_card.get("cardToken")

    # 4. Query single card
    total += 1
    ok, resp = step("GET  /cards/{token}", *call(query_card, path_params={"cardToken": new_token}))
    passed += ok

    # 5. Installments
    total += 1
    ok, resp = step("POST /installments", *call(installments, {
        "amount": "299.90", "binNumber": "454671"
    }))
    passed += ok

    # 6. BIN lookup
    total += 1
    ok, resp = step("GET  /bin/{bin}", *call(bin_h, path_params={"bin": "540667"}))
    passed += ok

    # 7. Payment systems
    total += 1
    ok, resp = step("GET  /payment-systems", *call(psystems))
    passed += ok

    # 8. 3D auth (returns mock HTML)
    total += 1
    ok, resp = step("POST /payments/auth3d", *call(auth3d, {
        "sessionToken": session_token,
        "cardToken": new_token or cards[0]["cardToken"],
        "amount": "299.90",
        "installmentCount": 1,
    }))
    passed += ok
    pg_tran_id = resp.get("pgTranId")
    has_html = bool(resp.get("htmlContent"))
    print(f"       3DS HTML present: {has_html}, pgTranId={pg_tran_id}")

    # 9. Sale finalize
    total += 1
    ok, resp = step("POST /payments/sale", *call(sale, {
        "pgTranId": pg_tran_id,
        "sessionToken": session_token,
        "merchantPaymentId": merchant_payment_id,
    }))
    passed += ok
    auth_code = resp.get("authCode")
    print(f"       authCode={auth_code}")

    # 10. Query transaction
    total += 1
    ok, resp = step("GET  /transactions/{id}", *call(query_tx, path_params={"pgTranId": pg_tran_id}))
    passed += ok

    # 11. Refund
    total += 1
    ok, resp = step("POST /transactions/refund", *call(refund, {
        "pgTranId": pg_tran_id, "amount": "299.90"
    }))
    passed += ok

    # 12. Void (will mark same tx voided after refund — still returns success in mock)
    total += 1
    ok, resp = step("POST /transactions/void", *call(void, {"pgTranId": pg_tran_id}))
    passed += ok

    # 13. Delete the card we added
    total += 1
    ok, resp = step("DELETE /cards/{token}", *call(
        delete_card,
        path_params={"cardToken": new_token},
        query={"customerId": customer}
    ))
    passed += ok

    # 14. Final list — new card should be gone
    total += 1
    ok, resp = step("GET  /cards (after delete)", *call(query_customer, query={"customerId": customer}))
    passed += ok
    final_tokens = {c["cardToken"] for c in (resp.get("cardList") or [])}
    print(f"       remaining card tokens: {final_tokens}")
    if new_token in final_tokens:
        print(f"       {RED}WARN: deleted card still present{RESET}")
        passed -= 1

    print("=" * 60)
    print(f"Result: {passed}/{total} passed")
    print("=" * 60)
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
