import Foundation

@MainActor
final class CartStore: ObservableObject {
    @Published private(set) var items: [CartItem] = []

    var total: Decimal {
        items.reduce(Decimal.zero) { $0 + $1.lineTotal }
    }

    var isEmpty: Bool { items.isEmpty }

    func add(_ product: Product, quantity: Int = 1) {
        if let idx = items.firstIndex(where: { $0.product.id == product.id }) {
            items[idx].quantity += quantity
        } else {
            items.append(CartItem(product: product, quantity: quantity))
        }
    }

    func remove(productId: String) {
        items.removeAll { $0.product.id == productId }
    }

    func updateQuantity(productId: String, quantity: Int) {
        guard let idx = items.firstIndex(where: { $0.product.id == productId }) else { return }
        if quantity <= 0 { items.remove(at: idx) }
        else { items[idx].quantity = quantity }
    }

    func clear() { items.removeAll() }
}
