import SwiftUI

struct RootView: View {
    @StateObject private var cart = CartStore()

    var body: some View {
        TabView {
            ProductListView()
                .environmentObject(cart)
                .tabItem { Label("Mağaza", systemImage: "bag.fill") }

            NavigationStack { SavedCardsView() }
                .tabItem { Label("Kartlarım", systemImage: "creditcard.fill") }
        }
    }
}
