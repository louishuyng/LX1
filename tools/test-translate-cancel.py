"""Run with python3 tools/test-translate-cancel.py on macOS. No AX or UI."""
from pathlib import Path
import subprocess
import tempfile


source = (Path(__file__).resolve().parents[1] / "app/Translate.swift").read_text()
# Compile the shipping service up to the SwiftUI entry, with a gated string reader.
start = source.index("@MainActor\n@objc(MuoiTranslation)")
end = source.index("    @objc func translate(", start)
production = source[start:end] + "}\n"

fixture = r"""
import Foundation

struct NSView { func removeFromSuperview() {} }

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
