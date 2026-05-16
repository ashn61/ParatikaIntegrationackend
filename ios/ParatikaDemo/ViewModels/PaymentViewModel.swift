import Foundation

@MainActor
final class PaymentViewModel: ObservableObject {
    @Published var threeDSHtml: String?
    @Published var pgTranId: String?
    @Published var sessionToken: String?
    @Published var merchantPaymentId: String?
    @Published var isProcessing = false
    @Published var errorMessage: String?
    @Published var result: TransactionResult?

    func startPayment(
        sessionToken: String,
        cardToken: String,
        amount: Decimal,
        installmentCount: Int,
        merchantPaymentId: String?
    ) async {
        isProcessing = true; errorMessage = nil
        defer { isProcessing = false }
        self.sessionToken = sessionToken
        self.merchantPaymentId = merchantPaymentId
        do {
            let resp = try await ParatikaAPI.auth3D(
                sessionToken: sessionToken,
                cardToken: cardToken,
                amount: amount,
                installmentCount: installmentCount,
                merchantPaymentId: merchantPaymentId
            )
            self.pgTranId = resp.pgTranId
            self.threeDSHtml = resp.htmlContent
        } catch {
            self.result = .failure((error as? LocalizedError)?.errorDescription ?? error.localizedDescription)
        }
    }

    func handle3DSOutcome(_ outcome: ThreeDSecureOutcome) async {
        threeDSHtml = nil
        switch outcome {
        case .cancelled:
            result = .failure("3D Secure iptal edildi")
        case .failed(let msg):
            result = .failure(msg)
        case .success(let pgTranId, let session):
            await finalizeSale(pgTranId: pgTranId, sessionToken: session ?? sessionToken)
        }
    }

    private func finalizeSale(pgTranId: String, sessionToken: String?) async {
        isProcessing = true; defer { isProcessing = false }
        do {
            let resp = try await ParatikaAPI.sale(
                pgTranId: pgTranId,
                sessionToken: sessionToken,
                merchantPaymentId: merchantPaymentId
            )
            result = TransactionResult(
                success: true,
                pgTranId: resp.pgTranId,
                authCode: resp.authCode,
                amount: resp.amount,
                message: "Ödeme başarılı"
            )
        } catch {
            result = .failure((error as? LocalizedError)?.errorDescription ?? error.localizedDescription)
        }
    }
}
