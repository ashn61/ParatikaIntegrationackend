import SwiftUI

struct PaymentResultView: View {
    let result: TransactionResult
    let onDone: () -> Void
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        VStack(spacing: 24) {
            Image(systemName: result.success ? "checkmark.seal.fill" : "xmark.octagon.fill")
                .font(.system(size: 80))
                .foregroundColor(result.success ? .green : .red)

            Text(result.success ? "Ödeme Başarılı" : "Ödeme Başarısız")
                .font(.title).bold()

            VStack(alignment: .leading, spacing: 8) {
                if let pg = result.pgTranId {
                    LabeledContent("İşlem No", value: pg).monospaced()
                }
                if let code = result.authCode {
                    LabeledContent("Onay Kodu", value: code).monospaced()
                }
                if let amount = result.amount {
                    LabeledContent("Tutar", value: "\(amount) ₺")
                }
                LabeledContent("Mesaj", value: result.message)
            }
            .font(.subheadline)
            .padding()
            .background(Color.gray.opacity(0.08))
            .clipShape(RoundedRectangle(cornerRadius: 12))

            Button {
                onDone()
                dismiss()
            } label: {
                Text("Tamam")
                    .frame(maxWidth: .infinity)
                    .padding()
                    .background(Color.accentColor)
                    .foregroundColor(.white)
                    .clipShape(RoundedRectangle(cornerRadius: 12))
            }

            Spacer()
        }
        .padding()
        .navigationTitle("Sonuç")
        .navigationBarBackButtonHidden()
    }
}
