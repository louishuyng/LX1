"""The films of draw.py: the sounds of the app under the frames that it drew."""
import array
import json
import subprocess as sp
import wave
from pathlib import Path

RATE = 44100
# One frame at 60 a second, in bytes of 16 bit sound.
FRAME = RATE // 60 * 2
# The dark page of the site. It shows in the round corners of a window.
GROUND = "0x111113"
# ffmpeg 9 takes the frames for straight alpha without it, which makes the round corners dark.
PREMULTIPLIED = "setparams=alpha_mode=premultiplied"
SOUNDS = Path(__file__).resolve().parents[2] / "app/sounds"
CUES = {
    "monitor": [(90, "move1")],
    "notes": [(i, "held") for i in (60, 76, 90, 112, 142, 158, 172)],
    "notes-vim": [(144, "delete"), (234, "turn"), (324, "held"), (432, "turn")],
    "open": [(i, "held") for i in (90, 144, 198)],
    "snippets": [(54, "turn"), (114, "open"), (138, "held"), (162, "held"), (198, "done")],
    "look-and-sound": [(54, "turn"), (120, "move1"), (162, "open"), (222, "done")],
    "updates": [(120, "move1")],
    "install": [(240, "turn")],
    "improve": [(96, "done")],
    "ask": [(i, "held") for i in range(24, 99, 5)] + [(120, "turn")],
    "translate": [(24, "open"), (48, "held"), (57, "held"), (66, "held"), (90, "turn"), (108, "held"), (117, "held"),
                  (126, "held"), (135, "held"), (144, "held"), (168, "turn"), (234, "done")],
    "case-converter": [*((i, "held") for i in range(36, 106, 5)), (120, "turn"), (192, "move1"), (204, "move2"), (252, "done")],
    "color-picker": [(48, "turn"), *((i, "held") for i in range(72, 114, 6)), (132, "turn"), (216, "open"), (264, "move1"), (276, "move2"), (312, "done")],
    "git-worktrees": [*((i, "held") for i in range(30, 96, 6)), (120, "turn"), (180, "move1"), (252, "done")],
    "json-tools": [(36, "held"), (90, "turn"), (222, "done")],
    "qr-code": [*((i, "held") for i in range(30, 126, 4)), (138, "turn")],
    "time-zones": [(30, "move1"), (54, "move2"), *((i, "held") for i in range(66, 116, 5)), (126, "move3"), *((i, "held") for i in range(136, 166, 6)),
                   (180, "turn"), (258, "move1"), (270, "move2"), (312, "done")],
    "unix-time": [(30, "move1"), *((i, "held") for i in range(42, 112, 5)), (126, "turn"), (204, "move1"), (264, "done")],
    "themes": [(42, "open"), (84, "move1"), (102, "held"), (144, "move2"), (162, "held"), (198, "move3"), (216, "held"), (258, "done")],
    "storage": [(54, "open"), (120, "open"), (192, "move1"), (222, "turn")],
}


def run(*args, **more):
    return sp.run([str(x) for x in args], check=True, stdout=sp.PIPE, **more).stdout


def resampled(data, rate):
    """16 bit mono sound at RATE."""
    if rate == RATE:
        return data
    return run("ffmpeg", "-v", "error", "-f", "s16le", "-ar", rate, "-ac", 1, "-i", "-", "-ar", RATE, "-f", "s16le", "-", input=data)


def cue(name):
    with wave.open(str(SOUNDS / (name + ".wav"))) as f:
        if f.getparams()[:2] != (1, 2):
            raise ValueError(name + ".wav is not 16 bit mono")
        return resampled(f.readframes(f.getnframes()), f.getframerate())


def cues(clip, ids):
    """When which sound starts. Without an entry in CUES, each change after a rest has one."""
    if clip in CUES:
        return CUES[clip]
    edges = [i for i in range(1, len(ids)) if ids[i] != ids[i - 1]]
    starts = [n for n, i in enumerate(edges) if i >= 12 and (n == 0 or i - edges[n - 1] >= 5)]
    typed = clip in ("calculator", "search", "google", "emoji", "reference-form")
    return [(edges[n], "held" if typed or n + 1 < len(edges) and edges[n + 1] - edges[n] <= 8 else "move%d" % (j % 3 + 1)) for j, n in enumerate(starts)]


def mixed(clip, ids):
    """The sound of the whole film."""
    out = bytearray(len(ids) * FRAME)
    for i, name in [(0, "intro" if clip == "install" else "show"), *cues(clip, ids)]:
        sound = cue(name)
        if i * FRAME + len(sound) > len(out):
            raise ValueError(f"{clip}: {name} at frame {i} is longer than the film")
        out[i * FRAME:i * FRAME + len(sound)] = sound
    return bytes(out)


def movie(clip, ids, frame, size, to):
    """Writes the film. `frame`: gives the pixels of an id, as BGRA with premultiplied alpha."""
    sound = to.with_suffix(".wav")
    with wave.open(str(sound), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        f.writeframes(mixed(clip, ids))
    wide = "%dx%d" % size
    look = (f"color={GROUND}:s={wide}:r=60[b];[0:v]{PREMULTIPLIED}[a];[b][a]overlay=format=rgb:shortest=1,scale=out_color_matrix=bt709:out_range=tv,"
            "format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[v]")
    with sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", wide, "-r", "60", "-i", "-", "-i", str(sound),
                   "-filter_complex", look, "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-threads", "4", "-preset", "fast", "-tune", "animation",
                   "-crf", "15", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(to)], stdin=sp.PIPE) as p:
        last = None
        for i in ids:
            if i != last:
                data, last = frame(i), i
            p.stdin.write(data)
        p.stdin.close()
        if p.wait():
            raise RuntimeError("ffmpeg failed for " + clip)
    v, a = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-of", "json", to))["streams"]
    if v["r_frame_rate"] != "60/1" or int(v["nb_frames"]) != len(ids) or abs(float(a["duration"]) - len(ids) / 60) >= .025:
        raise RuntimeError(f"{clip}: the film has not the length of its frames")
    peak = max(map(abs, array.array("f", run("ffmpeg", "-v", "error", "-i", to, "-map", "0:a", "-f", "f32le", "-"))))
    if not .001 < peak < 1:
        raise RuntimeError(f"{clip}: the loudest sound is {peak:.3f}")
