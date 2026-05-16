import SwiftUI

struct AddCardView: View {
    @StateObject private var vm = AddCardViewModel()
    @Environment(\.dismiss) private var dismiss
    let onCardAdded: (SavedCard) -> Void

    var body: some View {
        NavigationStack {
            Form {
                Section("Kart Bilgileri") {
                    TextField("Kart üzerindeki isim", text: $vm.nameOnCard)
                        .textInputAutocapitalization(.characters)

                    TextField("Kart numarası", text: $vm.pan)
                        .keyboardType(.numberPad)
                        .onChange(of: vm.pan) { _, new in
                            let digits = String(new.filter(\.isNumber).prefix(19))
                            if digits != new { vm.pan = digits }
                        }

                    HStack {
                        TextField("Ay (MM)", text: $vm.expiryMonth).keyboardType(.numberPad)
                        TextField("Yıl (YY)", text: $vm.expiryYear).keyboardType(.numberPad)
                        TextField("CVV", text: $vm.cvv).keyboardType(.numberPad)
                    }
                }
                Section("Kaydetme") {
                    TextField("Kart adı (örn. Maaş Kartım)", text: $vm.cardSaveName)
                    Text("Kart bilgileriniz Paratika kasasında token olarak güvenli saklanır.")
                        .font(.caption).foregroundColor(.secondary)
                }
                if let err = vm.errorMessage {
                    Section { Text(err).foregroundColor(.red).font(.footnote) }
                }
            }
            .navigationTitle("Yeni Kart")
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Vazgeç") { dismiss() }
                }
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Kaydet") {
                        Task {
                            if let card = await vm.submit() {
                                onCardAdded(card)
                                dismiss()
                            }
                        }
                    }
                    .disabled(!vm.isValid || vm.isSubmitting)
                }
            }
            .overlay {
                if vm.isSubmitting {
                    ProgressView().controlSize(.large).padding().background(.thinMaterial).clipShape(RoundedRectangle(cornerRadius: 12))
                }
            }
        }
    }
}
