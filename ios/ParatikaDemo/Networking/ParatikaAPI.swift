import Foundation

/// İstek/yanıt türleri — her Lambda endpoint'i için tek tek.
enum ParatikaAPI {

    // MARK: - Session

    struct CreateSessionRequest: Encodable {
        let amount: String
        let currency: String
        let customerId: String
        let merchantPaymentId: String?
    }

    static func createSession(amount: Decimal, customerId: String = APIConfig.demoCustomerId, merchantPaymentId: String? = nil) async throws -> SessionTokenResponse {
        let body = CreateSessionRequest(
            amount: NSDecimalNumber(decimal: amount).stringValue,
            currency: "TRY",
            customerId: customerId,
            merchantPaymentId: merchantPaymentId
        )
        let resp: SessionTokenResponse = try await APIClient.shared.request("session", method: "POST", body: body)
        try ensureSuccess(resp.responseCode, message: resp.errorMsg)
        return resp
    }

    // MARK: - Cards

    struct AddCardRequest: Encodable {
        let customerId: String
        let cardPan: String
        let expiryMonth: String
        let expiryYear: String
        let nameOnCard: String
        let cardSaveName: String
    }

    static func addCard(_ req: AddCardRequest) async throws -> AddCardResponse {
        let resp: AddCardResponse = try await APIClient.shared.request("cards", method: "POST", body: req)
        try ensureSuccess(resp.responseCode, message: resp.errorMsg)
        return resp
    }

    static func listCards(customerId: String = APIConfig.demoCustomerId) async throws -> [SavedCard] {
        let resp: CardListResponse = try await APIClient.shared.request("cards", method: "GET", query: ["customerId": customerId])
        try ensureSuccess(resp.responseCode)
        return resp.cardList ?? []
    }

    static func deleteCard(cardToken: String, customerId: String = APIConfig.demoCustomerId) async throws {
        let resp: DeleteCardResponse = try await APIClient.shared.request(
            "cards/\(cardToken)",
            method: "DELETE",
            query: ["customerId": customerId]
        )
        try ensureSuccess(resp.responseCode, message: resp.errorMsg)
    }

    // MARK: - Installments / BIN

    struct InstallmentRequest: Encodable {
        let amount: String
        let currency: String
        let binNumber: String?
        let cardToken: String?
    }

    static func queryInstallments(amount: Decimal, cardToken: String? = nil, binNumber: String? = nil) async throws -> InstallmentResponse {
        let body = InstallmentRequest(
            amount: NSDecimalNumber(decimal: amount).stringValue,
            currency: "TRY",
            binNumber: binNumber,
            cardToken: cardToken
        )
        let resp: InstallmentResponse = try await APIClient.shared.request("installments", method: "POST", body: body)
        try ensureSuccess(resp.responseCode, message: resp.errorMsg)
        return resp
    }

    // MARK: - 3DS / Sale

    struct Auth3DRequest: Encodable {
        let sessionToken: String
        let cardToken: String
        let amount: String
        let currency: String
        let installmentCount: Int
        let merchantPaymentId: String?
    }

    static func auth3D(sessionToken: String, cardToken: String, amount: Decimal, installmentCount: Int, merchantPaymentId: String?) async throws -> Auth3DResponse {
        let body = Auth3DRequest(
            sessionToken: sessionToken,
            cardToken: cardToken,
            amount: NSDecimalNumber(decimal: amount).stringValue,
            currency: "TRY",
            installmentCount: installmentCount,
            merchantPaymentId: merchantPaymentId
        )
        let resp: Auth3DResponse = try await APIClient.shared.request("payments/auth3d", method: "POST", body: body)
        try ensureSuccess(resp.responseCode, message: resp.errorMsg)
        return resp
    }

    struct SaleRequest: Encodable {
        let pgTranId: String
        let sessionToken: String?
        let merchantPaymentId: String?
    }

    static func sale(pgTranId: String, sessionToken: String?, merchantPaymentId: String?) async throws -> SaleResponse {
        let body = SaleRequest(pgTranId: pgTranId, sessionToken: sessionToken, merchantPaymentId: merchantPaymentId)
        let resp: SaleResponse = try await APIClient.shared.request("payments/sale", method: "POST", body: body)
        try ensureSuccess(resp.responseCode, message: resp.errorMsg)
        return resp
    }

    // MARK: - Helpers

    private static func ensureSuccess(_ code: String, message: String? = nil) throws {
        if code != "00" {
            throw APIError.paratika(message ?? "Paratika hata kodu: \(code)")
        }
    }
}
