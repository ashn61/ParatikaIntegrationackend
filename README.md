# Paratika Integration — AWS Lambda (Python) + SwiftUI

Paratika ödeme sağlayıcısı için **Direct Post 3D** modelinde uçtan uca entegrasyon. Backend her Paratika action'ı için ayrı bir AWS Lambda fonksiyonu olarak yapılandırılmıştır. iOS uygulaması; ürün listesi, sepet, kart kasası, 3D Secure WebView ve sonuç ekranlarını içerir.

## Yapı

```
ParatikaIntegration/
├── backend/             # AWS SAM + 14 Lambda + shared layer
│   ├── layer/python/    # paratika_client, mock_responses, validators, ...
│   ├── functions/       # her endpoint için ayrı handler.py
│   ├── template.yaml
│   └── README.md
└── ios/
    └── ParatikaDemo/    # SwiftUI uygulama kaynakları
        ├── Models/
        ├── Networking/
        ├── ViewModels/
        ├── Views/
        ├── ParatikaDemoApp.swift
        └── Info.plist
```

## Akış (Direct Post 3D)

```
[iOS] Ürün seç → Sepet → Checkout
   │
   ├── POST /session                ← SESSIONTOKEN
   ├── GET  /cards?customerId=...   ← QUERYCUSTOMER
   ├── POST /cards                  ← ADDCARD (kart kasası)
   ├── POST /installments           ← QUERYINSTALLMENT
   │
   └── POST /payments/auth3d        ← AUTH3D
           ↓ htmlContent
       WKWebView (3D Secure ekranı)
           ↓ paratikademo://3d-result?status=...
       POST /payments/sale          ← SALE finalize
           ↓
       PaymentResultView
```

## Backend Kurulum (Lokal)

Gereksinimler: AWS SAM CLI, Python 3.11.

```bash
cd backend
sam build
sam local start-api
# http://127.0.0.1:3000
```

Default'ta `MOCK_MODE=true` — Paratika test sunucusuna istek atılmaz, gerçekçi sahte cevaplar üretilir. Detaylı endpoint listesi ve curl örnekleri için `backend/README.md`.

### Gerçek Paratika test ortamına geçiş

```bash
MOCK_MODE=false \
PARATIKA_MERCHANT="<merchant>" \
PARATIKA_MERCHANT_USER="<user>" \
PARATIKA_MERCHANT_PASSWORD="<password>" \
sam local start-api
```

### AWS'e deploy

```bash
sam deploy --guided
```

## iOS Kurulum

iOS kaynakları bağımsız `.swift` dosyaları olarak verilmiştir. Xcode projesi oluşturma:

1. Xcode → **File → New → Project → iOS App**
2. Product Name: `ParatikaDemo`, Interface: SwiftUI, Language: Swift, Minimum iOS: 17.0
3. Oluşan proje klasöründeki default `ContentView.swift` ve `ParatikaDemoApp.swift` dosyalarını silin
4. Bu repo'daki `ios/ParatikaDemo/` klasörünün **içeriğini** (Models, Networking, ViewModels, Views, `ParatikaDemoApp.swift`, `Info.plist`) Xcode'a sürükleyip "Copy items if needed" + "Create groups" seçili olarak ekleyin
5. **Info.plist** dosyasını projeye eklerken Xcode'un kendi varsayılan Info plist ayarlarıyla çakışmaması için:
   - Target → Build Settings → "Generate Info.plist File" → **No**
   - "Info.plist File" → `ParatikaDemo/Info.plist`
6. `ios/ParatikaDemo/Networking/APIConfig.swift` içindeki `baseURL`'ü API Gateway adresinize göre güncelleyin (lokal SAM için `http://127.0.0.1:3000`).
7. Simulator'de çalıştırın (iPhone 15 vb.).

### Custom URL Scheme

`paratikademo://3d-result` 3D Secure WebView'inden dönüşü yakalar. `Info.plist`'te tanımlıdır.

## Uçtan Uca Test

1. `cd backend && sam local start-api` çalıştırın
2. Xcode'da simülatörü açın
3. **Mağaza** sekmesinde 1-2 ürün ekleyin → sepet ikonuna basın
4. **Sepet** ekranında "Ödemeye Geç"
5. **Checkout** açılır; iki seed kart otomatik gelir (mock vault). İsterseniz "Yeni" ile kart ekleyin
6. Taksit seçin → "Öde"
7. 3D Secure WebView'de "Onayla" → başarılı sonuç ekranı
   - "İptal / Reddet" denerseniz başarısız sonuç görürsünüz
8. **Kartlarım** sekmesinde kart silme: swipe ile kart silinir, listede güncellenir

## Cognito Eklendiğinde

`APIConfig.demoCustomerId` yerine Cognito kullanıcısının `sub` claim'i kullanılır. API Gateway'in önüne Cognito Authorizer eklenir; `template.yaml`'da `Auth: Authorizers: CognitoAuthorizer` bloğu açılır. iOS tarafında her istek Authorization header ile imzalanır.

## MVP'ye Dahil Servisler

SESSIONTOKEN · ADDCARD · DELETECARD · QUERYCUSTOMER · QUERYCARD · AUTH3D · SALE · 3D Callback · QUERYINSTALLMENT · QUERYBIN · QUERYTRANSACTION · REFUND · VOID · QUERYPAYMENTSYSTEMS (14 endpoint, her biri ayrı Lambda).
