import SwiftUI

struct CartView: View {
    @EnvironmentObject var cart: CartStore
    @State private var goCheckout = false

    var body: some View {
        VStack {
            if cart.isEmpty {
                ContentUnavailableView("Sepetiniz boş", systemImage: "cart", description: Text("Ürün listesinden ekleyin."))
            } else {
                List {
                    ForEach(cart.items) { item in
                        HStack {
                            Image(systemName: item.product.imageSystemName)
                                .frame(width: 36, height: 36)
                                .background(Color.gray.opacity(0.15))
                                .clipShape(RoundedRectangle(cornerRadius: 8))
                            VStack(alignment: .leading) {
                                Text(item.product.name).font(.subheadline).bold()
                                Text(CurrencyFormatter.string(item.product.price)).font(.caption).foregroundColor(.secondary)
                            }
                            Spacer()
                            Stepper("\(item.quantity)", value: Binding(
                                get: { item.quantity },
                                set: { cart.updateQuantity(productId: item.product.id, quantity: $0) }
                            ), in: 0...20).labelsHidden()
                            Text("\(item.quantity)").frame(width: 20)
                        }
                    }
                    .onDelete { indexSet in
                        for i in indexSet { cart.remove(productId: cart.items[i].product.id) }
                    }
                }
                .listStyle(.plain)

                VStack(spacing: 12) {
                    HStack {
                        Text("Toplam").font(.headline)
                        Spacer()
                        Text(CurrencyFormatter.string(cart.total)).font(.headline).bold()
                    }
                    Button {
                        goCheckout = true
                    } label: {
                        Text("Ödemeye Geç")
                            .frame(maxWidth: .infinity)
                            .padding()
                            .background(Color.accentColor)
                            .foregroundColor(.white)
                            .clipShape(RoundedRectangle(cornerRadius: 12))
                    }
                }
                .padding()
            }
        }
        .navigationTitle("Sepet")
        .navigationDestination(isPresented: $goCheckout) {
            CheckoutView(amount: cart.total)
        }
    }
}
