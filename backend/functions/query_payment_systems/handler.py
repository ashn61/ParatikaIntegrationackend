from paratika_client import call
from http_response import ok


def lambda_handler(event, context):
    return ok(call("QUERYPAYMENTSYSTEMS", {}))
