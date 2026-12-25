#!/usr/bin/env python3
"""Colour extraction for the statamic-kit identify skill.

Subcommands:

  palette  <folder>              clusters per image + pooled over all images
  focus    <image> [options]     the brand colour from a logo or a flat area
  contrast name=#hex ...         full WCAG matrix + which colours carry no text
  selftest                       proves the pipeline before real images

Clusters in CIELAB, not RGB. Equal distances in Lab roughly match equal
perceived colour differences; in RGB they do not. A k-means on RGB happily
merges dark burgundy with black while splitting three beiges the eye cannot
tell apart.

Needs pillow and numpy, in a venv (never the system python).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
except ModuleNotFoundError as exc:
    sys.exit(
        f"{exc.name} is missing. Run this script with the venv python, not the "
        "system python:\n"
        "  python3 -m venv venv && ./venv/bin/pip install -q pillow numpy\n"
        "  ./venv/bin/python colors.py selftest"
    )

MAX_SIDE = 220
SEED = 7
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


# --------------------------------------------------------------------------
# colour space
# --------------------------------------------------------------------------

def srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    """rgb in 0..1, shape (n, 3) -> Lab (D65)."""
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    m = np.array([
        [0.4124564, 0.3575761, 0.1804375],
        [0.2126729, 0.7151522, 0.0721750],
        [0.0193339, 0.1191920, 0.9503041],
    ])
    xyz = lin @ m.T
    white = np.array([0.95047, 1.0, 1.08883])
    t = xyz / white
    d = 6 / 29
    f = np.where(t > d ** 3, np.cbrt(t), t / (3 * d ** 2) + 4 / 29)
    return np.stack([
        116 * f[:, 1] - 16,
        500 * (f[:, 0] - f[:, 1]),
        200 * (f[:, 1] - f[:, 2]),
    ], axis=1)


def lab_to_srgb(lab: np.ndarray) -> np.ndarray:
    fy = (lab[:, 0] + 16) / 116
    fx = fy + lab[:, 1] / 500
    fz = fy - lab[:, 2] / 200
    d = 6 / 29
    g = lambda f: np.where(f > d, f ** 3, 3 * d ** 2 * (f - 4 / 29))
    xyz = np.stack([g(fx), g(fy), g(fz)], axis=1) * np.array([0.95047, 1.0, 1.08883])
    m = np.array([
        [3.2404542, -1.5371385, -0.4985314],
        [-0.9692660, 1.8760108, 0.0415560],
        [0.0556434, -0.2040259, 1.0572252],
    ])
    lin = np.clip(xyz @ m.T, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)


def hex_of(lab_row: np.ndarray) -> str:
    rgb = (lab_to_srgb(lab_row[None])[0] * 255).round().astype(int)
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def describe(lab_row: np.ndarray) -> str:
    L, a, b = lab_row
    c = float(np.hypot(a, b))
    h = float(np.degrees(np.arctan2(b, a)) % 360)
    return f"L*{L:5.1f} C*{c:5.1f} h{h:5.1f}"


# --------------------------------------------------------------------------
# clustering
# --------------------------------------------------------------------------

def kmeans(x: np.ndarray, k: int, weights: np.ndarray | None = None, iters: int = 60):
    """Weighted k-means with k-means++ init. Returns (centers, weight per center)."""
    rng = np.random.default_rng(SEED)
    w = np.ones(len(x)) if weights is None else weights.astype(float)
    k = min(k, len(x))

    centers = [x[rng.choice(len(x), p=w / w.sum())]]
    for _ in range(k - 1):
        d = np.min(((x[:, None, :] - np.array(centers)[None]) ** 2).sum(2), axis=1)
        p = d * w
        centers.append(x[rng.choice(len(x), p=p / p.sum())] if p.sum() > 0
                       else x[rng.integers(len(x))])
    centers = np.array(centers)

    for _ in range(iters):
        lab = np.argmin(((x[:, None, :] - centers[None]) ** 2).sum(2), axis=1)
        new = centers.copy()
        for i in range(k):
            m = lab == i
            if w[m].sum() > 0:
                new[i] = (x[m] * w[m, None]).sum(0) / w[m].sum()
        if np.allclose(new, centers, atol=1e-4):
            centers = new
            break
        centers = new

    lab = np.argmin(((x[:, None, :] - centers[None]) ** 2).sum(2), axis=1)
    mass = np.array([w[lab == i].sum() for i in range(k)])
    return centers, mass


def load(path: Path, crop=None, max_side=MAX_SIDE) -> np.ndarray:
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    return np.asarray(im, dtype=float).reshape(-1, 3) / 255


def show(centers, mass, indent="  ", floor=0.0):
    share = mass / mass.sum()
    for i in np.argsort(-share):
        if share[i] < floor:
            continue
        print(f"{indent}{hex_of(centers[i])}  {share[i] * 100:5.1f}%  {describe(centers[i])}")


# --------------------------------------------------------------------------
# contrast
# --------------------------------------------------------------------------

def luminance(h: str) -> float:
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(lin @ [0.2126, 0.7152, 0.0722])


def ratio(a: str, b: str) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# --------------------------------------------------------------------------
# subcommands
# --------------------------------------------------------------------------

def cmd_palette(args):
    folder = Path(args.folder)
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTS)
    if not files:
        sys.exit(f"no images in {folder}")

    pooled, pooled_w = [], []
    for p in files:
        centers, mass = kmeans(srgb_to_lab(load(p)), args.k)
        print(f"\n{p.name}")
        show(centers, mass)
        pooled.append(centers)
        # every image weighs the same, whatever its resolution
        pooled_w.append(mass / mass.sum() / len(files))

    centers, mass = kmeans(np.vstack(pooled), args.k_global,
                           weights=np.concatenate(pooled_w))
    print(f"\n=== pooled over {len(files)} images ===")
    show(centers, mass, floor=0.005)


def cmd_focus(args):
    """The brand colour usually covers a few percent of the area.

    A plain dominance count misses it: a logo is mostly background and the
    ink is a fraction. So first filter for what marks a brand colour (dark
    and chromatic, or light), and only then cluster.
    """
    crop = tuple(int(v) for v in args.crop.split(",")) if args.crop else None
    lab = srgb_to_lab(load(Path(args.image), crop=crop, max_side=args.max_side))
    c = np.hypot(lab[:, 1], lab[:, 2])

    if args.light:
        sel = lab[(lab[:, 0] > args.l_min) & (c > args.c_min)]
        what = f"light (L*>{args.l_min}, C*>{args.c_min})"
    else:
        sel = lab[(lab[:, 0] < args.l_max) & (c > args.c_min)]
        what = f"dark chromatic (L*<{args.l_max}, C*>{args.c_min})"

    if len(sel) < 50:
        sys.exit(f"too few pixels after filtering ({len(sel)}) — loosen the thresholds")

    centers, mass = kmeans(sel, args.k)
    print(f"{Path(args.image).name} — {what} — {len(sel)} px")
    show(centers, mass)


def cmd_contrast(args):
    pal = {}
    for item in args.colors:
        if "=" not in item:
            sys.exit(f"expected name=#hex, got: {item}")
        name, hx = item.split("=", 1)
        hx = "#" + hx.lstrip("#").upper()
        if len(hx) != 7:
            sys.exit(f"invalid hex: {item}")
        pal[name] = hx

    names = list(pal)
    width = max(len(n) for n in names) + 1

    print("Full matrix (foreground on background)\n")
    print(" " * width + "".join(f"{n:>9}" for n in names))
    for fg in names:
        row = "".join(f"{ratio(pal[fg], pal[bg]):9.2f}" for bg in names)
        print(f"{fg:<{width}}{row}")

    print("\nBody text needs 4.5 — large text and borders 3.0\n")
    fill_only = []
    for bg in names:
        ok = [fg for fg in names if fg != bg and ratio(pal[fg], pal[bg]) >= 4.5]
        big = [fg for fg in names if fg != bg and 3.0 <= ratio(pal[fg], pal[bg]) < 4.5]
        if ok:
            best = max(ok, key=lambda fg: ratio(pal[fg], pal[bg]))
            print(f"on {bg} ({pal[bg]}): text can be {', '.join(ok)} "
                  f"— best is {best} ({ratio(pal[best], pal[bg]):.2f})")
        else:
            fill_only.append(bg)
            near = max(big, key=lambda fg: ratio(pal[fg], pal[bg])) if big else None
            hint = (f" — highest is {near} at {ratio(pal[near], pal[bg]):.2f}"
                    if near else "")
            print(f"on {bg} ({pal[bg]}): NO text reaches AA{hint}")

    if fill_only:
        print(f"\nFILL-ONLY COLOURS — carry no body text: {', '.join(fill_only)}")
        print("Show these colours next to their text in the report, not under it.")


def cmd_selftest(args):
    """Proves the pipeline is right before it meets real images."""
    known = ["#FFFFFF", "#000000", "#C8102E", "#0057B8", "#F5E6D3", "#2D3A2E"]
    rgb = np.array([[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in known])
    back = [hex_of(l) for l in srgb_to_lab(rgb)]
    assert known == back, f"round trip broken: {list(zip(known, back))}"
    print("Lab round trip exact on 6 control colours")

    im = Image.new("RGB", (100, 100), (245, 230, 211))
    for y in range(60, 90):
        for x in range(100):
            im.putpixel((x, y), (45, 58, 46))
    for y in range(90, 100):
        for x in range(100):
            im.putpixel((x, y), (200, 87, 52))
    arr = np.asarray(im, dtype=float).reshape(-1, 3) / 255
    centers, mass = kmeans(srgb_to_lab(arr), 3)
    share = mass / mass.sum()
    got = sorted(zip((hex_of(c) for c in centers), share), key=lambda t: -t[1])
    want = [("#F5E6D3", 0.60), ("#2D3A2E", 0.30), ("#C85734", 0.10)]
    for (gh, gs), (wh, ws) in zip(got, want):
        assert gh == wh and abs(gs - ws) < 0.005, f"got {got}, expected {want}"
    print("Composition recovered exactly: 60/30/10 on a known test image")
    print("\nOK")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("palette", help="clusters per image + pooled")
    p.add_argument("folder")
    p.add_argument("--k", type=int, default=6, help="clusters per image")
    p.add_argument("--k-global", type=int, default=8, help="clusters pooled")
    p.set_defaults(func=cmd_palette)

    p = sub.add_parser("focus", help="the brand colour from a logo or flat area")
    p.add_argument("image")
    p.add_argument("--crop", help="x,y,x2,y2 to zoom in on a part")
    p.add_argument("--light", action="store_true", help="look for the light ground instead of the ink")
    p.add_argument("--l-max", type=float, default=45, help="max L* for dark ink")
    p.add_argument("--l-min", type=float, default=85, help="min L* with --light")
    p.add_argument("--c-min", type=float, default=15, help="min chroma")
    p.add_argument("--k", type=int, default=3)
    p.add_argument("--max-side", type=int, default=400)
    p.set_defaults(func=cmd_focus)

    p = sub.add_parser("contrast", help="WCAG matrix over the whole palette")
    p.add_argument("colors", nargs="+", metavar="name=#hex")
    p.set_defaults(func=cmd_contrast)

    p = sub.add_parser("selftest", help="proves the pipeline is right")
    p.set_defaults(func=cmd_selftest)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
