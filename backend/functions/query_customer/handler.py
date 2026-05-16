from paratika_client import call
from http_response import ok, error, query_param


def lambda_handler(event, context):
    customer_id = query_param(event, "customerId")
    if not customer_id:
        return error("customerId query parameter is required")
    return ok(call("QUERYCUSTOMER", {"customerId": customer_id}))
