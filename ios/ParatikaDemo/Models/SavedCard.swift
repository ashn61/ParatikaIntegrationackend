import Foundation

struct SavedCard: Identifiable, Hashable, Codable {
    let cardToken: String
    let cardSaveName: String
    let maskedPan: String
    let nameOnCard: String
    let expiryMonth: String
    let expiryYear: String
    let cardBrand: String
    let cardBankName: String?

    var id: String { cardToken }

    var binNumber: String {
        String(maskedPan.filter(\.isNumber).prefix(6))
    }

    var lastFour: String {
        String(maskedPan.filter(\.isNumber).suffix(4))
    }
}

struct CardListResponse: Codable {
    let responseCode: String
    let customerId: String?
    let cardList: [SavedCard]?
}

struct AddCardResponse: Codable {
    let responseCode: String
    let cardToken: String?
    let card: SavedCard?
    let errorMsg: String?
}

struct DeleteCardResponse: Codable {
    let responseCode: String
    let cardToken: String?
    let errorMsg: String?
}
