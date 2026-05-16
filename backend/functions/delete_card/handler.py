from paratika_client import call
from http_response import ok, error, path_param, query_param


def lambda_handler(event, context):
    card_token = path_param(event, "cardToken")
    customer_id = query_param(event, "customerId", "demo-customer-001")
    if not card_token:
        return error("cardToken path parameter is required")
    return ok(call("DELETECARD", {"cardToken": card_token, "customerId": customer_id}))
