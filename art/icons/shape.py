"""Shapes on the 24x24 grid as distance fields, and their outlines as smooth SVG paths.

A shape is a grid of signed distances, negative inside. `k` is how far two shapes pull on each other
where they join: 0 is a hard corner, 3 is a neck of liquid.
"""
import math

import contourpy
import numpy as np

STEP = 0.05
AXIS = np.arange(-1, 25 + STEP / 2, STEP)
X, Y = np.meshgrid(AXIS, AXIS)


def circle(x, y, r):
    return np.hypot(X - x, Y - y) - r


def box(x0, y0, x1, y1, r=0.0):
    cx, cy, hw, hh = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    dx, dy = np.abs(X - cx) - hw, np.abs(Y - cy) - hh
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


def seg(x0, y0, x1, y1, r):
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - x0 - t * dx, Y - y0 - t * dy) - r


def line(points, r):
    return union(*[seg(*a, *b, r) for a, b in zip(points, points[1:])])


def arc(x, y, r, start, end, n=48):
    """Points on a circle, in degrees; 0 is to the right and 90 is down."""
    return [(x + r * math.cos(math.radians(start + (end - start) * i / n)), y + r * math.sin(math.radians(start + (end - start) * i / n))) for i in range(n + 1)]


def cone(x0, y0, r0, x1, y1, r1):
    """A round end of `r0` thinning to a round end of `r1`."""
    length = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    along = (X - x0) * ux + (Y - y0) * uy
    side = np.abs(-(X - x0) * uy + (Y - y0) * ux)
    b = (r0 - r1) / length
    a = math.sqrt(1 - b * b)
    k = -b * side + a * along
    out = side * a + along * b - r0
    out = np.where(k < 0, np.hypot(side, along) - r0, out)
    return np.where(k > a * length, np.hypot(side, along - length) - r1, out)


def drop(x, y, r, tall=2.3, tip=0.25):
    """A drop with its belly at `x`, `y` and its tip `tall` radii above."""
    return union(cone(x, y, r, x, y - tall * r, tip), circle(x, y, r), k=0.6 * r)


def union(*shapes, k=0.0):
    out = shapes[0]
    for s in shapes[1:]:
        if k == 0:
            out = np.minimum(out, s)
        else:
            h = np.maximum(k - np.abs(out - s), 0) / k
            out = np.minimum(out, s) - h * h * k / 4
    return out


def cut(shape, *holes, k=0.0):
    for h in holes:
        shape = -union(-shape, h, k=k)
    return shape


def both(a, b, k=0.0):
    return -union(-a, -b, k=k)


def grow(shape, by):
    return shape - by


def ring(shape, r):
    """The outline of a shape, `r` to each side."""
    return np.abs(shape) - r


def _bezier(points, t0, t1):
    chord = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
    t = chord / chord[-1]
    b = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]
    base = points[0] * (b[0] + b[1])[:, None] + points[-1] * (b[2] + b[3])[:, None]
    a0, a1, rest = b[1][:, None] * t0, b[2][:, None] * t1, points - base
    m = np.array([[np.sum(a0 * a0), np.sum(a0 * a1)], [np.sum(a0 * a1), np.sum(a1 * a1)]])
    v = np.array([np.sum(a0 * rest), np.sum(a1 * rest)])
    if abs(np.linalg.det(m)) < 1e-9:
        s = np.array([chord[-1] / 3] * 2)
    else:
        s = np.linalg.solve(m, v)
        if min(s) < 0.02 * chord[-1] or max(s) > chord[-1]:
            s = np.array([chord[-1] / 3] * 2)
    c0, c1 = points[0] + t0 * s[0], points[-1] + t1 * s[1]
    fit = points[0] * b[0][:, None] + c0 * b[1][:, None] + c1 * b[2][:, None] + points[-1] * b[3][:, None]
    miss = np.hypot(*(fit - points).T)
    return c0, c1, miss


def _fit(points, tangents, tol):
    c0, c1, miss = _bezier(points, tangents[0], -tangents[-1])
    if miss.max() < tol or len(points) < 9:
        return [(c0, c1, points[-1])]
    at = min(max(int(miss.argmax()), 4), len(points) - 5)
    return _fit(points[: at + 1], tangents[: at + 1], tol) + _fit(points[at:], tangents[at:], tol)


def _num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".").replace("-0.", "-.").removeprefix("0") if abs(v) >= 0.005 else "0"


def path(shape, tol=0.025):
    """The outline of a shape as closed cubic curves; holes run through `fill-rule="evenodd"`."""
    out = []
    for loop in contourpy.contour_generator(X, Y, shape).lines(0.0):
        p = loop[:-1]
        length = np.hypot(*np.diff(loop, axis=0).T).sum()
        if len(p) < 16 or length < 1.0:
            continue
        n = max(24, int(length / 0.06))
        along = np.r_[0, np.cumsum(np.hypot(*np.diff(loop, axis=0).T))]
        at = np.linspace(0, along[-1], n, endpoint=False)
        p = np.c_[np.interp(at, along, loop[:, 0]), np.interp(at, along, loop[:, 1])]
        tan = np.roll(p, -2, axis=0) - np.roll(p, 2, axis=0)
        tan /= np.hypot(*tan.T)[:, None]
        p, tan = np.r_[p, p[:1]], np.r_[tan, tan[:1]]
        d = f"M{_num(p[0][0])} {_num(p[0][1])}"
        marks = [round(i * n / 4) for i in range(5)]
        for a, b in zip(marks, marks[1:]):
            for c in _fit(p[a : b + 1], tan[a : b + 1], tol):
                d += "C" + " ".join(f"{_num(q[0])} {_num(q[1])}" for q in c)
        out.append(d + "Z")
    return "".join(out)


def fill(shape, ink="currentColor", alpha=None):
    tone = f' fill-opacity="{alpha}"' if alpha else ""
    return f'<path fill="{ink}"{tone} fill-rule="evenodd" d="{path(shape)}"/>'


def red(shape):
    return fill(shape, "var(--red)")


def stroke(d, w=1.5, ink="currentColor"):
    return f'<path fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'
