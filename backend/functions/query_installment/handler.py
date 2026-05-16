from paratika_client import call
from http_response import ok, error, parse_body
from validators import ValidationError, require


def lambda_handler(event, context):
    body = parse_body(event)
    try:
        require(body, "amount")
    except ValidationError as e:
        return error(str(e))

    if not body.get("binNumber") and not body.get("cardToken") and not body.get("cardPan"):
        return error("Provide binNumber, cardToken or cardPan")

    params = {
        "amount": str(body["amount"]),
        "currency": body.get("currency", "TRY"),
        "binNumber": body.get("binNumber"),
        "cardToken": body.get("cardToken"),
        "cardPan": body.get("cardPan"),
    }
    return ok(call("QUERYINSTALLMENT", params))
