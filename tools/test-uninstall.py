"""Compile with the fixture-only sink. Never launch the production binary."""
from pathlib import Path
import plistlib
import subprocess
import tempfile

source = Path(__file__).resolve().parents[1] / "app/Uninstall.swift"
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    binary = root / "fixture"
    subprocess.run(["xcrun", "swiftc", "-parse-as-library", "-DUNINSTALL_TEST", source, "-o", binary], check=True)
    apps = root / "Applications"
    apps.mkdir()
    app = apps / "Example.app"
    contents = app / "Contents"
    (contents / "MacOS").mkdir(parents=True)
    executable = contents / "MacOS/Example"
    executable.write_bytes(b"fake")
    executable.chmod(0o700)
    info = contents / "Info.plist"
    identifier = "org.example.fixture"

    def metadata(name):
        info.write_bytes(plistlib.dumps(dict(CFBundlePackageType="APPL",
                                             CFBundleExecutable="Example",
                                             CFBundleIdentifier=name)))

    def call(*args, mode="", reviewed=None):
        if args[0] == "move":
            args = (*args, args[3] if reviewed is None else reviewed)
        out = subprocess.check_output([binary, *args], cwd=root, env={"SIMULATE": mode})
        assert out.endswith(b"\n") and out.count(b"\n") == 1
        return out[:-1].decode()

    def scan():
        status, token, size, *sizes, bundle = call("scan", app).split("\t")
        assert bundle == identifier
        assert status == "ok" and len(token) == 64
        assert int(size) == 4 + info.stat().st_size
        return token, list(map(int, sizes))

    for name in ("dev.louishuyng.muoi", "com.apple.fake", "../x", "group.example.shared", "a..b"):
        metadata(name)
        assert call("scan", app) == "denied"
    metadata(identifier)
    for path in ("Applications/Example.app", str(apps) + "/../Applications/Example.app", root):
        assert call("scan", path) == "denied"
    assert call("scan", app, mode="running") == "running"
    duplicate = apps / "Duplicate.app/Contents"
    duplicate.mkdir(parents=True)
    (duplicate / "Info.plist").write_bytes(info.read_bytes())
    assert call("scan", app) == "denied"
    duplicate.parent.rename(root / "unused")
    vendor = apps / "Vendor"
    vendor.mkdir()
    nested = vendor / "Another.app"
    (root / "unused").rename(nested)
    vendor.joinpath("loop").symlink_to(apps)
    assert call("scan", app) == "denied"
    nested.rename(root / "unused")
    nested.mkdir()
    assert scan()[1] == [-1] * 5
    (nested / "Contents").symlink_to(contents)
    assert call("scan", app) == "denied"
    (nested / "Contents").unlink()
    nested.rmdir()
    assert call("scan", app, mode="registered") == "denied"
    assert call("move", app, scan()[0], "0", mode="stagedRegistered") == "denied"
    assert app.exists() and not (root / "sink0").exists()
    for target in (app, info, executable):
        original = target.rename(root / "original")
        target.symlink_to(original)
        assert call("scan", app) == "denied"
        target.unlink()
        original.rename(target)
    versions = contents / "Frameworks/Test.framework/Versions"
    (versions / "A").mkdir(parents=True)
    (versions / "Current").symlink_to("A")
    (versions / "loop").symlink_to(app)
    assert scan()[1] == [-1] * 5
    items = []
    for i, folder in enumerate(("Application Support", "Caches", "Preferences", "Logs", "Containers")):
        item = root / "Library" / folder / identifier
        item.parent.mkdir(parents=True)
        if i == 2:
            item = item.with_suffix(".fixture.plist")
            item.write_bytes(b"xx")
        else:
            item.mkdir()
            if i:
                (item / "data").write_bytes(b"x" * i)
        items.append(item)
    support, cache, prefs, logs, container = items
    neighbor = cache.with_name(identifier + ".beta")
    neighbor.mkdir()
    link = cache / "alias"
    link.symlink_to(neighbor)
    assert scan()[1][1] == -1
    link.unlink()
    link.hardlink_to(prefs)
    assert scan()[1] == [0, -1, -1, 3, 4]
    link.unlink()
    token, sizes = scan()
    assert sizes == [0, 1, 2, 3, 4]
    incomplete = apps / "Unrelated.app"
    incomplete.mkdir()
    limited, sizes = scan()
    assert sizes == [-1] * 5
    assert call("move", app, token, "1") == "changed"
    assert call("move", app, limited, "1") == "changed"
    assert call("scan", app, mode="registered") == "denied"
    (root / "unused").rename(nested)
    assert call("scan", app) == "denied"
    nested.rename(root / "unused")
    assert call("move", app, limited, "0") == "ok"
    assert incomplete.exists() and all(p.exists() for p in items)
    (root / "sink0").rename(app)
    incomplete.rmdir()
    assert scan()[1] == [0, 1, 2, 3, 4]
    def app_only():
        status, review, _, *sizes, bundle = call("scan", app, mode="verify").split("\t")
        assert bundle == identifier
        assert status == "ok" and sizes == ["-1"] * 5
        assert call("move", app, review, "1", mode="verify") == "changed"
        assert app.exists() and support.exists()

    app_only()
    frameworks = (contents / "Frameworks").rename(root / "frameworks")
    executable.write_bytes(binary.read_bytes())
    subprocess.run(["xcrun", "codesign", "--force", "--sign", "-", "--identifier",
                    identifier, app], check=True)
    subprocess.run(["xcrun", "codesign", "--verify", app], check=True)
    app_only()
    (contents / "_CodeSignature").rename(root / "signature")
    frameworks.rename(contents / "Frameworks")
    executable.write_bytes(b"fake")
    token = scan()[0]
    assert call("move", app, token, "31", mode="newSigner") == "changed"
    assert call("move", app, token, "31", mode="lostSigner") == "changed"
    assert app.exists() and all(p.exists() for p in items)
    for mask in ("-1", "32", "1x", "+2"):
        assert call("move", app, token, mask) == "denied"
    assert call("move", app, token, "0", mode="running") == "running"
    for mode, replacement in [("reinstall", app), ("reinstallElsewhere", apps / "Second.app"),
                              ("nested", nested)]:
        assert call("move", app, scan()[0], "2", mode=mode) == "partial"
        assert replacement.exists() and cache.exists() and not (root / "sink2").exists()
        replacement.rename(root / mode)
        (root / "sink0").rename(app)
    for mode in ("lateRegistered", "lateMutation"):
        assert call("move", app, scan()[0], "2", mode=mode) == "partial"
        assert (cache / "data").exists() and not (root / "sink2").exists()
        if mode == "lateMutation":
            assert (cache / "added").exists()
        (root / "sink0").rename(app)
    token = scan()[0]
    assert call("move", app, token, "31", reviewed="30") == "denied"
    assert call("move", app, token, "1", reviewed="32") == "denied"
    assert app.exists() and all(p.exists() for p in items)
    assert call("move", app, token, "31", mode="lateLaunch") == "partial"
    assert not app.exists() and all(p.exists() for p in items)
    (root / "sink0").rename(app)
    token = scan()[0]
    old = cache.parent.rename(root / "old")
    cache.parent.mkdir()
    (old / identifier).rename(cache)
    assert call("move", app, token, "2") == "changed"
    token = scan()[0]
    prefs.rename(root / "saved")
    prefs.write_bytes(b"xx")
    assert call("move", app, token, "4") == "changed"
    # Replace the final component after the helper has pinned the reviewed object.
    assert call("move", app, scan()[0], "0", mode="swap0") == "changed"
    assert (app / "replacement").is_file() and not (root / "sink0").exists()
    app.rename(root / "returned")
    (root / "original0").rename(app)
    assert call("move", app, scan()[0], "2", mode="swap2") == "partial"
    assert (cache / "replacement").is_file() and not (root / "sink2").exists()
    cache.rename(root / "returned-cache")
    (root / "original2").rename(cache)
    (root / "sink0").rename(app)
    assert call("move", app, scan()[0], "0", mode="occupied0") == "recovery"
    assert (app / "new").is_file() and not (root / "sink0").exists()
    recovery, = apps.glob("Muoi Recovery *")
    app.rename(root / "occupied")
    (recovery / app.name).rename(app)
    recovery.rmdir()
    assert call("move", app, scan()[0], "0", mode="mutate0") == "changed"
    assert (app / "added").is_file() and not (root / "sink0").exists()
    (app / "added").unlink()
    interrupted = subprocess.run([binary, "move", app, scan()[0], "0", "0"], cwd=root,
                                 env={"SIMULATE": "interrupt0"})
    assert interrupted.returncode == 70 and not app.exists()
    recovery, = apps.glob("Muoi Recovery *")
    (recovery / app.name).rename(app)
    recovery.rmdir()
    token = scan()[0]
    assert call("move", app, token, "31", mode="fail0") == "failed"
    assert app.exists() and all(p.exists() for p in items)
    token = scan()[0]
    assert call("move", app, token, "29", mode="fail4") == "partial"
    assert not app.exists() and not support.exists() and not prefs.exists()
    assert cache.exists() and logs.exists() and container.exists()
    (root / "sink0").rename(app)
    token = scan()[0]
    assert call("move", app, token, "1") == "changed"
    assert call("move", app, token, "18") == "ok"
    assert not app.exists() and not cache.exists() and not container.exists()
    assert logs.exists() and (old / neighbor.name).exists()
    (root / "sink0").rename(app)
    assert call("move", app, scan()[0], "0") == "ok"
    assert logs.exists()
    assert not list(root.rglob("Muoi Recovery *"))
    print("uninstall fixtures passed")
