#!/usr/bin/env python3
"""Makes the pictures of the README from the newest clips in my repositories on GitHub.

    python3 strips.py              all of them
    python3 strips.py kick cars    only these

Needs Pillow 11.3 or newer, and NumPy.

The pictures are black and white, except for what the computer sees or draws. For each clip, a list says which
colors those are: a range of hues in degrees, and how strong and how bright a color has to be at least.
"""
import io
import sys
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image, ImageFilter, ImageOps

GITHUB = "https://raw.githubusercontent.com/Wavy-Hec"
FOLDER = Path(__file__).parent / "strips"
RATE = 12  # pictures a second
WIDE = 1200
SMALL = 480, 300  # for the three next to each other
GAP = 4

ORANGE = (12, 38, 0.55, 0.42)
YELLOW = (40, 56, 0.72, 0.60)


def newest(repository, path):
    with urlopen(f"{GITHUB}/{repository}/HEAD/{path}", timeout=60) as answer:
        return Image.open(io.BytesIO(answer.read()))


def play(clip, start, end, box, size, rate=RATE):
    """The pictures of a clip from one second to another, cut to a box and scaled."""
    wanted = [start + n / rate for n in range(round((end - start) * rate))]
    pictures, until = [], 0
    for n in range(clip.n_frames):
        clip.seek(n)
        clip.load()
        until += clip.info["duration"] / 1000
        while len(pictures) < len(wanted) and (wanted[len(pictures)] < until or n == clip.n_frames - 1):
            pictures.append(clip.convert("RGB").resize(size, Image.LANCZOS, box=box))
        if len(pictures) == len(wanted):
            break
    return pictures


def drawn(picture, colors, within=None):
    """Where a picture has one of the colors, from 0 to 1."""
    rgb = np.asarray(picture, float) / 255
    bright, low = rgb.max(2), rgb.min(2)
    spread = bright - low + 1e-9
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    hue = np.where(bright == r, (g - b) / spread % 6, np.where(bright == g, (b - r) / spread + 2, (r - g) / spread + 4))
    hue, strong = hue * 60, spread / (bright + 1e-9)
    found = np.zeros(bright.shape, bool)
    for first, last, least_strong, least_bright in colors:
        near = (hue >= first) & (hue <= last) if first < last else (hue >= first) | (hue <= last)
        found |= near & (strong >= least_strong) & (bright >= least_bright)
    if within:
        left, top, right, bottom = within
        inside = np.zeros_like(found)
        inside[top:bottom, left:right] = True
        found &= inside
    # a little wider than the color, so that the soft edge of a line keeps it too
    soft = Image.fromarray((found * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.7))
    return np.clip(np.asarray(soft, float) / 255 * 1.7, 0, 1)


def black_and_white(pictures, colors=(), within=None, keep=None, paint=None, middle=0.42, white=None, calm=None):
    """The pictures without color, except for what the computer drew.

    colors, within   these colors stay, everywhere or only in one box
    keep             a box in which everything stays as it is
    paint            draws the colors in this one instead, for lines too thin to be bright
    middle           how light the middle gray is, from 0 to 1
    white            what counts as white, if it isn't the brightest thing in the clip
    calm             takes the noise out of gravel: how many pixels wide
    """
    def gray(picture):
        return np.asarray(picture.convert("L"), float) / 255

    some = np.concatenate([gray(p).ravel()[::97] for p in pictures[:: max(1, len(pictures) // 8)]])
    black, brightest = np.percentile(some, (0.5, 99.5))
    white = white or brightest
    curve = np.log(middle) / np.log(np.clip((np.median(some) - black) / (white - black), 0.1, 0.9))
    curve = np.clip(curve, 0.6, 1.3)
    done = []
    for picture in pictures:
        mask = drawn(picture, colors, within)
        light = gray(picture.filter(ImageFilter.MedianFilter(calm)) if calm else picture)
        light = np.clip((light - black) / (white - black), 0, 1) ** curve * 226 + 16
        if keep:
            left, top, right, bottom = keep
            mask[top:bottom, left:right] = 1
        mask = mask[..., None]
        color = np.asarray(paint or picture, float)
        done.append(Image.fromarray((light[..., None] * (1 - mask) + color * mask).astype("uint8")))
    return done


def light_up(picture, box, color):
    """Gives the light things in a box a color."""
    light = np.asarray(picture.crop(box).convert("L"), float)[..., None]
    much = np.clip((light - 45) / 110, 0, 1)
    picture.paste(Image.fromarray((light * (1 - much) + np.array(color) * much).astype("uint8")), box[:2])


def side_by_side(*columns):
    """Puts clips next to each other. The longest one says how long it takes, and the others wait at their end."""
    wide = sum(column[0].width + GAP for column in columns) - GAP
    strips = []
    for n in range(max(map(len, columns))):
        strip, x = Image.new("RGB", (wide, columns[0][0].height)), 0
        for column in columns:
            strip.paste(column[min(n, len(column) - 1)], (x, 0))
            x += column[0].width + GAP
        strips.append(strip)
    return strips


def on_top(above, below):
    both = []
    for upper, lower in zip(above, below):
        picture = Image.new("RGB", (upper.width, upper.height + GAP + lower.height))
        picture.paste(upper, (0, 0))
        picture.paste(lower, (0, upper.height + GAP))
        both.append(picture)
    return both


def save(name, pictures, rest=1.5, still=-1, quality=50):
    """Saves a clip that rests at its end for some seconds, and one still for people who don't want things to move."""
    FOLDER.mkdir(exist_ok=True)
    pictures[still].save(FOLDER / f"{name}.webp", quality=86, method=6)
    size = f"{pictures[0].width} x {pictures[0].height}"
    if len(pictures) == 1:
        print(f"{name}: {size}")
        return
    file = FOLDER / f"{name}.avif"
    each = round(1000 / RATE)
    times = [each] * (len(pictures) - 1) + [round(rest * 1000)]
    pictures[0].save(file, save_all=True, append_images=pictures[1:], duration=times, loop=0, quality=quality, speed=6)
    print(f"{name}: {size}, {sum(times) / 1000:.1f} s, {file.stat().st_size // 1024} KB")


def save_small(name, pictures, **how):
    """The black at both sides becomes the gap to the next one."""
    save(name, [ImageOps.expand(picture, (GAP // 2, 0), "black") for picture in pictures], **how)


def kick():
    """Six moments of the spin kick. The robot moves from one into the next, and the path of its foot runs on over
    the edges."""
    moments = [1.72, 2.08, 2.40, 2.72, 3.08, 3.44]
    middles = [238, 246, 250, 262, 268, 262]  # where the robot is then, in the 480 pixels of the clip
    top, bottom = 52, 456
    high = 428
    wide = (WIDE - 5 * GAP) // 6
    scale = high / (bottom - top)
    size = (round(480 * scale),) * 2
    whole = play(newest("taekwondo-g1", "docs/spinkick.gif"), 0, 4.4, (0, 0, 480, 480), size, rate=25)
    whole = black_and_white(whole, [ORANGE], middle=0.2)
    top, bottom = round(top * scale), round(bottom * scale)

    def strip(shown):
        """shown: which picture of the clip each of the six has now"""
        picture = Image.new("RGB", (6 * wide + 5 * GAP, high))
        lefts = [round(middle * scale - wide / 2) for middle in middles]
        places = [(k, left, n * (wide + GAP)) for n, (k, left) in enumerate(zip(shown, lefts))]
        for k, left, x in places:
            picture.paste(whole[k].crop((left, top, left + wide, bottom)), (x, 0))
        for k, left, x in places[3:]:
            around = whole[k].crop((left - 34, top, left + wide + 44, bottom))
            path = Image.fromarray((drawn(around, [ORANGE]) * 255).astype("uint8"))
            picture.paste(around, (x - 34, 0), path)
        return picture

    last = [round(moment * 25) for moment in moments]
    pictures = [strip(last)] * 6
    for n, until in enumerate(last):
        since, step = (12, 2) if n == 0 else (last[n - 1], 1)
        for k in range(since, until, step):
            pictures.append(strip(last[:n] + [k] + last[n + 1:]))
    pictures.append(strip(last))
    save("kick", pictures, rest=2.5)


def sparring():
    """One robot kicks, the other one answers, and they bow. The three pictures move one after the other."""
    clip = newest("taekwondo-g1", "docs/sparring.gif")
    blue, red = (205, 232, 0.6, 0.4), (350, 10, 0.6, 0.4)
    moments = []
    for start, end, left in ((5.5, 6.44, 66), (8.2, 9.6, 45), (14.9, 16.9, 52)):
        moment = play(clip, start, end, (left, 88, left + 350, 396), (397, 350), rate=18)
        moments.append(black_and_white(moment, [blue, red], middle=0.2))
    last = [moment[-1] for moment in moments]
    pictures = side_by_side(*[[picture] for picture in last]) * 8
    for n, moment in enumerate(moments):
        for picture in moment:
            shown = last[:n] + [picture] + last[n + 1:]
            pictures += side_by_side(*[[picture] for picture in shown])
    save("sparring", pictures, rest=2.5)


def drone():
    """The drone measures the ground with a laser, and the robot walks to a person it found."""
    flight = play(newest("drone-search-rescue", "docs/media/flight.webp"), 1.4, 10, (110, 60, 755, 540), (516, 384))
    dots = [(85, 190, 0.08, 0.8), (120, 190, 0.1, 0.72)]
    flight = black_and_white(flight, dots, within=(0, 200, 516, 384), paint=(70, 240, 190), calm=3)
    walk = play(newest("drone-search-rescue", "docs/media/finale.webp"), 12.4, 21, (0, 0, 880, 495), (680, 384))
    walk = black_and_white(walk, [(165, 210, 0.35, 0.55), (112, 140, 0.75, 0.4)], keep=(551, 6, 677, 127))
    save("drone", side_by_side(flight, walk), still=62, quality=42)


def inside():
    """The robot in a building, what its camera sees, and the map it draws."""
    clip = newest("drone-search-rescue", "docs/media/find_people_walking.gif")
    seconds = 13.75, 17.2
    robot = play(clip, *seconds, (0, 56, 478, 456), (716, 598))
    robot = black_and_white(robot, [(208, 222, 0.6, 0.6)], middle=0.72)
    camera = play(clip, *seconds, (493, 76, 899, 304), (480, 270))
    camera = black_and_white(camera, [(350, 12, 0.6, 0.55)], paint=(233, 56, 48), middle=0.5)
    its_map = play(clip, *seconds, (493, 335, 899, 609), (480, 324))
    save("inside", side_by_side(robot, on_top(camera, its_map)), rest=2.2, still=-8)


def chair():
    """A vision-language model draws boxes around what it sees, and the robot goes by them."""
    pictures = play(newest("Second-Look", "docs/find-the-chair.webp"), 0, 8.5, (0, 12, 960, 528), (WIDE, 645))
    pictures = black_and_white(pictures, [YELLOW], within=(24, 8, 316, 400), keep=(37, 411, 303, 623), middle=0.56)
    save("chair", pictures, rest=2.5, still=26)


def cars():
    """A highway from a live camera. A car turns yellow when it is counted."""
    pictures = play(newest("ObjectDetection", "assets/live.webp"), 0, 6.5, (0, 0, 920, 440), (WIDE, 574))
    save("cars", black_and_white(pictures, [YELLOW]), rest=1 / RATE, still=45)


def duck():
    """The start test after the normal training, above, and after mine, below. Next to it, a duck picks up a stick."""
    race = newest("microduck-training", "docs/race.webp")
    orange = 255, 145, 40
    line = 0, 126, 716, 132
    rows = []
    for top in (18, 496):
        row = play(race, 0, 4.5, (220, top, 1160, top + 282), (716, 215))
        row = black_and_white(row, [(25, 50, 0.5, 0.45)], within=line, paint=orange, middle=0.09)
        for picture in row:
            light_up(picture, (0, 0, 716, 28), orange)  # the speeds
        rows.append(row)
    stick = play(newest("microduck-training", "docs/grab.webp"), 0, 6, (100, 25, 640, 513), (480, 434))
    save("duck", side_by_side(on_top(*rows), black_and_white(stick, middle=0.09)), rest=2.2)


def poker():
    """My cards and those on the table, until the last one is out."""
    pictures = play(newest("poker-rl", "docs/demo.gif"), 7.2, 16.2, (195, 162, 735, 499), SMALL, rate=6)
    save_small("poker", black_and_white(pictures, [(345, 8, 0.6, 0.5)], middle=0.55), rest=2.5)


def chess():
    """A game against the network. What it was thinking has the color."""
    pictures = play(newest("zero-to-checkmate", "docs/game.webp"), 0, 13.9, (0, 0, 1600, 1000), SMALL, rate=6)
    save_small("chess", black_and_white(pictures, [(36, 66, 0.52, 0.62), (355, 12, 0.6, 0.45)], middle=0.34), rest=2.5)


def fighters():
    """The arena from above, and what the two lookouts see."""
    clip = newest("fighters-that-talk", "gifs/doom-crew-talk.gif")
    pictures = play(clip, 0, 11.4, (8, 32, 312, 222), SMALL, rate=8)
    red, blue = (340, 12, 0.35, 0.28), (222, 250, 0.35, 0.28)
    save_small("fighters", black_and_white(pictures, [red, blue], white=0.8), still=30)


def planet():
    """The one clip that keeps all of its colors, because the computer drew all of it."""
    pictures = play(newest("planet.txt", "shots/dive.avif"), 4.2, 13.6, (0, 140, 1660, 860), (WIDE, 520))
    save("planet", pictures, quality=46)


EVERY = kick, sparring, drone, inside, chair, cars, duck, poker, chess, fighters, planet
STRIPS = {make.__name__: make for make in EVERY}

if __name__ == "__main__":
    names = sys.argv[1:] or list(STRIPS)
    for name in names:
        if name not in STRIPS:
            sys.exit(f"There is no {name}. There are: {', '.join(STRIPS)}")
    for name in names:
        STRIPS[name]()
