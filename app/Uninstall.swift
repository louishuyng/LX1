import AppKit
import CryptoKit
import Foundation
import Security

private let files = FileManager.default
#if UNINSTALL_TEST
private let home = files.currentDirectoryPath
private let roots = [home + "/Applications"]
private let simulation = ProcessInfo.processInfo.environment["SIMULATE"]
private let guarded = UInt32(simulation == "system" ? UF_HIDDEN : SF_RESTRICTED)
private var asked = false
#else
private let home = files.homeDirectoryForCurrentUser.path
private let roots = [home + "/Applications", "/Applications"]
private let guarded = UInt32(SF_RESTRICTED)
#endif

private struct MissingPath: Error {}

private enum Stop: String, Error {
    // `denied` is a check of ours, `blocked` is macOS refusing and `protected` is a part of macOS.
    case denied, blocked, protected, running, changed, cancelled, failed, recovery
}

private func refusal(_ rest: Stop = .denied) -> Stop {
    errno == EPERM || errno == EACCES ? .blocked : rest
}

// Reject aliases from case folding, path normalization and symlinks in any component.
private func inspect<T>(_ path: String, read: Bool = false,
                        _ body: (Int32, stat) throws -> T) throws -> T {
    let fd = open(path, (read ? O_RDONLY : O_EVTONLY) | O_NOFOLLOW_ANY | O_NONBLOCK | O_CLOEXEC)
    if fd < 0 && errno == ENOENT { throw MissingPath() }
    guard fd >= 0 else { throw refusal() }
    defer { close(fd) }
    var s = stat()
    var actual = [CChar](repeating: 0, count: Int(MAXPATHLEN))
    guard fstat(fd, &s) == 0, fcntl(fd, F_GETPATH, &actual) == 0,
          String(cString: actual).utf8.elementsEqual(path.utf8) else { throw Stop.denied }
    return try body(fd, s)
}

private func identity(_ s: stat) -> String {
    "\(s.st_dev):\(s.st_ino):\(s.st_birthtimespec.tv_sec):\(s.st_birthtimespec.tv_nsec)"
}

private func directory(_ path: String, allowRoot: Bool = false) throws -> stat {
    try inspect(path) { _, s in
        guard s.st_mode & S_IFMT == S_IFDIR,
              s.st_uid == getuid() || (allowRoot && s.st_uid == 0),
              s.st_mode & 0o002 == 0 else { throw Stop.denied }
        return s
    }
}

private func metadata(_ app: String) throws -> [String: Any] {
    try inspect(app + "/Contents/Info.plist", read: true) { fd, s in
        guard s.st_mode & S_IFMT == S_IFREG, s.st_nlink == 1,
              s.st_size > 0, s.st_size <= 4_194_304,
              let data = try FileHandle(fileDescriptor: fd, closeOnDealloc: false)
                .read(upToCount: Int(s.st_size)), data.count == s.st_size,
              let info = try PropertyListSerialization.propertyList(from: data, format: nil)
                as? [String: Any] else { throw Stop.denied }
        return info
    }
}

// Stops only for Muỗi itself, a part of macOS or a path that is not an app the panel lists.
// An app that is not `sound` may go to the Trash, but its identifier cannot name related files.
private func validate(_ app: String) throws -> (id: String, sound: Bool) {
    let name = (app as NSString).lastPathComponent
    let listed = roots.contains { root in
        guard app.hasPrefix(root + "/") else { return false }
        let parts = app.dropFirst(root.count + 1).split(separator: "/", omittingEmptySubsequences: false)
        return parts.count <= 2 && !parts.contains { $0.isEmpty || $0.hasPrefix(".") } &&
            !parts.dropLast().contains { $0.lowercased().hasSuffix(".app") }
    }
    guard getuid() != 0, getuid() == geteuid(), listed, name.hasSuffix(".app"),
          !["muoi.app", "muỗi.app"].contains(name.lowercased()),
          !name.unicodeScalars.contains(where: CharacterSet.controlCharacters.contains)
    else { throw Stop.denied }
    var entry = stat()
    if lstat(app, &entry) == 0 && entry.st_flags & guarded != 0 { throw Stop.protected }
    try inspect(app) { _, s in
        guard s.st_mode & S_IFMT == S_IFDIR else { throw Stop.denied }
    }
    guard let info = try? metadata(app) else { return ("", false) }
    let id = info["CFBundleIdentifier"] as? String ?? ""
    let executable = info["CFBundleExecutable"] as? String ?? ""
    guard !(id.lowercased() + ".").hasPrefix("dev.louishuyng.muoi."), executable.lowercased() != "muoi"
    else { throw Stop.denied }
    let runs = try? inspect(app + "/Contents/MacOS/" + executable) { _, s in
        s.st_mode & S_IFMT == S_IFREG && s.st_mode & 0o100 != 0 && s.st_size > 0
    }
    let sound = info["CFBundlePackageType"] as? String == "APPL" && id.utf8.count <= 249 &&
        id.wholeMatch(of: #/[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+/#) != nil &&
        !["com.apple.", "group."].contains(where: (id.lowercased() + ".").hasPrefix) &&
        !executable.contains("/") && !executable.contains("\0") && runs == true &&
        (try? directory(app, allowRoot: true)) != nil && (try? directory(app + "/Contents", allowRoot: true)) != nil
    return (id, sound)
}

// A valid Developer ID or Mac App Store signature is not proof of historical data ownership.
private func signer(_ app: String, _ id: String, rechecking: Bool = false) -> String? {
    #if UNINSTALL_TEST
    if simulation != "verify" {
        if rechecking && simulation == "lostSigner" { return nil }
        return simulation == "newSigner" ? "second" : "fixture"
    }
    #endif
    let rule = """
        identifier "\(id)" and anchor apple generic and
        (certificate leaf[field.1.2.840.113635.100.6.1.9] exists or
          (certificate 1[field.1.2.840.113635.100.6.2.6] exists and
           certificate leaf[field.1.2.840.113635.100.6.1.13] exists))
        """
    var code: SecStaticCode?
    var required: SecRequirement?
    var designated: SecRequirement?
    var details: CFDictionary?
    // Validate executable and sealed Info.plist offline, without walking resources.
    let flags = SecCSFlags(rawValue: kSecCSCheckAllArchitectures | kSecCSDoNotValidateResources)
    guard SecStaticCodeCreateWithPath(URL(fileURLWithPath: app) as CFURL, [], &code) == errSecSuccess,
          let code,
          SecRequirementCreateWithString(rule as CFString, [], &required) == errSecSuccess,
          let required,
          SecStaticCodeCheckValidity(code, flags, required) == errSecSuccess,
          SecCodeCopyDesignatedRequirement(code, [], &designated) == errSecSuccess,
          let designated, SecStaticCodeCheckValidity(code, flags, designated) == errSecSuccess,
          SecCodeCopySigningInformation(code, SecCSFlags(rawValue: kSecCSSigningInformation),
                                        &details) == errSecSuccess,
          let info = details as? [String: Any],
          info[kSecCodeInfoIdentifier as String] as? String == id,
          let team = info[kSecCodeInfoTeamIdentifier as String] as? String, !team.isEmpty,
          let hash = info[kSecCodeInfoUnique as String] as? Data, !hash.isEmpty
    else { return nil }
    return team + ":" + hash.base64EncodedString()
}

// An unknown path may be this app, which macOS can run from a random folder. A twin in Applications is not.
private func uses(_ owner: String?, _ path: String, _ app: String, _ id: String, _ twins: [String]) -> Bool {
    !twins.contains(path) && (owner?.lowercased() == id.lowercased() || path == app || path.hasPrefix(app + "/"))
}

// Asks as the Dock does, so an app can still offer to save. `checkUse` then says whether it has gone.
private func quit(_ app: String, _ id: String) throws {
    #if UNINSTALL_TEST
    asked = true
    #else
    let twins = try checkDuplicates(app, id).twins
    let open = NSWorkspace.shared.runningApplications.filter { uses($0.bundleIdentifier, $0.bundleURL?.path ?? "", app, id, twins) }
    for process in open { process.terminate() }
    let end = Date(timeIntervalSinceNow: 10)
    while open.contains(where: { !$0.isTerminated }) && Date() < end {
        RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.1))
    }
    #endif
}

private func checkUse(_ app: String, _ id: String, moved: Bool = false, original: String? = nil) throws -> Bool {
    var (complete, twins) = try checkDuplicates(original ?? app, id)
    if moved {
        var entry = stat()
        guard lstat(app, &entry) == -1, errno == ENOENT else { throw Stop.changed }
    }
    #if UNINSTALL_TEST
    var processes: [(id: String?, path: String)] = []
    if simulation == "running" || (simulation == "open" && !asked) || (original == home + "/sink0" && simulation == "lateLaunch") { processes = [(id, app)] }
    if simulation == "translocated" { processes = [(id, home + "/translocated/Example.app")] }
    if simulation == "twinRunning" { processes = twins.map { (id, $0) } }
    var matches = [app]
    if let original { matches.append(original) }
    if simulation == "registered" || (simulation == "stagedRegistered" && moved) ||
        (simulation == "lateRegistered" && moved &&
        !files.fileExists(atPath: home + "/Library/Caches/" + id)) {
        matches.append(home + "/unused")
    }
    #else
    let workspace = NSWorkspace.shared
    let processes = workspace.runningApplications.map { (id: $0.bundleIdentifier, path: $0.bundleURL?.path ?? "") }
    guard !CommandLine.arguments[0].hasPrefix(app + "/") else { throw Stop.denied }
    let matches = workspace.urlsForApplications(withBundleIdentifier: id).map(\.path)
    #endif
    if processes.contains(where: { uses($0.id, $0.path, app, id, twins) }) { throw Stop.running }
    // Launch Services can retain the absent source or follow the original into the Trash.
    for match in matches where !match.utf8.elementsEqual(app.utf8) {
        if let original, match.utf8.elementsEqual(original.utf8) { continue }
        complete = false
    }
    return complete
}

// Data may be shared with a twin or with an app that cannot be read, so neither is `complete`.
private func checkDuplicates(_ app: String, _ id: String) throws -> (complete: Bool, twins: [String]) {
    var complete = true
    var twins: [String] = []
    func visit(_ folder: String, depth: Int) throws {
        guard depth < 128 else { throw Stop.denied }
        try inspect(folder, read: true) { fd, _ in
            let copy = dup(fd)
            guard copy >= 0 else { throw Stop.denied }
            guard let stream = fdopendir(copy) else { close(copy); throw Stop.denied }
            defer { closedir(stream) }
            while true {
                errno = 0
                guard let entry = readdir(stream) else {
                    guard errno == 0 else { throw Stop.denied }
                    break
                }
                let length = Int(entry.pointee.d_namlen)
                guard let name = withUnsafeBytes(of: entry.pointee.d_name, {
                    String(bytes: $0.prefix(length), encoding: .utf8)
                }) else { throw Stop.denied }
                if name == "." || name == ".." { continue }
                let path = folder + "/" + name
                if path.utf8.elementsEqual(app.utf8) { continue }
                var s = stat()
                guard fstatat(fd, name, &s, AT_SYMLINK_NOFOLLOW) == 0 else { throw Stop.denied }
                if s.st_mode & S_IFMT != S_IFDIR { continue }
                if name.lowercased().hasSuffix(".app") {
                    guard let candidate = (try? metadata(path))?["CFBundleIdentifier"] as? String,
                          !candidate.isEmpty else {
                        // Keep looking for twins, but never offer shared data.
                        complete = false
                        continue
                    }
                    if candidate.lowercased() == id.lowercased() {
                        complete = false
                        twins.append(path)
                    }
                } else {
                    do { try visit(path, depth: depth + 1) } catch { complete = false }
                }
            }
        }
    }
    // Launch Services may not yet know about a newly copied bundle.
    for root in roots {
        var s = stat()
        if lstat(root, &s) != 0 && errno == ENOENT { continue }
        _ = try directory(root, allowRoot: true)
        try visit(root, depth: 0)
    }
    return (complete, twins)
}

private struct Item: Equatable {
    let path: String
    let bytes: Int64
    let parentID: String
    let objectID: String
    let change: String
    let tree: String
    var digest: String { "\(path):\(parentID):\(change):\(tree)" }

    init(_ path: String, regular: Bool = false, application: Bool = false) throws {
        let parent = try directory((path as NSString).deletingLastPathComponent, allowRoot: application)
        var hash = SHA256()
        var rootID = ""
        var rootChange = ""
        var total: Int64 = 0

        func visit(_ child: String, depth: Int) throws {
            guard depth < 128 else { throw Stop.denied }
            func record(_ s: stat) throws -> Bool {
                let folder = s.st_mode & S_IFMT == S_IFDIR
                // An app holds what its maker put there. Data must be plain files of this user.
                guard s.st_dev == parent.st_dev, depth != 0 || folder != regular,
                      application || (s.st_uid == getuid() && s.st_mode & 0o002 == 0 &&
                                      (folder || (s.st_mode & S_IFMT == S_IFREG && s.st_nlink == 1)))
                else { throw Stop.denied }
                if s.st_mode & S_IFMT == S_IFREG {
                    guard s.st_size >= 0, total <= Int64.max - s.st_size else { throw Stop.denied }
                    total += s.st_size
                }
                // Renaming changes the root's ctime, not its contents or its descendants.
                if depth == 0 {
                    rootID = identity(s)
                    rootChange = "\(s.st_ctimespec.tv_sec):\(s.st_ctimespec.tv_nsec)"
                }
                let change = depth == 0 ? s.st_mtimespec : s.st_ctimespec
                let stamp = "\(identity(s)):\(change.tv_sec):\(change.tv_nsec):\(s.st_mode):\(s.st_size)"
                hash.update(data: [0])
                hash.update(data: Data(child.utf8.dropFirst(path.utf8.count)))
                hash.update(data: Data("\0\(stamp)".utf8))
                return folder
            }
            var entry = stat()
            // The user may not be allowed to look into every folder of an app.
            if application && depth > 0 && lstat(child, &entry) == 0 &&
                (entry.st_mode & S_IFMT != S_IFDIR || access(child, R_OK | X_OK) != 0) {
                _ = try record(entry)
                return
            }
            if try inspect(child, { _, s in try record(s) }) {
                for name in try files.contentsOfDirectory(atPath: child).sorted() {
                    try visit(child + "/" + name, depth: depth + 1)
                }
            }
        }

        try visit(path, depth: 0)
        self.path = path
        bytes = total
        parentID = identity(parent)
        objectID = rootID
        change = rootChange
        tree = hash.finalize().map { String(format: "%02x", $0) }.joined()
    }
}

private let folders = ["Application Support", "Caches", "Preferences", "Logs", "Containers"]

private func related(_ id: String, _ index: Int) throws -> Item {
    let library = home + "/Library"
    _ = try directory(library)
    let path = library + "/" + folders[index] + "/" + id
    return try Item(path + (index == 2 ? ".plist" : ""), regular: index == 2)
}

private func sendToTrash(_ path: String, _ index: Int) throws -> String? {
    #if UNINSTALL_TEST
    if simulation == "fail\(index)" { throw Stop.failed }
    try files.moveItem(atPath: path, toPath: home + "/sink\(index)")
    return home + "/sink\(index)"
    #else
    var destination: NSURL?
    try files.trashItem(at: URL(fileURLWithPath: path), resultingItemURL: &destination)
    return destination?.path
    #endif
}

private func movable(_ path: String) -> Bool {
    access(path, W_OK) == 0 && access((path as NSString).deletingLastPathComponent, W_OK) == 0
}

private let finderScript = """
    on run argv
      try
        set target to (POSIX file (item 1 of argv)) as alias
        with timeout of 540 seconds
          tell application id "com.apple.finder" to set moved to (delete target) as alias
        end timeout
        return POSIX path of moved
      on error number n
        return n as text
      end try
    end run
    """

// Only Finder can ask for the password that moving this app takes, so the app cannot be staged.
// The caller has just checked it. What arrived in the Trash is checked against the review.
private func trashWithFinder(_ item: Item) throws -> String? {
    let answer: String
    #if UNINSTALL_TEST
    if simulation == "cancel" { answer = "-128" }
    else if simulation == "noFinder" { answer = "-1743" }
    else {
        chmod(item.path, 0o700)
        if simulation == "swapFinder" {
            try files.moveItem(atPath: item.path, toPath: home + "/original0")
            try files.createDirectory(atPath: item.path, withIntermediateDirectories: false)
        }
        try files.moveItem(atPath: item.path, toPath: home + "/sink0")
        answer = home + "/sink0/"
    }
    #else
    let task = Process()
    let output = Pipe()
    task.executableURL = URL(fileURLWithPath: "/usr/bin/osascript")
    task.arguments = ["-e", finderScript, item.path]
    task.environment = [:]
    task.standardInput = FileHandle.nullDevice
    task.standardOutput = output
    task.standardError = FileHandle.nullDevice
    try task.run()
    answer = String(decoding: output.fileHandleForReading.readDataToEndOfFile(), as: UTF8.self)
        .trimmingCharacters(in: .newlines)
    task.waitUntilExit()
    #endif
    var s = stat()
    if lstat(item.path, &s) == 0 {
        switch answer {
        case "-128": throw Stop.cancelled
        case "-1743": throw Stop.blocked
        default: throw Stop.failed
        }
    }
    guard answer.hasPrefix("/") else { return nil }
    let destination = answer.hasSuffix("/") ? String(answer.dropLast()) : answer
    if lstat(destination, &s) == 0 && identity(s) != item.objectID { throw Stop.changed }
    return destination
}

private func trash(_ item: Item, _ index: Int, beforeTrash: (String) throws -> Void) throws -> String? {
    let parent = (item.path as NSString).deletingLastPathComponent
    let name = (item.path as NSString).lastPathComponent
    let folder = "Muoi Recovery " + UUID().uuidString
    let stage = parent + "/" + folder
    let path = stage + "/" + name
    let flags = UInt32(RENAME_EXCL | RENAME_NOFOLLOW_ANY)
    return try inspect(parent) { source, original in
        guard identity(original) == item.parentID else { throw Stop.changed }
        return try inspect(item.path) { _, entry in
            guard identity(entry) == item.objectID else { throw Stop.changed }
            guard mkdirat(source, folder, 0o700) == 0 else { throw refusal() }
            // Never recursively remove a staging folder. If interrupted, the original
            // name and its containing directory remain visible beside the old path.
            defer { _ = unlinkat(source, folder, AT_REMOVEDIR) }
            return try inspect(stage) { target, dir in
                guard dir.st_uid == getuid(), dir.st_mode & 0o777 == 0o700 else { throw Stop.denied }
                #if UNINSTALL_TEST
                if simulation == "swap\(index)" {
                    try files.moveItem(atPath: item.path, toPath: home + "/original\(index)")
                    try files.createDirectory(atPath: item.path, withIntermediateDirectories: false)
                    try Data().write(to: URL(fileURLWithPath: item.path + "/replacement"))
                }
                #endif
                guard renameatx_np(source, name, target, name, flags) == 0 else { throw refusal(.changed) }
                do {
                    #if UNINSTALL_TEST
                    if simulation == "interrupt\(index)" { _exit(70) }
                    if simulation == "occupied\(index)" {
                        try files.createDirectory(atPath: item.path, withIntermediateDirectories: false)
                        try Data().write(to: URL(fileURLWithPath: item.path + "/new"))
                        throw Stop.failed
                    }
                    if simulation == "mutate\(index)" { try Data().write(to: URL(fileURLWithPath: path + "/added")) }
                    #endif
                    let held = try Item(path, regular: index == 3, application: index == 0)
                    guard held.parentID == identity(dir), held.tree == item.tree else { throw Stop.changed }
                    try beforeTrash(path)
                    #if UNINSTALL_TEST
                    if simulation == "lateMutation" && index == 2 {
                        try Data().write(to: URL(fileURLWithPath: path + "/added"))
                    }
                    #endif
                    guard try Item(path, regular: index == 3, application: index == 0) == held else { throw Stop.changed }
                    return try inspect(path) { _, last in
                        guard identity(last) == item.objectID else { throw Stop.changed }
                        return try sendToTrash(path, index)
                    }
                } catch {
                    guard renameatx_np(target, name, source, name, flags) == 0 else { throw Stop.recovery }
                    throw error
                }
            }
        }
    }
}

private func run(_ args: [String]) throws -> String {
    let moving = args.first == "move"
    guard moving ? args.count == 5 : args.count == 2 && ["scan", "quit"].contains(args.first)
    else { throw Stop.denied }
    let app = args[1]
    var mask = 0
    if moving {
        guard let value = Int(args[3]), (0..<32).contains(value), String(value) == args[3],
              let reviewed = Int(args[4]), (0..<32).contains(reviewed), String(reviewed) == args[4],
              value & ~reviewed == 0 else { throw Stop.denied }
        mask = value
    }
    let target = try validate(app)
    let id = target.id
    if args.first == "quit" { try quit(app, id) }
    let complete = try checkUse(app, id)
    let bundle = try Item(app, application: true)
    let identity = target.sound ? signer(app, id) : nil
    let items = folders.indices.map { !complete || identity == nil ? nil : try? related(id, $0) }
    let review = [id, String(target.sound), identity ?? "-", bundle.digest] + items.map { $0?.digest ?? "-" }
    let token = SHA256.hash(data: Data(review.joined(separator: ":").utf8))
        .map { String(format: "%02x", $0) }.joined()
    if !moving {
        return (["ok", token, String(bundle.bytes)] + items.map { String($0?.bytes ?? -1) } + [target.sound ? id : ""])
            .joined(separator: "\t")
    }

    let selected = folders.indices.filter { mask & (1 << $0) != 0 }
    guard token == args[2], selected.allSatisfy({ items[$0] != nil }),
          try validate(app) == target, try Item(app, application: true) == bundle
    else { throw Stop.changed }
    guard try checkUse(app, id) || selected.isEmpty else { throw Stop.changed }
    guard try validate(app) == target, !target.sound || signer(app, id, rechecking: true) == identity
    else { throw Stop.changed }
    let destination: String?
    do {
        if movable(app) {
            destination = try trash(bundle, 0) { staged in
                guard try checkUse(app, id, moved: true, original: staged) || selected.isEmpty else { throw Stop.changed }
            }
        } else {
            destination = try trashWithFinder(bundle)
        }
        #if UNINSTALL_TEST
        if simulation == "reinstall" || simulation == "reinstallElsewhere" || simulation == "nested" {
            let second = simulation == "nested" ? "/Vendor/Another.app" : "/Second.app"
            try files.copyItem(atPath: home + "/sink0", toPath: simulation == "reinstall" ? app : roots[0] + second)
        }
        #endif
    } catch Stop.recovery {
        throw Stop.recovery
    } catch {
        var s = stat()
        guard lstat(app, &s) == 0 else { return "partial" }
        throw error
    }
    do {
        for i in selected {
            guard let item = items[i], try related(id, i) == item else { return "partial" }
            guard try checkUse(app, id, moved: true, original: destination) else { return "partial" }
            _ = try trash(item, i + 1) { _ in
                guard try checkUse(app, id, moved: true, original: destination) else { throw Stop.changed }
            }
        }
    } catch Stop.recovery {
        throw Stop.recovery
    } catch {
        return "partial"
    }
    return "ok"
}

@main
struct MuoiUninstall {
    static func main() {
        do {
            print(try run(Array(CommandLine.arguments.dropFirst())))
        } catch is MissingPath {
            print(Stop.denied.rawValue)
        } catch let status as Stop {
            print(status.rawValue)
        } catch let error as CocoaError where [.fileWriteNoPermission, .fileReadNoPermission].contains(error.code) {
            print(Stop.blocked.rawValue)
        } catch {
            print("failed")
        }
    }
}
