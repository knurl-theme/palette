#!/usr/bin/env python3
"""Work out every Knurl color in OKLCH, check its contrast, and write palette.json, palette.css and preview.svg."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).parent

# Grays are named by their OKLCH lightness, in percent.
GRAYS = [16, 20, 23, 25, 28, 32, 35, 38, 44, 48, 50, 54, 56, 60, 62, 65, 68, 71, 75, 77, 79, 83, 87, 91, 94, 95, 96, 97, 99, 100]
GRAY_HUE = 286

# Buttons use these exact colors in light and dark.
ACCENTS = {
    "cobalt": dict(lightness=0.563, chroma=0.193, hue=256.2),
    "copper": dict(lightness=0.575, chroma=0.152, hue=47.2),
    "garnet": dict(lightness=0.560, chroma=0.196, hue=13.3),
    "malachite": dict(lightness=0.547, chroma=0.150, hue=144.1),
}
LIGHT_TEXT_CONTRAST = 5.7  # WCAG contrast on white for links and code, so they stay readable on selections too.
DARK_LINK_APCA = 55  # How strongly dark-mode links read against the page, the same for every accent.

# Fixed colors for meaning: errors, warnings, diffs, terminals, callouts. Three are the accents' links, so they match.
# Red has a hue of its own, so an error never looks like a Garnet link. Its lightness is set by hand: solved for contrast, it turns pink.
SIGNALS = {
    "red": dict(chroma=0.210, hue=25, light=0.54, dark=0.69),
    "orange": "copper",
    "yellow": dict(chroma=0.130, hue=88),
    "green": "malachite",
    "cyan": dict(chroma=0.110, hue=205),
    "blue": "cobalt",
    "purple": dict(chroma=0.160, hue=300),
    "pink": dict(chroma=0.160, hue=345),
}
HIGHLIGHT = {"light": dict(lightness=0.93, chroma=0.10, hue=95), "dark": dict(lightness=0.39, chroma=0.07, hue=88)}  # A highlighter, behind text.
LIGHT_SIGNAL_CONTRAST = 4.9  # WCAG contrast on white for signals that aren't accents.

# In code the accent leads, on keywords. Every other kind of token has a quieter hue of its own, the same in every accent,
# except that blue stands in for the hue the accent already uses.
CODE = {
    "string": "green",
    "number": "orange",
    "type": "yellow",
    "member": "cyan",
    "function": "purple",
    "meta": "pink",
}
CODE_TAKEN = {"copper": "number", "garnet": "meta", "malachite": "string"}
STAND_IN_CHROMA = 0.160  # Keeps the stand-in blue quieter than the accent.
CODE_CHROMA = {"light": 0.85, "dark": 0.65}  # How much of a signal's chroma code keeps. Dark colors on white need more.


def to_linear(lightness, chroma, hue):
    a, b = chroma * math.cos(math.radians(hue)), chroma * math.sin(math.radians(hue))
    l = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (lightness - 0.0894841775 * a - 1.291485548 * b) ** 3
    return (
        4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
        -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
        -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
    )


def color(lightness, chroma, hue):
    """An OKLCH color and its hex. Chroma drops until the color fits in sRGB, so both always match."""
    while chroma > 0 and not all(-0.0005 <= c <= 1.0005 for c in to_linear(lightness, chroma, hue)):
        chroma -= 0.001
    chroma = max(chroma, 0)
    rgb = [min(1, max(0, c)) for c in to_linear(lightness, chroma, hue)]
    rgb = [12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055 for c in rgb]
    return {
        "hex": "#" + "".join(f"{round(c * 255):02x}" for c in rgb),
        "oklch": f"oklch({lightness * 100:.1f}% {chroma:.3f} {hue:g})",
    }


def channels(hex_color):
    return [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]


def wcag(a, b):
    def luminance(hex_color):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels(hex_color)]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def apca(text, background):
    """APCA 0.1.9 contrast, as a positive number."""

    def luminance(hex_color):
        y = sum(k * c**2.4 for k, c in zip((0.2126729, 0.7151522, 0.072175), channels(hex_color)))
        return y + (0.022 - y) ** 1.414 if y < 0.022 else y

    t, b = luminance(text), luminance(background)
    score = (b**0.56 - t**0.57) if b > t else (t**0.62 - b**0.65)
    return max(0, score * 114 - 2.7)


def gray(percent):
    """Nearly neutral, a touch cool. The tint fades out toward black and white."""
    lightness = percent / 100
    return color(lightness, 0.008 * min(1, 2 * lightness, 10 * (1 - lightness)), GRAY_HUE)


def light_lightness(chroma, hue, contrast):
    return next(
        step / 500 for step in range(400, 150, -1) if wcag(color(step / 500, chroma, hue)["hex"], "#ffffff") >= contrast
    )


def dark_lightness(chroma, hue, contrast):
    page = gray(20)["hex"]
    return next(step / 500 for step in range(250, 500) if apca(color(step / 500, chroma, hue)["hex"], page) >= contrast)


def accent(lightness, chroma, hue):
    strength = min(chroma / 0.16, 1)

    def tint(tint_lightness, base, extra):
        return color(tint_lightness, base + extra * strength, hue)

    light_link = light_lightness(chroma, hue, LIGHT_TEXT_CONTRAST)
    dark_link = dark_lightness(chroma, hue, DARK_LINK_APCA)
    return {
        "light": {
            "link": color(light_link, chroma, hue),
            "link-hover": color(light_link - 0.05, chroma, hue),
            "fill": color(lightness, chroma, hue),
            "fill-hover": color(lightness - 0.03, chroma, hue),
            "mark": tint(0.89, 0.01, 0.06),
            "selected": tint(0.925, 0.006, 0.036),
            "tint": tint(0.962, 0.003, 0.018),
            "wash": tint(0.983, 0.001, 0.009),
        },
        "dark": {
            "link": color(dark_link, chroma, hue),
            "link-hover": color(dark_link + 0.07, chroma * 0.75, hue),
            "fill": color(lightness, chroma, hue),
            "fill-hover": color(lightness - 0.03, chroma, hue),
            "mark": tint(0.325, 0.01, 0.08),
            "selected": color(lightness, chroma, hue),
            "tint": tint(0.27, 0.01, 0.045),
            "wash": tint(0.96, 0.003, 0.018),
        },
    }


def signal(source, accents):
    if isinstance(source, str):
        return {mode: accents[source][mode]["link"] for mode in ("light", "dark")}
    chroma, hue = source["chroma"], source["hue"]
    return {
        "light": color(source.get("light") or light_lightness(chroma, hue, LIGHT_SIGNAL_CONTRAST), chroma, hue),
        "dark": color(source.get("dark") or dark_lightness(chroma, hue, DARK_LINK_APCA), chroma, hue),
    }


def code(name):
    """A quieter signal, and a "soft" shade of it nearer the text color, to tell related tokens apart."""
    seed = SIGNALS[name]
    seed = ACCENTS[seed] if isinstance(seed, str) else seed
    strength = min(seed["chroma"], STAND_IN_CHROMA) if name == "blue" else seed["chroma"]
    chroma, hue = {mode: strength * share for mode, share in CODE_CHROMA.items()}, seed["hue"]
    soft = {mode: c * 0.6 for mode, c in chroma.items()}
    return {
        "light": color(light_lightness(chroma["light"], hue, LIGHT_TEXT_CONTRAST), chroma["light"], hue),
        "dark": color(dark_lightness(chroma["dark"], hue, 60), chroma["dark"], hue),
    }, {
        "light": color(light_lightness(soft["light"], hue, 8.5), soft["light"], hue),
        "dark": color(dark_lightness(soft["dark"], hue, 76), soft["dark"], hue),
    }


def check(palette):
    """Every pair of text and background must pass WCAG AA."""
    white, ink, dark_page = "#ffffff", palette["gray"]["23"]["hex"], palette["gray"]["20"]["hex"]
    for name, modes in palette["signal"].items():
        ratio = min(wcag(modes["light"]["hex"], white), wcag(modes["dark"]["hex"], dark_page))
        if ratio < 4.5:
            raise SystemExit(f"{name}: only {ratio:.2f}:1 on the page")
    for name, modes in palette["accent"].items():
        light, dark = ({k: v["hex"] for k, v in modes[mode].items()} for mode in ("light", "dark"))
        pairs = {
            "light link on page": (light["link"], white),
            "light link on tint": (light["link"], light["tint"]),
            "light button": (white, light["fill"]),
            "light selected row": (ink, light["selected"]),
            "light text selection": (ink, light["mark"]),
            "light link on selection": (light["link"], light["selected"]),
            "dark link on page": (dark["link"], dark_page),
            "dark link on tint": (dark["link"], dark["tint"]),
            "dark button": (white, dark["fill"]),
            "dark text selection": (white, dark["mark"]),
        }
        pairs |= {f"light {part}": (light[part], white) for part in CODE}
        pairs |= {f"light {part} on selection": (light[part], light["selected"]) for part in CODE}
        pairs |= {f"dark {part}": (dark[part], dark_page) for part in CODE}
        worst = min(pairs, key=lambda pair: wcag(*pairs[pair]))
        ratio = wcag(*pairs[worst])
        if ratio < 4.5:
            raise SystemExit(f"{name}: {worst} is only {ratio:.2f}:1")
        print(f"{name}: lowest contrast {ratio:.1f}:1 ({worst}), dark link APCA {apca(*pairs['dark link on page']):.0f}")


def css(palette):
    grays = "".join(f"\t--knurl-gray-{step}: {c['oklch']};\n" for step, c in palette["gray"].items())
    out = f":root {{\n{grays}}}\n"
    for mode in ("light", "dark"):
        lines = "".join(f"\t--knurl-{name}: {modes[mode]['oklch']};\n" for name, modes in palette["signal"].items())
        lines += f"\t--knurl-highlight: {palette['highlight'][mode]['oklch']};\n"
        out += f'\n[data-knurl$="-{mode}"] {{\n{lines}}}\n'
    for name, modes in palette["accent"].items():
        for mode, roles in modes.items():
            lines = "".join(f"\t--knurl-{role}: {c['oklch']};\n" for role, c in roles.items())
            out += f'\n[data-knurl="{name}-{mode}"] {{\n{lines}}}\n'
    return out


def preview(palette):
    """One row per accent: its light half, then its dark half."""
    roles = ["link", "fill", "mark", "selected", "tint"]
    cell, gap, row = 88, 8, 72
    half = len(roles) * (cell + gap) + gap
    height = len(palette["accent"]) * row + 2 * gap
    out = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * half} {height}" role="img" aria-label="Cobalt, Copper, Garnet and Malachite in light and dark">'
    out += f'<rect width="{half}" height="{height}" fill="#ffffff"/><rect x="{half}" width="{half}" height="{height}" fill="{palette["gray"]["20"]["hex"]}"/>'
    for y, modes in enumerate(palette["accent"].values()):
        for side, mode in enumerate(("light", "dark")):
            for x, role in enumerate(roles):
                out += f'<rect x="{side * half + gap + x * (cell + gap)}" y="{gap + y * row + gap / 2:g}" width="{cell}" height="{row - gap}" rx="8" fill="{modes[mode][role]["hex"]}"/>'
    return out + "</svg>\n"


accents = {name: accent(**seed) for name, seed in ACCENTS.items()}
for name in ACCENTS:
    for part, source in CODE.items():
        normal, soft = code("blue" if CODE_TAKEN.get(name) == part else source)
        for mode in ("light", "dark"):
            accents[name][mode] |= {part: normal[mode], f"{part}-soft": soft[mode]}
palette = {
    "gray": {str(step): gray(step) for step in GRAYS},
    "accent": accents,
    "signal": {name: signal(source, accents) for name, source in SIGNALS.items()},
    "highlight": {mode: color(**seed) for mode, seed in HIGHLIGHT.items()},
}
check(palette)
(ROOT / "palette.json").write_text(json.dumps(palette, indent=2) + "\n")
(ROOT / "palette.css").write_text(css(palette))
(ROOT / "preview.svg").write_text(preview(palette))
