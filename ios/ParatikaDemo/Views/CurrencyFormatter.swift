import Foundation

enum CurrencyFormatter {
    static let tl: NumberFormatter = {
        let f = NumberFormatter()
        f.numberStyle = .currency
        f.currencyCode = "TRY"
        f.locale = Locale(identifier: "tr_TR")
        f.maximumFractionDigits = 2
        return f
    }()

    static func string(_ amount: Decimal) -> String {
        tl.string(from: NSDecimalNumber(decimal: amount)) ?? "\(amount) ₺"
    }
}
