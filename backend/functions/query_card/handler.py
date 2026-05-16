from paratika_client import call
from http_response import ok, error, path_param


def lambda_handler(event, context):
    card_token = path_param(event, "cardToken")
    if not card_token:
        return error("cardToken path parameter is required")
    return ok(call("QUERYCARD", {"cardToken": card_token}))
