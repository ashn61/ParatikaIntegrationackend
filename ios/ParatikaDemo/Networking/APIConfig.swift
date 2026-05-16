import Foundation

enum APIConfig {
    /// Lambda API Gateway base URL.
    /// Lokal SAM için: http://127.0.0.1:3000
    /// Deploy sonrası SAM çıktısındaki ApiUrl'ü buraya yazın.
    static let baseURL: URL = URL(string: "http://127.0.0.1:3000")!

    /// Mock kullanıcı kimliği (Cognito entegre edilene kadar sabit).
    static let demoCustomerId = "demo-customer-001"

    /// 3D Secure callback URL şeması — Info.plist ile uyumlu olmalı.
    static let callbackScheme = "paratikademo"
    static let callbackHost = "3d-result"
}
