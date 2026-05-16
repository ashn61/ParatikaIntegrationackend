import Foundation

struct SessionTokenResponse: Codable {
    let responseCode: String
    let sessionToken: String?
    let merchantPaymentId: String?
    let errorMsg: String?
}

struct Auth3DResponse: Codable {
    let responseCode: String
    let pgTranId: String?
    let htmlContent: String?
    let threeDSecureUrl: String?
    let errorMsg: String?
}

struct SaleResponse: Codable {
    let responseCode: String
    let pgTranId: String?
    let authCode: String?
    let merchantPaymentId: String?
    let amount: String?
    let errorMsg: String?
}
