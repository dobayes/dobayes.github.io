"""Draw the dobayes marks from the bold italic vartheta of Latin Modern Math.

    python3 make_logo.py [path/to/latinmodern-math.otf]

Writes, into the folder above this one:
  logo.svg       the mark: vartheta followed by the "given" bar
  logo-dark.svg  the mark in light blue, for the dark theme
  logo-alt.svg   backup mark: the vartheta on its own
  icon.svg       app icon / favicon: white vartheta on dark blue
"""
import os
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

DEFAULT_FONTS = [
    "/usr/share/texmf/fonts/opentype/public/lm-math/latinmodern-math.otf",
    "/usr/local/texlive/2025/texmf-dist/fonts/opentype/public/lm-math/latinmodern-math.otf",
    "/Library/TeX/Root/texmf-dist/fonts/opentype/public/lm-math/latinmodern-math.otf",
]
DARK = "#03396c"      # bayesplot blue, "dark"
MID = "#6497b1"       # bayesplot blue, "mid"
DARK_MODE = "#9ec3e6" # light blue for the dark theme
VARTHETA = 0x1D751    # MATHEMATICAL BOLD ITALIC THETA SYMBOL


def load_font():
    paths = sys.argv[1:] + DEFAULT_FONTS
    for p in paths:
        if os.path.exists(p):
            return TTFont(p)
    sys.exit("latinmodern-math.otf not found; pass its path as the first argument")


def outline(font, cp, height, x, baseline):
    """Glyph `cp` scaled so its ink is `height` tall, ink left edge at x, ink bottom at baseline."""
    gs = font.getGlyphSet()
    name = font.getBestCmap()[cp]
    bp = BoundsPen(gs)
    gs[name].draw(bp)
    xmin, ymin, xmax, ymax = bp.bounds
    s = height / (ymax - ymin)
    pen = SVGPathPen(gs)
    gs[name].draw(TransformPen(pen, (s, 0, 0, -s, x - xmin * s, baseline + ymin * s)))
    return pen.getCommands(), (xmax - xmin) * s


NOTICE = ("\u00a9 2026 dobayes. All rights reserved. The dobayes name, logo and icon are original designs "
          "created for dobayes and owned by its founder. They are not covered by the repository's MIT or CC BY 4.0 licenses.")


def svg(w, h, body, title):
    meta = ('<metadata><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/"><rdf:Description>'
            f'<dc:creator>dobayes</dc:creator><dc:rights>{NOTICE}</dc:rights>'
            '</rdf:Description></rdf:RDF></metadata>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-labelledby="t">'
            f'<!-- {NOTICE} -->'
            f'<title id="t">{title}</title>{meta}{body}</svg>\n')


def mark(font, bar_colour=DARK, colour=DARK):
    """vartheta | : glyph 180 tall; the bar runs from above the glyph to below its baseline."""
    pad, gh = 10, 180
    top, base = pad + 14, pad + 14 + gh
    d, gw = outline(font, VARTHETA, gh, pad, base)
    bar_w = 22
    gap = 30
    bx = pad + gw + gap
    body = (f'<path d="{d}" fill="{colour}"/>'
            f'<rect x="{bx:.1f}" y="{pad}" width="{bar_w}" height="{gh + 28}" rx="3" fill="{bar_colour}"/>')
    return svg(bx + bar_w + pad, gh + 28 + 2 * pad, body, "dobayes: the letter vartheta followed by a vertical bar")


def alt(font):
    pad, gh = 10, 200
    d, gw = outline(font, VARTHETA, gh, pad, pad + gh)
    return svg(gw + 2 * pad, gh + 2 * pad, f'<path d="{d}" fill="{DARK}"/>', "dobayes: the letter vartheta")


def icon(font):
    size, gh = 256, 150
    _, gw = outline(font, VARTHETA, gh, 0, 0)
    d, _ = outline(font, VARTHETA, gh, (size - gw) / 2, (size + gh) / 2)
    body = f'<rect width="{size}" height="{size}" rx="60" fill="{DARK}"/><path d="{d}" fill="#ffffff"/>'
    return svg(size, size, body, "dobayes icon: white vartheta on dark blue")


if __name__ == "__main__":
    f = load_font()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    marks = (("logo.svg", mark(f)), ("logo-dark.svg", mark(f, DARK_MODE, DARK_MODE)),
             ("logo-alt.svg", alt(f)), ("icon.svg", icon(f)))
    for name, content in marks:
        with open(os.path.join(out, name), "w") as fh:
            fh.write(content)
        print("wrote", name)
