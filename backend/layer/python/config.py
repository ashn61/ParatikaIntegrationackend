import os

MOCK_MODE = os.environ.get("MOCK_MODE", "true").lower() == "true"

PARATIKA_BASE_URL = os.environ.get(
    "PARATIKA_BASE_URL",
    "https://test.paratika.com.tr/paratika/api/v2",
)

MERCHANT = os.environ.get("PARATIKA_MERCHANT", "TEST_MERCHANT")
MERCHANT_USER = os.environ.get("PARATIKA_MERCHANT_USER", "TEST_USER")
MERCHANT_PASSWORD = os.environ.get("PARATIKA_MERCHANT_PASSWORD", "TEST_PASSWORD")

DEFAULT_CURRENCY = "TRY"
DEFAULT_CUSTOMER_ID = "demo-customer-001"

CORS_ALLOW_ORIGIN = os.environ.get("CORS_ALLOW_ORIGIN", "*")
