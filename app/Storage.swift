import AppKit
import CryptoKit
import Foundation

// The part of the helper that Storage uses. It clears one thing at a time, so the panel can say how far it is and stop.

private let histories: Set<String> = [".git", ".hg", ".svn", ".jj"]
private let libraries = [".photoslibrary", ".aplibrary", ".musiclibrary", ".tvlibrary"]
// The folders of the apps Music and TV, and what they call the one with the files wherever it was moved to.
private let mediaFolders: Set<String> = ["Media.localized", "iTunes Media", "iTunes Music", "Music/Music", "Music/iTunes", "Movies/TV"]
// What the two put into that folder, which may also have a name that the user gave it.
private let mediaSigns: Set<String> = ["Automatically Add to Music.localized", "Automatically Add to TV.localized", "Automatically Add to iTunes.localized", "Automatically Add to iTunes"]
#if UNINSTALL_TEST
private let away = UInt32(simulation == "cloud" ? UF_HIDDEN : SF_DATALESS)
#else
private let away = UInt32(SF_DATALESS)
#endif
private let locks = UInt32(UF_IMMUTABLE | UF_APPEND | SF_IMMUTABLE | SF_APPEND | SF_RESTRICTED | SF_NOUNLINK)

// Only what Storage offers may go: inside these folders of Library, inside the two hidden caches it knows, below a
// folder in home, or a file that lies loose in home. On a drive that is everything but its hidden folders.
private func offered(_ path: String, folder: Bool) -> (yes: Bool, comesBack: Bool) {
    let parts = path.split(separator: "/", omittingEmptySubsequences: false).dropFirst().map(String.init)
    guard path.hasPrefix("/"), !parts.isEmpty, !parts.contains(where: { $0.isEmpty || $0 == "." || $0 == ".." }) else { return (false, false) }
    if path.hasPrefix("/Volumes/") { return (parts.count > 2 && !parts[2].hasPrefix("."), made(parts, in: "")) }
    guard path.hasPrefix(home + "/") else { return (false, false) }
    let below = path.dropFirst(home.count + 1).split(separator: "/").map(String.init)
    if below[0] == "Library" {
        guard below.count > 2 else { return (false, false) }
        return (["Caches", "Logs", "Developer"].contains(below[1]), true)
    }
    if below[0].hasPrefix(".") {
        let known = below.starts(with: [".npm", "_cacache"]) || below.starts(with: [".cargo", "registry"])
        return (known, true)
    }
    if below[0] == "Applications" { return (false, false) }
    return (below.count > 1 || !folder, made(below, in: home))
}

// A build puts copies of projects here, with a history that it makes again.
// Only the file of a project beside it tells a build from a folder that has its name.
private func made(_ parts: [String], in top: String) -> Bool {
    parts.indices.contains { i in
        guard let file = ["node_modules": "package.json", "target": "Cargo.toml"][parts[i]] else { return false }
        var s = stat()
        return lstat(([top] + parts[..<i] + [file]).joined(separator: "/"), &s) == 0 && s.st_mode & S_IFMT == S_IFREG
    }
}

private func keeps(_ name: String, in above: String) -> Bool {
    histories.contains(name) || libraries.contains(where: name.lowercased().hasSuffix) || mediaFolders.contains(name) || mediaFolders.contains(above + "/" + name)
}

private func isMedia(_ folder: String) -> Bool {
    var s = stat()
    return mediaSigns.contains { lstat(folder + "/" + $0, &s) == 0 }
}

// What one thing takes on the disk. `alone`: what comes back when only it goes. `copies`: how many share `id`.
private struct Space { var size: Int64, alone: Int64, id: UInt64, copies: UInt64, linked: Bool }

// `folder` and `name`: where the file is, for what macOS says about its copies.
private func space(_ s: stat, _ folder: Int32, _ name: [CChar]) -> Space {
    let size = Int64(s.st_blocks) * 512
    guard s.st_mode & S_IFMT == S_IFREG else { return Space(size: size, alone: size, id: 0, copies: 1, linked: false) }
    if s.st_nlink > 1 { return Space(size: size, alone: 0, id: s.st_ino, copies: UInt64(s.st_nlink), linked: true) }
    guard size > 0 else { return Space(size: size, alone: size, id: 0, copies: 1, linked: false) }
    var wants = attrlist()
    wants.bitmapcount = UInt16(ATTR_BIT_MAP_COUNT)
    wants.forkattr = UInt32(ATTR_CMNEXT_PRIVATESIZE | ATTR_CMNEXT_CLONEID | ATTR_CMNEXT_CLONE_REFCNT)
    // Length, then own bytes, number of the clone and how many there are, without gaps.
    var said = [UInt8](repeating: 0, count: 64)
    guard getattrlistat(folder, name, &wants, &said, said.count, UInt(FSOPT_NOFOLLOW | FSOPT_ATTR_CMN_EXTENDED)) == 0,
          said.withUnsafeBytes({ $0.loadUnaligned(as: UInt32.self) }) >= 24 else { return Space(size: size, alone: size, id: 0, copies: 1, linked: false) }
    let (own, id, count) = said.withUnsafeBytes {
        ($0.loadUnaligned(fromByteOffset: 4, as: Int64.self), $0.loadUnaligned(fromByteOffset: 12, as: UInt64.self), $0.loadUnaligned(fromByteOffset: 20, as: UInt32.self))
    }
    return Space(size: size, alone: min(max(own, 0), size), id: id, copies: UInt64(count), linked: false)
}

// What many things take together, when some share their space.
private struct Shared {
    var links: [UInt64: (left: UInt64, bytes: Int64)] = [:]
    var clones: [UInt64: (left: UInt64, bytes: Int64)] = [:]
    var bytes: Int64 = 0
    var free: Int64 = 0
    // Those that share with something, which may be in a folder that is looked at apart.
    var common: [Space] = []

    mutating func add(_ x: Space) {
        if x.linked {
            common.append(x)
            // Its space comes back when the last of its names goes.
            if let known = links[x.id] {
                links[x.id]!.left = known.left - 1
                if known.left == 1 { free += known.bytes }
                return
            }
            links[x.id] = (x.copies - 1, x.size)
            bytes += x.size
            return
        }
        bytes += x.size
        free += x.alone
        guard x.copies > 1, x.alone < x.size else { return }
        common.append(x)
        let known = clones[x.id] ?? (x.copies, x.size - x.alone)
        clones[x.id] = (known.left - 1, known.bytes)
        if known.left == 1 { free += known.bytes }
    }
}

extension Item {
    // Reads names, sizes and dates of everything in it, never what is in a file, and follows no link.
    init(stored path: String) throws { try self.init(stored: path, counting: nil) }

    fileprivate init(stored path: String, counting: ((stat, Int32, [CChar]) -> Void)?) throws {
        guard path.hasPrefix("/") else { throw Stop.denied }
        let parentPath = (path as NSString).deletingLastPathComponent
        let parent = try inspect(parentPath) { _, s in
            guard s.st_mode & S_IFMT == S_IFDIR, s.st_uid == getuid() else { throw Stop.denied }
            return s
        }
        var hash = SHA256()
        var top = stat()
        var total: Int64 = 0
        var open = true

        func visit(_ folder: Int32, _ name: [CChar], in above: String, depth: Int, history: Bool) throws {
            guard depth < 128 else { throw Stop.denied }
            var s = stat()
            guard fstatat(folder, name, &s, AT_SYMLINK_NOFOLLOW) == 0 else { throw refusal(.changed) }
            let holds = s.st_mode & S_IFMT == S_IFDIR
            // What is only in iCloud would be fetched by a look inside, and deleted there too.
            guard s.st_flags & away == 0 else { throw Stop.denied }
            // A disk that is mounted inside is not a part of it.
            guard s.st_dev == parent.st_dev, depth > 0 || s.st_uid == getuid(),
                  history || !(keeps(String(cString: name), in: above) || mediaSigns.contains(String(cString: name))) else { throw Stop.denied }
            if depth == 0 { top = s }
            if s.st_flags & locks != 0 { open = false }
            total += Int64(s.st_blocks) * 512
            // Renaming changes the dates of the thing itself, not of what is in it.
            let change = depth == 0 ? s.st_mtimespec : s.st_ctimespec
            let numbers = [Int64(depth), Int64(s.st_dev), Int64(bitPattern: s.st_ino), Int64(s.st_mode), s.st_size,
                           Int64(s.st_birthtimespec.tv_sec), Int64(s.st_birthtimespec.tv_nsec), Int64(change.tv_sec), Int64(change.tv_nsec)]
            numbers.withUnsafeBytes { hash.update(bufferPointer: $0) }
            if depth > 0 { name.withUnsafeBytes { hash.update(bufferPointer: $0) } }
            counting?(s, folder, name)
            guard holds else { return }
            if s.st_uid != getuid() { open = false }
            let fd = openat(folder, name, O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC)
            guard fd >= 0 else { throw refusal(.changed) }
            defer { close(fd) }
            var held = stat()
            guard fstat(fd, &held) == 0, identity(held) == identity(s) else { throw Stop.changed }
            for child in try names(fd).sorted(by: { $0.lexicographicallyPrecedes($1) }) {
                try visit(fd, child, in: String(cString: name), depth: depth + 1, history: history)
            }
        }

        let last = (path as NSString).lastPathComponent
        // The holding folder has the name of the thing in it, so what was asked about is what counts.
        let folder = parentPath.range(of: "/Muoi Recovery ", options: .backwards).map { String(parentPath[..<$0.lowerBound]) } ?? parentPath
        let around = folder.split(separator: "/").map(String.init)
        try inspect(path) { _, s in
            let kind = s.st_mode & S_IFMT
            let (yes, comesBack) = offered(folder + "/" + last, folder: kind == S_IFDIR)
            guard kind == S_IFDIR || kind == S_IFREG, yes, comesBack || !(zip([""] + around, around).contains(where: { keeps($1, in: $0) }) || around.indices.contains { isMedia("/" + around[...$0].joined(separator: "/")) }) else { throw Stop.denied }
            try inspect(parentPath, read: true) { fd, _ in
                try visit(fd, Array(last.utf8CString), in: around.last ?? "", depth: 0, history: comesBack)
            }
        }
        self.path = path
        sort = .stored
        bytes = total
        parentID = identity(parent)
        objectID = identity(top)
        change = "\(top.st_ctimespec.tv_sec):\(top.st_ctimespec.tv_nsec)"
        wipes = open
        tree = hash.finalize().map { String(format: "%02x", $0) }.joined()
    }

    fileprivate var token: String {
        SHA256.hash(data: Data(digest.utf8)).map { String(format: "%02x", $0) }.joined()
    }
}

// The app that has something open in each of the folders, or nothing. A cache also counts when its app is open.
private func users(_ paths: [String]) -> [String] {
    var found = [String](repeating: "", count: paths.count)
    let last = paths.map { ($0 as NSString).lastPathComponent.lowercased() }
    for app in NSWorkspace.shared.runningApplications {
        guard let id = app.bundleIdentifier?.lowercased(), let name = app.localizedName else { continue }
        for i in paths.indices where found[i].isEmpty && last[i] == id { found[i] = name }
    }
    var count = proc_listallpids(nil, 0)
    var pids = [pid_t](repeating: 0, count: Int(max(count, 0)) + 64)
    count = proc_listallpids(&pids, Int32(pids.count * MemoryLayout<pid_t>.stride))
    let mine = getpid()
    for pid in pids.prefix(Int(max(count, 0))) where pid > 0 && pid != mine {
        guard found.contains("") else { break }
        func mark(_ path: String) {
            for i in paths.indices where found[i].isEmpty && (path == paths[i] || path.hasPrefix(paths[i] + "/")) { found[i] = called(pid) }
        }
        let size = proc_pidinfo(pid, PROC_PIDLISTFDS, 0, nil, 0)
        guard size > 0 else { continue }
        var fds = [proc_fdinfo](repeating: proc_fdinfo(), count: Int(size) / MemoryLayout<proc_fdinfo>.stride + 16)
        let got = proc_pidinfo(pid, PROC_PIDLISTFDS, 0, &fds, Int32(fds.count * MemoryLayout<proc_fdinfo>.stride))
        for fd in fds.prefix(Int(max(got, 0)) / MemoryLayout<proc_fdinfo>.stride) where fd.proc_fdtype == UInt32(PROX_FDTYPE_VNODE) {
            var info = vnode_fdinfowithpath()
            if proc_pidfdinfo(pid, fd.proc_fd, PROC_PIDFDVNODEPATHINFO, &info, Int32(MemoryLayout.size(ofValue: info))) > 0 { mark(text(&info.pvip.vip_path)) }
        }
        var place = proc_vnodepathinfo()
        if proc_pidinfo(pid, PROC_PIDVNODEPATHINFO, 0, &place, Int32(MemoryLayout.size(ofValue: place))) > 0 { mark(text(&place.pvi_cdir.vip_path)) }
        mark(program(pid))
    }
    return found.map { $0.replacingOccurrences(of: "\t", with: " ").replacingOccurrences(of: "\n", with: " ") }
}

private func text<T>(_ chars: inout T) -> String {
    withUnsafeBytes(of: &chars) { String(decoding: $0.prefix(while: { $0 != 0 }), as: UTF8.self) }
}

private func program(_ pid: pid_t) -> String {
    var path = [CChar](repeating: 0, count: Int(4 * MAXPATHLEN))
    return proc_pidpath(pid, &path, UInt32(path.count)) > 0 ? String(cString: path) : ""
}

// The name of the app around a program, such as the browser around one of its helpers.
private func called(_ pid: pid_t) -> String {
    let path = program(pid)
    if let end = path.range(of: ".app/") { return (String(path[..<end.lowerBound]) as NSString).lastPathComponent }
    let name = (path as NSString).lastPathComponent
    return name.isEmpty ? "an app" : name
}

// A drive that was removed takes its folder in Volumes with it.
private func driveGone(_ path: String) -> Bool {
    #if UNINSTALL_TEST
    if simulation == "pulled9" { return true }
    #endif
    guard path.hasPrefix("/Volumes/") else { return false }
    var (drive, above) = (stat(), stat())
    let top = path.split(separator: "/").prefix(2).joined(separator: "/")
    return lstat("/" + top, &drive) != 0 || lstat("/Volumes", &above) != 0 || drive.st_dev == above.st_dev
}

private func status(_ error: Error, _ path: String) -> String {
    // It is in its holding folder there, which the user has to know once the drive is back.
    if case Stop.recovery = error { return Stop.recovery.rawValue }
    if driveGone(path) { return "gone" }
    switch error {
    case is MissingPath: return "missing"
    case is Torn: return "torn"
    case Stop.running: return "busy"
    case let stop as Stop: return stop.rawValue
    case let error as CocoaError where error.code == .featureUnsupported: return "far"
    case let error as CocoaError where [.fileWriteNoPermission, .fileReadNoPermission].contains(error.code): return "blocked"
    default: return "failed"
    }
}

// Several folders at once: reading what is in them is nearly all of the work.
private func look(_ paths: [String]) -> String {
    var seen = [(line: String, own: Shared)](repeating: ("", Shared()), count: paths.count)
    seen.withUnsafeMutableBufferPointer { slots in
        nonisolated(unsafe) let slots = slots
        DispatchQueue.concurrentPerform(iterations: paths.count) { i in
            var own = Shared()
            do {
                let item = try Item(stored: paths[i]) { s, fd, name in own.add(space(s, fd, name)) }
                slots[i] = ("ok\t\(item.token)\t\(own.bytes)\t\(own.free)", own)
            } catch { slots[i].line = status(error, paths[i]) + "\t-\t0\t0" }
        }
    }
    var all = Shared()
    for (_, own) in seen {
        // What shares with nothing counts as it is, and the rest once more with what it shares with.
        all.free += own.free
        for x in own.common { all.add(x) }
        all.free -= alone(own)
    }
    var lines = seen.map(\.line)
    let used = users(paths)
    for i in paths.indices where !used[i].isEmpty && lines[i].hasPrefix("ok") { lines[i] = "busy\t-\t0\t0" }
    return (lines + ["together\t\(all.free)"]).joined(separator: "\n")
}

// What the shared ones of a folder gave back when it was looked at by itself.
private func alone(_ own: Shared) -> Int64 {
    var again = Shared()
    for x in own.common { again.add(x) }
    return again.free
}

private func clear(_ path: String, _ token: String, wiping: Bool) -> String {
    var user = users([path])[0]
    guard user.isEmpty else { return "busy\t" + user }
    do {
        let item = try Item(stored: path)
        guard item.token == token else { throw Stop.changed }
        guard item.wipes || !wiping else { throw Stop.blocked }
        _ = try remove(item, 9, wiping: wiping) { held in
            user = users([held])[0]
            if !user.isEmpty { throw Stop.running }
        }
        return "ok"
    } catch Stop.running { return "busy\t" + user } catch { return status(error, path) }
}

func storage(_ args: [String]) throws -> String? {
    guard getuid() != 0, getuid() == geteuid(), let verb = args.first else { throw Stop.denied }
    // Nothing that this process opens may make iCloud fetch it.
    _ = setiopolicy_np(IOPOL_TYPE_VFS_MATERIALIZE_DATALESS_FILES, IOPOL_SCOPE_PROCESS, IOPOL_MATERIALIZE_DATALESS_FILES_OFF)
    let paths = Array(args.dropFirst())
    switch verb {
    case "uses" where !paths.isEmpty: return users(paths).joined(separator: "\n")
    case "look" where !paths.isEmpty: return look(paths)
    case "clear" where args.count == 4 && ["move", "delete"].contains(args[1]): return clear(args[2], args[3], wiping: args[1] == "delete")
    default: return nil
    }
}
