import Foundation

@MainActor
final class CheckoutViewModel: ObservableObject {
    @Published var savedCards: [SavedCard] = []
    @Published var selectedCard: SavedCard?
    @Published var installmentOptions: [InstallmentOption] = []
    @Published var selectedInstallment: InstallmentOption?
    @Published var sessionToken: String?
    @Published var merchantPaymentId: String?
    @Published var isLoading = false
    @Published var errorMessage: String?

    let amount: Decimal

    init(amount: Decimal) {
        self.amount = amount
    }

    func bootstrap() async {
        isLoading = true; errorMessage = nil
        defer { isLoading = false }
        do {
            async let session = ParatikaAPI.createSession(amount: amount)
            async let cards = ParatikaAPI.listCards()
            let (s, c) = try await (session, cards)
            self.sessionToken = s.sessionToken
            self.merchantPaymentId = s.merchantPaymentId
            self.savedCards = c
            if let first = c.first {
                await selectCard(first)
            }
        } catch {
            errorMessage = (error as? LocalizedError)?.errorDescription ?? error.localizedDescription
        }
    }

    func selectCard(_ card: SavedCard) async {
        selectedCard = card
        await reloadInstallments(for: card)
    }

    func reloadInstallments(for card: SavedCard) async {
        do {
            let resp = try await ParatikaAPI.queryInstallments(amount: amount, cardToken: card.cardToken, binNumber: card.binNumber)
            self.installmentOptions = resp.installmentList ?? []
            self.selectedInstallment = installmentOptions.first
        } catch {
            errorMessage = error.localizedDescription
        }
    }

    func refreshCards() async {
        do {
            self.savedCards = try await ParatikaAPI.listCards()
            if selectedCard == nil, let first = savedCards.first {
                await selectCard(first)
            }
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}
