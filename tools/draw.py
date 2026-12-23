"""Draws the profile README's pictures: assets/cover.svg and assets/layer-*.svg.

    pip install fonttools brotli
    python3 tools/draw.py FONT_DIR

FONT_DIR holds two open fonts from Fontsource, as woff2 files:
dela-gothic-one-latin-400-normal and zen-kaku-gothic-new-latin-700-normal.
Text is written out as outlines, because GitHub blocks fonts inside pictures.
All motion is CSS, so it stops for anyone who has asked for reduced motion.
"""

import math
import random
import sys
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 1000

INK = "#0b0d17"
NAVY = "#141c44"
BLUE = "#234a8c"
TEAL = "#1fa3a8"
CORAL = "#f0644b"
YELLOW = "#ffc64a"
PAPER = "#f6eedc"


# ---------------------------------------------------------------- text

class Font:
    def __init__(self, path):
        self.f = TTFont(path)
        self.glyphs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm

    def width(self, s, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm

    def path(self, s, x, y, size, anchor="start"):
        if anchor == "middle":
            x -= self.width(s, size) / 2
        elif anchor == "end":
            x -= self.width(s, size)
        k = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in s:
            g = self.glyphs[self.cmap[ord(c)]]
            g.draw(TransformPen(pen, Transform(k, 0, 0, -k, x, y)))
            x += g.width * k
        return pen.getCommands()


DELA = ZEN = None


def text(s, x, y, size, fill=PAPER, font=None, anchor="start", extra=""):
    return f'<path d="{(font or ZEN).path(s, x, y, size, anchor)}" fill="{fill}" {extra}/>'


def title(s, x, y, size, fill=PAPER, shadow=INK, off=5, anchor="start"):
    """Poster lettering: an ink shadow set down and to the right."""
    d = DELA.path(s, x, y, size, anchor)
    return (f'<path d="{d}" transform="translate({off} {off})" fill="{shadow}" stroke="{shadow}" '
            f'stroke-width="7" stroke-linejoin="round"/><path d="{d}" fill="{fill}" stroke="{shadow}" '
            f'stroke-width="7" stroke-linejoin="round" paint-order="stroke"/>')


def caption(name, lines, x, y, size=54, fill=PAPER):
    out = title(name, x, y, size, fill)
    for i, line in enumerate(lines):
        yy = y + 46 + i * 36
        d = ZEN.path(line, x, yy, 27)
        out += (f'<path d="{d}" fill="{PAPER}" stroke="{INK}" stroke-width="6" '
                f'stroke-linejoin="round" paint-order="stroke"/>')
    return out


# ---------------------------------------------------------------- the page

class Page:
    def __init__(self, h, label, bg):
        self.h, self.label, self.bg = h, label, bg
        self.css, self.defs, self.body = [], [], []
        self.n = 0

    def id(self, p="i"):
        self.n += 1
        return f"{p}{self.n}"

    def add(self, *s):
        self.body += s

    def anim(self, frames, dur, timing="linear", delay=0, extra=""):
        """Returns a class that plays the keyframes, given as {percent: css}."""
        c = self.id("a")
        k = "".join(f"{p:g}%{{{v}}}" for p, v in frames.items())
        self.css.append(f"@keyframes {c}{{{k}}}.{c}{{animation:{c} {dur}s {timing} {delay}s infinite;{extra}}}")
        return c

    def scroll(self, art, dist, dur, period=W):
        """Repeats art along x and slides it left for ever; it must tile over the period."""
        c = self.anim({0: "transform:translateX(0)", 100: f"transform:translateX({-dist}px)"}, dur)
        i = self.id("t")
        self.defs.append(f'<g id="{i}">{art}</g>')
        return f'<g class="{c}"><use href="#{i}"/><use href="#{i}" x="{period}"/></g>'

    def light(self, color, x2, y2, near=.75, far=.12):
        """A beam's fill: bright at the lamp, faint at the far end."""
        i = self.id("l")
        self.defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{x2}" y2="{y2}">'
                         f'<stop stop-color="{color}" stop-opacity="{near}"/><stop offset="1" stop-color="{color}" stop-opacity="{far}"/></linearGradient>')
        return f"url(#{i})"

    def halftone(self, y0, y1, color, step=14, up=True):
        """Dots that grow from y0 to y1 until they meet, like a printed gradient."""
        rows = int((y1 - y0) / (step / 2))
        out = ""
        for r in range(rows):
            f = (r + 1) / rows if up else 1 - r / rows
            rad = f ** 0.8 * step * 0.52
            y = y0 + r * step / 2
            p = self.id("h")
            ox = step / 2 if r % 2 else 0
            self.defs.append(
                f'<pattern id="{p}" width="{step}" height="{step}" x="{ox}" y="{y:.1f}" patternUnits="userSpaceOnUse">'
                f'<circle cx="{step/2}" cy="{step/2}" r="{rad:.1f}" fill="{color}"/></pattern>')
            out += f'<rect y="{y:.1f}" width="{W}" height="{step}" fill="url(#{p})"/>'
        self.add(out)

    def save(self, name):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W}" height="{self.h}" '
               f'role="img" aria-label="{self.label}"><style>{"".join(self.css)}'
               f'@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
               f'<defs><clipPath id="page"><rect width="{W}" height="{self.h}"/></clipPath>{"".join(self.defs)}</defs>'
               f'<g clip-path="url(#page)"><rect width="{W}" height="{self.h}" fill="{self.bg}"/>{"".join(self.body)}</g></svg>')
        (OUT / name).write_text(svg)
        print(f"{name:26}{len(svg)/1024:7.0f} KB")


# ---------------------------------------------------------------- scenery

def ridge(base, amp, seed, fill, depth=400, rough=0.35):
    """A mountain line whose ends meet, so it can scroll."""
    rnd = random.Random(seed)
    waves = [(k, rnd.uniform(0.5, 1) / k ** 0.9, rnd.uniform(0, 6.28)) for k in (1, 2, 3, 5, 8, 13)]
    pts = []
    for i in range(0, W + 1, 10):
        t = i / W * 2 * math.pi
        y = sum(a * abs(math.sin(k * t / 2 + p)) if k % 2 == 0 else a * math.sin(k * t + p) * rough for k, a, p in waves)
        pts.append(f"{i},{base - amp * y:.0f}")
    first = pts[0].split(",")[1]
    return f'<path d="M0,{base+depth}L{"L".join(pts)}L{W+2},{first}V{base+depth}z" fill="{fill}"/>'


def grass(y, n, hmin, hmax, fill, seed):
    rnd = random.Random(seed)
    d = ""
    for _ in range(n):
        x, h, lean = rnd.uniform(8, W - 8), rnd.uniform(hmin, hmax), rnd.uniform(-10, 16)
        d += f"M{x:.0f},{y+4}q{lean*.2:.0f},{-h*.6:.0f} {lean:.0f},{-h:.0f}q{4-lean*.4:.0f},{h*.5:.0f} {5-lean:.0f},{h:.0f}z"
    return f'<path d="{d}" fill="{fill}"/>'


def stars(p, n, y1, seed, y0=8):
    rnd = random.Random(seed)
    groups = [p.anim({0: "opacity:1", 50: "opacity:.25", 100: "opacity:1"}, d, "ease-in-out") for d in (3.1, 4.3, 5.7)]
    for g in groups:
        d = ""
        for _ in range(n // 3):
            x, y, r = rnd.uniform(0, W), rnd.uniform(y0, y1), rnd.choice((1.2, 1.6, 2.4))
            d += f"M{x-r:.0f},{y:.0f}a{r},{r} 0 1,0 {2*r},0a{r},{r} 0 1,0 {-2*r},0"
        p.add(f'<path class="{g}" d="{d}" fill="{PAPER}"/>')


# ---------------------------------------------------------------- the robots

def ik(x, y, l1, l2):
    """Hip and knee angles, in degrees, that put the foot at x, y; the knee points back."""
    d = min(math.hypot(x, y), l1 + l2 - 0.5)
    a = math.atan2(-x, y)
    hip = a + math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))
    knee = math.acos((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)) - math.pi
    return math.degrees(hip), math.degrees(knee)


STRIDE, LEG, STAND = 27, 50, 84


def dog(p, x, y, k=1.0, cycle=0.9, body=PAPER, accent=TEAL):
    """A trotting quadruped facing right, its feet on y. Ground must slide 4*STRIDE*k per cycle."""
    def leg(hx, phase, near):
        hips, knees = {}, {}
        for i in range(17):
            t = (i / 16 + phase) % 1
            if t < 0.5:
                fx, fy = STRIDE * (1 - 4 * t), STAND
            else:
                s = (t - 0.5) * 2
                fx, fy = -STRIDE * math.cos(math.pi * s), STAND - 24 * math.sin(math.pi * s)
            h, n = ik(fx, fy, LEG, LEG)
            hips[i / 16 * 100] = f"transform:rotate({h:.1f}deg)"
            knees[i / 16 * 100] = f"transform:rotate({n:.1f}deg)"
        ch, cn = p.anim(hips, cycle), p.anim(knees, cycle)
        col = body if near else "#8d93a8"
        h0, n0 = hips[0].split(":")[1], knees[0].split(":")[1]
        h0, n0 = h0.replace("deg", ""), n0.replace("deg", "")
        return (f'<g transform="translate({hx} 0)"><g class="{ch}" transform="{h0}">'
                f'<g transform="translate(0 {LEG})"><g class="{cn}" transform="{n0}">'
                f'<path d="M-5,-4L6,-4L3,{LEG-4}L-3,{LEG-4}z" fill="{INK}" stroke="{INK}" stroke-width="7" stroke-linejoin="round"/>'
                f'<path d="M-5,-4L6,-4L3,{LEG-4}L-3,{LEG-4}z" fill="{col}"/><circle cy="{LEG-3}" r="6" fill="{INK}"/></g></g>'
                f'<path d="M-11,-6L11,-6L7,{LEG}L-7,{LEG}z" fill="{col}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
                f'<circle cy="{LEG}" r="7" fill="{INK}"/></g>'
                f'<circle r="15" fill="{INK}"/><circle r="8" fill="{accent if near else "#5d6379"}"/></g>')

    bob = p.anim({0: "transform:translateY(0)", 25: "transform:translateY(-4px)", 50: "transform:translateY(0)",
                  75: "transform:translateY(-4px)", 100: "transform:translateY(0)"}, cycle, "ease-in-out")
    trunk = (f'<path d="M-92,-20L-84,-34L70,-36L88,-24L88,8L74,16L-80,16L-92,6z" fill="{body}" stroke="{INK}" '
             f'stroke-width="5" stroke-linejoin="round"/>'
             f'<path d="M-60,-34L-52,-46L30,-46L38,-35z" fill="{accent}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
             f'<path d="M-70,-8H52" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M84,-30L112,-36L132,-22L132,-2L112,8L84,2z" fill="{body}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
             f'<path d="M112,-27L133,-24L133,-6L112,-4z" fill="{INK}"/><circle cx="123" cy="-15" r="5" fill="{YELLOW}"/>')
    return (f'<g transform="translate({x} {y-(STAND+3)*k:.1f}) scale({k})">'
            f'{leg(-58, .5, False)}{leg(62, 0, False)}<g class="{bob}">{trunk}</g>{leg(-66, 0, True)}{leg(54, .5, True)}</g>')


def drone(p, x, y, k=1.0, accent=CORAL):
    hover = p.anim({0: "transform:translate(0,0) rotate(-1.5deg)", 50: "transform:translate(6px,-12px) rotate(1.5deg)",
                    100: "transform:translate(0,0) rotate(-1.5deg)"}, 4.2, "ease-in-out")
    spin = p.anim({0: "transform:scaleX(1)", 50: "transform:scaleX(.12)", 100: "transform:scaleX(1)"}, 0.16)

    def rotor(rx, ry, back):
        c = "#8d93a8" if back else PAPER
        return (f'<g transform="translate({rx} {ry})"><path d="M-6,0H6V18H-6z" fill="{INK}"/>'
                f'<ellipse rx="46" ry="6" fill="{c}" opacity=".35"/><g class="{spin}"><ellipse rx="46" ry="4.5" fill="{c}" stroke="{INK}" stroke-width="3"/></g>'
                f'<circle r="5" fill="{INK}"/></g>')

    return (f'<g transform="translate({x} {y}) scale({k})"><g class="{hover}">{rotor(-62,-30,True)}{rotor(66,-30,True)}'
            f'<path d="M-104,-6L-20,2L20,2L104,-6" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-104,-6L-20,2L20,2L104,-6" fill="none" stroke="{PAPER}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M-42,-12L-28,-26L28,-26L42,-12L34,16L-34,16z" fill="{accent}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-24,-26L-16,-34L16,-34L24,-26z" fill="{PAPER}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M-30,16L-44,38M30,16L44,38M-56,38H-32M32,38H56" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
            f'<circle cy="18" r="13" fill="{INK}"/><circle cy="20" r="6" fill="{YELLOW}"/>'
            f'{rotor(-108,-22,False)}{rotor(108,-22,False)}</g></g>')


def figure(limbs, head, fill=PAPER, belt=None):
    """A small figure from its limbs, inked first and then filled."""
    d = "".join(limbs)
    out = (f'<path d="{d}" stroke="{INK}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
           f'<circle cx="{head[0]}" cy="{head[1]}" r="13" fill="{INK}"/>'
           f'<path d="{d}" stroke="{fill}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
           f'<circle cx="{head[0]}" cy="{head[1]}" r="9" fill="{fill}"/>')
    return out + (f'<path d="{belt}" stroke="{CORAL}" stroke-width="5" stroke-linecap="round" fill="none"/>' if belt else "")


def waver(p, x, y, k, pace, flip=False):
    """Someone in the rubble, waving at the drone at their own pace."""
    arm = p.anim({0: "transform:rotate(-8deg)", 50: "transform:rotate(26deg)", 100: "transform:rotate(-8deg)"}, pace, "ease-in-out", -pace * .4)
    body = figure(["M0,-42V-22L-8,0", "M0,-22L9,0", "M0,-38L-13,-24"], (0, -55))
    up = (f'<g transform="translate(0 -38)"><g class="{arm}"><path d="M0,0L14,-20" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
          f'<path d="M0,0L14,-20" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/></g></g>')
    return f'<g transform="translate({x} {y}) scale({-k if flip else k} {k})">{up}{body}</g>'


def fighter(p, x, y, k):
    """Bounces in a fighting stance, then throws a high kick."""
    dur = 3.2
    poses = (
        (figure(["M0,-42V-22L-15,-10L-13,0", "M0,-22L13,-12L16,0", "M0,-38L9,-30L17,-41", "M0,-38L-5,-28L7,-26"], (1, -56), belt="M-4,-24H5"),
         {0: 1, 58: 0, 84: 1}),
        (figure(["M-4,-42L0,-23L-3,-11L-1,0", "M0,-23L15,-31L9,-15", "M-4,-39L6,-33L12,-41", "M-4,-39L-12,-29"], (-5, -56), belt="M-4,-24H4"),
         {0: 0, 58: 1, 63: 0, 78: 1, 84: 0}),
        (figure(["M-13,-39L0,-24L-3,-11L-1,0", "M0,-24L38,-54", "M-13,-37L-2,-43", "M-13,-37L-24,-27"], (-19, -51), belt="M-4,-28L3,-22")
         + f'<path d="M20,-8A52,52 0 0,0 46,-44" stroke="{YELLOW}" stroke-width="6" stroke-linecap="round" fill="none"/>',
         {0: 0, 63: 1, 78: 0}),
    )
    out = ""
    for i, (art, keys) in enumerate(poses):
        f = {t: f"opacity:{v}" for t, v in keys.items()}
        f[100] = f"opacity:{list(keys.values())[-1]}"
        out += f'<g class="{p.anim(f, dur, "step-end")}" opacity="{keys[0]}">{art}</g>'
    hop = p.anim({0: "transform:translateY(0)", 50: "transform:translateY(-4px)", 100: "transform:translateY(0)"}, .4, "ease-in-out")
    return f'<g transform="translate({x} {y}) scale({k})"><g class="{hop}">{out}</g></g>'


def hiker(p, x, y, k, cycle):
    """Walks along behind the robot with a pack and a stick."""
    def swing(a, o=0):
        return p.anim({0: f"transform:rotate({a}deg)", 50: f"transform:rotate({-a}deg)", 100: f"transform:rotate({a}deg)"}, cycle, "ease-in-out", o)

    def limb(d, cls, at, col=PAPER):
        return (f'<g transform="translate({at})"><g class="{cls}"><path d="{d}" stroke="{INK}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
                f'<path d="{d}" stroke="{col}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></g></g>')

    bob = p.anim({0: "transform:translateY(0)", 25: "transform:translateY(-3px)", 50: "transform:translateY(0)", 75: "transform:translateY(-3px)",
                  100: "transform:translateY(0)"}, cycle, "ease-in-out")
    stick = (f'<g transform="translate(3 -37)"><g class="{swing(14)}"><path d="M0,0L15,8" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
             f'<path d="M15,-10L19,38" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><path d="M0,0L15,8" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/></g></g>')
    return (f'<g transform="translate({x} {y}) scale({k})">{limb("M0,0L2,11L-1,21", swing(-26), "0 -21", "#8d93a8")}{limb("M0,0L2,11L-1,21", swing(26), "0 -21")}'
            f'<g class="{bob}"><path d="M-6,-45H-20Q-25,-45 -25,-39V-24Q-25,-19 -20,-19H-6z" fill="{CORAL}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-27,-49H-6" stroke="{INK}" stroke-width="12" stroke-linecap="round"/><path d="M-27,-49H-6" stroke="{TEAL}" stroke-width="6" stroke-linecap="round"/>'
            f'{figure(["M2,-41L0,-21"], (5, -55))}<path d="M-5,-58A10,10 0 0,1 15,-58L22,-56" fill="{TEAL}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>{stick}</g></g>')


def corners(x, y, w, h, color, s=16, sw=5):
    """The corner marks of a detection box."""
    d = (f"M{x},{y+s}V{y}H{x+s}M{x+w-s},{y}H{x+w}V{y+s}M{x+w},{y+h-s}V{y+h}H{x+w-s}M{x+s},{y+h}H{x}V{y+h-s}")
    return (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw+5}"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"/>')


def tag(s, x, y, fill=YELLOW, size=20):
    w = ZEN.width(s, size) + 16
    return (f'<rect x="{x}" y="{y-size-2:.0f}" width="{w:.0f}" height="{size+10}" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
            + text(s, x + 8, y + 1, size, INK))


# ---------------------------------------------------------------- the pictures

def cover():
    p = Page(520, "Hector Lugo III. I train robots to see, decide and move.", NAVY)
    stars(p, 90, 210, 3)
    p.halftone(110, 230, BLUE)
    p.add(f'<rect y="228" width="{W}" height="300" fill="{BLUE}"/>')
    p.halftone(250, 370, CORAL)
    p.add(f'<rect y="368" width="{W}" height="200" fill="{CORAL}"/>')
    # The sun, with the print dots of its lower half.
    p.add(f'<circle cx="742" cy="312" r="150" fill="{INK}"/><circle cx="742" cy="312" r="143" fill="{YELLOW}"/>')
    p.add(p.scroll(ridge(400, 58, 11, "#7c3350"), W, 90))
    p.add(p.scroll(ridge(436, 46, 5, "#3a2348"), W, 48))
    cycle, k = 0.9, 1.02
    dur = W / (4 * STRIDE * k / cycle)
    p.add(p.scroll(f'<rect y="462" width="{W+2}" height="80" fill="{INK}"/>' + grass(466, 120, 8, 30, INK, 8), W, dur))
    p.add(drone(p, 842, 104, .78))
    p.add(hiker(p, 570, 470, 1.18, cycle), dog(p, 742, 478, k, cycle))
    p.add(p.scroll(grass(522, 46, 18, 62, "#1b2038", 21), W, dur * .72))
    p.add(title("Hector", 48, 128, 104), title("Lugo III", 48, 236, 104))
    p.add(f'<path d="{ZEN.path("I train robots to see, decide and move.", 52, 506, 30)}" fill="{PAPER}" stroke="{INK}" '
          f'stroke-width="8" stroke-linejoin="round" paint-order="stroke"/>')
    p.save("cover.svg")


def orbit():
    p = Page(420, "planet.txt: a planet you can land on, drawn entirely in text.", INK)
    stars(p, 120, 400, 9)
    cx, cy, R, step = 716, 206, 148, 14
    rnd = random.Random(4)
    seen = set()
    clip = p.id("c")
    p.defs.append(f'<clipPath id="{clip}"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>')

    def glyph(ch, x, y, size):
        k = f"g{ord(ch)}"
        if k not in seen:
            seen.add(k)
            p.defs.append(f'<path id="{k}" d="{ZEN.path(ch, 0, 0, 20)}"/>')
        return f'<use href="#{k}" transform="translate({x:.0f} {y:.0f})scale({size/20:g})"/>'

    def ring(front):
        out = {YELLOW: "", CORAL: ""}
        for j, (rx, n) in enumerate(((206, 92), (228, 102), (250, 112))):
            for i in range(n):
                a = 2 * math.pi * i / n
                if (math.sin(a) > 0) != front:
                    continue
                x, y = rx * math.cos(a), rx * .2 * math.sin(a)
                t = math.radians(-18)
                X, Y = cx + x * math.cos(t) - y * math.sin(t), cy + x * math.sin(t) + y * math.cos(t)
                out[CORAL if j == 1 else YELLOW] += glyph(rnd.choice("=-:~"), X - 5, Y + 5, 17)
        return "".join(f'<g fill="{c}">{d}</g>' for c, d in out.items())

    p.add(ring(False), f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="#0d1734"/><g clip-path="url(#{clip})">')
    # Each latitude is a strip of characters that slides past, so the ball seems to turn.
    cols = 44
    land = {}
    for r in range(22):
        for c in range(cols):
            a, b = c / cols * 2 * math.pi, r / 22 * math.pi
            v = math.sin(2 * a + 1.3) * math.sin(b * 2.1) + .7 * math.sin(3 * a - 2 * b) + .45 * math.cos(5 * a + 4 * b)
            land[r, c] = v
    for r in range(22):
        y = cy - R + 8 + r * step
        sea = green = high = ""
        for c in range(cols):
            v = land[r, c]
            x = c * 11
            if r in (0, 21) or (r in (1, 20) and v > -.2):
                high += glyph("#", x, y + 5, 15)
            elif v > .75:
                high += glyph("^", x, y + 8, 17)
            elif v > .1:
                green += glyph(rnd.choice("%&"), x, y + 5, 14)
            else:
                sea += glyph(rnd.choice("~~-="), x, y + 5, 15)
        art = f'<g fill="#3f8fd0">{sea}</g><g fill="{TEAL}">{green}</g><g fill="{PAPER}">{high}</g>'
        half = math.sqrt(max(0, R * R - (y - cy) ** 2))
        p.add(f'<g transform="translate({cx-R-6} 0)">{p.scroll(art, cols*11, 30, cols*11)}</g>')
    p.add(f'<path d="M{cx-R-9},{cy-R-9}H{cx+R+9}V{cy+R+9}H{cx-R-9}z M{cx-46-R*1.06},{cy-34}a{R*1.06},{R*1.06} 0 1,0 {R*2.12},0'
          f'a{R*1.06},{R*1.06} 0 1,0 {-R*2.12},0z" fill="{INK}" fill-rule="evenodd" opacity=".72"/></g>')
    beam = p.anim({0: "opacity:1", 50: "opacity:.55", 100: "opacity:1"}, 2.4, "ease-in-out")
    p.add(f'<g class="{beam}"><g transform="translate({cx-62} {cy-84}) rotate(-31)"><path d="M-4,0L-9,-128H9L4,0z" fill="{p.light(YELLOW, 0, -128, 1, 0)}"/></g><circle cx="{cx-62}" cy="{cy-84}" r="7" fill="{YELLOW}"/></g>')
    p.add(ring(True))
    p.add(caption("planet.txt", ["A planet you can fly down to", "and walk on, made of text."], 48, 176))
    p.halftone(350, 422, NAVY)
    p.save("layer-1-orbit.svg")


def sky():
    p = Page(500, "Drone Search and Rescue: a drone finds people in the rubble and a robot walks to them.", NAVY)
    stars(p, 30, 120, 14)
    p.halftone(60, 190, BLUE)
    p.add(f'<rect y="188" width="{W}" height="320" fill="{BLUE}"/>')
    cloud = "".join(f'<path d="M{x},{y}h{w}a17,17 0 0,0 0,-34h-16a30,30 0 0,0 -56,-16a24,24 0 0,0 -42,12h-{w-96}a19,19 0 0,0 0,38z" fill="{c}"/>'
                    for x, y, w, c in ((60, 330, 170, "#3f6db0"), (560, 296, 150, "#3f6db0"), (300, 372, 200, "#5d8bc8"), (780, 380, 160, "#5d8bc8")))
    p.add(p.scroll(cloud, W, 80))
    sweep = p.anim({0: "transform:rotate(17deg)", 50: "transform:rotate(-17deg)", 100: "transform:rotate(17deg)"}, 7, "ease-in-out")
    p.add(f'<g transform="translate(700 172)"><g class="{sweep}"><path d="M0,0L-92,330H92z" fill="{p.light(YELLOW, 0, 330, .8, .3)}"/>'
          f'<path d="M0,0L-92,330M0,0L92,330" stroke="{YELLOW}" stroke-width="3" stroke-dasharray="4 10"/></g></g>')
    # The rubble.
    rnd = random.Random(6)
    blocks = ""
    for i in range(34):
        x, s = i * 31 - 14, rnd.uniform(26, 62)
        blocks += (f'<rect x="{x}" y="{474-s*.6:.0f}" width="{s*1.2:.0f}" height="{s*1.6:.0f}" fill="{rnd.choice(("#1b2038", "#262c4a", "#30365a"))}" '
                   f'stroke="{INK}" stroke-width="4" transform="rotate({rnd.uniform(-24, 24):.0f} {x+s/2:.0f} 470)"/>')
    p.add(blocks, f'<path d="M0,476L120,470L300,482L520,472L760,482L1000,474V510H0z" fill="{INK}"/>')
    for x, a, b, k, pace, flip in ((600, 58, 42, 1, .7, False), (712, 33, 67, .82, .52, True), (806, 12, 88, 1.08, .95, True)):
        p.add(waver(p, x, 480, k, pace, flip))
        lo = min(a, b)
        pop = p.anim({0: "transform:scale(1)", max(lo - 6, 1): "transform:scale(1)", lo: "transform:scale(1.5)", lo + 7: "transform:scale(1)",
                      100: "transform:scale(1)"}, 7, "ease-in-out")
        p.add(f'<g transform="translate({x} 412)"><g class="{pop}"><path d="M0,0C-6,-14 -18,-20 -18,-34a18,18 0 1,1 36,0C18,-20 6,-14 0,0z" '
              f'fill="{CORAL}" stroke="{INK}" stroke-width="4"/><circle cy="-34" r="7" fill="{PAPER}"/></g></g>')
    p.add(drone(p, 700, 146, 1.12))
    p.add(title("Drone Search", 48, 116, 54))
    p.add(caption("& Rescue", ["The drone maps a disaster site", "and pins everyone it finds.", "Then a robot walks to them."], 48, 178))
    p.save("layer-2-sky.svg")


def ridge_layer():
    p = Page(440, "MultiCam: can one model put many camera views together?", BLUE)
    p.add(f'<rect width="{W}" height="26" fill="{INK}"/>')
    p.halftone(40, 200, CORAL)
    p.add(f'<rect y="198" width="{W}" height="260" fill="{CORAL}"/>')
    p.add(ridge(330, 60, 31, "#7c3350"), ridge(392, 40, 17, "#3a2348"))
    walk = p.anim({0: "transform:translateX(-56px)", 50: "transform:translateX(56px)", 100: "transform:translateX(-56px)"}, 8, "ease-in-out")
    fx, fy = 724, 360
    cams = ((524, 236, TEAL), (724, 118, YELLOW), (926, 236, PAPER))
    heads = ""
    for cx, cy, c in cams:
        def aim(dx):
            return math.degrees(math.atan2(fy - cy, fx + dx - cx))
        turn = p.anim({0: f"transform:rotate({aim(-56):.1f}deg)", 50: f"transform:rotate({aim(56):.1f}deg)",
                       100: f"transform:rotate({aim(-56):.1f}deg)"}, 8, "ease-in-out")
        L = math.hypot(fx - cx, fy - cy) + 40
        p.add(f'<g transform="translate({cx} {cy})"><g class="{turn}" transform="rotate({aim(-56):.1f})"><path d="M20,0L{L+90:.0f},-84V84z" fill="{p.light(c, round(L + 60), 0, .8, .12)}"/></g></g>')
        pole = "" if cx == 724 else f'<path d="M{cx},{cy}V404" stroke="{INK}" stroke-width="13"/>'
        heads += (f'{pole}<g transform="translate({cx} {cy})"><g class="{turn}" transform="rotate({aim(-56):.1f})">'
                  f'<path d="M-36,-19H20V19H-36z" fill="{PAPER}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                  f'<path d="M20,-12H36V12H20z" fill="{INK}"/><circle cx="-20" cy="-4" r="5" fill="{CORAL}"/></g><circle r="8" fill="{INK}"/></g>')
    p.add(f'<path d="M0,402L200,394L460,404L740,392L1000,400V450H0z" fill="{INK}"/>')
    # The top camera hangs from a wire strung between the poles.
    p.add(f'<path d="M524,232Q620,96 724,100Q830,96 926,232" fill="none" stroke="{INK}" stroke-width="5"/>')
    p.add(heads)
    p.add(f'<g class="{walk}">{fighter(p, 720, 402, 1.4)}{corners(676, 300, 104, 112, YELLOW)}</g>')
    p.add(caption("MultiCam", ["Three cameras saw the kick.", "Can one model put their", "views together?"], 48, 176))
    p.save("layer-3-ridge.svg")


def ground():
    p = Page(420, "VLM navigation: tell a robot dog where to go and it finds the way by looking.", "#3a2348")
    p.add(f'<rect width="{W}" height="26" fill="{INK}"/>')
    p.halftone(30, 170, TEAL)
    p.add(f'<rect y="168" width="{W}" height="300" fill="{TEAL}"/>')
    cycle, k = 0.9, 1.12
    dur = W / (4 * STRIDE * k / cycle)
    p.add(p.scroll(ridge(316, 40, 23, "#157780"), W, 60), p.scroll(ridge(356, 26, 8, "#0f4f5c"), W, 30))
    p.add(p.scroll(f'<rect y="368" width="{W+2}" height="80" fill="{INK}"/>' + grass(372, 130, 8, 26, INK, 12), W, dur))
    look = p.anim({0: "transform:rotate(-3deg)", 50: "transform:rotate(3deg)", 100: "transform:rotate(-3deg)"}, 3, "ease-in-out")
    p.add(f'<g transform="translate(756 272)"><g class="{look}"><path d="M0,0L230,-62V62z" fill="{p.light(YELLOW, 225, 0, .95, 0)}"/></g></g>')
    float_ = p.anim({0: "transform:translateY(0)", 50: "transform:translateY(-8px)", 100: "transform:translateY(0)"}, 3, "ease-in-out")
    p.add(f'<g class="{float_}"><circle cx="934" cy="270" r="33" fill="{INK}"/><circle cx="934" cy="270" r="28" fill="{CORAL}"/>'
          f'<path d="M918,258a22,22 0 0,1 18,-10" stroke="{PAPER}" stroke-width="6" stroke-linecap="round" fill="none"/>'
          f'{corners(890, 226, 88, 88, YELLOW)}</g>')
    p.add(dog(p, 606, 380, k, cycle))
    # What the person asked for.
    p.add(f'<path d="M524,66H806a22,22 0 0,1 22,22v44a22,22 0 0,1 -22,22H700l-22,40l-14,-40H524a22,22 0 0,1 -22,-22v-44a22,22 0 0,1 22,-22z" '
          f'fill="{PAPER}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>', text("Find the red disk.", 665, 121, 32, INK, anchor="middle"))
    p.add(p.scroll(grass(424, 34, 16, 48, "#1b2038", 33), W, dur * .72))
    p.add(caption("VLM Navigation", ["Tell a robot dog where", "to go, and it finds the", "way by looking."], 48, 176, 46))
    p.save("layer-4-ground.svg")


def car(k, body, flip=False):
    """A car facing right, its wheels on y = 0."""
    s = -1 if flip else 1
    return (f'<g transform="scale({s*k} {k})"><path d="M-74,-14V-40L-48,-44L-28,-70H26L50,-44L74,-38V-14z" fill="{body}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-36,-46L-22,-62H-4V-46zM4,-46V-62H22L36,-46z" fill="{INK}"/><path d="M62,-34H74V-26H62z" fill="{YELLOW}"/>'
            f'<circle cx="-42" cy="-14" r="16" fill="{INK}"/><circle cx="42" cy="-14" r="16" fill="{INK}"/><circle cx="-42" cy="-14" r="6" fill="{PAPER}"/><circle cx="42" cy="-14" r="6" fill="{PAPER}"/></g>')


def street():
    p = Page(440, "FlowCount: counts traffic live and flags the car going the wrong way.", INK)
    # A lit city, so the street has something behind it.
    p.add(f'<rect y="26" width="{W}" height="280" fill="{NAVY}"/>')
    rnd = random.Random(12)
    x, far, lit = 0, "", ""
    while x < W:
        w, h = rnd.choice((56, 72, 90)), rnd.uniform(80, 225)
        far += f'<rect x="{x}" y="{302-h:.0f}" width="{w}" height="{h+8:.0f}" fill="{rnd.choice(("#20295c", "#1a2250"))}"/>'
        for wy in range(int(302 - h) + 14, 286, 22):
            for wx in range(x + 10, x + w - 12, 18):
                if rnd.random() < .3 and (x > 440 or wy > 215):
                    lit += f"M{wx},{wy}h9v11h-9z"
        x += w
    p.add(far, f'<path d="{lit}" fill="{YELLOW}" opacity=".8"/>')
    p.add(f'<rect y="302" width="{W}" height="140" fill="#2a2f49"/><path d="M0,304H{W}" stroke="{INK}" stroke-width="8"/>')
    p.add(f'<path d="M0,346H{W}" stroke="{PAPER}" stroke-width="6" stroke-dasharray="44 30"/>')
    p.add(f'<path d="M720,302V440" stroke="{YELLOW}" stroke-width="8"/>')
    blink = p.anim({0: "opacity:1", 49: "opacity:1", 50: "opacity:.25", 99: "opacity:.25", 100: "opacity:1"}, .6)

    def drive(y, way, dur, start, end, rest, col, name, box, wrong=False):
        """Crosses the street between two moments of a shared loop, so cars never meet."""
        a, b = (-190, 1190) if way > 0 else (1190, -190)
        f = {0: a, start: a, end: b, 100: b}
        # Starts part-way round the loop; rest is where it stands with motion turned off.
        c = p.anim({t: f"transform:translateX({x-rest}px)" for t, x in f.items()}, dur, delay=-dur * .72)
        flash = f'<g class="{blink}">' if wrong else "<g>"
        p.add(f'<g class="{c}"><g transform="translate({rest} {y})">{car(.82, col, way < 0 and not wrong)}'
              f'{flash}{corners(-72, -66, 144, 72, box, 16, 7 if wrong else 5)}</g>{tag(name, -72, -74, CORAL if wrong else YELLOW)}</g></g>')

    drive(328, 1, 14, 0, 62, 420, PAPER, "car 7", TEAL)
    drive(328, 1, 14, 38, 100, 880, TEAL, "car 4", TEAL)
    drive(422, -1, 18, 0, 38, 1300, YELLOW, "car 5", YELLOW)
    drive(422, -1, 18, 13, 51, 1300, TEAL, "car 8", YELLOW)
    drive(422, 1, 18, 56, 98, 560, CORAL, "wrong way", CORAL, True)
    p.add(caption("FlowCount", ["Counts live traffic and flags", "anyone going the wrong way."], 48, 118))
    p.save("layer-5-street.svg")


def card(x, y, rank=None, k=1.0, r=0):
    """A heart with its rank, or the back of a card."""
    face = (text(rank, 0, -4, 21, CORAL, anchor="middle") + f'<path transform="translate(0 11)" d="M0,-5C-6,-13 -15,-5 0,8C15,-5 6,-13 0,-5z" fill="{CORAL}"/>'
            if rank else f'<path d="M-8,-15H8V15H-8zM-8,-15L8,15M8,-15L-8,15" stroke="{PAPER}" stroke-width="2.5" fill="none"/>')
    return (f'<g transform="translate({x} {y}) rotate({r}) scale({k})"><rect x="-18" y="-26" width="36" height="52" rx="5" fill="{PAPER if rank else TEAL}" '
            f'stroke="{INK}" stroke-width="4"/>{face}</g>')


def chips(x, y, n, col):
    return "".join(f'<ellipse cx="{x}" cy="{y-i*6}" rx="13" ry="6" fill="{col}" stroke="{INK}" stroke-width="3"/>' for i in range(n)) + \
        f'<ellipse cx="{x}" cy="{y-(n-1)*6}" rx="6" ry="2.5" fill="{PAPER}"/>'


def basement():
    p = Page(460, "Poker RL: a poker agent that learned by playing itself, with a seat open for you.", "#4a2a2e")
    p.add(f'<rect width="{W}" height="22" fill="#2a2f49"/><path d="M0,22H{W}V54L880,48L700,60L520,50L330,62L160,50L0,58z" fill="{INK}"/>')
    rnd = random.Random(3)
    rocks = "".join(f'<ellipse cx="{rnd.uniform(0, W):.0f}" cy="{rnd.choice((rnd.uniform(70, 96), rnd.uniform(432, 452))):.0f}" rx="{rnd.uniform(8, 22):.0f}" ry="{rnd.uniform(5, 10):.0f}" fill="#6d4440"/>' for _ in range(46))
    p.add(rocks)
    p.add(f'<rect x="404" y="104" width="560" height="312" fill="#1c1a35" stroke="{INK}" stroke-width="12"/>')
    lx = 684
    sway = p.anim({0: "transform:rotate(-3deg)", 50: "transform:rotate(3deg)", 100: "transform:rotate(-3deg)"}, 5, "ease-in-out")
    p.defs.append('<clipPath id="room"><rect x="410" y="110" width="548" height="300"/></clipPath>')
    p.add(f'<g clip-path="url(#room)"><g transform="translate({lx} 110)"><g class="{sway}"><path d="M-40,62L-300,330H300L40,62z" fill="{YELLOW}" opacity=".3"/></g></g>'
          f'<rect x="404" y="378" width="560" height="40" fill="#5b3a3c"/></g>')
    blink = [p.anim({0: "transform:scaleY(1)", 92: "transform:scaleY(1)", 95: "transform:scaleY(.1)", 98: "transform:scaleY(1)", 100: "transform:scaleY(1)"}, d, delay=-e)
             for d, e in ((4.1, 0), (5.3, 2), (3.7, 1), (4.7, 3), (6.1, 2.4))]

    def bot(x, y, col, i, k=1.0, look=0):
        nod = p.anim({0: "transform:rotate(-3deg)", 50: "transform:rotate(3deg)", 100: "transform:rotate(-3deg)"}, 2.6 + i * .5, "ease-in-out", -i)
        return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-36,64L-30,28H30L36,64z" fill="{col}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
                f'<g class="{nod}"><path d="M0,-34V-52" stroke="{INK}" stroke-width="6"/><circle cy="-54" r="7" fill="{CORAL}" stroke="{INK}" stroke-width="4"/>'
                f'<rect x="-33" y="-34" width="66" height="54" rx="9" fill="{col}" stroke="{INK}" stroke-width="5"/>'
                f'<rect x="-24" y="-22" width="48" height="24" rx="5" fill="{INK}"/><g transform="translate({look} -10)"><g class="{blink[i]}">'
                f'<circle cx="-10" r="6" fill="{YELLOW}"/><circle cx="10" r="6" fill="{YELLOW}"/></g></g><path d="M-9,11H9" stroke="{INK}" stroke-width="4" stroke-linecap="round"/></g></g>')

    p.add(bot(584, 232, TEAL, 1, .86, 4), bot(684, 222, PAPER, 2, .86, 0), bot(784, 232, CORAL, 3, .86, -4))
    p.add(f'<ellipse cx="{lx}" cy="318" rx="206" ry="52" fill="{INK}"/><ellipse cx="{lx}" cy="308" rx="200" ry="48" fill="#6d3b2e"/><ellipse cx="{lx}" cy="304" rx="178" ry="38" fill="#1b7f6e"/>'
          f'<path d="M{lx-26},356L{lx-40},410H{lx+40}L{lx+26},356z" fill="{INK}"/>')
    for i, rank in enumerate(("10", "J", "Q", "K", "A")):
        p.add(card(lx - 84 + i * 42, 300, rank))
    p.add(chips(lx - 138, 312, 4, CORAL), chips(lx - 118, 322, 2, YELLOW), chips(lx + 134, 314, 3, YELLOW), chips(lx + 112, 324, 5, CORAL))
    p.add(bot(476, 296, YELLOW, 0, 1.04, 7), bot(892, 296, "#8d93a8", 4, 1.04, -7))
    # The lamp and, in front of the table, the empty chair.
    p.add(f'<g transform="translate({lx} 110)"><g class="{sway}"><path d="M0,0V34" stroke="{INK}" stroke-width="6"/><path d="M-46,64L-22,32H22L46,64z" fill="{CORAL}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/><ellipse cy="64" rx="24" ry="7" fill="{YELLOW}"/></g></g>')
    bob = p.anim({0: "transform:translateY(0)", 50: "transform:translateY(-6px)", 100: "transform:translateY(0)"}, 1.6, "ease-in-out")
    p.add(card(lx - 11, 345, None, .8, -9), card(lx + 11, 345, None, .8, 9))
    p.add(f'<g transform="translate({lx} 0)"><path d="M-34,352H34V384H-34z" fill="{PAPER}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/><path d="M-28,384V410M28,384V410" stroke="{INK}" stroke-width="8"/></g>')
    p.add(f'<g class="{bob}">{text("you", lx, 376, 25, INK, anchor="middle")}</g>')
    p.add(caption("Poker RL", ["It learned poker by", "playing itself. There's", "a seat open for you."], 48, 186))
    p.save("layer-6-basement.svg")


if __name__ == "__main__":
    fonts = Path(sys.argv[1])
    DELA = Font(next(fonts.rglob("dela-gothic-one-latin-400-normal.woff2")))
    ZEN = Font(next(fonts.rglob("zen-kaku-gothic-new-latin-700-normal.woff2")))
    OUT.mkdir(exist_ok=True)
    cover(), orbit(), sky(), ridge_layer(), ground(), street(), basement()
