import SwiftUI
import WebKit

@main
struct KompaktApp: App {
    var body: some Scene {
        WindowGroup {
            MobileScreen().preferredColorScheme(.dark)
        }
    }
}

struct MobileScreen: UIViewControllerRepresentable {
    func makeUIViewController(context: Context) -> MarketController { MarketController() }
    func updateUIViewController(_ controller: MarketController, context: Context) {}
}

final class MarketController: UIViewController, WKNavigationDelegate {
    private let tabs = UISegmentedControl(items: ["Bazaar", "Speaker", "Journal", "24h"])
    private let filters = UIStackView()
    private let content = UIView()
    private let status = UILabel()
    private let refresh = UIButton(type: .system)
    private let routes = ["/en/bazar", "/en/terminal", "", "/en/bazar"]
    private var pages: [Int: WKWebView] = [:]
    private var selected: Int { tabs.selectedSegmentIndex }
    private let mint = UIColor(red: 0.39, green: 0.87, blue: 0.79, alpha: 1)

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 0.06, green: 0.105, blue: 0.165, alpha: 1)
        tabs.selectedSegmentIndex = 0
        tabs.selectedSegmentTintColor = mint
        tabs.setTitleTextAttributes([.foregroundColor: UIColor.black], for: .selected)
        tabs.addTarget(self, action: #selector(selectPage), for: .valueChanged)
        refresh.setImage(UIImage(systemName: "arrow.clockwise"), for: .normal)
        refresh.accessibilityLabel = "Refresh"
        refresh.tintColor = mint
        refresh.addTarget(self, action: #selector(reloadPage), for: .touchUpInside)
        let nav = UIStackView(arrangedSubviews: [tabs, refresh])
        nav.alignment = .center
        refresh.widthAnchor.constraint(equalToConstant: 44).isActive = true
        refresh.heightAnchor.constraint(equalToConstant: 44).isActive = true
        filters.distribution = .fillEqually
        filters.spacing = 8
        for (index, name) in ["Shell filters", "SP perfection"].enumerated() {
            let button = UIButton(type: .system)
            button.configuration = .tinted()
            button.setTitle(name, for: .normal)
            button.tintColor = index == 0 ? mint : .systemPurple
            button.tag = index
            button.addTarget(self, action: #selector(openFilter(_:)), for: .touchUpInside)
            filters.addArrangedSubview(button)
        }
        let minimum = filters.heightAnchor.constraint(greaterThanOrEqualToConstant: 44)
        minimum.priority = .defaultHigh
        minimum.isActive = true
        status.textAlignment = .center
        status.font = .preferredFont(forTextStyle: .caption1)
        status.textColor = .secondaryLabel
        status.numberOfLines = 2
        let stack = UIStackView(arrangedSubviews: [nav, filters, status, content])
        stack.axis = .vertical
        stack.spacing = 6
        stack.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(stack)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            stack.topAnchor.constraint(equalTo: safe.topAnchor),
            stack.bottomAnchor.constraint(equalTo: safe.bottomAnchor),
            stack.leadingAnchor.constraint(equalTo: safe.leadingAnchor, constant: 6),
            stack.trailingAnchor.constraint(equalTo: safe.trailingAnchor, constant: -6)
        ])
        content.setContentHuggingPriority(.defaultLow, for: .vertical)
        selectPage()
    }

    @objc private func selectPage() {
        view.endEditing(true)
        let index = selected
        filters.isHidden = index != 0
        refresh.isHidden = index == 2
        status.text = index == 2 ? "Stored on this iPhone" : "Nostar.fr · Pinch to zoom"
        for (key, web) in pages { web.isHidden = key != index }
        guard pages[index] == nil else { return }
        let config = WKWebViewConfiguration()
        config.preferences.javaScriptCanOpenWindowsAutomatically = false
        if index != 2 {
            for name in (index == 3 ? ["start", "mobile", "filters", "movers"] : ["start", "mobile", "filters", "speaker"]) {
                guard let url = Bundle.main.url(forResource: name, withExtension: "js"),
                      let js = try? String(contentsOf: url, encoding: .utf8) else {
                    status.text = "Missing filter resources"
                    return
                }
                config.userContentController.addUserScript(WKUserScript(source: js, injectionTime: name == "start" ? .atDocumentStart : .atDocumentEnd, forMainFrameOnly: true))
            }
        }
        let web = WKWebView(frame: content.bounds, configuration: config)
        web.autoresizingMask = [.flexibleWidth, .flexibleHeight]
        web.navigationDelegate = self
        web.scrollView.contentInsetAdjustmentBehavior = .never
        web.scrollView.keyboardDismissMode = .onDrag
        web.isOpaque = false
        web.backgroundColor = view.backgroundColor
        pages[index] = web
        content.addSubview(web)
        reloadPage()
    }

    @objc private func reloadPage() {
        guard let web = pages[selected] else { return }
        if selected == 2 {
            guard let url = Bundle.main.url(forResource: "journal", withExtension: "html") else { return }
            web.loadFileURL(url, allowingReadAccessTo: url)
        } else if let url = URL(string: "https://www.nostar.fr" + routes[selected] + (selected == 3 ? "?serveur=Dragonveil" : "")) {
            status.text = "Loading Nostar.fr…"
            web.load(URLRequest(url: url, cachePolicy: .reloadIgnoringLocalCacheData))
        }
    }

    @objc private func openFilter(_ button: UIButton) {
        guard selected == 0, let web = pages[0] else { return }
        web.evaluateJavaScript("window.llOpen ? window.llOpen(\(button.tag)) : false") { [weak self] value, _ in
            guard let self = self, self.selected == 0 else { return }
            self.status.text = value as? Bool == true ? "Nostar.fr · Pinch to zoom" : "Waiting for Nostar · Try again when loaded"
        }
    }

    func webView(_ webView: WKWebView, decidePolicyFor action: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
        guard let url = action.request.url, action.targetFrame?.isMainFrame == true else {
            decisionHandler(.cancel)
            return
        }
        if webView === pages[2] {
            decisionHandler(url.isFileURL && url.lastPathComponent == "journal.html" ? .allow : .cancel)
            return
        }
        let route = webView === pages[1] ? routes[1] : routes[0]
        let allowed = url.scheme == "https" && ["nostar.fr", "www.nostar.fr"].contains(url.host ?? "") && url.port == nil && url.path == route
        decisionHandler(allowed ? .allow : .cancel)
    }

    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        if selected != 2 && webView === pages[selected] {
            status.text = webView.title == "Nostar is updating" ? "Nostar is updating · Retry later" : "Nostar.fr · Pinch to zoom"
        }
    }
    func webView(_ webView: WKWebView, didFailProvisionalNavigation navigation: WKNavigation!, withError error: Error) {
        if webView === pages[selected] && (error as NSError).code != NSURLErrorCancelled {
            status.text = "Connection failed · Tap refresh to retry"
        }
    }
    func webViewWebContentProcessDidTerminate(_ webView: WKWebView) {
        webView.reload()
    }
}
