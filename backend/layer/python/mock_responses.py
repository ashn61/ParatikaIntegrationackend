"""Mock response generator — mirrors Paratika test-env response shapes."""
import json
import os
import tempfile
import uuid
from datetime import datetime, timedelta

from validators import mask_pan, detect_brand

_STORE_PATH = os.path.join(tempfile.gettempdir(), "paratika_mock_state.json")


def _load():
    if not os.path.exists(_STORE_PATH):
        return {"cards": {}, "sessions": {}, "transactions": {}}
    try:
        with open(_STORE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"cards": {}, "sessions": {}, "transactions": {}}


def _save(state):
    try:
        with open(_STORE_PATH, "w", encoding="utf-8") as f:
            json.dump(state, f)
    except Exception:
        pass


def _seed_cards_if_empty(state, customer_id):
    if customer_id in state["cards"]:
        return
    state["cards"][customer_id] = [
        {
            "cardToken": "MOCK-CARD-SEED-1",
            "cardSaveName": "Kişisel Kart",
            "maskedPan": "454671******1234",
            "nameOnCard": "TEST KULLANICI",
            "expiryMonth": "12",
            "expiryYear": "28",
            "cardBrand": "VISA",
            "cardBankName": "Yapı Kredi",
        },
        {
            "cardToken": "MOCK-CARD-SEED-2",
            "cardSaveName": "İş Kartı",
            "maskedPan": "540667******5678",
            "nameOnCard": "TEST KULLANICI",
            "expiryMonth": "06",
            "expiryYear": "27",
            "cardBrand": "MASTERCARD",
            "cardBankName": "Akbank",
        },
    ]


def _success(extra=None):
    body = {"responseCode": "00", "responseMsg": "Approved"}
    if extra:
        body.update(extra)
    return body


# ---------- session ----------

def session_token(params):
    state = _load()
    token = f"MOCK-SESS-{uuid.uuid4().hex[:24]}"
    state["sessions"][token] = {
        "merchantPaymentId": params.get("merchantPaymentId") or f"ORDER-{uuid.uuid4().hex[:8]}",
        "amount": str(params.get("amount", "0")),
        "currency": params.get("currency", "TRY"),
        "customerId": params.get("customerId"),
        "customerEmail": params.get("customerEmail"),
        "expiresAt": (datetime.utcnow() + timedelta(days=7)).isoformat() + "Z",
    }
    _save(state)
    return _success({"sessionToken": token, "merchantPaymentId": state["sessions"][token]["merchantPaymentId"]})


def query_session(params):
    state = _load()
    sess = state["sessions"].get(params.get("sessionToken"))
    if not sess:
        return {"responseCode": "98", "errorCode": "ERR10010", "errorMsg": "Session not found"}
    return _success({"session": sess})


# ---------- card vault ----------

def add_card(params):
    state = _load()
    customer = params.get("customerId") or "demo-customer-001"
    _seed_cards_if_empty(state, customer)
    pan = str(params.get("cardPan", ""))
    card = {
        "cardToken": f"MOCK-CARD-{uuid.uuid4().hex[:16]}",
        "cardSaveName": params.get("cardSaveName") or "Kartım",
        "maskedPan": mask_pan(pan),
        "nameOnCard": params.get("nameOnCard", ""),
        "expiryMonth": str(params.get("expiryMonth", "")).zfill(2),
        "expiryYear": str(params.get("expiryYear", "")).zfill(2)[-2:],
        "cardBrand": detect_brand(pan),
        "cardBankName": "Test Bank",
    }
    state["cards"].setdefault(customer, []).append(card)
    _save(state)
    return _success({"cardToken": card["cardToken"], "card": card})


def delete_card(params):
    state = _load()
    customer = params.get("customerId") or "demo-customer-001"
    token = params.get("cardToken")
    cards = state["cards"].get(customer, [])
    remaining = [c for c in cards if c["cardToken"] != token]
    if len(remaining) == len(cards):
        return {"responseCode": "98", "errorCode": "ERR10027", "errorMsg": "Card token not found"}
    state["cards"][customer] = remaining
    _save(state)
    return _success({"cardToken": token})


def query_customer(params):
    state = _load()
    customer = params.get("customerId") or "demo-customer-001"
    _seed_cards_if_empty(state, customer)
    _save(state)
    return _success({"customerId": customer, "cardList": state["cards"][customer]})


def query_card(params):
    state = _load()
    token = params.get("cardToken")
    for cards in state["cards"].values():
        for c in cards:
            if c["cardToken"] == token:
                return _success({"card": c})
    return {"responseCode": "98", "errorCode": "ERR10027", "errorMsg": "Card token not found"}


# ---------- 3D / sale ----------

def _build_3d_html(session_token, callback_scheme="paratikademo"):
    pg_tran_id = f"PG-{uuid.uuid4().hex[:14].upper()}"
    success_url = f"{callback_scheme}://3d-result?status=success&pgTranId={pg_tran_id}&sessionToken={session_token}"
    fail_url = f"{callback_scheme}://3d-result?status=failed&errorMsg=Authentication%20declined&sessionToken={session_token}"
    return pg_tran_id, f"""<!doctype html>
<html lang=\"tr\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">
<title>Paratika 3D Secure (Mock)</title>
<style>
  body {{ font-family: -apple-system, system-ui, sans-serif; padding: 24px; background: #f5f6fa; color: #222; }}
  .card {{ background: white; border-radius: 12px; padding: 24px; box-shadow: 0 4px 20px rgba(0,0,0,0.08); max-width: 420px; margin: 40px auto; }}
  h2 {{ margin-top: 0; }}
  .muted {{ color: #666; font-size: 14px; }}
  input {{ width: 100%; padding: 12px; font-size: 18px; letter-spacing: 4px; text-align: center; border: 1px solid #ddd; border-radius: 8px; margin: 12px 0; box-sizing: border-box; }}
  button {{ width: 100%; padding: 14px; font-size: 16px; border-radius: 8px; border: none; margin-top: 8px; cursor: pointer; }}
  .primary {{ background: #2d6cdf; color: white; }}
  .danger {{ background: #eee; color: #c0392b; }}
</style></head>
<body><div class=\"card\">
  <h2>3D Secure Doğrulama</h2>
  <p class=\"muted\">Mock ortamda SMS kodunuz: <b>123456</b></p>
  <input id=\"otp\" maxlength=\"6\" placeholder=\"000000\" inputmode=\"numeric\">
  <button class=\"primary\" onclick=\"location.href='{success_url}&otp='+document.getElementById('otp').value\">Onayla</button>
  <button class=\"danger\" onclick=\"location.href='{fail_url}'\">İptal / Reddet</button>
  <p class=\"muted\" style=\"margin-top:16px;font-size:12px\">PG TranID: {pg_tran_id}</p>
</div></body></html>"""


def auth_3d(params):
    """Mock 3D auth — returns HTML to render inside WKWebView."""
    state = _load()
    sess_token = params.get("sessionToken") or "MOCK-SESS-UNKNOWN"
    pg_tran_id, html = _build_3d_html(sess_token)
    state["transactions"][pg_tran_id] = {
        "pgTranId": pg_tran_id,
        "sessionToken": sess_token,
        "cardToken": params.get("cardToken"),
        "installmentCount": params.get("installmentCount", 1),
        "status": "PENDING_3D",
        "amount": str(params.get("amount", "0")),
        "createdAt": datetime.utcnow().isoformat() + "Z",
    }
    _save(state)
    return _success({
        "pgTranId": pg_tran_id,
        "htmlContent": html,
        "threeDSecureUrl": f"data:text/html;charset=utf-8,{html}",
    })


def sale(params):
    """Finalize sale after 3D step."""
    state = _load()
    pg_tran_id = params.get("pgTranId") or f"PG-{uuid.uuid4().hex[:14].upper()}"
    tx = state["transactions"].get(pg_tran_id, {})
    tx.update({
        "pgTranId": pg_tran_id,
        "status": "APPROVED",
        "approvedAt": datetime.utcnow().isoformat() + "Z",
        "authCode": uuid.uuid4().hex[:6].upper(),
        "merchantPaymentId": params.get("merchantPaymentId") or tx.get("merchantPaymentId") or f"ORDER-{uuid.uuid4().hex[:8]}",
    })
    state["transactions"][pg_tran_id] = tx
    _save(state)
    return _success({
        "pgTranId": pg_tran_id,
        "authCode": tx["authCode"],
        "merchantPaymentId": tx["merchantPaymentId"],
        "amount": tx.get("amount", "0"),
    })


# ---------- query / installments / bin ----------

def query_installment(params):
    bin6 = (params.get("binNumber") or str(params.get("cardPan", ""))[:6])
    brand = "VISA" if bin6.startswith("4") else "MASTERCARD"
    options = [
        {"installmentCount": 1, "totalAmount": params.get("amount"), "perInstallmentAmount": params.get("amount")},
        {"installmentCount": 2, "totalAmount": None, "perInstallmentAmount": None},
        {"installmentCount": 3, "totalAmount": None, "perInstallmentAmount": None},
        {"installmentCount": 6, "totalAmount": None, "perInstallmentAmount": None},
        {"installmentCount": 9, "totalAmount": None, "perInstallmentAmount": None},
        {"installmentCount": 12, "totalAmount": None, "perInstallmentAmount": None},
    ]
    return _success({
        "binNumber": bin6,
        "cardBrand": brand,
        "bankName": "Akbank" if brand == "MASTERCARD" else "Yapı Kredi",
        "installmentList": options,
    })


def query_bin(params):
    bin6 = (params.get("binNumber") or "")[:6]
    return _success({
        "binNumber": bin6,
        "cardBrand": detect_brand(bin6 + "0000000000"),
        "bankName": "Akbank" if bin6.startswith("5") else "Yapı Kredi",
        "cardType": "CREDIT",
        "businessCard": False,
    })


def query_transaction(params):
    state = _load()
    tx = state["transactions"].get(params.get("pgTranId")) or {}
    if not tx:
        return {"responseCode": "98", "errorCode": "ERR10010", "errorMsg": "Transaction not found"}
    return _success({"transaction": tx})


def query_payment_systems(_params):
    return _success({
        "paymentSystems": [
            {"name": "AKBANK", "vposType": "AKBANK", "active": True, "supports3D": True},
            {"name": "YAPIKREDI", "vposType": "YAPIKREDI", "active": True, "supports3D": True},
            {"name": "GARANTI", "vposType": "GARANTI", "active": True, "supports3D": True},
            {"name": "ISBANK", "vposType": "ISBANK", "active": True, "supports3D": True},
        ]
    })


# ---------- post-payment ops ----------

def refund(params):
    state = _load()
    pg_tran_id = params.get("pgTranId")
    tx = state["transactions"].get(pg_tran_id)
    if not tx:
        return {"responseCode": "98", "errorCode": "ERR10010", "errorMsg": "Transaction not found"}
    tx["status"] = "REFUNDED"
    tx["refundedAt"] = datetime.utcnow().isoformat() + "Z"
    state["transactions"][pg_tran_id] = tx
    _save(state)
    return _success({"pgTranId": pg_tran_id, "refundAmount": params.get("amount", tx.get("amount"))})


def void(params):
    state = _load()
    pg_tran_id = params.get("pgTranId")
    tx = state["transactions"].get(pg_tran_id)
    if not tx:
        return {"responseCode": "98", "errorCode": "ERR10010", "errorMsg": "Transaction not found"}
    tx["status"] = "VOIDED"
    tx["voidedAt"] = datetime.utcnow().isoformat() + "Z"
    state["transactions"][pg_tran_id] = tx
    _save(state)
    return _success({"pgTranId": pg_tran_id})


# ---------- dispatch ----------

_DISPATCH = {
    "SESSIONTOKEN": session_token,
    "QUERYSESSION": query_session,
    "ADDCARD": add_card,
    "DELETECARD": delete_card,
    "QUERYCUSTOMER": query_customer,
    "QUERYCARD": query_card,
    "AUTH3D": auth_3d,
    "SALE": sale,
    "QUERYINSTALLMENT": query_installment,
    "QUERYBIN": query_bin,
    "QUERYTRANSACTION": query_transaction,
    "QUERYPAYMENTSYSTEMS": query_payment_systems,
    "REFUND": refund,
    "VOID": void,
}


def for_action(action, params):
    handler = _DISPATCH.get(action)
    if not handler:
        return {"responseCode": "98", "errorCode": "ERR10001", "errorMsg": f"Unknown action {action}"}
    return handler(params or {})
