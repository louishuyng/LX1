"""Compile with the fixture-only sink. Never launch the production binary."""
from pathlib import Path
import os
import plistlib
import shutil
import stat
import subprocess
import tempfile

app_folder = Path(__file__).resolve().parents[1] / "app"
source = [app_folder / "Uninstall.swift", app_folder / "Storage.swift"]
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    binary = root / "fixture"
    subprocess.run(["xcrun", "swiftc", "-parse-as-library", "-DUNINSTALL_TEST", *source, "-o", binary], check=True)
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
        if args[0] in ("move", "delete"):
            args = (*args, args[3] if reviewed is None else reviewed)
        out = subprocess.check_output([binary, *args], cwd=root, env={"SIMULATE": mode})
        assert out.endswith(b"\n") and out.count(b"\n") == 1
        return out[:-1].decode()

    def scan(mode=""):
        status, token, size, *sizes, bundle, wipes = call("scan", app, mode=mode).split("\t")
        assert bundle == identifier and wipes in ("0", "1")
        assert status == "ok" and len(token) == 64
        assert int(size) == 4 + info.stat().st_size
        return token, list(map(int, sizes))

    def alone(mode=""):
        """Muỗi may move this app and offers none of its files."""
        status, token, _, *sizes, bundle, _ = call("scan", app, mode=mode).split("\t")
        assert (status, sizes, bundle) == ("ok", ["-1"] * 5, "")
        return token

    metadata("dev.louishuyng.muoi")
    assert call("scan", app) == "denied"
    for name in ("com.apple.fake", "../x", "group.example.shared", "a..b"):
        metadata(name)
        alone()
    metadata(identifier)
    for path in ("Applications/Example.app", str(apps) + "/../Applications/Example.app", root):
        assert call("scan", path) == "denied"
    assert call("scan", app, mode="running") == "running"
    # Quitting only asks. The review starts once the app has gone.
    assert call("scan", app, mode="open") == "running"
    assert call("quit", app, mode="open").startswith("ok\t")
    assert call("quit", app, mode="running") == "running"
    assert app.exists()
    duplicate = apps / "Duplicate.app/Contents"
    duplicate.mkdir(parents=True)
    (duplicate / "Info.plist").write_bytes(info.read_bytes())
    assert scan()[1] == [-1] * 5
    duplicate.parent.rename(root / "unused")
    vendor = apps / "Vendor"
    vendor.mkdir()
    nested = vendor / "Another.app"
    (root / "unused").rename(nested)
    vendor.joinpath("loop").symlink_to(apps)
    assert scan()[1] == [-1] * 5
    nested.rename(root / "unused")
    nested.mkdir()
    assert scan()[1] == [-1] * 5
    (nested / "Contents").symlink_to(contents)
    assert scan()[1] == [-1] * 5
    (nested / "Contents").unlink()
    nested.rmdir()
    apps.chmod(0o500)
    assert call("move", app, scan()[0], "0") == "blocked"
    apps.chmod(0o000)
    assert call("scan", app) == "blocked"
    apps.chmod(0o700)
    assert app.exists() and not (root / "sink0").exists()
    for target in (app, info, executable):
        original = target.rename(root / "original")
        target.symlink_to(original)
        if target == app:
            assert call("scan", app) == "denied"
            os.chflags(app, stat.UF_HIDDEN, follow_symlinks=False)
            assert call("scan", app, mode="system") == "protected"
        else:
            alone()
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
    assert call("move", app, limited, "0") == "ok"
    assert incomplete.exists() and all(p.exists() for p in items)
    (root / "sink0").rename(app)
    incomplete.rmdir()
    token, sizes = scan()
    assert sizes == [0, 1, 2, 3, 4]
    # Two apps can share one identifier. Remove the reviewed one and keep the data of both.
    assert scan("registered")[1] == [-1] * 5
    assert call("move", app, token, "1", mode="stagedRegistered") == "changed"
    assert app.exists() and not (root / "sink0").exists()
    for twin in (apps / "Twin.app", nested):
        (root / "unused").rename(twin)
        for mode in ("", "twinRunning"):
            limited, sizes = scan(mode)
            assert sizes == [-1] * 5
            assert call("move", app, token, "1", mode=mode) == "changed"
            assert call("move", app, limited, "1", mode=mode) == "changed"
            assert app.exists()
            assert call("move", app, limited, "0", mode=mode) == "ok"
            assert not app.exists() and twin.exists() and all(p.exists() for p in items)
            (root / "sink0").rename(app)
        # macOS may run a quarantined app from a path of its own.
        for mode in ("running", "translocated"):
            assert call("move", app, limited, "0", mode=mode) == "running"
        twin.rename(root / "unused")
    assert scan()[1] == [0, 1, 2, 3, 4]
    # What is odd inside an app never stops its removal. Only its files stay.
    metadata("com.apple.fake")
    assert call("move", app, alone(), "0") == "ok"
    (root / "sink0").rename(app)
    info.rename(root / "info")
    assert call("scan", app, mode="running") == "running"
    assert call("move", app, alone(), "0") == "ok"
    (root / "sink0").rename(app)
    (root / "info").unlink()
    metadata(identifier)
    odd = contents / "odd"
    odd.mkdir()
    (odd / "file").write_bytes(b"")
    (odd / "file").chmod(0o666)
    (odd / "hard").hardlink_to(odd / "file")
    (odd / "closed").mkdir()
    (odd / "closed").chmod(0o000)
    odd.chmod(0o777)
    assert scan()[1] == [0, 1, 2, 3, 4]
    assert call("move", app, scan()[0], "0") == "ok"
    (root / "sink0").rename(app)
    (odd / "closed").chmod(0o700)
    odd.rename(root / "odd")
    app.rename(vendor / app.name)
    inside = vendor / app.name
    assert call("scan", inside).startswith("ok\t")
    inside.rename(app)
    # Finder asks for a password when this user may not move the app.
    app.chmod(0o500)
    token = scan()[0]
    for mode, answer in (("cancel", "cancelled"), ("noFinder", "blocked"), ("running", "running")):
        assert call("move", app, token, "2", mode=mode) == answer
        assert app.exists() and cache.exists() and not (root / "sink0").exists()
    assert call("move", app, token, "2", mode="swapFinder") == "partial"
    assert cache.exists() and not app.exists()
    (root / "sink0").rename(root / "swapped")
    (root / "original0").rename(app)
    app.chmod(0o500)
    assert call("move", app, scan()[0], "2") == "ok"
    assert not app.exists() and not cache.exists() and support.exists()
    (root / "sink0").rename(app)
    (root / "sink2").rename(cache)
    assert scan()[1] == [0, 1, 2, 3, 4]
    def app_only():
        status, review, _, *sizes, bundle, _ = call("scan", app, mode="verify").split("\t")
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

    # Deleting for good. The Trash of the fixture has to stay as it is.
    (root / "sink0").rename(app)
    trashed = sorted(root.glob("sink*"))
    for item in (cache, container, support):
        item.mkdir(parents=True, exist_ok=True)
        (item / "data").write_bytes(b"x")
    prefs.write_bytes(b"xx")
    outside = root / "outside"
    outside.mkdir()
    (outside / "mine").write_bytes(b"keep")
    (contents / "link").symlink_to(outside)
    (contents / "\u1ed3 name").write_bytes(b"")
    spare = root / "spare"
    shutil.copytree(app, spare, symlinks=True)

    def again():
        if (contents / "still").exists():
            (contents / "still").chmod(0o700)
        if app.exists():
            shutil.rmtree(app)
        shutil.copytree(spare, app, symlinks=True)

    def deletable():
        return call("scan", app).split("\t")[-1]

    def places():
        return app.exists(), cache.exists(), prefs.exists()

    assert deletable() == "1"
    # A password, a lock or a folder that nobody has looked into leaves only the Trash.
    app.chmod(0o500)
    assert deletable() == "0" and call("delete", app, scan()[0], "0") == "denied"
    app.chmod(0o700)
    os.chflags(info, stat.UF_IMMUTABLE)
    assert deletable() == "0" and call("delete", app, scan()[0], "0") == "denied"
    os.chflags(info, 0)
    (contents / "closed").mkdir(mode=0o000)
    assert deletable() == "0" and call("delete", app, scan()[0], "0") == "denied"
    (contents / "closed").rmdir()
    assert places() == (True, True, True)
    # A folder without the right to write is the user's own, so it can go.
    (contents / "still").mkdir()
    (contents / "still/file").write_bytes(b"")
    (contents / "still").chmod(0o500)
    token = scan()[0]
    for mask in ("-1", "32", "1x"):
        assert call("delete", app, token, mask) == "denied"
    assert call("delete", app, token, "2", mode="running") == "running"
    assert call("delete", app, "0" * 64, "2") == "changed"
    # What was swapped or changed after the review goes back and stays whole.
    assert call("delete", app, scan()[0], "0", mode="swap0") == "changed"
    assert (app / "replacement").is_file()
    app.rename(root / "swapped-app")
    (root / "original0").rename(app)
    assert call("delete", app, scan()[0], "0", mode="mutate0") == "changed"
    assert (app / "added").is_file() and executable.is_file()
    (app / "added").unlink()
    assert call("delete", app, scan()[0], "0", mode="fail0") == "failed" and executable.is_file()
    # Something new took the place, so both stay.
    assert call("delete", app, scan()[0], "0", mode="occupied0") == "recovery"
    recovery, = apps.glob("Muoi Recovery *")
    assert (app / "new").is_file() and (recovery / app.name / "Contents/MacOS/Example").is_file()
    app.rename(root / "occupied-app")
    (recovery / app.name).rename(app)
    recovery.rmdir()
    # A failure in the middle says which part has gone and puts the rest where it was.
    assert call("delete", app, scan()[0], "6", mode="tear0") == "partial\t0\t1"
    assert places() == (True, True, True)
    again()
    assert call("delete", app, scan()[0], "6", mode="tear2") == "partial\t1\t4"
    assert places() == (False, True, True)
    (cache / "data").write_bytes(b"x")
    again()
    assert call("delete", app, scan()[0], "6", mode="swap2") == "partial\t1\t0"
    assert (cache / "replacement").is_file()
    shutil.rmtree(cache)
    (root / "original2").rename(cache)
    again()
    assert call("delete", app, scan()[0], "6", mode="fail3") == "partial\t5\t0"
    assert places() == (False, False, True)
    # Killed in the middle, the rest waits in the holding folder.
    again()
    killed = subprocess.run([binary, "delete", app, scan()[0], "0", "0"], cwd=root, env={"SIMULATE": "kill0"})
    assert killed.returncode == 70 and not app.exists()
    recovery, = apps.glob("Muoi Recovery *")
    assert (recovery / app.name).exists()
    shutil.rmtree(recovery)
    again()
    assert call("delete", app, scan()[0], "4") == "ok"
    assert places() == (False, False, False) and support.exists() and container.exists()
    assert (outside / "mine").read_bytes() == b"keep"
    assert sorted(root.glob("sink*")) == trashed and not list(root.rglob("Muoi Recovery *"))
    print("uninstall fixtures passed")
