import AppKit
import NaturalLanguage
import SwiftUI
import Translation

// macOS 15 supplies a session only through a mounted SwiftUI view.
@MainActor
@objc(MuoiTranslation)
final class MuoiTranslation: NSObject {
    private static let instance = MuoiTranslation()
    @objc static func shared() -> MuoiTranslation { instance }

    private var generation = 0
    private var catalog: String?
    private var catalogTask: Task<Void, Never>?
    private var task: Task<Void, Never>?
    private var host: NSView?
    private weak var preparingPanel: NSPanel?
    private weak var consentSheet: NSWindow?
    private var awaitingConsent = false
    private var warmer: NSPanel?

    // The launcher is nonactivating. Check the actual key window, not app activation.
    @objc func preparationFocus() -> Int {
        guard let panel = preparingPanel, panel.isVisible, let key = NSApp.keyWindow else { return 0 }
        if key === panel { return 1 }
        guard awaitingConsent || consentSheet === key, host?.window === panel, panel.attachedSheet === key,
              key.sheetParent === panel, key.isVisible else { return 0 }
        consentSheet = key
        return 2
    }

    private func finishConsent() {
        // A quick response can leave the sheet key before the first panel poll.
        _ = preparationFocus()
        awaitingConsent = false
    }

    @objc private(set) var reply: String?
    @objc private(set) var language = ""

    @objc func cancelWork() {
        awaitingConsent = false
        consentSheet = nil
        preparingPanel = nil
        generation &+= 1
        task?.cancel()
        task = nil
        host?.removeFromSuperview()
        host = nil
        reply = nil
        language = ""
    }

    @objc func finish() {
        catalogTask?.cancel()
        catalogTask = nil
        catalog = nil
        cancelWork()
    }

    // The first translation of a process loads Apple's model, about a second. A window that is never shown
    // does that ahead of time, and only for languages that are already installed.
    @objc(warmFrom:to:) func warm(from: String, to: String) {
        guard warmer == nil, from != to else { return }
        let window = NSPanel(contentRect: NSRect(x: 0, y: 0, width: 1, height: 1),
                             styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: true)
        window.isReleasedWhenClosed = false
        warmer = window
        let a = Locale.Language(identifier: from), b = Locale.Language(identifier: to)
        Task {
            guard await LanguageAvailability().status(from: a, to: b) == .installed else { return }
            window.contentView = NSHostingView(rootView: Color.clear.frame(width: 1, height: 1)
                .translationTask(source: a, target: b) { session in
                    _ = try? await session.translate("OK")
                    MuoiTranslation.shared().warmer?.contentView = nil
                })
        }
    }

    @objc func translate(_ text: String, from: String, to: String) {
        start(text, from: from, to: to, preparing: false)
    }

    @objc(prepareFrom:to:) func prepare(from: String, to: String) {
        guard !from.isEmpty, !to.isEmpty, from != to else { return }
        start("", from: from, to: to, preparing: true)
    }

    private func start(_ text: String, from: String, to: String, preparing: Bool) {
        cancelWork()
        let id = generation
        // A note or permission panel can become key while the language check is pending.
        guard let panel = NSApp?.keyWindow as? NSPanel, panel.isVisible, panel.title == "Muỗi",
              let parent = panel.contentView else { reply = "!return to Translate and try again"; return }
        if preparing { preparingPanel = panel }
        task = Task { [self, weak panel, weak parent] in
            guard generation == id else { return }
            let source = await Task.detached {
                guard from.isEmpty else { return from }
                guard let detected = NLLanguageRecognizer.dominantLanguage(for: text) else { return "" }
                return Locale.Language(identifier: detected.rawValue).minimalIdentifier
            }.value
            guard generation == id else { return }
            language = source
            guard !source.isEmpty else { reply = "!choose a language"; return }
            guard source != to else {
                reply = from.isEmpty ? "#reverse" : "!change the target language"
                return
            }
            let a = Locale.Language(identifier: source), b = Locale.Language(identifier: to)
            let status = await LanguageAvailability().status(from: a, to: b)
            guard generation == id else { return }
            switch status {
            case .installed:
                if preparing { reply = "#installed"; return }
            case .supported:
                if !preparing { reply = "#missing"; return }
            default:
                reply = "!language pair unavailable"
                return
            }
            guard let panel, let parent, panel.isVisible, panel === NSApp.keyWindow,
                  panel.contentView === parent else { reply = "!return to Translate and try again"; return }
            let view = NSHostingView(rootView: Color.clear.frame(width: 1, height: 1)
                .translationTask(source: a, target: b) { [weak self, weak panel, weak parent] session in
                    guard self?.generation == id else { return }
                    guard let panel, let parent, panel.isVisible, panel === NSApp.keyWindow,
                          panel.contentView === parent, self?.host?.window === panel else {
                        self?.reply = "!return to Translate and try again"
                        return
                    }
                    if preparing {
                        guard panel.attachedSheet == nil else { self?.reply = "#retry"; return }
                        self?.awaitingConsent = true
                        do {
                            try await session.prepareTranslation()
                            guard self?.generation == id, !Task.isCancelled else { return }
                            self?.finishConsent()
                            await self?.waitForInstallation(from: a, to: b, generation: id)
                        } catch {
                            if self?.generation == id {
                                self?.finishConsent()
                                self?.reply = "#retry"
                            }
                        }
                        return
                    }
                    do {
                        let output = try await session.translate(text).targetText
                        guard self?.generation == id else { return }
                        self?.reply = output.utf8.contains(0) || output.utf8.count > 65536 ? "!translation too long" : "=" + output
                    } catch {
                        if self?.generation == id { self?.reply = "!translation unavailable · try again" }
                    }
                })
            view.frame = NSRect(x: 0, y: 0, width: 1, height: 1)
            host = view
            parent.addSubview(view, positioned: .below, relativeTo: nil)
            if view.window !== panel {
                view.removeFromSuperview()
                host = nil
                reply = "!return to Translate and try again"
            }
        }
    }

    // prepareTranslation may return while an earlier download is still running.
    // The panel also bounds the whole request, including time in the system sheet.
    private func waitForInstallation(from: Locale.Language, to: Locale.Language, generation id: Int) async {
        let availability = LanguageAvailability()
        for attempt in 0...240 {
            guard generation == id, !Task.isCancelled else { return }
            let status = await availability.status(from: from, to: to)
            guard generation == id, !Task.isCancelled else { return }
            if status == .installed { reply = "#installed"; return }
            guard status == .supported, attempt < 240 else { reply = "#retry"; return }
            do { try await Task.sleep(for: .seconds(1)) }
            catch { return }
        }
    }

    // Editing cancels a translation, not the language list for the open page.
    @objc var translationLanguages: String? {
        if catalogTask == nil {
            catalogTask = Task {
                let rows = await Self.languageRows()
                guard !Task.isCancelled else { return }
                catalog = rows
            }
        }
        if catalog == "" {
            catalogTask = nil
            catalog = nil
            return ""
        }
        return catalog
    }

    private nonisolated static func languageRows() async -> String {
        let languages = await LanguageAvailability().supportedLanguages
        let display = Locale.current
        let codes = Set(languages.map(\.minimalIdentifier))
        let rows = codes.map { code in
            (code, display.localizedString(forIdentifier: code) ?? code,
             Locale(identifier: code).localizedString(forIdentifier: code) ?? code)
        }.sorted { a, b in
            let first = ["en", "vi"]
            let i = first.firstIndex(of: a.0) ?? first.count
            let j = first.firstIndex(of: b.0) ?? first.count
            return i == j ? a.1 < b.1 : i < j
        }
        return rows.map { "\($0.0)\t\($0.1)\t\($0.2)" }.joined(separator: "\n")
    }
}
