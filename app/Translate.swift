import AppKit
import NaturalLanguage
import SwiftUI
import Translation

// AX calls can wait on the app that owns the document. Never make one on the panel thread.
private enum Selection {
    static func value(_ field: AXUIElement, _ key: String) -> CFTypeRef? {
        var result: CFTypeRef?
        guard AXUIElementCopyAttributeValue(field, key as CFString, &result) == .success else { return nil }
        return result
    }

    static func range(_ field: AXUIElement) -> CFRange? {
        guard let raw = value(field, kAXSelectedTextRangeAttribute),
              CFGetTypeID(raw) == AXValueGetTypeID() else { return nil }
        var result = CFRange()
        guard AXValueGetValue(raw as! AXValue, .cfRange, &result) else { return nil }
        return result
    }

    static func read(_ pid: pid_t) -> String? {
        guard pid > 0, pid != getpid(), AXIsProcessTrusted() else { return nil }
        let app = AXUIElementCreateApplication(pid)
        AXUIElementSetMessagingTimeout(app, 0.25)
        guard let raw = value(app, kAXFocusedUIElementAttribute),
              CFGetTypeID(raw) == AXUIElementGetTypeID() else { return nil }
        let field = raw as! AXUIElement
        var owner: pid_t = 0
        guard AXUIElementGetPid(field, &owner) == .success, owner == pid else { return nil }
        AXUIElementSetMessagingTimeout(field, 0.25)
        guard permitsSelection(field),
              let range = range(field), range.location >= 0, (1...16384).contains(range.length),
              let text = value(field, kAXSelectedTextAttribute) as? String,
              text.utf16.count == range.length, text.utf8.count <= 16384, !text.utf8.contains(0)
        else { return nil }
        return text
    }

    static func permitsSelection(_ field: AXUIElement) -> Bool {
        guard let role = value(field, kAXRoleAttribute) as? String else { return false }
        var raw: CFTypeRef?
        switch AXUIElementCopyAttributeValue(field, kAXSubroleAttribute as CFString, &raw) {
        case .attributeUnsupported, .noValue:
            // A text area can omit its subrole. A text field may hide a password.
            return raw == nil && role == kAXTextAreaRole
        case .success:
            guard let subrole = raw as? String else { return false }
            return role == kAXTextFieldRole && subrole == kAXSearchFieldSubrole
        default:
            return false
        }
    }
}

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
    @objc private(set) var reply: String?
    @objc private(set) var language = ""

    @objc func cancelWork() {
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

    @objc func capture(_ pid: Int32) {
        finish()
        let id = generation
        task = Task {
            guard !Task.isCancelled else { return }
            let captured = await Task.detached { Selection.read(pid) }.value
            guard generation == id else { return }
            reply = captured ?? ""
        }
    }

    @objc func translate(_ text: String, from: String, to: String) {
        cancelWork()
        let id = generation
        // A note or permission panel can become key while the language check is pending.
        guard let panel = NSApp?.keyWindow as? NSPanel, panel.isVisible, panel.title == "Muỗi",
              let parent = panel.contentView else { reply = "!return to Translate and try again"; return }
        task = Task { [self, weak panel, weak parent] in
            guard generation == id else { return }
            let source = await Task.detached {
                guard from.isEmpty else { return from }
                guard let detected = NLLanguageRecognizer.dominantLanguage(for: text) else { return "" }
                return Locale.Language(identifier: detected.rawValue).minimalIdentifier
            }.value
            guard generation == id else { return }
            language = source
            guard !source.isEmpty else { reply = "!choose a source language"; return }
            guard source != to else { reply = "!change the target language"; return }
            let a = Locale.Language(identifier: source), b = Locale.Language(identifier: to)
            let status = await LanguageAvailability().status(from: a, to: b)
            guard generation == id else { return }
            guard status != .unsupported else { reply = "!language pair unavailable"; return }
            guard status == .installed else { reply = "!download both languages in System Settings › Keyboard › Translation Languages"; return }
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
        let english = Locale(identifier: "en")
        let codes = Set(languages.map(\.minimalIdentifier))
        let rows = codes.map { code in
            (code, english.localizedString(forIdentifier: code) ?? code)
        }.sorted { a, b in
            let first = ["en", "vi"]
            let i = first.firstIndex(of: a.0) ?? first.count
            let j = first.firstIndex(of: b.0) ?? first.count
            return i == j ? a.1 < b.1 : i < j
        }
        return rows.map { "\($0.0)\t\($0.1)" }.joined(separator: "\n")
    }
}
