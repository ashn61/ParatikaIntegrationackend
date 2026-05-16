import Foundation

struct InstallmentOption: Identifiable, Hashable, Codable {
    let installmentCount: Int
    let totalAmount: String?
    let perInstallmentAmount: String?

    var id: Int { installmentCount }

    var displayLabel: String {
        installmentCount == 1 ? "Tek Çekim" : "\(installmentCount) Taksit"
    }
}

struct InstallmentResponse: Codable {
    let responseCode: String
    let binNumber: String?
    let cardBrand: String?
    let bankName: String?
    let installmentList: [InstallmentOption]?
    let errorMsg: String?
}
