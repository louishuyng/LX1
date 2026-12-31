"""What Storage clears, on invented files in a temporary folder. Never launch the production binary."""
from pathlib import Path
import os
import shutil
import socket
import stat
import subprocess
import tempfile
import time

app = Path(__file__).resolve().parents[1] / "app"
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    binary = root / "fixture"
    subprocess.run(["xcrun", "swiftc", "-parse-as-library", "-DUNINSTALL_TEST", app / "Uninstall.swift", app / "Storage.swift", "-o", binary], check=True)
    home = root / "home"
    home.mkdir()

    def call(*args, mode=""):
        done = subprocess.run([binary, *args], cwd=home, env={"SIMULATE": mode}, capture_output=True)
        assert done.returncode == 0, done
        return done.stdout.decode()[:-1].split("\n")

    def put(path, kb=8, *, at=None):
        file = (at or home) / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(os.urandom(kb * 1024))
        return file

    def look(*paths, mode=""):
        *lines, together = call("look", *paths, mode=mode)
        name, free = together.split("\t")
        assert name == "together" and len(lines) == len(paths)
        found = []
        for line in lines:
            status, token, size, alone = line.split("\t")
            assert (len(token) == 64) == (status == "ok")
            found.append((status, token, int(size), int(alone)))
        return found, int(free)

    def token(path):
        (one,), _ = look(path)
        assert one[0] == "ok", one
        return one[1]

    def clear(verb, path, mode="", reviewed=None):
        answer, = call("clear", verb, path, reviewed or token(path), mode=mode)
        return answer

    def is_whole():
        """Nothing is left in a holding folder."""
        return not list(home.rglob("Muoi Recovery *"))

    sink = home / "sink9"

    def unsink():
        shutil.rmtree(sink) if sink.is_dir() else sink.unlink()

    # Only what Storage offers is looked at, and what has to stay stays.
    cache = home / "Library/Caches/org.example.reader"
    put("Library/Caches/org.example.reader/a/b", 40)
    put("Library/Mail/box/message")
    put("Library/Preferences/org.example.reader.plist")
    put(".ssh/key/one")
    put(".npm/_cacache/data")
    put(".cargo/registry/src/x.git/HEAD")
    put("shop/.git/HEAD")
    put("shop/src/main.rs")
    put("shop/Cargo.toml", 1)
    put("shop/target/debug/.git/HEAD")
    put("shop/web/package.json", 1)
    put("shop/web/node_modules/next/.git/HEAD")
    put("notes/deep/Pictures.photoslibrary/original")
    put("Applications/Example.app/Contents/x")
    put("loose.zip")
    for path in ("Library", "Library/Caches", "Library/Mail/box", "Library/Mail/box/message", "Library/Preferences/org.example.reader.plist",
                 ".ssh", ".ssh/key", ".npm", ".cargo", "shop", "shop/.git", "shop/.git/HEAD", "notes", "notes/deep", "notes/deep/Pictures.photoslibrary",
                 "notes/deep/Pictures.photoslibrary/original", "Applications/Example.app", "shop/../loose.zip", "shop//src", "Shop/src"):
        (one,), _ = look(f"{home}/{path}")
        assert one[0] == "denied", (path, one)
    for path in ("/", "/etc/hosts", "/usr/bin", root / "fixture", "loose.zip", "/Applications", "/Users"):
        (one,), _ = look(path)
        assert one[0] == "denied", (path, one)
    for path in ("Library/Caches/org.example.reader", ".npm/_cacache", ".cargo/registry", "shop/src", "shop/src/main.rs", "shop/target",
                 "shop/web/node_modules", "loose.zip"):
        assert look(f"{home}/{path}")[0][0][0] == "ok", path
    assert look(home / "shop/none")[0][0][0] == "missing"

    # A clean-up moves exactly what was looked at.
    assert clear("move", cache) == "ok"
    assert not cache.exists() and (sink / "a/b").stat().st_size == 40 * 1024 and is_whole()
    sink.rename(cache)
    before = token(cache)
    put("Library/Caches/org.example.reader/a/c")
    assert clear("move", cache, reviewed=before) == "changed" and (cache / "a/c").exists() and not sink.exists()
    before = token(cache)
    (cache / "a/b").write_bytes(b"new")
    assert clear("delete", cache, reviewed=before) == "changed" and (cache / "a/b").read_bytes() == b"new"
    # The same name with a new file behind it is not what was looked at.
    zipped = home / "loose.zip"
    before = token(zipped)
    zipped.rename(root / "old")
    put("loose.zip")
    assert clear("delete", zipped, reviewed=before) == "changed" and zipped.exists()
    zipped.unlink()
    assert clear("move", zipped, reviewed=before) == "missing"

    # Swapped, changed or stopped in the middle: it goes back to its place.
    for verb in ("move", "delete"):
        before = token(cache)
        assert clear(verb, cache, mode="swap9") == "changed"
        assert (cache / "replacement").exists() and is_whole() and not sink.exists()
        shutil.rmtree(cache)
        (home / "original9").rename(cache)
        assert clear(verb, cache, mode="mutate9") == "changed" and (cache / "added").exists() and is_whole()
        (cache / "added").unlink()
        assert clear(verb, cache, mode="fail9") == "failed" and (cache / "a/b").exists() and is_whole()
        assert clear(verb, cache, mode="occupied9") == "recovery" and (cache / "new").exists()
        held, = home.rglob("Muoi Recovery *")
        assert (held / cache.name / "a/b").exists()
        shutil.rmtree(cache)
        (held / cache.name).rename(cache)
        held.rmdir()
    assert clear("delete", cache, mode="tear9") == "torn"
    assert cache.exists() and len([f for f in cache.rglob("*") if f.is_file()]) == 1 and is_whole()
    shutil.rmtree(cache)

    # A link is taken itself, never what it leads to. Sockets and pipes go too.
    kept = put("precious/file", 64)
    build = home / "shop/target"
    (build / "link").symlink_to(home / "precious")
    (build / "file-link").symlink_to(kept)
    os.mkfifo(build / "pipe")
    here = os.getcwd()
    os.chdir(build)
    with socket.socket(socket.AF_UNIX) as s:
        s.bind("socket")
    os.chdir(here)
    build.joinpath("read-only").mkdir()
    put("shop/target/read-only/x")
    build.joinpath("read-only").chmod(0o500)
    assert clear("delete", build) == "ok" and not build.exists() and kept.stat().st_size == 64 * 1024
    linked = home / "shop/linked"
    linked.symlink_to(home / "precious")
    assert look(linked)[0][0][0] == "denied"
    assert look(linked / "file")[0][0][0] == "denied"
    linked.unlink()

    # What macOS or its owner locked can go to the Trash only when macOS lets it, and never for good.
    locked = put("shop/build/locked").parent
    os.chflags(locked / "locked", stat.UF_IMMUTABLE)
    (one,), _ = look(locked)
    assert one[0] == "ok"
    assert clear("delete", locked) == "blocked" and (locked / "locked").exists()
    os.chflags(locked / "locked", 0)
    (locked / "shut").mkdir()
    (locked / "shut").chmod(0)
    assert look(locked)[0][0][0] == "blocked"
    (locked / "shut").chmod(0o700)
    (home / "shop").chmod(0o500)
    assert clear("move", locked) == "blocked" and locked.exists()
    (home / "shop").chmod(0o700)

    # A file with two names frees its space with the last of them, and so does a copy that shares it.
    one, two = put("a/one/big", 512).parent, home / "a/two"
    two.mkdir()
    os.link(one / "big", two / "big")
    (first, second), together = look(one, two)
    assert first[2] >= 512 * 1024 and first[3] < 64 * 1024 and second[3] < 64 * 1024
    assert 512 * 1024 <= together < 600 * 1024
    single, alone = look(one)
    assert alone == single[0][3]
    copy = home / "a/three"
    copy.mkdir()
    subprocess.run(["cp", "-c", put("a/four/big", 512), copy / "big"], check=True)
    (first, second), together = look(home / "a/four", copy)
    assert first[2] >= 512 * 1024
    if first[3] < 512 * 1024:
        assert first[3] < 64 * 1024 and 512 * 1024 <= together < 600 * 1024

    # A folder that only has the name of a build may be the user's own work, with the only copy of its history.
    for name in ("target", "node_modules"):
        put(f"plans/{name}/deep/.git/HEAD")
        for path in (f"plans/{name}", f"plans/{name}/deep", f"plans/{name}/deep/.git/HEAD"):
            assert look(home / path)[0][0][0] == "denied", path

    # Music and TV keep their files in folders of their own, on this Mac or on a drive.
    for path in ("Music/Music/Media.localized/Music/song.m4a", "Music/iTunes/iTunes Media/song.m4a", "Movies/TV/Media.localized/film.m4v", "moved/Media.localized/film.m4v"):
        file = put(path)
        while file != home:
            top = file.parent == home
            assert look(file)[0][0][0] == "denied" or top and file.name == "moved", file
            file = file.parent
    # Such a folder may have a name of its own. It stays, with what is in it and what is around it.
    for sign in ("Automatically Add to Music.localized", "Automatically Add to TV.localized", "Automatically Add to iTunes.localized", "Automatically Add to iTunes"):
        put(f"far/{sign}/x/{sign}/.keep")
        song = put(f"far/{sign}/x/Band/song.m4a")
        for path in (song, song.parent, song.parent.parent, song.parent.parent.parent, song.parent.parent / sign):
            assert look(path)[0][0][0] == "denied", path
    shutil.rmtree(home / "far")
    for path in ("Music/iTunes Music/song.m4a", "songs/iTunes Music/song.m4a"):
        assert look(put(path))[0][0][0] == "denied" and look((home / path).parent)[0][0][0] == "denied", path
    for path in ("songs/Automatically Add to Nothing/a", "Music/demo/take.wav", "Movies/trip/film.mov"):
        assert look(put(path).parent)[0][0][0] == "ok", path

    # What is only in iCloud would be fetched by a look, and deleted there too.
    os.chflags(put("notes/trip/away/page").parent, stat.UF_HIDDEN)
    for path in ("notes/trip", "notes/trip/away"):
        assert look(home / path)[0][0][0] == "ok" and look(home / path, mode="cloud")[0][0][0] == "denied", path
    assert clear("move", home / "notes/trip", mode="cloud") == "denied" and (home / "notes/trip/away/page").exists()

    # A drive that is pulled out after the thing went to its holding folder leaves it there.
    put("taken/film/a")
    assert clear("move", home / "taken/film", mode="pulled9") == "recovery"
    held, = (home / "taken").glob("Muoi Recovery *")
    assert (held / "film/a").exists()
    shutil.rmtree(home / "taken")

    # An app that has something open in it keeps it.
    held = home / "a/one/big"
    with open(held):
        user, nobody = call("uses", one, home / "shop/src")
        assert user and nobody == ""
        assert look(one)[0][0][0] == "busy"
        assert clear("move", one, reviewed="x").startswith("busy\t") and held.exists()
    assert call("uses", one) == [""]
    inside = subprocess.Popen(["/bin/sleep", "30"], cwd=one)
    try:
        assert call("uses", one) == ["sleep"]
    finally:
        inside.kill()
        inside.wait()

    # On a drive that was taken out nothing counts as cleared.
    assert look("/Volumes/muoi-no-such-drive/films/a.mov")[0][0][0] == "gone"
    assert clear("move", "/Volumes/muoi-no-such-drive/films/a.mov", reviewed="x") == "gone"

    # Killed in the middle, the thing keeps its name in a folder next to its place.
    before = token(one)
    done = subprocess.run([binary, "clear", "move", one, before], cwd=home, env={"SIMULATE": "interrupt9"})
    assert done.returncode == 70 and not one.exists()
    held, = home.rglob("Muoi Recovery *")
    assert held.parent == one.parent and (held / "one/big").exists()

    many = home / "many/node_modules"
    for i in range(200):
        folder = many / f"package-{i}"
        folder.mkdir(parents=True)
        for k in range(50):
            (folder / f"{k}.js").write_bytes(b"x")
    began = time.monotonic()
    assert clear("move", many) == "ok"
    print(f"storage fixtures passed, 10,000 files in {time.monotonic() - began:.1f} s")
