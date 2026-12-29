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
import CoreFoundation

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
let kAXStaticTextRole = "AXStaticText", kAXValueAttribute = "AXValue"
let kAXSearchFieldSubrole = "AXSearchField", kAXSecureTextFieldSubrole = "AXSecureTextField"
let kAXFocusedUIElementAttribute = "focused", kAXSelectedTextRangeAttribute = "range"
let kAXSelectedTextAttribute = "selection"

struct NSRunningApplication {
    init?(processIdentifier: Int32) {}
    var bundleIdentifier: String? { field.browser }
}
typealias AXTextMarker = NSNumber
final class AXTextMarkerRange: NSObject {
    let start, end: AXTextMarker
    init(_ start: AXTextMarker, _ end: AXTextMarker) { self.start = start; self.end = end }
}
func AXTextMarkerRangeGetTypeID() -> Int { 3 }
func AXTextMarkerRangeCopyStartMarker(_ r: AXTextMarkerRange) -> AXTextMarker { r.start }
func AXTextMarkerRangeCopyEndMarker(_ r: AXTextMarkerRange) -> AXTextMarker { r.end }
func AXTextMarkerRangeCreate(_ a: CFAllocator?, _ start: AXTextMarker, _ end: AXTextMarker) -> AXTextMarkerRange {
    AXTextMarkerRange(start, end)
}
final class AXUIElement: NSObject {
    var browser: String?
    var markers: AXTextMarkerRange?
    var first, last: AXUIElement?
    var role: AnyObject? = kAXTextAreaRole as NSString
    var status = AXError.attributeUnsupported
    var subrole: AnyObject?
    var editable: AnyObject? = kCFBooleanFalse
    var editableStatus = AXError.success
    var writable = false
    var writableStatus = AXError.success
    var timeoutStatus = AXError.success
    var span: NSRange?
    var ranges = 0, texts = 0
    var text = "Đừng đốt tôi."
    var owner: Int32 = 41
    var untouched: Bool { ranges == 0 && texts == 0 }
}
var field = AXUIElement()
func AXIsProcessTrusted() -> Bool { true }
func AXUIElementCreateApplication(_ pid: Int32) -> AXUIElement { field }
@discardableResult
func AXUIElementSetMessagingTimeout(_ f: AXUIElement, _ seconds: Float) -> AXError { f.timeoutStatus }
func AXUIElementIsAttributeSettable(_ f: AXUIElement, _ key: String, _ flag: inout DarwinBoolean) -> AXError {
    precondition(key == kAXValueAttribute)
    flag = DarwinBoolean(f.writable)
    return f.writableStatus
}
func AXUIElementGetPid(_ f: AXUIElement, _ pid: inout Int32) -> AXError { pid = f.owner; return .success }
func CFGetTypeID(_ obj: AnyObject) -> Int { obj is AXUIElement ? 1 : obj is AXValue ? 2 : obj is AXTextMarkerRange ? 3 : 0 }
func AXUIElementGetTypeID() -> Int { 1 }
func AXValueGetTypeID() -> Int { 2 }
func AXValueGetValue(_ v: AXValue, _ kind: Kind, _ span: inout NSRange) -> Bool { span = v.span; return true }

func AXUIElementCopyParameterizedAttributeValue(_ f: AXUIElement, _ key: String, _ arg: AnyObject, _ out: inout AnyObject?) -> AXError {
    switch key {
    case "AXUIElementForTextMarker": out = arg === f.markers?.start ? f.first : f.last
    case "AXTextMarkerRangeForUIElement": out = (arg as! AXUIElement).markers
    case "AXLengthForTextMarkerRange":
        let range = arg as! AXTextMarkerRange
        out = NSNumber(value: range.end.intValue - range.start.intValue)
    case "AXStringForTextMarkerRange":
        f.texts += 1
        let range = arg as! AXTextMarkerRange
        out = (f.text as NSString).substring(with: NSRange(location: range.start.intValue, length: range.end.intValue - range.start.intValue)) as NSString
    default: fatalError("unexpected parameter")
    }
    return .success
}
func AXUIElementCopyAttributeValue(_ f: AXUIElement, _ key: String, _ out: inout AnyObject?) -> AXError {
    switch key {
    case "AXSelectedTextMarkerRange": out = f.markers
    case "focused": out = f
    case "role": out = f.role
    case "subrole": out = f.subrole; return f.status
    case "AXEditable": out = f.editable; return f.editableStatus
    case "range": f.ranges += 1; out = AXValue(f.span ?? NSRange(location: 0, length: f.text.utf16.count))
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
        func aside() {
            field = AXUIElement()
            field.role = "AXGroup" as NSString
            field.browser = "at.studio.AsideBrowser"
            field.text = "Hello\nWorld"
            field.span = NSRange(location: 0, length: 6)
            field.markers = AXTextMarkerRange(0, 6)
            field.first = AXUIElement()
            field.last = AXUIElement()
            field.first!.markers = AXTextMarkerRange(0, 5)
            field.last!.markers = AXTextMarkerRange(6, 11)
            for node in [field, field.first!, field.last!] {
                node.editable = nil
                node.editableStatus = .noValue
                if node !== field { node.role = kAXStaticTextRole as NSString }
            }
        }
        aside()
        check(Selection.read(41) == "Hello" && field.texts == 1, "Aside paragraph boundary")
        field.last = field.first
        field.span = NSRange(location: 1, length: 3)
        field.markers = AXTextMarkerRange(1, 4)
        check(Selection.read(41) == "ell", "Aside partial leaf")
        aside(); field.browser = nil
        check(Selection.read(41) == nil && field.untouched, "unrecognized group")
        aside(); field.last!.owner = 42
        check(Selection.read(41) == nil && field.texts == 0, "foreign endpoint")
        aside(); field.first!.role = kAXTextFieldRole as NSString
        check(Selection.read(41) == nil && field.texts == 0, "input endpoint")
        aside(); field.first!.editable = kCFBooleanTrue; field.first!.editableStatus = .success
        check(Selection.read(41) == nil && field.texts == 0, "editable leaf")
        aside(); field.first!.markers = AXTextMarkerRange(0, 3)
        check(Selection.read(41) == nil && field.texts == 0, "intervening content")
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
        for role in ["AXWebArea", "AXDocument", "AXStaticText"] {
            field = AXUIElement()
            field.role = role as NSString
            field.text = "Mưa 🌧"
            check(Selection.read(41) == field.text, role)
            func reject(_ reason: String, _ configure: (AXUIElement) -> Void) {
                field = AXUIElement()
                field.role = role as NSString
                configure(field)
                check(Selection.read(41) == nil && field.untouched, role + " " + reason)
            }
            reject("secure") { $0.status = .success; $0.subrole = kAXSecureTextFieldSubrole as NSString }
            reject("unknown subrole") { $0.status = .success; $0.subrole = "AXUnknown" as NSString }
            reject("subrole timeout") { $0.status = .cannotComplete }
            reject("editable") { $0.editable = kCFBooleanTrue }
            reject("not boolean") { $0.editable = NSNumber(value: 0) }
            reject("missing") { $0.editable = nil }
            reject("unsupported") { $0.editableStatus = .attributeUnsupported }
            reject("stale false") { $0.editableStatus = .cannotComplete }
            reject("writable") { $0.writable = true }
            reject("unknown writability") { $0.writableStatus = .failure }
            reject("wrong owner") { $0.owner = 42 }
            reject("timeout setup") { $0.timeoutStatus = .failure }
        }
        for span in [NSRange(location: -1, length: 1), NSRange(location: 0, length: 0),
                     NSRange(location: 0, length: 16385)] {
            field = AXUIElement()
            field.role = "AXWebArea" as NSString
            field.span = span
            check(Selection.read(41) == nil && field.texts == 0, "invalid range")
        }
        field = AXUIElement()
        field.role = "AXDocument" as NSString
        field.text = String(repeating: "雨", count: 6000)
        check(Selection.read(41) == nil, "byte limit")
        field.text = "a\0b"
        check(Selection.read(41) == nil, "embedded NUL")
        field.text = "🌧"
        field.span = NSRange(location: 1, length: 1)
        check(Selection.read(41) == nil, "UTF-16 mismatch")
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
