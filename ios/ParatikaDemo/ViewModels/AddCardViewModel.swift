import Foundation

@MainActor
final class AddCardViewModel: ObservableObject {
    @Published var cardSaveName = ""
    @Published var nameOnCard = ""
    @Published var pan = ""
    @Published var expiryMonth = ""
    @Published var expiryYear = ""
    @Published var cvv = ""
    @Published var isSubmitting = false
    @Published var errorMessage: String?

    var formattedPan: String {
        let digits = pan.filter(\.isNumber)
        return stride(from: 0, to: digits.count, by: 4)
            .map { i -> String in
                let start = digits.index(digits.startIndex, offsetBy: i)
                let end = digits.index(start, offsetBy: min(4, digits.count - i))
                return String(digits[start..<end])
            }
            .joined(separator: " ")
    }

    var isValid: Bool {
        let digits = pan.filter(\.isNumber)
        return digits.count >= 13 && digits.count <= 19
            && !nameOnCard.trimmingCharacters(in: .whitespaces).isEmpty
            && Int(expiryMonth) ?? 0 >= 1 && Int(expiryMonth) ?? 0 <= 12
            && Int(expiryYear) ?? 0 > 0
            && cvv.count >= 3
    }

    func submit() async -> SavedCard? {
        guard isValid else { errorMessage = "Lütfen kart bilgilerini eksiksiz girin"; return nil }
        isSubmitting = true; errorMessage = nil
        defer { isSubmitting = false }
        let req = ParatikaAPI.AddCardRequest(
            customerId: APIConfig.demoCustomerId,
            cardPan: pan.filter(\.isNumber),
            expiryMonth: expiryMonth,
            expiryYear: expiryYear,
            nameOnCard: nameOnCard,
            cardSaveName: cardSaveName.isEmpty ? "Kartım" : cardSaveName
        )
        do {
            let resp = try await ParatikaAPI.addCard(req)
            return resp.card
        } catch {
            errorMessage = (error as? LocalizedError)?.errorDescription ?? error.localizedDescription
            return nil
        }
    }
}
