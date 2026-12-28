"""Exercise the actual Swift Selection against fake AX, without a window or permissions."""
from pathlib import Path
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] / "app/Translate.swift").read_text()
for forbidden in ("AXUIElementSetAttributeValue", "AXUIElementSetMultipleAttributeValues",
                  "AXUIElementPerformAction", "AXUIElementPostKeyboardEvent", "NSPasteboard"):
    if forbidden in source:
        raise SystemExit(f"Translate must only read selection: {forbidden}")
selection = source[source.index("private enum Selection"):source.index("// macOS 15 supplies")]

fake = r"""
import Foundation

typealias CFTypeRef = AnyObject
typealias CFString = String
typealias CFRange = NSRange
enum AXError { case success, attributeUnsupported, noValue, cannotComplete, invalidUIElement, failure }
enum Kind { case cfRange }
final class AXValue {
    let span: NSRange
    init(_ span: NSRange) { self.span = span }
}
let kAXRoleAttribute = "role", kAXSubroleAttribute = "subrole"
let kAXTextFieldRole = "AXTextField", kAXTextAreaRole = "AXTextArea"
let kAXSearchFieldSubrole = "AXSearchField", kAXSecureTextFieldSubrole = "AXSecureTextField"
let kAXFocusedUIElementAttribute = "focused", kAXSelectedTextRangeAttribute = "range"
let kAXSelectedTextAttribute = "selection"

final class AXUIElement {
    var role: AnyObject? = kAXTextAreaRole as NSString
    var status = AXError.attributeUnsupported
    var subrole: AnyObject?
    var ranges = 0, texts = 0
    var text = "Đừng đốt tôi."
    var owner: Int32 = 41
    var untouched: Bool { ranges == 0 && texts == 0 }
}
var field = AXUIElement()
func AXIsProcessTrusted() -> Bool { true }
func AXUIElementCreateApplication(_ pid: Int32) -> AXUIElement { field }
func AXUIElementSetMessagingTimeout(_ f: AXUIElement, _ seconds: Float) {}
func AXUIElementGetPid(_ f: AXUIElement, _ pid: inout Int32) -> AXError { pid = f.owner; return .success }
func CFGetTypeID(_ obj: AnyObject) -> Int { obj is AXUIElement ? 1 : obj is AXValue ? 2 : 0 }
func AXUIElementGetTypeID() -> Int { 1 }
func AXValueGetTypeID() -> Int { 2 }
func AXValueGetValue(_ v: AXValue, _ kind: Kind, _ span: inout NSRange) -> Bool { span = v.span; return true }

func AXUIElementCopyAttributeValue(_ f: AXUIElement, _ key: String, _ out: inout AnyObject?) -> AXError {
    switch key {
    case "focused": out = f
    case "role": out = f.role
    case "subrole": out = f.subrole; return f.status
    case "range": f.ranges += 1; out = AXValue(NSRange(location: 0, length: f.text.utf16.count))
    case "selection": f.texts += 1; out = f.text as NSString
    default: fatalError("unexpected attribute")
    }
    return .success
}
"""

tests = r"""
@main struct Tests {
    static func main() {
        var failures = 0
        func check(_ ok: Bool, _ name: String) {
            print(ok ? "PASS" : "FAIL", name, "range/text", field.ranges, field.texts)
            if !ok { failures += 1 }
        }
        let denied: [(String, AnyObject?, AXError, AnyObject?)] = [
            ("secure", "AXTextField" as NSString, .success, "AXSecureTextField" as NSString),
            ("secure area", "AXTextArea" as NSString, .success, "AXSecureTextField" as NSString),
            ("nil on success", "AXTextArea" as NSString, .success, nil),
            ("invalid type", "AXTextArea" as NSString, .success, NSNumber(value: 1)),
            ("empty", "AXTextArea" as NSString, .success, "" as NSString),
            ("unknown", "AXTextField" as NSString, .success, "AXUnknown" as NSString),
            ("timeout", "AXTextArea" as NSString, .cannotComplete, nil),
            ("invalid element", "AXTextArea" as NSString, .invalidUIElement, nil),
            ("error", "AXTextArea" as NSString, .failure, nil),
            ("missing role", nil, .noValue, nil),
            ("bad role", NSNumber(value: 2), .attributeUnsupported, nil),
            ("field unsupported", "AXTextField" as NSString, .attributeUnsupported, nil),
            ("field no value", "AXTextField" as NSString, .noValue, nil),
            ("inconsistent error", "AXTextArea" as NSString, .noValue, "AXSecureTextField" as NSString)
        ]
        for (name, role, status, subrole) in denied {
            field = AXUIElement()
            guard Selection.read(41) == field.text else { fatalError("safe control failed") }
            field.ranges = 0
            field.texts = 0
            field.role = role
            field.status = status
            field.subrole = subrole
            let blocked = Selection.read(41) == nil
            check(blocked && field.untouched, name)
        }
        for status: AXError in [.attributeUnsupported, .noValue, .success] {
            field = AXUIElement()
            field.status = status
            if status == .success {
                field.role = "AXTextField" as NSString
                field.subrole = "AXSearchField" as NSString
            }
            let result: String? = Selection.read(41)
            check(result == field.text && field.ranges == 1 && field.texts == 1, "allowed \(status)")
        }
        field = AXUIElement()
        field.owner = 42
        check(Selection.read(41) == nil && field.untouched, "wrong PID")
        field = AXUIElement()
        let original = Selection.read(41)
        field.text = "Đừng đốt tao."
        check(original == "Đừng đốt tôi." && Selection.read(41) == "Đừng đốt tao.", "changed selection")
        field.status = .success
        field.subrole = kAXSecureTextFieldSubrole as NSString
        field.ranges = 0
        field.texts = 0
        check(Selection.read(41) == nil && field.untouched, "secure after capture")
        let released = { [weak previous = field] in previous == nil }
        field = AXUIElement()
        check(released() && original == "Đừng đốt tôi.", "snapshot retains no field")
        if failures > 0 { exit(1) }
    }
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = Path(tmp) / "test-selection"
    subprocess.run(["xcrun", "swiftc", "-parse-as-library", "-module-cache-path",
                    str(Path(tmp) / "modules"), "-o", exe, "-"],
                   input=fake + selection + tests, text=True, check=True)
    raise SystemExit(subprocess.run([exe], timeout=15).returncode)
