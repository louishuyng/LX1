"""A Chrome that is installed, without a window and without a package, for test_home.py, test_layout.py and pictures/web.py.
CHROME names a different one."""
import base64
import contextlib
import fcntl
import functools
import http.server
import io
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build  # noqa: E402

LATEST = {"tag_name": "v9.8.7", "draft": False, "prerelease": False}
# What a page plays is written down here, before its own scripts run.
LISTEN = ("window.heard = []; { const start = AudioBufferSourceNode.prototype.start;"
          "AudioBufferSourceNode.prototype.start = function (...a) { heard.push(this.buffer.duration); return start.apply(this, a); }; }")


def chrome():
    names = (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "google-chrome", "chromium", "chromium-browser")
    return next(filter(None, (shutil.which(n) for n in names if n)), None)


class Browser:
    """One tab of Chrome, over its debugging pipe. Every request goes through here: GitHub is invented, and what belongs
    to nobody we know is refused and written down."""

    def __init__(self, program, home):
        self.home, self.latest, self.asked, self.errors = home, LATEST, [], []
        self.folder, self.count, self.rest = tempfile.mkdtemp(), 0, b""
        pipes = os.pipe() + os.pipe()
        # Away from 3 and 4, which Chrome reads from and writes to.
        its, self.to, self.back, out = (fcntl.fcntl(fd, fcntl.F_DUPFD, 20) for fd in pipes)
        for fd in pipes:
            os.close(fd)

        def give():
            os.dup2(its, 3)
            os.dup2(out, 4)
        self.process = subprocess.Popen(
            [program, "--headless=new", "--mute-audio", "--no-first-run", "--disable-background-networking", "--remote-debugging-pipe",
             "--user-data-dir=" + self.folder, "about:blank"], preexec_fn=give, pass_fds=(3, 4), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.close(its)
        os.close(out)
        self.session = None
        tab = next(t for t in self.send("Target.getTargets")["targetInfos"] if t["type"] == "page")
        self.session = self.send("Target.attachToTarget", targetId=tab["targetId"], flatten=True)["sessionId"]
        for name in ("Page", "Runtime", "Log"):
            self.send(name + ".enable")
        self.send("Fetch.enable", patterns=[{"urlPattern": "*"}])
        self.send("Page.addScriptToEvaluateOnNewDocument", source=LISTEN)

    def send(self, method, **params):
        self.count += 1
        mine, said = self.count, {"id": self.count, "method": method, "params": params}
        if self.session:
            said["sessionId"] = self.session
        os.write(self.to, json.dumps(said).encode() + b"\0")
        end = time.time() + 30
        while time.time() < end:
            for got in self.hear(end - time.time()):
                if got.get("id") == mine:
                    if "error" in got:
                        raise AssertionError("%s: %s" % (method, got["error"]))
                    return got["result"]
        raise AssertionError("%s: no answer" % method)

    def hear(self, seconds):
        """What came in. Requests are answered on the way."""
        if not select.select([self.back], [], [], max(0, seconds))[0]:
            return []
        part = os.read(self.back, 1 << 20)
        if not part:
            raise OSError("Chrome is gone")
        *lines, self.rest = (self.rest + part).split(b"\0")
        out = []
        for line in lines:
            got = json.loads(line)
            out.append(got)
            if got.get("method") == "Fetch.requestPaused":
                self.answer(got["params"])
            elif got.get("method") == "Runtime.exceptionThrown":
                self.errors.append(got["params"]["exceptionDetails"]["exception"].get("description"))
            elif got.get("method") == "Log.entryAdded" and got["params"]["entry"]["level"] == "error":
                self.errors.append(got["params"]["entry"]["text"])
        return out

    def answer(self, asked):
        url = asked["request"]["url"]
        self.asked.append(url)
        if url.startswith((self.home, "blob:", "data:", "about:")):
            return self.post("Fetch.continueRequest", requestId=asked["requestId"])
        if url == build.RELEASE_API and self.latest:
            return self.post("Fetch.fulfillRequest", requestId=asked["requestId"], responseCode=200,
                             responseHeaders=[{"name": "Access-Control-Allow-Origin", "value": "*"}], body=base64.b64encode(json.dumps(self.latest).encode()).decode())
        return self.post("Fetch.failRequest", requestId=asked["requestId"], errorReason="BlockedByClient")

    def post(self, method, **params):
        """Without waiting for the answer, because something else waits already."""
        self.count += 1
        os.write(self.to, json.dumps({"id": self.count, "method": method, "params": params, "sessionId": self.session}).encode() + b"\0")

    def rests(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            self.hear(end - time.time())

    def js(self, text):
        got = self.send("Runtime.evaluate", expression=text, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in got:
            raise AssertionError("%s\n%s" % (text, got["exceptionDetails"].get("exception", {}).get("description")))
        return got["result"].get("value")

    def until(self, text, seconds=5):
        end = time.time() + seconds
        while not self.js(text):
            if time.time() > end:
                raise AssertionError("never true: " + text)
            self.rests(.05)

    def size(self, wide, high, sharp=2):
        phone = wide < 1000
        self.send("Emulation.setDeviceMetricsOverride", width=wide, height=high, deviceScaleFactor=sharp, mobile=phone)
        self.send("Emulation.setTouchEmulationEnabled", enabled=phone)

    def go(self, at="", calm=False, dark=False):
        self.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce" if calm else "no-preference"},
                                                          {"name": "prefers-color-scheme", "value": "dark" if dark else "light"}])
        self.asked, self.errors = [], []
        self.send("Page.navigate", url=self.home + at)
        self.until("location.href.startsWith(%s) && document.readyState === 'complete'" % json.dumps(self.home + at))

    def key(self, name, code, text=""):
        self.send("Input.dispatchKeyEvent", type="keyDown" if text else "rawKeyDown", key=name, code=name, windowsVirtualKeyCode=code, **({"text": text} if text else {}))
        self.send("Input.dispatchKeyEvent", type="keyUp", key=name, code=name, windowsVirtualKeyCode=code)

    def place(self, what):
        return self.js("(() => { const e = document.querySelector(%s); e.scrollIntoView({ block: 'center', behavior: 'instant' });"
                       "const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()" % json.dumps(what))

    def click(self, what):
        x, y = self.place(what)
        for kind in ("mousePressed", "mouseReleased"):
            self.send("Input.dispatchMouseEvent", type=kind, x=x, y=y, button="left", clickCount=1)

    def tap(self, what):
        x, y = self.place(what)
        self.send("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}])
        self.send("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])

    def swipe(self, what, across):
        """Step by step, because Chrome on Linux leaves the moves out of Input.synthesizeScrollGesture."""
        x, y = self.place(what)
        self.send("Input.dispatchTouchEvent", type="touchStart", touchPoints=[{"x": x, "y": y}])
        for step in range(1, 11):
            self.send("Input.dispatchTouchEvent", type="touchMove", touchPoints=[{"x": x + across * step / 10, "y": y}])
        self.send("Input.dispatchTouchEvent", type="touchEnd", touchPoints=[])

    def picture(self):
        """What the window shows now, as PNG."""
        return base64.b64decode(self.send("Page.captureScreenshot")["data"])

    def close(self):
        self.process.kill()
        self.process.wait()
        os.close(self.to)
        os.close(self.back)
        shutil.rmtree(self.folder, ignore_errors=True)


def start(case):
    """A browser with a fresh build of the site, for all tests of a class. Without Chrome they are skipped, but never on GitHub."""
    program = chrome()
    if not program:
        if os.environ.get("CI"):
            raise AssertionError("there is no Chrome, and these tests need one")
        raise unittest.SkipTest("there is no Chrome")
    there = served()
    home = there.__enter__()
    case.addClassCleanup(there.__exit__, None, None, None)
    try:
        case.browser = Browser(program, home)
    except OSError as e:
        if os.environ.get("CI"):
            raise
        raise unittest.SkipTest("Chrome may not start here: %s" % e)
    case.addClassCleanup(case.browser.close)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@contextlib.contextmanager
def served(days=dict):
    """The address of a fresh build of this checkout, on this Mac only. `days` gives the dates, and without it each is today."""
    folder, history = tempfile.mkdtemp(), build.history
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=folder))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    build.history = days
    try:
        home = "http://127.0.0.1:%d/" % server.server_port
        with contextlib.redirect_stdout(io.StringIO()):
            build.Site(home, folder).build()
        yield home
    finally:
        build.history = history
        server.shutdown()
        server.server_close()
        shutil.rmtree(folder, ignore_errors=True)
