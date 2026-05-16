# Paratika Integration — Backend

AWS Lambda fonksiyonları (her Paratika action için ayrı fonksiyon) + ortak Lambda Layer.

## Yapı

```
backend/
├── layer/python/        # shared layer — paratika_client, mock_responses, validators, ...
├── functions/<name>/    # her endpoint için ayrı handler.py
├── template.yaml        # AWS SAM
└── requirements.txt
```

## Lokal Çalıştırma

```bash
cd backend
sam build
sam local start-api
```

API `http://127.0.0.1:3000` üzerinde dinler. Mock cevaplar default açıktır (`MOCK_MODE=true`).

### Hızlı testler

```bash
# Session oluştur
curl -X POST http://localhost:3000/session \
  -H "Content-Type: application/json" \
  -d '{"amount":"250.00","currency":"TRY","customerId":"demo-customer-001"}'

# Kayıtlı kartları listele
curl "http://localhost:3000/cards?customerId=demo-customer-001"

# Yeni kart ekle
curl -X POST http://localhost:3000/cards \
  -H "Content-Type: application/json" \
  -d '{"customerId":"demo-customer-001","cardPan":"4546711234567894","expiryMonth":"12","expiryYear":"28","nameOnCard":"TEST KULLANICI","cardSaveName":"Kişisel"}'

# Taksit sorgula
curl -X POST http://localhost:3000/installments \
  -H "Content-Type: application/json" \
  -d '{"amount":"250.00","binNumber":"454671"}'

# 3D Secure başlat (HTML döner — WKWebView'da gösterilecek)
curl -X POST http://localhost:3000/payments/auth3d \
  -H "Content-Type: application/json" \
  -d '{"sessionToken":"MOCK-SESS-xxx","cardToken":"MOCK-CARD-SEED-1","amount":"250.00","installmentCount":1}'
```

## Deploy

```bash
sam deploy --guided
```

İlk deploy'da bölge ve stack adı sorulacak. Parametre olarak `MockMode`, `ParatikaMerchant`, `ParatikaMerchantUser`, `ParatikaMerchantPassword` istenir.

## Mock'tan Gerçeğe Geçiş

`MOCK_MODE=false` yapın ve `PARATIKA_MERCHANT*` değişkenlerini gerçek değerlerle doldurun. Kod yapısı aynı kalır.

## Endpoint Listesi

| Method | Path                          | Lambda                | Paratika Action      |
|--------|-------------------------------|-----------------------|----------------------|
| POST   | /session                      | session_token         | SESSIONTOKEN         |
| POST   | /cards                        | add_card              | ADDCARD              |
| GET    | /cards?customerId=...         | query_customer        | QUERYCUSTOMER        |
| GET    | /cards/{cardToken}            | query_card            | QUERYCARD            |
| DELETE | /cards/{cardToken}            | delete_card           | DELETECARD           |
| POST   | /payments/auth3d              | auth_3d               | AUTH3D               |
| POST   | /payments/sale                | sale                  | SALE                 |
| POST   | /payments/3dcallback          | sale_3d_callback      | (3DS return)         |
| POST   | /installments                 | query_installment     | QUERYINSTALLMENT     |
| GET    | /bin/{bin}                    | query_bin             | QUERYBIN             |
| GET    | /transactions/{pgTranId}      | query_transaction     | QUERYTRANSACTION     |
| POST   | /transactions/refund          | refund                | REFUND               |
| POST   | /transactions/void            | void                  | VOID                 |
| GET    | /payment-systems              | query_payment_systems | QUERYPAYMENTSYSTEMS  |
