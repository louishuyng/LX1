"""Run with python3 tools/test-translate-cancel.py on macOS. No AX or UI."""
from pathlib import Path
import subprocess
import tempfile


source = (Path(__file__).resolve().parents[1] / "app/Translate.swift").read_text()
# Compile the shipping service up to the SwiftUI entry, with a gated string reader.
start = source.index("@MainActor\n@objc(MuoiTranslation)")
end = source.index("    @objc func translate(", start)
# Exercise both completion paths with a session that returns before the next panel turn.
begin = source.index("                        guard panel.attachedSheet", end)
finish = source.index("                        return\n                    }", begin)
production = source[start:end] + r"""
    private func waitForInstallation(from: Int, to: Int, generation: Int) async {
        reply = "#installed"
    }

    func respond(_ panel: NSPanel, session: Session) async {
        preparingPanel = panel
        host = NSView(window: panel)
        let id = generation
        let a = 0, b = 1
        let run = { @MainActor [weak self] in
""" + source[begin:finish] + """
        }
        await run()
    }
}
"""

fixture = r"""
import Foundation

class NSWindow {
    var isVisible = true
    weak var sheetParent: NSPanel?
}
final class NSPanel: NSWindow { var attachedSheet: NSWindow? }
struct NSView { let window: NSWindow; func removeFromSuperview() {} }
@MainActor enum NSApp { static var keyWindow: NSWindow? }

@MainActor struct Session {
    let attach: () -> Void
    let fails: Bool
    func prepareTranslation() async throws {
        attach()
        if fails { throw CancellationError() }
    }
}

final class Gate: Sendable {
    let entered = DispatchSemaphore(value: 0)
    let resume = DispatchSemaphore(value: 0)
}

private enum Selection {
    static let gates = (0..<5).map { _ in Gate() }
    static func read(_ pid: Int32) -> String? {
        let gate = gates[Int(pid)]
        gate.entered.signal()
        precondition(gate.resume.wait(timeout: .now() + 5) == .success)
        return "fixture-\(pid)"
    }
}
"""

tests = r"""
extension MuoiTranslation {
    func submit(_ index: Int32) -> Task<Void, Never> {
        capture(index)
        return task!
    }
}

@main struct Regression {
    @MainActor static func main() async {
        let service = MuoiTranslation.shared()
        for fails in [false, true] {
            for observed in [false, true] {
                let panel = NSPanel(), sheet = NSWindow()
                NSApp.keyWindow = panel
                await service.respond(panel, session: Session(attach: {
                    panel.attachedSheet = sheet
                    sheet.sheetParent = panel
                    NSApp.keyWindow = sheet
                    if observed { precondition(service.preparationFocus() == 2) }
                }, fails: fails))
                precondition(service.reply == (fails ? "#retry" : "#installed"))
                guard service.preparationFocus() == 2 else {
                    print("FAIL key sheet after response: fails=\(fails), observed=\(observed)")
                    exit(1)
                }
                NSApp.keyWindow = NSWindow()
                precondition(service.preparationFocus() == 0)
                panel.attachedSheet = nil
                NSApp.keyWindow = panel
                precondition(service.preparationFocus() == 1)
                let unrelated = NSWindow()
                unrelated.sheetParent = panel
                panel.attachedSheet = unrelated
                NSApp.keyWindow = unrelated
                precondition(service.preparationFocus() == 0)
                service.cancelWork()
                NSApp.keyWindow = panel
                precondition(service.preparationFocus() == 0)
            }
            let panel = NSPanel()
            await service.respond(panel, session: Session(attach: { service.cancelWork() }, fails: fails))
            precondition(service.reply == nil && service.preparationFocus() == 0)
            print("PASS fast and observed consent, dismissal, unrelated focus and cancellation: fails=\(fails)")
        }
        func waitForRead(_ index: Int) async {
            let entered = Selection.gates[index].entered
            await withCheckedContinuation { continuation in
                DispatchQueue.global().async {
                    precondition(entered.wait(timeout: .now() + 5) == .success)
                    continuation.resume()
                }
            }
        }
        for i in 0...1 {
            let pending = service.submit(Int32(i))
            if i == 0 { service.finish() } else { service.cancelWork() }
            await pending.value
            precondition(Selection.gates[i].entered.wait(timeout: .now()) == .timedOut)
            precondition(service.reply == nil)
            print(i == 0 ? "PASS finish before capture" : "PASS cancel before capture")
        }
        let old = service.submit(2)
        await waitForRead(2)
        service.finish()
        let fresh = service.submit(3)
        await waitForRead(3)
        Selection.gates[3].resume.signal()
        await fresh.value
        precondition(service.reply == "fixture-3")
        print("PASS new session")
        Selection.gates[2].resume.signal()
        await old.value
        precondition(service.reply == "fixture-3")
        print("PASS late read cannot overwrite new reply")
        service.finish()
        precondition(service.reply == nil)
        print("PASS close clears reply")
        let pending = service.submit(4)
        await waitForRead(4)
        service.cancelWork()
        Selection.gates[4].resume.signal()
        await pending.value
        precondition(service.reply == nil)
        print("PASS cancel during capture")
    }
}
"""

with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "test-cancel"
    subprocess.run(["xcrun", "swiftc", "-parse-as-library", "-module-cache-path",
                    str(Path(tmp) / "modules"), "-o", exe, "-"],
                   input=fixture + production + tests, text=True, check=True)
    raise SystemExit(subprocess.run([exe], timeout=20).returncode)
