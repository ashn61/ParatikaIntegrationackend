import SwiftUI

struct CheckoutView: View {
    @StateObject private var vm: CheckoutViewModel
    @StateObject private var payment = PaymentViewModel()
    @EnvironmentObject var cart: CartStore

    @State private var showAddCard = false
    @State private var showResult = false

    init(amount: Decimal) {
        _vm = StateObject(wrappedValue: CheckoutViewModel(amount: amount))
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 18) {
                summary
                cardsSection
                installmentsSection
                if let err = vm.errorMessage {
                    Text(err).foregroundColor(.red).font(.footnote)
                }
                payButton
            }
            .padding()
        }
        .navigationTitle("Ödeme")
        .task { await vm.bootstrap() }
        .sheet(isPresented: $showAddCard) {
            AddCardView { newCard in
                showAddCard = false
                Task {
                    await vm.refreshCards()
                    if let card = vm.savedCards.first(where: { $0.cardToken == newCard.cardToken }) {
                        await vm.selectCard(card)
                    }
                }
            }
        }
        .fullScreenCover(isPresented: Binding(
            get: { payment.threeDSHtml != nil },
            set: { if !$0 { payment.threeDSHtml = nil } }
        )) {
            ThreeDSecureView(htmlContent: payment.threeDSHtml ?? "") { outcome in
                Task { await payment.handle3DSOutcome(outcome) }
            }
        }
        .navigationDestination(isPresented: Binding(
            get: { payment.result != nil },
            set: { if !$0 { payment.result = nil } }
        )) {
            if let r = payment.result {
                PaymentResultView(result: r) {
                    if r.success { cart.clear() }
                }
            }
        }
        .overlay {
            if vm.isLoading || payment.isProcessing {
                ProgressView().controlSize(.large).padding().background(.thinMaterial).clipShape(RoundedRectangle(cornerRadius: 12))
            }
        }
    }

    private var summary: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Sipariş Özeti").font(.headline)
            ForEach(cart.items) { item in
                HStack {
                    Text("\(item.product.name) × \(item.quantity)")
                    Spacer()
                    Text(CurrencyFormatter.string(item.lineTotal))
                }.font(.subheadline)
            }
            Divider()
            HStack {
                Text("Toplam").bold()
                Spacer()
                Text(CurrencyFormatter.string(vm.amount)).bold()
            }
        }
        .padding()
        .background(Color.gray.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }

    private var cardsSection: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text("Kayıtlı Kartlar").font(.headline)
                Spacer()
                Button {
                    showAddCard = true
                } label: {
                    Label("Yeni", systemImage: "plus.circle.fill")
                }
            }

            if vm.savedCards.isEmpty {
                Text("Kayıtlı kart yok. \"Yeni\" ile ekleyebilirsiniz.")
                    .font(.footnote).foregroundColor(.secondary)
            } else {
                ForEach(vm.savedCards) { card in
                    CardRow(card: card, isSelected: vm.selectedCard?.cardToken == card.cardToken) {
                        Task { await vm.selectCard(card) }
                    } onDelete: {
                        Task {
                            try? await ParatikaAPI.deleteCard(cardToken: card.cardToken)
                            await vm.refreshCards()
                        }
                    }
                }
            }
        }
    }

    private var installmentsSection: some View {
        Group {
            if !vm.installmentOptions.isEmpty {
                VStack(alignment: .leading, spacing: 8) {
                    Text("Taksit Seçeneği").font(.headline)
                    ScrollView(.horizontal, showsIndicators: false) {
                        HStack {
                            ForEach(vm.installmentOptions) { opt in
                                Button {
                                    vm.selectedInstallment = opt
                                } label: {
                                    Text(opt.displayLabel)
                                        .padding(.vertical, 8).padding(.horizontal, 14)
                                        .background(vm.selectedInstallment?.id == opt.id ? Color.accentColor : Color.gray.opacity(0.15))
                                        .foregroundColor(vm.selectedInstallment?.id == opt.id ? .white : .primary)
                                        .clipShape(Capsule())
                                }
                            }
                        }
                    }
                }
            }
        }
    }

    private var payButton: some View {
        Button {
            Task {
                guard let session = vm.sessionToken, let card = vm.selectedCard else { return }
                await payment.startPayment(
                    sessionToken: session,
                    cardToken: card.cardToken,
                    amount: vm.amount,
                    installmentCount: vm.selectedInstallment?.installmentCount ?? 1,
                    merchantPaymentId: vm.merchantPaymentId
                )
            }
        } label: {
            Text("\(CurrencyFormatter.string(vm.amount)) Öde")
                .frame(maxWidth: .infinity)
                .padding()
                .background(vm.selectedCard != nil ? Color.accentColor : Color.gray)
                .foregroundColor(.white)
                .clipShape(RoundedRectangle(cornerRadius: 12))
        }
        .disabled(vm.selectedCard == nil || vm.sessionToken == nil)
    }
}

private struct CardRow: View {
    let card: SavedCard
    let isSelected: Bool
    let onSelect: () -> Void
    let onDelete: () -> Void

    var body: some View {
        HStack(spacing: 12) {
            Image(systemName: isSelected ? "largecircle.fill.circle" : "circle")
                .foregroundColor(isSelected ? .accentColor : .gray)
            VStack(alignment: .leading, spacing: 2) {
                Text(card.cardSaveName).font(.subheadline).bold()
                Text(card.maskedPan).font(.footnote).foregroundColor(.secondary).monospaced()
                Text("\(card.cardBrand) • \(card.cardBankName ?? "")").font(.caption2).foregroundColor(.secondary)
            }
            Spacer()
            Button(role: .destructive, action: onDelete) {
                Image(systemName: "trash")
            }.buttonStyle(.borderless)
        }
        .padding()
        .background(Color.gray.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: 12))
        .contentShape(Rectangle())
        .onTapGesture(perform: onSelect)
    }
}
