from paratika_client import call
from http_response import ok, error, parse_body
from validators import ValidationError, require


def lambda_handler(event, context):
    body = parse_body(event)
    try:
        require(body, "pgTranId")
    except ValidationError as e:
        return error(str(e))

    params = {
        "pgTranId": body["pgTranId"],
        "sessionToken": body.get("sessionToken"),
        "merchantPaymentId": body.get("merchantPaymentId"),
        "amount": body.get("amount"),
    }
    return ok(call("SALE", params))
