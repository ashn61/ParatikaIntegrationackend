import SwiftUI

struct ProductListView: View {
    @EnvironmentObject var cart: CartStore
    @State private var showCart = false

    private let products = Product.demoCatalog

    var body: some View {
        NavigationStack {
            List(products) { product in
                ProductRow(product: product) {
                    cart.add(product)
                }
            }
            .navigationTitle("Ürünler")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        showCart = true
                    } label: {
                        ZStack(alignment: .topTrailing) {
                            Image(systemName: "cart")
                            if !cart.isEmpty {
                                Text("\(cart.items.count)")
                                    .font(.caption2).bold()
                                    .foregroundColor(.white)
                                    .padding(4)
                                    .background(Circle().fill(Color.red))
                                    .offset(x: 10, y: -8)
                            }
                        }
                    }
                }
            }
            .navigationDestination(isPresented: $showCart) {
                CartView()
            }
        }
    }
}

private struct ProductRow: View {
    let product: Product
    let onAdd: () -> Void

    var body: some View {
        HStack(spacing: 14) {
            Image(systemName: product.imageSystemName)
                .font(.system(size: 28))
                .frame(width: 56, height: 56)
                .background(Color.gray.opacity(0.15))
                .clipShape(RoundedRectangle(cornerRadius: 12))

            VStack(alignment: .leading, spacing: 4) {
                Text(product.name).font(.headline)
                Text(product.description).font(.caption).foregroundColor(.secondary).lineLimit(2)
                Text(CurrencyFormatter.string(product.price)).font(.subheadline).bold()
            }

            Spacer()

            Button(action: onAdd) {
                Image(systemName: "plus.circle.fill").font(.title2)
            }
            .buttonStyle(.borderless)
        }
        .padding(.vertical, 6)
    }
}
