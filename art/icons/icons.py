"""Twelve icons of Muỗi: solid shapes with a bite taken out, and blood sitting in the bite. Usage: icons.py OUT.json

They are pasted by hand into src/look/icon_art.blood, where "ai" is ART_ACCOUNT and "suggestions" is ART_SUGGEST.
"""
import json
import math
import sys

from shape import arc, both, box, circle, cone, cut, drop, fill, grow, line, red, seg, stroke, union


def slant(points):
    """Points of a chain drawn level round 0, 0, turned to run up to the right in the middle of the grid."""
    s = math.sqrt(0.5)
    return [(12 + (u + v) * s, 12 + (v - u) * s) for u, v in points]


def gear(k=0.5):
    """A gear of eight blunt teeth."""
    turns = [math.radians(45 * i) for i in range(8)]
    return union(circle(12, 12, 7.2), *[seg(12, 12, 12 + 8.2 * math.cos(a), 12 + 8.2 * math.sin(a), 1.8) for a in turns], k=k)


def g_lens(x, y, r, half):
    """The ring of a magnifying glass, open like a G."""
    return line(arc(x, y, r, -45, -347), half)


def link_half(side):
    ends = [(side * 2.1, -3.7)] + [(side * -x, y) for x, y in arc(-5.2, 0, 3.7, 270, 90)] + [(side * 2.1, 3.7)]
    return [(x, y) for x, y in ends]


def icons():
    k = 0.6

    def bitten(body, blood, gap=1.15):
        return fill(cut(body, grow(blood, gap), k=k)) + red(blood)

    chain = [line(slant(link_half(s)), 1.55) for s in (-1, 1)]
    vein = seg(*slant([(-2.7, 0)])[0], *slant([(2.7, 0)])[0], 1.25)
    chain_ink = cut(union(*[both(c, -grow(vein, 1.0), k=k) for c in chain]), seg(*slant([(0, -6)])[0], *slant([(0, 6)])[0], 0.8), k=k)
    hand = union(
        box(6.1, 11.2, 18.9, 21.9, 5.2),
        cone(8.3, 17.6, 2.4, 3.6, 12.2, 1.45),
        seg(7.5, 12.5, 7.5, 6.0, 1.3), seg(10.9, 12.5, 10.9, 3.4, 1.3), seg(14.3, 12.5, 14.3, 3.9, 1.3), seg(17.6, 13.5, 17.6, 7.0, 1.3), k=0.5)
    hand = cut(hand, *[seg(x, y, x, 11.3, 0.42) for x, y in ((9.2, 2), (12.6, 2), (15.95, 2))], k=0.3)
    a_shape = union(seg(3.6, 19.7, 8.1, 4.4, 1.5), seg(8.1, 4.4, 12.1, 18, 1.5), seg(5.4, 15, 10.8, 15, 1.1), k=0.4)
    tick = line([(15.4, 17.6), (17.7, 20.0), (20.9, 14.6)], 1.2)
    bar = seg(11.6, 10.4, 17.4, 10.4, 1.35)
    return {
        "general": bitten(gear(), drop(12, 13.1, 2.4, 2.1)),
        "look": fill(cut(circle(11.6, 12.4, 9.5), circle(17.0, 7.6, 7.8), k=k)) + red(circle(17.6, 7.2, 2.9)),
        "keys": bitten(cut(box(2, 3.4, 22, 20.6, 4.4), *[circle(x, 7.6, 1.05) for x in (6.6, 10.2, 13.8, 17.4)], *[circle(x, 11.5, 1.05) for x in (8.4, 12, 15.6)], k=0.2), seg(9.2, 16.1, 14.8, 16.1, 1.1), 0.95),
        "ai": fill(cut(union(box(3.6, 6.6, 20.4, 18.0, 5.4), line(arc(4.2, 8.0, 5.0, -5, -80), 0.95), line(arc(19.8, 8.0, 5.0, 185, 260), 0.95), k=0.8), circle(8.7, 12.0, 1.75), circle(15.3, 12.0, 1.75), grow(cone(12, 16.0, 1.3, 12, 21.35, 0.6), 1.0), k=0.4)) + red(cone(12, 16.0, 1.3, 12, 21.35, 0.6)),
        "suggestions": fill(cut(union(cone(12, 9.4, 7.4, 12, 17.0, 3.0), k=0), box(0, 17.4, 24, 25), grow(drop(12, 11.2, 2.0), 1.1), k=k)) + fill(box(8.9, 19.0, 15.1, 21.9, 1.4)) + red(drop(12, 11.2, 2.0)),
        "monitor": fill(cut(box(2, 3, 22, 21, 5.0), line([(5.6, 12.6), (8.4, 12.6), (10.5, 7.7), (13.6, 16.7), (15.3, 12.6)], 0.95), grow(circle(17.7, 12.6, 1.5), 0.9), k=0.4)) + red(circle(17.7, 12.6, 1.5)),
        "clipboard": bitten(cut(box(3.6, 4.0, 20.4, 22, 4.2), seg(8.2, 12.6, 15.8, 12.6, 0.95), seg(8.2, 16.9, 12.6, 16.9, 0.95), k=0.2), box(8, 2, 16, 7, 2.2), 1.1),
        "improve": bitten(a_shape, tick, 0.95),
        "google": fill(union(g_lens(10.4, 10.4, 6.7, 1.65), seg(16.0, 16.0, 20.2, 20.2, 1.75), k=1.0)) + red(bar),
        "links": fill(chain_ink) + red(vein),
        "force": bitten(hand, drop(12.4, 17.2, 1.9, 2.0), 1.0),
        "leader": stroke("M20.9 13a8.9 8.9 0 0 0-17.8 0a6.8 6.8 0 0 0 13.6 0a4.7 4.7 0 0 0-9.4 0a2.6 2.6 0 0 0 5.2 0", 2.2),
    }


if __name__ == "__main__":
    with open(sys.argv[1], "w") as f:
        json.dump(icons(), f, indent=1)
