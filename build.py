#!/usr/bin/env python3
"""Work out every Knurl color in OKLCH, check its contrast, and write palette.json, palette.css and preview.svg."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).parent

# Grays are named by their OKLCH lightness, in percent.
GRAYS = [16, 20, 23, 25, 28, 32, 35, 38, 44, 48, 50, 54, 56, 60, 62, 65, 68, 71, 75, 77, 79, 83, 87, 91, 94, 95, 96, 97, 99, 100]

# Four siblings cut from one cloth. They share seven pigments: vermilion, avocado, rhodamine, gold, cobalt, violet and teal
# (teal for properties), with comments quiet and italic. A vermilion-orange cursor marks every one of them. What tells them
# apart is color alone: which pigment leads. The lead colors the keywords, links, selection and button, and another pigment
# takes over the lead's usual token: vermilion for Enamel's calls, cobalt for Patina's strings (and vermilion for its calls,
# so green never sits beside large runs of red). Poster leads with vermilion, so the same rule turns its code: cobalt strings,
# violet calls and avocado for meta, the rarest token. All four sit on neutral white and charcoal paper.
# Leads are vivid, and code is rich but no brighter than it must be to read: in dark mode every code color sits at the same
# weight, about 7:1. These choices come from a 600-vote blind bakeoff (vivid leads won 40 to 20 against balanced, rich
# code 21 to 11 against moderate) and a blind judging of real VS Code captures, where gray properties read as monochrome
# and Patina's green beside vermilion strings read as Christmas.
# Every color is OKLCH: (lightness, chroma, hue). "editor" is the ground, which tints and shifts that sibling's grays.
SIBLINGS = {
    "poster": {
        "light": {
            "keyword": (0.450, 0.179, 32.9),
            "string": (0.521, 0.171, 259.1),
            "number": (0.537, 0.169, 351.9),
            "type": (0.518, 0.106, 83.9),
            "member": (0.505, 0.170, 182.0),
            "function": (0.534, 0.171, 302.2),
            "meta": (0.498, 0.157, 144.9),
            "link": (0.450, 0.179, 32.9),
            "cursor": (0.608, 0.169, 46.8),
            "fill": (0.584, 0.199, 43.8),
            "tint": (0.905, 0.033, 49.3),
            "editor": (1.0, 0.0, 0.0),
        },
        "dark": {
            "keyword": (0.765, 0.141, 32.0),
            "string": (0.718, 0.144, 259.3),
            "number": (0.736, 0.144, 352.1),
            "type": (0.720, 0.145, 83.8),
            "member": (0.707, 0.145, 182.0),
            "function": (0.732, 0.143, 301.9),
            "meta": (0.701, 0.145, 145.0),
            "link": (0.765, 0.141, 32.0),
            "cursor": (0.729, 0.170, 47.0),
            "fill": (0.584, 0.199, 43.8),
            "tint": (0.331, 0.044, 42.9),
            "editor": (0.245, 0.0, 0.0),
        },
    },
    "brass": {
        "light": {
            "keyword": (0.496, 0.103, 77.6),
            "string": (0.501, 0.158, 144.9),
            "number": (0.539, 0.171, 352.0),
            "type": (0.534, 0.169, 39.6),
            "member": (0.505, 0.170, 182.0),
            "function": (0.521, 0.171, 259.1),
            "meta": (0.536, 0.171, 302.2),
            "link": (0.496, 0.103, 77.6),
            "cursor": (0.596, 0.164, 47.2),
            "fill": (0.566, 0.117, 69.8),
            "tint": (0.905, 0.044, 85.2),
            "editor": (1.0, 0.0, 0.0),
        },
        "dark": {
            "keyword": (0.754, 0.156, 90.0),
            "string": (0.707, 0.145, 145.1),
            "number": (0.742, 0.143, 351.8),
            "type": (0.739, 0.145, 35.2),
            "member": (0.707, 0.145, 182.0),
            "function": (0.725, 0.144, 259.1),
            "meta": (0.736, 0.145, 301.9),
            "link": (0.754, 0.156, 90.0),
            "cursor": (0.735, 0.170, 47.1),
            "fill": (0.566, 0.117, 69.8),
            "tint": (0.330, 0.045, 81.6),
            "editor": (0.245, 0.0, 0.0),
        },
    },
    "enamel": {
        "light": {
            "keyword": (0.482, 0.201, 266.2),
            "string": (0.501, 0.157, 145.0),
            "number": (0.540, 0.171, 352.3),
            "type": (0.521, 0.107, 83.2),
            "member": (0.505, 0.170, 182.0),
            "function": (0.536, 0.170, 39.8),
            "meta": (0.540, 0.170, 329.9),
            "link": (0.482, 0.201, 266.2),
            "cursor": (0.604, 0.168, 46.8),
            "fill": (0.572, 0.201, 265.9),
            "tint": (0.894, 0.031, 258.9),
            "editor": (1.0, 0.0, 0.0),
        },
        "dark": {
            "keyword": (0.755, 0.125, 265.6),
            "string": (0.708, 0.145, 144.8),
            "number": (0.739, 0.143, 352.2),
            "type": (0.724, 0.145, 83.8),
            "member": (0.707, 0.145, 182.0),
            "function": (0.736, 0.144, 44.3),
            "meta": (0.738, 0.144, 329.7),
            "link": (0.755, 0.125, 265.6),
            "cursor": (0.729, 0.170, 47.0),
            "fill": (0.572, 0.201, 265.9),
            "tint": (0.331, 0.045, 260.1),
            "editor": (0.245, 0.0, 0.0),
        },
    },
    "patina": {
        "light": {
            "keyword": (0.458, 0.126, 150.0),
            "string": (0.525, 0.170, 259.2),
            "number": (0.543, 0.169, 351.9),
            "type": (0.523, 0.107, 83.8),
            "member": (0.505, 0.170, 182.0),
            "function": (0.538, 0.170, 39.5),
            "meta": (0.539, 0.170, 301.8),
            "link": (0.458, 0.126, 150.0),
            "cursor": (0.598, 0.165, 46.9),
            "fill": (0.545, 0.149, 150.0),
            "tint": (0.904, 0.040, 150.0),
            "editor": (1.0, 0.0, 0.0),
        },
        "dark": {
            "keyword": (0.745, 0.15, 150.0),
            "string": (0.733, 0.145, 259.2),
            "number": (0.749, 0.144, 352.4),
            "type": (0.734, 0.144, 83.9),
            "member": (0.707, 0.145, 182.0),
            "function": (0.745, 0.145, 44.5),
            "meta": (0.745, 0.144, 302.0),
            "link": (0.745, 0.15, 150.0),
            "cursor": (0.738, 0.170, 47.1),
            "fill": (0.545, 0.149, 150.0),
            "tint": (0.330, 0.050, 150.0),
            "editor": (0.245, 0.0, 0.0),
        },
    },
}

LIGHT_TEXT_CONTRAST = 4.5  # WCAG contrast for code and links on the editor, the sidebar and a selection.
DARK_LINK_APCA = 55  # How strongly dark-mode links read against the page.
COLOR_BLIND_SEPARATION = 0.05  # Least OKLab distance between a keyword and error red, as deuteranopes and protanopes see them.

# Fixed colors for meaning: errors, warnings, diffs, terminals, callouts. The same in every sibling.
# Red has a hue of its own, and keywords keep a clear step of lightness from it. Its lightness is set by hand: solved for
# contrast, it turns pink.
SIGNALS = {
    "red": dict(chroma=0.210, hue=25, light=0.54, dark=0.69),
    "orange": dict(chroma=0.152, hue=47.2, light=0.524, dark=0.748),
    "yellow": dict(chroma=0.130, hue=88),
    "green": dict(chroma=0.150, hue=144.1, light=0.496, dark=0.722),
    "cyan": dict(chroma=0.110, hue=205),
    "blue": dict(chroma=0.193, hue=256.2, light=0.514, dark=0.738),
    "purple": dict(chroma=0.160, hue=300),
    "pink": dict(chroma=0.160, hue=345),
}
HIGHLIGHT = {"light": dict(lightness=0.93, chroma=0.10, hue=95), "dark": dict(lightness=0.37, chroma=0.07, hue=88)}  # A highlighter, behind text.
LIGHT_SIGNAL_CONTRAST = 4.9  # WCAG contrast on white for signals.

CODE = ["keyword", "string", "number", "type", "member", "function", "meta"]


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
    """Neutral: in the 2026 blind bakeoff neutral gray beat cool, warm and tinted grays 58 times out of 63."""
    lightness = percent / 100
    return color(lightness, 0, 0)


def light_lightness(chroma, hue, contrast):
    return next(
        step / 500 for step in range(400, 150, -1) if wcag(color(step / 500, chroma, hue)["hex"], "#ffffff") >= contrast
    )


def dark_lightness(chroma, hue, contrast, page):
    return next(step / 500 for step in range(250, 500) if apca(color(step / 500, chroma, hue)["hex"], page) >= contrast)


def sibling_grays(light_ground, dark_ground):
    """The grays, leaning toward a sibling's ground. Light steps scale toward its light paper and dark steps toward its
    dark one, so contrast between them holds and every port's roles land on that sibling's ground without knowing it."""
    out = {}
    for step in GRAYS:
        lightness = step / 100
        if lightness >= 0.5:
            ground_lightness, chroma, hue = light_ground
            lightness *= ground_lightness
        else:
            ground_lightness, chroma, hue = dark_ground
            lightness = 1 - (1 - lightness) * (1 - ground_lightness) / 0.8
        out[f"gray-{step}"] = color(lightness, chroma * min(1, 4 * lightness), hue)
    return out


def sibling(name):
    """A sibling's roles in light and dark: its grays, its lead color in links and selections, and its code."""
    seeds = SIBLINGS[name]
    grays = sibling_grays(seeds["light"]["editor"], seeds["dark"]["editor"])
    modes = {}
    for mode, seed in seeds.items():
        link, fill, (tint_l, tint_c, tint_h) = seed["link"], seed["fill"], seed["tint"]
        lead = lambda lightness, chroma: color(lightness, chroma, tint_h)
        roles = dict(grays)
        if mode == "light":
            while wcag(color(*link)["hex"], color(*seed["tint"])["hex"]) < LIGHT_TEXT_CONTRAST:
                link = (link[0] - 0.002, link[1], link[2])
            roles |= {
                "link": color(*link),
                "link-hover": color(link[0] - 0.05, link[1], link[2]),
                "cursor": color(*seed["cursor"]),
                "fill": color(*fill),
                "fill-hover": color(fill[0] - 0.03, fill[1], fill[2]),
                "mark": lead(0.89, tint_c * 1.6 + 0.004),
                "selected": color(*seed["tint"]),
                "tint": lead(0.962, tint_c * 0.5),
                "wash": lead(0.983, tint_c * 0.25),
            }
        else:
            roles |= {
                "link": color(*link),
                "link-hover": color(link[0] + 0.07, link[1] * 0.75, link[2]),
                "cursor": color(*seed["cursor"]),
                "fill": color(*fill),
                "fill-hover": color(fill[0] - 0.03, fill[1], fill[2]),
                "mark": color(*seed["tint"]),
                "selected": color(*fill),
                "tint": lead(0.27, tint_c * 0.8),
                "wash": lead(0.96, tint_c * 0.5),
            }
        page = grays["gray-20"]["hex"]
        for part in CODE:
            lightness, chroma, hue = seed[part]
            if mode == "light":  # Code stays readable on a selected line, so it may sit a little deeper than its seed.
                while wcag(color(lightness, chroma, hue)["hex"], roles["selected"]["hex"]) < LIGHT_TEXT_CONTRAST:
                    lightness -= 0.002
            soft = chroma * 0.6
            roles[part] = color(lightness, chroma, hue)
            roles[f"{part}-soft"] = (
                color(light_lightness(soft, hue, 8.5), soft, hue)
                if mode == "light"
                else color(dark_lightness(soft, hue, 76, page), soft, hue)
            )
        if mode == "dark":  # Code stays readable where text is selected or a search matches, so the mark may sit deeper.
            mark = seed["tint"]
            while min(wcag(roles[part]["hex"], color(*mark)["hex"]) for part in CODE) < LIGHT_TEXT_CONTRAST:
                mark = (mark[0] - 0.005, mark[1], mark[2])
            roles["mark"] = color(*mark)
        modes[mode] = roles
    return modes


def signal(source):
    chroma, hue = source["chroma"], source["hue"]
    return {
        "light": color(source.get("light") or light_lightness(chroma, hue, LIGHT_SIGNAL_CONTRAST), chroma, hue),
        "dark": color(source.get("dark") or dark_lightness(chroma, hue, DARK_LINK_APCA, gray(20)["hex"]), chroma, hue),
    }


# How people with the two common kinds of red-green color blindness see a color (Machado 2009, full strength).
COLOR_BLINDNESS = {
    "deuteranopia": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "protanopia": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
}


def seen(hex_color, matrix):
    """A color in OKLab, as someone with this kind of color blindness sees it."""
    rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels(hex_color)]
    r, g, b = [min(1, max(0, sum(m * c for m, c in zip(row, rgb)))) for row in matrix]
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
        1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
        0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s,
    )


def check(palette):
    """Every pair of text and background must pass WCAG AA, dark links must reach APCA 55, and keywords must stay apart
    from error red for color-blind readers."""
    for name, modes in palette["accent"].items():
        light, dark = ({k: v["hex"] for k, v in modes[mode].items()} for mode in ("light", "dark"))
        pages = {"light": (light["gray-100"], light["gray-97"]), "dark": (dark["gray-20"], dark["gray-23"])}
        pairs = {
            "light button": ("#ffffff", light["fill"]),
            "light selected row": (light["gray-23"], light["selected"]),
            "light text selection": (light["gray-23"], light["mark"]),
            "light link on tint": (light["link"], light["tint"]),
            "dark button": ("#ffffff", dark["fill"]),
            "dark text selection": (dark["gray-100"], dark["mark"]),
        }
        pairs |= {f"light {part} on selection": (light[part], light["selected"]) for part in CODE + ["link"]}
        pairs |= {f"dark {part} on selection": (dark[part], dark["mark"]) for part in CODE}
        for mode, roles in (("light", light), ("dark", dark)):
            for page, where in zip(pages[mode], ("editor", "sidebar")):
                pairs |= {f"{mode} {part} on {where}": (roles[part], page) for part in CODE + ["link"]}
            pairs |= {f"{mode} {signal} on editor": (palette["signal"][signal][mode]["hex"], pages[mode][0]) for signal in palette["signal"]}
        worst = min(pairs, key=lambda pair: wcag(*pairs[pair]))
        ratio = wcag(*pairs[worst])
        if ratio < 4.5:
            raise SystemExit(f"{name}: {worst} is only {ratio:.2f}:1")
        link_apca = apca(dark["link"], dark["gray-20"])
        if link_apca < DARK_LINK_APCA:
            raise SystemExit(f"{name}: dark link reaches only APCA {link_apca:.0f}")
        apart = min(
            math.dist(seen(roles["keyword"], matrix), seen(palette["signal"]["red"][mode]["hex"], matrix))
            for mode, roles in (("light", light), ("dark", dark))
            for matrix in COLOR_BLINDNESS.values()
        )
        if apart < COLOR_BLIND_SEPARATION:
            raise SystemExit(f"{name}: keywords and error red are only {apart:.3f} apart for color-blind readers")
        print(f"{name}: lowest contrast {ratio:.1f}:1 ({worst}), dark link APCA {link_apca:.0f}, keyword vs red {apart:.3f}")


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
    out = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {2 * half} {height}" role="img" aria-label="Poster, Brass, Enamel and Patina in light and dark">'
    out += f'<rect width="{half}" height="{height}" fill="#ffffff"/><rect x="{half}" width="{half}" height="{height}" fill="{palette["gray"]["20"]["hex"]}"/>'
    for y, modes in enumerate(palette["accent"].values()):
        for side, mode in enumerate(("light", "dark")):
            for x, role in enumerate(roles):
                out += f'<rect x="{side * half + gap + x * (cell + gap)}" y="{gap + y * row + gap / 2:g}" width="{cell}" height="{row - gap}" rx="8" fill="{modes[mode][role]["hex"]}"/>'
    return out + "</svg>\n"


palette = {
    "gray": {str(step): gray(step) for step in GRAYS},
    "accent": {name: sibling(name) for name in SIBLINGS},
    "signal": {name: signal(source) for name, source in SIGNALS.items()},
    "highlight": {mode: color(**seed) for mode, seed in HIGHLIGHT.items()},
}
check(palette)
(ROOT / "palette.json").write_text(json.dumps(palette, indent=2) + "\n")
(ROOT / "palette.css").write_text(css(palette))
(ROOT / "preview.svg").write_text(preview(palette))
