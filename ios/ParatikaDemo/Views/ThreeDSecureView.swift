import SwiftUI
import WebKit

struct ThreeDSecureView: View {
    let htmlContent: String
    let onResult: (ThreeDSecureOutcome) -> Void
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            ThreeDSWebView(html: htmlContent) { outcome in
                onResult(outcome)
                dismiss()
            }
            .navigationTitle("3D Secure")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("İptal") {
                        onResult(.cancelled)
                        dismiss()
                    }
                }
            }
        }
    }
}

private struct ThreeDSWebView: UIViewRepresentable {
    let html: String
    let onResult: (ThreeDSecureOutcome) -> Void

    func makeCoordinator() -> Coordinator { Coordinator(onResult: onResult) }

    func makeUIView(context: Context) -> WKWebView {
        let cfg = WKWebViewConfiguration()
        let web = WKWebView(frame: .zero, configuration: cfg)
        web.navigationDelegate = context.coordinator
        web.loadHTMLString(html, baseURL: nil)
        return web
    }

    func updateUIView(_ uiView: WKWebView, context: Context) {}

    final class Coordinator: NSObject, WKNavigationDelegate {
        let onResult: (ThreeDSecureOutcome) -> Void
        init(onResult: @escaping (ThreeDSecureOutcome) -> Void) { self.onResult = onResult }

        func webView(_ webView: WKWebView, decidePolicyFor navigationAction: WKNavigationAction,
                     decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
            guard let url = navigationAction.request.url else {
                decisionHandler(.allow); return
            }
            if url.scheme == APIConfig.callbackScheme {
                decisionHandler(.cancel)
                let comps = URLComponents(url: url, resolvingAgainstBaseURL: false)
                let items = comps?.queryItems ?? []
                func value(_ name: String) -> String? { items.first(where: { $0.name == name })?.value }
                let status = value("status") ?? "failed"
                if status == "success", let pgTranId = value("pgTranId") {
                    onResult(.success(pgTranId: pgTranId, sessionToken: value("sessionToken")))
                } else {
                    onResult(.failed(message: value("errorMsg") ?? "3D Secure başarısız"))
                }
                return
            }
            decisionHandler(.allow)
        }
    }
}
