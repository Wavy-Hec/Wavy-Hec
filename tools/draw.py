"""Draws the banner on my profile, assets/cover.svg.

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


def title(s, x, y, size, fill=PAPER, shadow=INK, off=5, anchor="start"):
    """Poster lettering: an ink shadow set down and to the right."""
    d = DELA.path(s, x, y, size, anchor)
    return (f'<path d="{d}" transform="translate({off} {off})" fill="{shadow}" stroke="{shadow}" '
            f'stroke-width="7" stroke-linejoin="round"/><path d="{d}" fill="{fill}" stroke="{shadow}" '
            f'stroke-width="7" stroke-linejoin="round" paint-order="stroke"/>')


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


# ---------------------------------------------------------------- the pictures

def cover():
    p = Page(520, "Hector Lugo III. Robotics and machine learning.", NAVY)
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
    p.add(f'<path d="{ZEN.path("robotics and machine learning", 52, 506, 30)}" fill="{PAPER}" stroke="{INK}" '
          f'stroke-width="8" stroke-linejoin="round" paint-order="stroke"/>')
    p.save("cover.svg")


if __name__ == "__main__":
    fonts = Path(sys.argv[1])
    DELA = Font(next(fonts.rglob("dela-gothic-one-latin-400-normal.woff2")))
    ZEN = Font(next(fonts.rglob("zen-kaku-gothic-new-latin-700-normal.woff2")))
    OUT.mkdir(exist_ok=True)
    cover()
