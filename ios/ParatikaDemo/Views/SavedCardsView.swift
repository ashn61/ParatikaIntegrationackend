import SwiftUI

struct SavedCardsView: View {
    @State private var cards: [SavedCard] = []
    @State private var isLoading = false
    @State private var errorMessage: String?
    @State private var showAddCard = false

    var body: some View {
        List {
            if cards.isEmpty && !isLoading {
                ContentUnavailableView("Kayıtlı kart yok", systemImage: "creditcard")
            }
            ForEach(cards) { card in
                VStack(alignment: .leading, spacing: 4) {
                    Text(card.cardSaveName).font(.headline)
                    Text(card.maskedPan).font(.subheadline).monospaced().foregroundColor(.secondary)
                    Text("\(card.cardBrand) • \(card.cardBankName ?? "")").font(.caption).foregroundColor(.secondary)
                }
            }
            .onDelete(perform: deleteCard)
        }
        .navigationTitle("Kartlarım")
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                Button { showAddCard = true } label: { Image(systemName: "plus") }
            }
        }
        .task { await refresh() }
        .refreshable { await refresh() }
        .sheet(isPresented: $showAddCard) {
            AddCardView { _ in
                Task { await refresh() }
            }
        }
        .alert("Hata", isPresented: Binding(get: { errorMessage != nil }, set: { _ in errorMessage = nil })) {
            Button("Tamam") { errorMessage = nil }
        } message: {
            Text(errorMessage ?? "")
        }
    }

    private func refresh() async {
        isLoading = true; defer { isLoading = false }
        do {
            cards = try await ParatikaAPI.listCards()
        } catch {
            errorMessage = (error as? LocalizedError)?.errorDescription ?? error.localizedDescription
        }
    }

    private func deleteCard(at offsets: IndexSet) {
        let tokens = offsets.map { cards[$0].cardToken }
        Task {
            for token in tokens {
                try? await ParatikaAPI.deleteCard(cardToken: token)
            }
            await refresh()
        }
    }
}
