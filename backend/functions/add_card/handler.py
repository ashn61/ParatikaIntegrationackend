from paratika_client import call
from http_response import ok, error, parse_body
from validators import ValidationError, require, luhn_check, expiry_format


def lambda_handler(event, context):
    body = parse_body(event)
    try:
        require(body, "customerId", "cardPan", "expiryMonth", "expiryYear", "nameOnCard")
        if not luhn_check(body["cardPan"]):
            raise ValidationError("Invalid card number")
        expiry_format(body["expiryMonth"], body["expiryYear"])
    except ValidationError as e:
        return error(str(e))

    params = {
        "customerId": body["customerId"],
        "cardPan": "".join(c for c in str(body["cardPan"]) if c.isdigit()),
        "expiryMonth": str(body["expiryMonth"]).zfill(2),
        "expiryYear": str(body["expiryYear"]),
        "nameOnCard": body["nameOnCard"],
        "cardSaveName": body.get("cardSaveName") or "Kartım",
    }
    return ok(call("ADDCARD", params))
