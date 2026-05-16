from paratika_client import call
from http_response import ok, error, path_param


def lambda_handler(event, context):
    bin_number = path_param(event, "bin")
    if not bin_number or len(bin_number) < 6:
        return error("bin path parameter must be at least 6 digits")
    return ok(call("QUERYBIN", {"binNumber": bin_number[:6]}))
