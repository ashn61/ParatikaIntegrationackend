import Foundation

struct TransactionResult: Hashable {
    let success: Bool
    let pgTranId: String?
    let authCode: String?
    let amount: String?
    let message: String

    static func failure(_ message: String) -> TransactionResult {
        .init(success: false, pgTranId: nil, authCode: nil, amount: nil, message: message)
    }
}

enum ThreeDSecureOutcome {
    case success(pgTranId: String, sessionToken: String?)
    case failed(message: String)
    case cancelled
}
