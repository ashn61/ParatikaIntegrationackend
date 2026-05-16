from paratika_client import call
from http_response import ok, error, parse_body
from validators import ValidationError, require, positive_amount


def lambda_handler(event, context):
    body = parse_body(event)
    try:
        require(body, "sessionToken", "cardToken", "amount")
        positive_amount(body["amount"])
    except ValidationError as e:
        return error(str(e))

    params = {
        "sessionToken": body["sessionToken"],
        "cardToken": body["cardToken"],
        "amount": str(body["amount"]),
        "currency": body.get("currency", "TRY"),
        "installmentCount": int(body.get("installmentCount", 1)),
        "merchantPaymentId": body.get("merchantPaymentId"),
        "cvv": body.get("cvv"),
    }
    return ok(call("AUTH3D", params))
