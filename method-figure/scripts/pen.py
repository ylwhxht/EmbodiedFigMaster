"""Layered SVG primitives. Dimensions are in viewBox units. No baked layout or article text."""

from pathlib import Path
from contextlib import contextmanager
from html import escape
import math, re, os, base64, mimetypes

try:
    from PIL import ImageFont
except ImportError:
    ImageFont = None
from functools import lru_cache

K = "#10141c"
D = "#475361"
B = "#2456a8"
T = "#056d65"
O = "#b84d00"
R = "#bd2431"
M = "#963962"
W = "#ffffff"
ICE = "#e3ecfc"
MINT = "#dcf5f0"
SAND = "#fff0d9"
PINK = "#ffebe8"
FOG = "#f5f6f8"
GRAY = "#d1d9e4"
PEN = os.getenv("PEN_FAMILY", "Comic Sans MS") + ", Comic Sans, Chalkboard SE, Comic Neue, cursive"
MATH = os.getenv("PEN_MATH_FAMILY", "Cambria Math") + ", Cambria, Times New Roman, serif"
ASSETS = (
    Path(os.environ["METHOD_FIGURE_ASSETS"]) if os.environ.get("METHOD_FIGURE_ASSETS") else None
)
esc = lambda s: escape(str(s), quote=True)


def fmt(n):
    return ("%.3f" % n).rstrip("0").rstrip(".")


@lru_cache(maxsize=96)
def _font(size, bold, math):
    if not ImageFont:
        return None
    name = "cambria.ttc" if math else ("comicbd.ttf" if bold else "comic.ttf")
    names = [
        os.getenv("PEN_MATH" if math else "PEN_BOLD" if bold else "PEN_REGULAR"),
        "C:/Windows/Fonts/" + name,
        name,
    ]
    for n in names:
        if not n:
            continue
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass


def width(s, size=29, bold=False, eq=False):
    f = _font(round(size * 4), bold, eq)
    return (
        f.getlength(str(s)) / 4 if f else sum((1 if ord(c) > 255 else 0.63) for c in str(s)) * size
    )


def _points(ps):
    return "M" + " L".join(fmt(x) + " " + fmt(y) for x, y in ps)


class Fig:
    def __init__(self, w=1800, h=820, title="", mm=178):
        if not all(math.isfinite(n) and n > 0 for n in (w, h, mm)):
            raise ValueError("Canvas and print dimensions must be positive and finite")
        self.w = w
        self.h = h
        self.mm = mm
        self.title = title
        self.nodes = []
        self.defs = []
        self.ids = set()
        self.rect(0, 0, w, h, W, None, 0, 0, name="paper")

    def _id(self, name):
        if not name:
            return ""
        key = re.sub(r"[^A-Za-z_0-9-]", "-", str(name))
        base = key
        i = 1
        while key in self.ids:
            i += 1
            key = base + "-" + str(i)
        self.ids.add(key)
        return ' id="' + key + '"'

    @contextmanager
    def group(self, name, *, formula=False):
        """Flag only optional notation for the separate reading preview."""
        role = ' data-role="formula"' if formula else ""
        self.nodes.append("<g" + self._id(name) + role + ">")
        try:
            yield self
        finally:
            self.nodes.append("</g>")

    def raw(self, s):
        self.nodes.append(s)

    def t(self, x, y, s, z=29, c=K, b=False, a="m", limit=None, eq=False, name=None, rot=0):
        """Text centered vertically at y. Anchor l,m,r. TeX-like _{...} and ^{...} in eq mode."""
        s = str(s)
        parts = re.split(r"([_^]\{[^{}]*\})", s) if eq else [s]

        def sub(p):
            return eq and p[:2] in ("_{", "^{")

        def body(p):
            return p[2:-1] if sub(p) else p

        actual = sum(width(body(p), z * (0.74 if sub(p) else 1), b, eq) for p in parts)
        if limit and actual > limit:
            z *= limit / actual
        if z * self.mm * 72 / (25.4 * self.w) < 6.55:
            print("Check size:", str(s)[:46], round(z, 2))
        anchor = {"l": "start", "r": "end", "m": "middle", "c": "middle"}.get(a, a)
        trans = f' transform="rotate({rot} {x} {y})"' if rot else ""
        content = ""
        for p in parts:
            if sub(p):
                dy = z * (0.22 if p[0] == "_" else -0.42)
                content += f'<tspan dy="{fmt(dy)}" font-size="{fmt(z * 0.74)}">{esc(body(p))}</tspan><tspan dy="{fmt(-dy)}">&#8203;</tspan>'
            else:
                content += esc(p)
        fam = MATH if eq else PEN
        self.raw(
            f'<text{self._id(name)} x="{x}" y="{fmt(y + z * (0.31 if eq else 0.325))}" font-family="{esc(fam)}" font-size="{fmt(z)}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{anchor}"{trans}>{content}</text>'
        )

    def eq(self, x, y, s, z=34, c=K, a="m", limit=None, name=None):
        self.t(x, y, s, z, c, False, a, limit, True, name)

    def rect(self, x, y, w, h, fill=W, stroke=K, r=12, lw=2.5, dash="", name=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(
            f'<rect{self._id(name)} x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{lw}"{ds}/>'
        )

    def dot(self, x, y, r, fill=W, stroke=K, lw=2.5, name=None):
        self.raw(
            f'<circle{self._id(name)} cx="{x}" cy="{y}" r="{r}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{lw}"/>'
        )

    def path(self, d, c=K, lw=3, fill=None, dash="", opacity=1, name=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(
            f'<path{self._id(name)} d="{esc(d)}" fill="{fill or "none"}" stroke="{c or "none"}" stroke-width="{lw}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"{ds}/>'
        )

    def line(self, ps, c=K, lw=3, dash="", name=None):
        self.path(_points(ps), c, lw, None, dash, name=name)

    def arrow(self, ps, c=K, lw=3.5, dash="", head=14, halo=0, name="flow"):
        """Open V-tip. Use at least two distinct terminal points."""
        if len(ps) < 2 or tuple(ps[-1]) == tuple(ps[-2]):
            raise ValueError("An arrow must have a nonzero final segment")
        x, y = ps[-1]
        xx, yy = ps[-2]
        u = math.atan2(y - yy, x - xx)
        tips = [(x - head * math.cos(u + d), y - head * math.sin(u + d)) for d in (-0.52, 0.52)]
        with self.group(name):
            if halo:
                self.line(ps, W, lw + halo)
            self.line(ps, c, lw, dash)
            self.line([tips[0], ps[-1], tips[1]], c, lw)

    def card(self, x, y, w, h, stroke=K, fill=W, r=16, shadow=True, lw=3, name="callout"):
        with self.group(name):
            if shadow:
                self.rect(x + 6, y + 7, w, h, "#e4e5e9", None, r)
                self.rect(x + 3, y + 4, w, h, "#d3d6db", None, r)
            self.rect(x, y, w, h, fill, stroke, r, lw)

    def tab(self, x, y, s, c=B, bg=ICE, z=30, w=None, h=None, name="tab"):
        """A centered, outlined tab. Align y with the upper edge of its parent frame."""
        h = h or z * 1.55
        w = w or width(s, z, True) + 38
        with self.group(name):
            self.rect(x - w / 2, y - h / 2, w, h, bg, c, 11, 3)
            self.t(x, y, s, z, c, True, limit=w - 15)

    def badge(self, x, y, s, c=B, r=21):
        with self.group("badge"):
            self.dot(x, y, r, c, W, 3)
            self.t(x, y, s, r * 1.25, W, True, limit=r * 1.56)

    def img(self, key, x, y, w, h, r=0, outline=None, name=None):
        """PNG/JPEG kept whole, transparent assets contained, framed photos cropped to fill."""
        p = Path(key)
        if not p.is_file() and ASSETS and len(p.parts) == 1:
            p = ASSETS / (p if p.suffix else p.with_suffix(".png"))
        if not p.is_file():
            raise FileNotFoundError(f"Create or pass a standalone project image first: {key}")
        if p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            raise ValueError("Use a single PNG, JPEG or WebP asset")
        if p.resolve().is_relative_to(Path(__file__).resolve().parents[1] / "references"):
            raise ValueError("References are for comparison only")
        data = base64.b64encode(p.read_bytes()).decode()
        clip = ""
        fit = "meet"
        if r:
            fit = "slice"
            cid = "crop" + str(len(self.defs))
            self.defs.append(
                f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/></clipPath>'
            )
            clip = f' clip-path="url(#{cid})"'
        mime = mimetypes.guess_type(str(p))[0] or "image/png"
        self.raw(
            f'<image{self._id(name or "asset-" + p.stem)} x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid {fit}"{clip} href="data:{mime};base64,{data}"/>'
        )
        if outline:
            self.rect(x, y, w, h, None, outline, r, 3)

    def node(self, x, y, r, key, c=D, name="node", *, crop=False):
        """Set crop=True for a full photo. Transparent objects keep their aspect ratio."""
        with self.group(name):
            self.dot(x, y, r, W, c, 3.4)
            if crop:
                self.img(key, x - r + 3, y - r + 3, 2 * r - 6, 2 * r - 6, r - 3)
            else:
                self.img(key, x - 0.84 * r, y - 0.76 * r, 1.68 * r, 1.52 * r)

    def bar(self, x, y, w, h, fraction, c=B, n=0):
        if (
            not 0 <= fraction <= 1
            or not isinstance(n, int)
            or n < 0
            or w <= max(0, (n - 1) * 4)
            or h <= 0
        ):
            raise ValueError("Check the bar dimensions, segment count and fraction in [0, 1]")
        with self.group("bar"):
            if n:
                k = (w - (n - 1) * 4) / n
                for i in range(n):
                    self.rect(
                        x + i * (k + 4),
                        y,
                        k,
                        h,
                        c if i < round(n * fraction) else "#e7edf4",
                        None,
                        3,
                    )
            else:
                self.rect(x, y, w, h, "#e7edf4", None, 4)
                if fraction:
                    self.rect(x, y, w * fraction, h, c, None, 4)

    def save(self, p):
        out = Path(p)
        out.parent.mkdir(parents=True, exist_ok=True)
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.mm}mm" height="{fmt(self.mm * self.h / self.w)}mm" role="img"><title>{esc(self.title)}</title><defs>'
            + "".join(self.defs)
            + "</defs>\n"
            + "\n".join(self.nodes)
            + "\n</svg>"
        )
        out.write_text(svg, encoding="utf8")
