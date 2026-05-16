"""Receives Paratika 3D callback POST.

In mock mode the iOS app handles 3DS via custom URL scheme, so this endpoint
is primarily for real-mode usage. We still expose it for production parity.
"""
import urllib.parse

from paratika_client import call
from http_response import ok, parse_body


def lambda_handler(event, context):
    body = parse_body(event)
    if not body and event.get("body"):
        body = dict(urllib.parse.parse_qsl(event["body"]))

    pg_tran_id = body.get("pgTranId") or body.get("PGTRANID")
    if not pg_tran_id:
        return ok({"responseCode": "98", "errorMsg": "Missing pgTranId in callback"})

    return ok(call("SALE", {
        "pgTranId": pg_tran_id,
        "sessionToken": body.get("sessionToken") or body.get("SESSIONTOKEN"),
        "merchantPaymentId": body.get("merchantPaymentId") or body.get("MERCHANTPAYMENTID"),
    }))
