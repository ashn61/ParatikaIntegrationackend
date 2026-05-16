from paratika_client import call
from http_response import ok, error, parse_body
from validators import ValidationError, require, positive_amount


def lambda_handler(event, context):
    body = parse_body(event)
    try:
        require(body, "amount", "customerId")
        positive_amount(body["amount"])
    except ValidationError as e:
        return error(str(e))

    params = {
        "amount": str(body["amount"]),
        "currency": body.get("currency", "TRY"),
        "merchantPaymentId": body.get("merchantPaymentId"),
        "customerId": body["customerId"],
        "customerEmail": body.get("customerEmail"),
        "customerName": body.get("customerName"),
        "customerPhone": body.get("customerPhone"),
        "returnUrl": body.get("returnUrl"),
    }
    return ok(call("SESSIONTOKEN", params))
