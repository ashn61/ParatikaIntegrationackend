import Foundation

struct Product: Identifiable, Hashable, Codable {
    let id: String
    let name: String
    let description: String
    let price: Decimal
    let imageSystemName: String

    static let demoCatalog: [Product] = [
        .init(
            id: "p-001",
            name: "Kablosuz Kulaklık",
            description: "Aktif gürültü engelleme, 30 saat pil ömrü.",
            price: 1499.00,
            imageSystemName: "headphones"
        ),
        .init(
            id: "p-002",
            name: "Sırt Çantası",
            description: "15\" laptop uyumlu, su geçirmez kumaş.",
            price: 749.50,
            imageSystemName: "backpack.fill"
        ),
        .init(
            id: "p-003",
            name: "Akıllı Saat",
            description: "Nabız, SpO2, uyku takibi.",
            price: 2299.00,
            imageSystemName: "applewatch"
        ),
        .init(
            id: "p-004",
            name: "Kahve Termosu",
            description: "12 saat sıcak tutar, 500 ml.",
            price: 299.90,
            imageSystemName: "cup.and.saucer.fill"
        )
    ]
}

struct CartItem: Identifiable, Hashable {
    let product: Product
    var quantity: Int
    var id: String { product.id }
    var lineTotal: Decimal { product.price * Decimal(quantity) }
}
