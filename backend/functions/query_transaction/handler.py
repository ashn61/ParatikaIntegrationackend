from paratika_client import call
from http_response import ok, error, path_param


def lambda_handler(event, context):
    pg_tran_id = path_param(event, "pgTranId")
    if not pg_tran_id:
        return error("pgTranId path parameter is required")
    return ok(call("QUERYTRANSACTION", {"pgTranId": pg_tran_id}))
