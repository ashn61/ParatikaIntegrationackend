"""Paratika API client.

In MOCK_MODE returns deterministic mock responses without any network call.
With MOCK_MODE=false performs form-encoded POST to the Paratika test endpoint.
"""
import logging

import config
import mock_responses

log = logging.getLogger(__name__)
log.setLevel(logging.INFO)


def call(action, params):
    payload = {
        "ACTION": action,
        "MERCHANT": config.MERCHANT,
        "MERCHANTUSER": config.MERCHANT_USER,
        "MERCHANTPASSWORD": config.MERCHANT_PASSWORD,
        **{k: v for k, v in (params or {}).items() if v is not None},
    }
    log.info("paratika.call action=%s mock=%s", action, config.MOCK_MODE)

    if config.MOCK_MODE:
        return mock_responses.for_action(action, params or {})

    import requests  # imported lazily; only present when MOCK_MODE=false

    response = requests.post(config.PARATIKA_BASE_URL, data=payload, timeout=30)
    response.raise_for_status()
    try:
        return response.json()
    except ValueError:
        return {"responseCode": "98", "errorCode": "ERR_PARSE", "errorMsg": "Non-JSON response", "raw": response.text}
