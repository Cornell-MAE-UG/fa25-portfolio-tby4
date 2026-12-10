"""Draw the project cover illustrations in assets/images/covers/.

Run from anywhere:   python _tools/make_covers.py            (all covers)
                     python _tools/make_covers.py wrench pump  (just some)

Every cover is 1800 x 1200 px (3:2) in one shared style: dark background with a
soft colored glow, a faint grid, white line art, one accent color per project
and small monospace labels. The drawings use the real numbers from each write-up.
(Jekyll ignores this folder because its name starts with an underscore.)
"""
import io
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import to_rgb
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch, FancyBboxPatch,
                                PathPatch, Polygon, Rectangle)
from matplotlib.path import Path
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "images", "covers")

W, H = 180, 120          # drawing units, 1 unit = 10 px
BG = "#0b0c0f"
INK = "#eef0f2"
DIM = "#8a9099"
DARK = "#14161b"

_FONT_PATHS = ["C:/Windows/Fonts/consola.ttf", "/System/Library/Fonts/Menlo.ttc",
               "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"]
MONO_PATH = next((p for p in _FONT_PATHS if os.path.exists(p)), None)


# ----------------------------------------------------------------- helpers

def canvas(glow, at=(0.5, 0.5), radius=0.8, strength=0.9):
    fig = plt.figure(figsize=(W / 10, H / 10), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    ny, nx = 300, 450
    y, x = np.mgrid[0:1:ny * 1j, 0:1:nx * 1j]
    d = np.hypot((x - at[0]) * 1.5, y - at[1]) / radius
    t = (np.clip(1 - d, 0, 1) ** 2 * strength)[..., None]
    vig = (1 - 0.4 * np.clip(np.hypot((x - 0.5) * 1.5, y - 0.5), 0, 1) ** 2)[..., None]
    img = (np.array(to_rgb(BG)) * (1 - t) + np.array(to_rgb(glow)) * t) * vig
    ax.imshow(np.clip(img, 0, 1), extent=[0, W, 0, H], origin="lower",
              zorder=-20, interpolation="bicubic")
    for g in range(0, W + 1, 5):
        ax.plot([g, g], [0, H], color="white", lw=0.5,
                alpha=0.055 if g % 20 == 0 else 0.022, zorder=-19)
    for g in range(0, H + 1, 5):
        ax.plot([0, W], [g, g], color="white", lw=0.5,
                alpha=0.055 if g % 20 == 0 else 0.022, zorder=-19)
    return fig, ax


def text(ax, x, y, s, size=26, color=DIM, ha="left", va="center", z=20, **kw):
    fp = fm.FontProperties(fname=MONO_PATH) if MONO_PATH else fm.FontProperties(family="monospace")
    fp.set_size(size * 0.72)
    ax.text(x, y, s, fontproperties=fp, color=color, ha=ha, va=va, zorder=z, **kw)


def frame(ax, fig_no, title, note=None, note_color=INK):
    m, n = 6, 3.2
    for cx, cy, sx, sy in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        ax.plot([cx, cx + sx * n], [cy, cy], color=DIM, lw=1.4, alpha=0.8, zorder=20)
        ax.plot([cx, cx], [cy, cy + sy * n], color=DIM, lw=1.4, alpha=0.8, zorder=20)
    text(ax, 11, H - 11, f"FIG. {fig_no:02d}", color=DIM)
    text(ax, W - 11, H - 11, title, color=DIM, ha="right")
    if note:
        text(ax, W - 11, 11, note, color=note_color, ha="right")


def glow(ax, x, y, color, lw=2.5, z=5, alpha=1.0, ls="-"):
    for mult, a in ((9, 0.035), (5, 0.07), (2.4, 0.18)):
        ax.plot(x, y, color=color, lw=lw * mult, alpha=a * alpha, ls=ls,
                solid_capstyle="round", zorder=z)
    ax.plot(x, y, color=color, lw=lw, alpha=alpha, ls=ls, solid_capstyle="round", zorder=z + 0.1)


def line(ax, x, y, color=INK, lw=2, alpha=1.0, z=5, ls="-"):
    ax.plot(x, y, color=color, lw=lw, alpha=alpha, ls=ls, solid_capstyle="round",
            solid_joinstyle="round", zorder=z)


def arrow(ax, p0, p1, color=INK, lw=2, size=26, z=8, rad=0.0, alpha=1.0):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=size, color=color,
                                 lw=lw, alpha=alpha, shrinkA=0, shrinkB=0, zorder=z,
                                 connectionstyle=f"arc3,rad={rad}"))


def spring(x, y0, y1, w=2.6, n=6, end=2.0):
    xs, ys = [x, x], [y0, y0 + end]
    step = (y1 - y0 - 2 * end) / (2 * n)
    for i in range(2 * n):
        xs.append(x + (w if i % 2 == 0 else -w))
        ys.append(y0 + end + step * (i + 0.5))
    xs += [x, x]
    ys += [y1 - end, y1]
    return np.array(xs), np.array(ys)


def hatch_ground(ax, x0, x1, y, step=2.5, depth=2.5, alpha=0.35):
    line(ax, [x0, x1], [y, y], color=INK, lw=2, alpha=0.8)
    for x in np.arange(x0 + step, x1 + 0.01, step):
        line(ax, [x, x - depth], [y, y - depth], color=INK, lw=1, alpha=alpha)


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=100, facecolor=BG)
    plt.close(fig)
    buf.seek(0)
    path = os.path.join(OUT, name + ".jpg")
    Image.open(buf).convert("RGB").save(path, quality=88, optimize=True, progressive=True)
    print("wrote", os.path.relpath(path, ROOT), f"{os.path.getsize(path) // 1024} KB")


def circle_hit(p0, r0, p1, r1):
    """Both intersection points of two circles."""
    d = np.linalg.norm(p1 - p0)
    a = (r0 ** 2 - r1 ** 2 + d ** 2) / (2 * d)
    h = np.sqrt(max(r0 ** 2 - a ** 2, 0.0))
    mid = p0 + a * (p1 - p0) / d
    perp = np.array([-(p1 - p0)[1], (p1 - p0)[0]]) / d
    return mid + h * perp, mid - h * perp


# ----------------------------------------------------------------- 01 suspension

def suspension():
    from scipy.integrate import solve_ivp

    accent = "#4fd8ff"
    fig, ax = canvas("#0c3a4c", at=(0.62, 0.55), radius=0.85)

    # quarter-car model from the write-up
    m2, m1, k2, k1, b = 319.0, 37.5, 30000.0, 300000.0, 3500.0
    kp, kd, ki = 33000.0, 8000.0, 1000.0

    # ---- schematic (left)
    def road_y(x):
        return 14 + np.where((x > 27) & (x < 63), 6.5 * np.sin(np.pi * (x - 27) / 36), 0)

    xr = np.linspace(8, 80, 400)
    line(ax, xr, road_y(xr), color=INK, lw=2.4)
    for x in np.arange(10, 80, 2.6):
        line(ax, [x, x - 2.4], [road_y(np.array(x)) - 0.2, road_y(np.array(x)) - 2.6],
             color=INK, lw=1, alpha=0.25)
    ax.add_patch(Circle((45, 21.9), 1.3, fc=DARK, ec=INK, lw=1.8, zorder=6))
    sx, sy = spring(45, 22, 31, w=2.0, n=4, end=1.2)
    line(ax, sx, sy, lw=2)
    text(ax, 49, 26.5, "k1", color=DIM, size=22)

    def mass(x0, y0, w, h, label, alpha=1.0, ls="-", z=6):
        ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=1.6",
                                    fc=DARK if alpha == 1 else "none", ec=INK, lw=2.2,
                                    alpha=alpha, ls=ls, zorder=z))
        if label:
            text(ax, x0 + w / 2, y0 + h / 2, label, color=INK, ha="center", size=24, z=z + 1)

    mass(29, 31, 32, 10, "m1 · 37.5 kg")
    # suspension: spring, damper, active actuator
    sx, sy = spring(36, 41, 64, w=2.4, n=6, end=2)
    line(ax, sx, sy, lw=2)
    text(ax, 31.5, 52.5, "k2", size=22, ha="right")
    line(ax, [45, 45], [41, 47], lw=2)
    line(ax, [42, 42, 48, 48], [55, 47, 47, 55], lw=2)
    line(ax, [42.8, 47.2], [52, 52], lw=2.6)
    line(ax, [45, 45], [52, 64], lw=2)
    text(ax, 40.6, 59, "b", size=22, ha="center", color=DIM)
    for yy in (41, 64):
        line(ax, [54, 54], [yy, yy + (5 if yy == 41 else -5)], color=accent, lw=2)
    ax.add_patch(FancyBboxPatch((51.6, 46), 4.8, 13, boxstyle="round,pad=0,rounding_size=1",
                                fc="#0b2a36", ec=accent, lw=2.2, zorder=6))
    glow(ax, [51.6, 56.4, 56.4, 51.6, 51.6], [46, 46, 59, 59, 46], accent, lw=1.2, z=5.5, alpha=0.7)
    arrow(ax, (54, 52.5), (54, 57.6), color=accent, lw=1.6, size=14)
    arrow(ax, (54, 52.5), (54, 47.4), color=accent, lw=1.6, size=14)
    text(ax, 59, 52.5, "f", color=accent, size=24)
    for off, a in ((7, 0.10), (3.5, 0.22)):
        mass(27, 64 + off, 36, 15, None, alpha=a, ls="--", z=4)
    mass(27, 64, 36, 15, "m2 · 319 kg")
    # coordinates
    for y, lab in ((71.5, "x2"), (36, "x1"), (14, "g")):
        line(ax, [12, 22], [y, y], color=DIM, lw=1.2, ls=(0, (3, 3)), alpha=0.8)
        arrow(ax, (16, y), (16, y + 6), color=DIM, lw=1.4, size=14)
        text(ax, 13.5, y + 3.5, lab, size=20, ha="right")

    # ---- Bode magnitude (top right)
    w = np.logspace(0, 2, 600)
    s = 1j * w
    C = kp + kd * s + ki / s

    def x2_over_g(ctrl):
        return k1 * (b * s + k2) / ((m2 * s ** 2 + b * s + k2 + ctrl) * (m1 * s ** 2 + b * s + k2 + k1)
                                    - (b * s + k2) * (b * s + k2 + ctrl))

    db_p = 20 * np.log10(np.abs(x2_over_g(0)))
    db_a = 20 * np.log10(np.abs(x2_over_g(C)))
    bx0, bx1, by0, by1 = 92, 170, 70, 102
    db_lo, db_hi = -45, 12

    def bxy(wv, db):
        return bx0 + (np.log10(wv)) / 2 * (bx1 - bx0), by0 + (np.clip(db, db_lo, db_hi) - db_lo) / (db_hi - db_lo) * (by1 - by0)

    line(ax, [bx0, bx0, bx1], [by1, by0, by0], color=DIM, lw=1.2, alpha=0.7)
    for wv, lab in ((1, "1"), (10, "10"), (100, "100 rad/s")):
        X, _ = bxy(wv, 0)
        line(ax, [X, X], [by0, by0 - 1.2], color=DIM, lw=1.2)
        text(ax, X, by0 - 3.6, lab, size=18, ha="center" if wv < 100 else "right")
    X0, Y0 = bxy(1, 0)
    line(ax, [bx0, bx1], [Y0, Y0], color=DIM, lw=1, alpha=0.4, ls=(0, (2, 3)))
    text(ax, bx0 - 1.5, Y0, "0 dB", size=18, ha="right")
    x, y = bxy(w, db_p)
    line(ax, x, y, color=INK, lw=2.2, alpha=0.75, z=6)
    x, y = bxy(w, db_a)
    glow(ax, x, y, accent, lw=2.6, z=7)
    ipk = np.argmax(db_p)
    px, py = bxy(w[ipk], db_p[ipk])
    line(ax, [px, px], [by0, py], color=accent, lw=1.2, ls=(0, (2, 3)), alpha=0.9)
    ax.add_patch(Circle((px, py), 1.1, fc=accent, ec="none", zorder=9))
    ax.add_patch(Circle((px, py), 2.4, fc="none", ec=accent, lw=1.2, alpha=0.6, zorder=9))
    text(ax, px + 3.5, py + 2.2, f"PEAK {w[ipk]:.2f} rad/s", color=accent, size=20)
    text(ax, bx0, by1 + 4.5, "|X2/G| · BODY RESPONSE", size=20)

    # ---- speed-hump simulation at 22 mph (bottom right)
    v, Lh, hh = 9.94, 3.66, 0.089
    T = Lh / v

    def road(t):
        return hh * np.sin(np.pi * t / T) if 0 <= t <= T else 0.0

    def rhs(t, st, active):
        x2, v2, x1, v1, ie = st
        f = -(kp * x2 + kd * v2 + ki * ie) if active else 0.0
        fs = k2 * (x2 - x1) + b * (v2 - v1)
        return [v2, (-fs + f) / m2, v1, (fs - k1 * (x1 - road(t)) - f) / m1, x2]

    t = np.linspace(0, 2.2, 1500)
    acc = {}
    for active in (False, True):
        sol = solve_ivp(rhs, (0, 2.2), [0, 0, 0, 0, 0], t_eval=t, args=(active,), max_step=0.002)
        acc[active] = np.gradient(sol.y[1], t)
    ax0, ax1, ay0, ay1 = 92, 170, 18, 52
    amax = 11.0

    def axy(tv, a):
        return ax0 + tv / 2.2 * (ax1 - ax0), (ay0 + ay1) / 2 + a / amax * (ay1 - ay0) / 2

    line(ax, [ax0, ax0], [ay0, ay1], color=DIM, lw=1.2, alpha=0.7)
    x, y = axy(np.array([0, 2.2]), np.zeros(2))
    line(ax, x, y, color=DIM, lw=1, alpha=0.5)
    hx = axy(np.array([0, T]), np.zeros(2))[0]
    ax.add_patch(Rectangle((hx[0], ay0), hx[1] - hx[0], ay1 - ay0, fc=accent, alpha=0.06, zorder=1))
    text(ax, (hx[0] + hx[1]) / 2, ay0 - 3, "HUMP", size=16, ha="center")
    x, y = axy(t, acc[False])
    ax.fill_between(x, (ay0 + ay1) / 2, y, color=INK, alpha=0.06, lw=0, zorder=2)
    line(ax, x, y, color=INK, lw=2, alpha=0.6, z=6)
    x, y = axy(t, acc[True])
    glow(ax, x, y, accent, lw=2.6, z=7)
    text(ax, ax0, ay1 + 4.5, "BODY ACCEL · SPEED HUMP @ 22 MPH", size=20)
    lx = 150
    line(ax, [lx, lx + 4], [ay1 - 1, ay1 - 1], color=INK, lw=2, alpha=0.6)
    text(ax, lx + 5.5, ay1 - 1, "PASSIVE", size=16)
    glow(ax, [lx, lx + 4], [ay1 - 5, ay1 - 5], accent, lw=2)
    text(ax, lx + 5.5, ay1 - 5, "PID", size=16, color=accent)

    frame(ax, 5, "QUARTER-CAR · TOYOTA PRIUS")
    save(fig, "active-suspension")


# ----------------------------------------------------------------- 02 torque wrench

def wrench():
    fig, ax = canvas("#221d58", at=(0.42, 0.55), radius=0.9, strength=0.85)
    cmap = plt.get_cmap("turbo")
    s, k = 6.9, 2.3            # units per inch along the bar, width exaggeration
    x0, y0 = 22, 68            # drive center
    L, delta = 18.0, 1.36      # load point and deflection (in)
    dvis = delta * s * 1.25    # drawn deflection

    def defl(x):
        return np.where(x <= L, delta * x ** 2 * (3 * L - x) / (2 * L ** 3),
                        delta + 1.5 * delta / L * (x - L))

    def smooth(u):
        u = np.clip(u, 0, 1)
        return u * u * (3 - 2 * u)

    def half_w(x):
        hw = 0.17 + 0.33 * np.exp(-(x / 0.6) ** 2)
        grip = smooth((x - 16.3) / 0.5) * (1 - smooth((x - 19.1) / 0.4))
        return hw + (0.375 - 0.17) * grip * (x > 15)

    xs = np.linspace(0, 19.5, 700)
    X = x0 + xs * s
    Yc = y0 - defl(xs) / delta * dvis
    Hw = half_w(xs) * s * k
    # rounded end
    tip = np.clip((xs - 19.15) / 0.35, 0, 1)
    Hw = Hw * np.sqrt(np.clip(1 - tip ** 2, 0, 1))
    stress = np.where(xs < L, (L - xs) / L * (0.17 / half_w(xs)) ** 2, 0.0)

    # undeformed ghost
    for sgn in (1, -1):
        line(ax, X, y0 + sgn * Hw, color=INK, lw=1.2, alpha=0.28, ls=(0, (4, 4)), z=3)
    # stress-colored deformed bar
    quads, cols = [], []
    for i in range(len(xs) - 1):
        quads.append([(X[i], Yc[i] - Hw[i]), (X[i + 1], Yc[i + 1] - Hw[i + 1]),
                      (X[i + 1], Yc[i + 1] + Hw[i + 1]), (X[i], Yc[i] + Hw[i])])
        cols.append(cmap(0.08 + 0.88 * stress[i]))
    ax.add_collection(PolyCollection(quads, facecolors=cols, edgecolors=cols, lw=0.6, zorder=6))
    for sgn in (1, -1):
        line(ax, X, Yc + sgn * Hw, color="white", lw=1.4, alpha=0.55, z=7)
    # head and drive
    r_head = 0.5 * s * k
    ax.add_patch(Circle((x0, y0), r_head * 2.2, fc=cmap(0.96), ec="none", alpha=0.05, zorder=4))
    ax.add_patch(Circle((x0, y0), r_head, fc=cmap(0.93), ec="white", lw=1.6, zorder=8))
    q = 0.375 * s * k / 2
    ax.add_patch(Rectangle((x0 - q, y0 - q), 2 * q, 2 * q, fc="#15161c", ec="white", lw=1.4, zorder=9))
    # pointer and scale at the grip end
    xe = x0 + 20.2 * s
    line(ax, [x0, xe], [y0, y0], color=INK, lw=1.2, alpha=0.55, ls=(0, (1.5, 3)), z=5)
    ye = y0 - defl(np.array(19.5)) / delta * dvis
    for i, yy in enumerate(np.linspace(y0, ye, 13)):
        line(ax, [xe, xe + (2.6 if i % 4 == 0 else 1.4)], [yy, yy], color=INK, lw=1.4, alpha=0.8)
    line(ax, [xe, xe], [y0, ye], color=INK, lw=1.4, alpha=0.8)
    text(ax, xe + 4, y0, "0", size=18, color=DIM)
    text(ax, xe + 4, ye, "600", size=18, color=INK)
    # load
    xl = x0 + L * s
    yl = y0 - dvis + half_w(np.array(L)) * s * k
    arrow(ax, (xl, yl + 15), (xl, yl + 1.5), color=INK, lw=2.4, size=30)
    text(ax, xl, yl + 18.5, "P = 33.3 lbf", size=20, color=INK, ha="center")
    # torque arc
    th = np.linspace(np.radians(150), np.radians(260), 80)
    R = r_head + 6
    glow(ax, x0 + R * np.cos(th), y0 + R * np.sin(th), "#ffe26a", lw=2, z=8)
    arrow(ax, (x0 + R * np.cos(th[-3]), y0 + R * np.sin(th[-3])),
          (x0 + R * np.cos(th[-1]) + 0.6, y0 + R * np.sin(th[-1]) - 0.2), color="#ffe26a", lw=2, size=24)
    text(ax, x0 - 4, y0 + R + 4.5, "T = 600 in·lbf", size=20, color="#ffe26a")
    # dimension line
    yd = y0 - 26
    line(ax, [x0, xl], [yd, yd], color=DIM, lw=1.2)
    for xx in (x0, xl):
        line(ax, [xx, xx], [yd - 2, yd + 2], color=DIM, lw=1.2)
    text(ax, (x0 + xl) / 2, yd - 3.5, "L = 18 in", size=20, ha="center")
    text(ax, xe + 4, ye - 6, f"δ = {delta} in", size=20, color=INK, ha="center")
    # stress colorbar
    cb = np.linspace(0, 1, 256)[None, :]
    ax.imshow(cmap(0.08 + 0.88 * cb), extent=[118, 166, 21, 23.4], aspect="auto", zorder=9)
    text(ax, 118, 26.8, "MAX PRINCIPAL STRESS", size=16)
    text(ax, 118, 17.5, "0", size=16)
    text(ax, 166, 17.5, "62.3 ksi", size=16, ha="right")

    frame(ax, 9, "TORQUE WRENCH · PH 13-8Mo H1000")
    save(fig, "torque-wrench")


# ----------------------------------------------------------------- 03 strandbeest

def jansen_leg(theta):
    """Joint positions of one Theo Jansen leg (his 'holy numbers'), crank at the origin."""
    a, b, c, d, e, f, g, h, i, j, k, l, m = (38, 41.5, 39.3, 40.1, 55.8, 39.4, 36.7,
                                              65.7, 49, 50, 61.9, 7.8, 15)
    O = np.array([0.0, 0.0])
    B = np.array([-a, -l])
    M = m * np.array([np.cos(theta), np.sin(theta)])
    J1 = max(circle_hit(M, j, B, b), key=lambda p: p[1])
    J2 = min(circle_hit(M, k, B, c), key=lambda p: p[1])
    J3 = min(circle_hit(J1, e, B, d), key=lambda p: p[0])
    J4 = min(circle_hit(J3, f, J2, g), key=lambda p: p[0])
    F = min(circle_hit(J4, h, J2, i), key=lambda p: p[1])
    return dict(O=O, B=B, M=M, J1=J1, J2=J2, J3=J3, J4=J4, F=F)


LINKS = [("O", "M"), ("M", "J1"), ("M", "J2"), ("B", "J1"), ("B", "J2"), ("B", "J3"),
         ("J1", "J3"), ("J3", "J4"), ("J2", "J4"), ("J4", "F"), ("J2", "F")]


def strandbeest():
    accent = "#ffb347"
    fig, ax = canvas("#4a2c08", at=(0.5, 0.62), radius=0.85, strength=0.85)
    sc, cx, cy = 0.6, 92, 76

    def place(p, mirror=False):
        return np.array([cx + (-p[0] if mirror else p[0]) * sc, cy + p[1] * sc])

    def leg(theta, mirror):
        th = np.pi - theta if mirror else theta
        return {kk: place(vv, mirror) for kk, vv in jansen_leg(th).items()}

    # wind
    rng = np.random.default_rng(4)
    for yy in np.linspace(14, 108, 15):
        xs = np.linspace(0, W, 300)
        ys = yy + 1.6 * np.sin(xs / 17 + yy) + 0.8 * np.sin(xs / 7.3 + 2 * yy)
        start = rng.uniform(0, 60)
        seg = (xs > start) & (xs < start + rng.uniform(50, 110))
        line(ax, xs[seg], ys[seg], color=INK, lw=1, alpha=0.09, z=1)
        if rng.random() < 0.45:
            jx = np.where(seg)[0][-1]
            arrow(ax, (xs[jx - 4], ys[jx - 4]), (xs[jx], ys[jx]), color=INK, lw=1, size=12, alpha=0.25, z=1)
    text(ax, 11, 100, "WIND →", color=DIM, size=20)

    # foot paths
    ths = np.linspace(0, 2 * np.pi, 361)
    for mirror in (False, True):
        path = np.array([leg(t, mirror)["F"] for t in ths])
        glow(ax, path[:, 0], path[:, 1], accent, lw=2.2, z=3, alpha=0.9)
    ground = min(np.array([leg(t, False)["F"] for t in ths])[:, 1]) - 1.0
    hatch_ground(ax, 16, 168, ground, alpha=0.18)

    # legs: dim phases behind, bright pair in front
    def draw_leg(P, color, lw, alpha, z, joints=False, tri_alpha=0.0):
        for tri in (("B", "J1", "J3"), ("J2", "J4", "F")):
            if tri_alpha:
                ax.add_patch(Polygon([P[n] for n in tri], closed=True, fc=color, alpha=tri_alpha,
                                     ec="none", zorder=z - 0.5))
        for p, q in LINKS:
            line(ax, [P[p][0], P[q][0]], [P[p][1], P[q][1]], color=color, lw=lw, alpha=alpha, z=z)
        if joints:
            for n in ("M", "J1", "J2", "J3", "J4"):
                ax.add_patch(Circle(P[n], 1.0, fc=DARK, ec=color, lw=1.6, zorder=z + 1))
            ax.add_patch(Circle(P["F"], 1.5, fc=accent, ec="none", zorder=z + 1))

    for ph in (3.14,):
        for mirror in (False, True):
            draw_leg(leg(1.0 + ph, mirror), INK, 1.3, 0.16, 4)
    front = 1.0
    for mirror in (False, True):
        draw_leg(leg(front, mirror), INK, 2.6, 0.95, 7, joints=True, tri_alpha=0.10)
    # frame bar through the fixed pivots, crank and hub
    L_, R_ = leg(front, False), leg(front, True)
    line(ax, [L_["B"][0], R_["B"][0]], [L_["B"][1], R_["B"][1]], color=INK, lw=4, alpha=0.9, z=8)
    line(ax, [L_["B"][0], L_["O"][0], R_["B"][0]], [L_["B"][1], L_["O"][1], R_["B"][1]],
         color=INK, lw=2, alpha=0.6, z=8)
    for P in (L_["B"], R_["B"]):
        ax.add_patch(Circle(P, 1.5, fc=DARK, ec=INK, lw=2, zorder=9))
    ax.add_patch(Circle(L_["O"], 15 * sc, fc="none", ec=accent, lw=1.2, ls=(0, (2, 3)), alpha=0.7, zorder=6))
    ax.add_patch(Circle(L_["O"], 2.0, fc=accent, ec="none", zorder=9))

    # turbine on a mast above the crank
    tx, ty = 34, 86
    line(ax, [tx, cx], [ty, cy], color=INK, lw=1.6, alpha=0.4, ls=(0, (3, 3)), z=5)
    for n in range(6):
        ang = n * np.pi / 3 + 0.3
        tt = np.linspace(0, 1, 30)
        r = 3 + 9 * tt
        a = ang + 0.5 * tt
        bx, by = tx + r * np.cos(a), ty + r * np.sin(a) * 0.55
        ax.add_patch(Polygon(np.column_stack([np.r_[bx, (tx + r * np.cos(a + 0.28))[::-1]],
                                              np.r_[by, (ty + r * np.sin(a + 0.28) * 0.55)[::-1]]]),
                             closed=True, fc=INK, alpha=0.75, ec="none", zorder=7))
    ax.add_patch(Circle((tx, ty), 2.2, fc=accent, ec="none", zorder=8))
    text(ax, tx, ty - 10, "TURBINE", size=18, ha="center")
    text(ax, W - 11, 11, "WIND → TURBINE → CRANK → LEGS", size=18, color=DIM, ha="right")

    frame(ax, 2, "STRANDBEEST · JANSEN LINKAGE")
    save(fig, "strandbeest")


# ----------------------------------------------------------------- 04 water pump

def pump():
    accent = "#55c2ff"
    fig, ax = canvas("#0a2d5e", at=(0.38, 0.5), radius=0.8, strength=0.9)
    cx, cy = 66, 56
    cmap = plt.get_cmap("Blues")

    # control volume
    ax.add_patch(FancyBboxPatch((18, 10), 104, 96, boxstyle="round,pad=0,rounding_size=4",
                                fc="none", ec=INK, lw=1.4, ls=(0, (5, 4)), alpha=0.45, zorder=2))
    text(ax, 21, 102, "CONTROL VOLUME", size=16)

    # volute (clockwise spiral, discharge at the top heading right)
    phi = np.linspace(0, 2 * np.pi, 400)
    r = 30 + 10 * phi / (2 * np.pi)
    vx, vy = cx + (r + 1.5) * np.sin(phi), cy + (r + 1.5) * np.cos(phi)
    pipe_end = 132
    out_x = np.r_[vx, pipe_end]
    out_y = np.r_[vy, cy + 41.5]
    inside = Polygon(np.column_stack([np.r_[out_x, pipe_end, cx],
                                      np.r_[out_y, cy + 28.5, cy + 28.5]]),
                     closed=True, fc="#0e2440", ec="none", alpha=0.55, zorder=2)
    ax.add_patch(inside)
    line(ax, out_x, out_y, color=INK, lw=3.2, z=6)
    line(ax, [cx, pipe_end], [cy + 28.5, cy + 28.5], color=INK, lw=3.2, z=6)
    tongue = np.linspace(-0.25, 0, 20)
    line(ax, cx + 28.5 * np.sin(tongue), cy + 28.5 * np.cos(tongue), color=INK, lw=3.2, z=6)
    text(ax, cx - 34, cy - 37, "VOLUTE", size=18)

    # flow: spirals from the eye, faster outward
    for n in range(14):
        p0 = n * 2 * np.pi / 14
        rr = np.linspace(5, 37, 140)
        pp = p0 + 0.105 * (rr - 5) + 0.0009 * (rr - 5) ** 2
        xs, ys = cx + rr * np.sin(pp), cy + rr * np.cos(pp)
        pts = np.column_stack([xs, ys]).reshape(-1, 1, 2)
        segs = np.concatenate([pts[:-1], pts[1:]], axis=1)
        speed = np.linspace(0.25, 1, len(segs))
        lc = LineCollection(segs, colors=[(*to_rgb(accent), a * 0.75) for a in speed ** 1.5],
                            linewidths=1.6 + 1.6 * speed, zorder=4, capstyle="round")
        ax.add_collection(lc)
        lc.set_clip_path(inside)
    for yy, a in ((cy + 31, 0.6), (cy + 35, 0.95), (cy + 39, 0.6)):
        glow(ax, [cx + 8, pipe_end - 6], [yy, yy], accent, lw=1.8, z=5, alpha=a)
        arrow(ax, (pipe_end - 10, yy), (pipe_end - 2, yy), color=accent, lw=1.8, size=18, alpha=a)

    # impeller: hub, backward-curved vanes, shroud
    ax.add_patch(Circle((cx, cy), 27, fc="none", ec=INK, lw=1.2, ls=(0, (2, 3)), alpha=0.5, zorder=5))
    for n in range(7):
        rr = np.linspace(7.5, 26.5, 60)
        pp = n * 2 * np.pi / 7 - 0.075 * (rr - 7.5) - 0.0015 * (rr - 7.5) ** 2
        xs, ys = cx + rr * np.sin(pp), cy + rr * np.cos(pp)
        line(ax, xs, ys, color="#0b1220", lw=8, z=6)
        line(ax, xs, ys, color=INK, lw=4.6, z=7)
    ax.add_patch(Circle((cx, cy), 8.5, fc=DARK, ec=INK, lw=2.4, zorder=8))
    ax.add_patch(Circle((cx, cy), 5.2, fc="#081a30", ec=accent, lw=1.6, zorder=9))
    hexa = np.array([[cx + 2.2 * np.cos(a), cy + 2.2 * np.sin(a)] for a in np.arange(6) * np.pi / 3])
    ax.add_patch(Polygon(hexa, closed=True, fc=INK, ec="none", zorder=10))
    th = np.linspace(np.radians(60), np.radians(-20), 60)
    glow(ax, cx + 13.5 * np.cos(th), cy + 13.5 * np.sin(th), "#ffe26a", lw=2, z=11)
    arrow(ax, (cx + 13.5 * np.cos(th[-4]), cy + 13.5 * np.sin(th[-4])),
          (cx + 13.5 * np.cos(th[-1]), cy + 13.5 * np.sin(th[-1]) - 0.4), color="#ffe26a", lw=2, size=22, z=11)
    text(ax, cx + 13, cy + 15, "ω", size=26, color="#ffe26a")

    # energy and mass crossing the control volume
    arrow(ax, (cx - 24, 0), (cx - 4, cy - 6), color=accent, lw=2.2, size=26, rad=-0.25, z=12)
    text(ax, cx - 22, 14, "ṁ in", size=22, color=accent)
    text(ax, pipe_end + 2, cy + 35, "ṁ out", size=22, color=accent)
    arrow(ax, (4, 78), (24, 78), color="#ffe26a", lw=2.4, size=26)
    text(ax, 4, 82.5, "Ẇ in", size=22, color="#ffe26a")
    text(ax, 119, 14, "HEAT LOSS ≈ 0", size=18, color=DIM, ha="right")

    # analysis steps
    steps = ["MASS BALANCE", "ENERGY BALANCE", "EFFICIENCY", "ENTROPY BALANCE"]
    for n, st in enumerate(steps):
        yy = 70 - n * 11
        text(ax, 136, yy, f"{n + 1:02d}", size=18, color=accent)
        text(ax, 143, yy, st, size=18, color=INK)
        line(ax, [136, 172], [yy - 4.5, yy - 4.5], color=INK, lw=1, alpha=0.15)
    text(ax, 136, 82, "VIVOSUN 400 GPH", size=18, color=DIM)

    frame(ax, 3, "CENTRIFUGAL PUMP · CONTROL VOLUME")
    save(fig, "water-pump")


# ----------------------------------------------------------------- 05 coffee grinder

def bean(ax, x, y, ang, s=1.0, z=12):
    e = Ellipse((x, y), 7.2 * s, 5 * s, angle=np.degrees(ang), fc="#6b3a1f", ec="#2a160a", lw=1.2, zorder=z)
    ax.add_patch(e)
    ax.add_patch(Ellipse((x - 1.0 * s * np.cos(ang) + 0.9 * s * np.sin(ang),
                          y - 1.0 * s * np.sin(ang) - 0.9 * s * np.cos(ang) + 1.4 * s),
                         3.2 * s, 1.4 * s, angle=np.degrees(ang), fc="#9b5d33", ec="none", alpha=0.55, zorder=z))
    t = np.linspace(-1, 1, 30)
    cx_, cy_ = 3.0 * s * t, 0.5 * s * np.sin(t * np.pi)
    ca, sa = np.cos(ang), np.sin(ang)
    line(ax, x + cx_ * ca - cy_ * sa, y + cx_ * sa + cy_ * ca, color="#1e0f06", lw=1.6, z=z + 0.1)


def grinder():
    accent = "#f0a060"
    fig, ax = canvas("#4a2312", at=(0.42, 0.52), radius=0.85, strength=0.85)
    cx, cy = 76, 58
    rng = np.random.default_rng(7)

    # metal shading helper: image clipped to a patch
    def shaded(patch, fn):
        ny = nx = 400
        y, x = np.mgrid[-1:1:ny * 1j, -1:1:nx * 1j]
        img = fn(x, y)
        im = ax.imshow(img, extent=[cx - 46, cx + 46, cy - 46, cy + 46], origin="lower", cmap="gray",
                       vmin=0, vmax=1, zorder=patch.get_zorder(), interpolation="bicubic")
        ax.add_patch(patch)
        patch.set_visible(False)
        im.set_clip_path(patch)

    def ring_path(r0, r1, n=200):
        t = np.linspace(0, 2 * np.pi, n)
        outer = np.column_stack([cx + r1 * np.cos(t), cy + r1 * np.sin(t)])
        inner = np.column_stack([cx + r0 * np.cos(t[::-1]), cy + r0 * np.sin(t[::-1])])
        verts = np.r_[outer, inner]
        codes = np.r_[[Path.MOVETO], [Path.LINETO] * (n - 1), [Path.MOVETO], [Path.LINETO] * (n - 1)]
        return Path(verts, codes)

    # grounds around the burr
    ang = rng.uniform(0, 2 * np.pi, 900)
    rad = 46 + rng.exponential(7, 900)
    keep = rad < 75
    ax.scatter(cx + rad[keep] * np.cos(ang[keep]), cy + rad[keep] * np.sin(ang[keep]),
               s=rng.uniform(2, 14, keep.sum()), c="#5a3018", alpha=0.8, lw=0, zorder=3)

    # outer burr ring
    theta = lambda x, y: np.arctan2(y, x)
    shaded(PathPatch(ring_path(33.5, 44), zorder=5),
           lambda x, y: 0.34 + 0.16 * np.cos(theta(x, y) - 2.3) + 0.05 * np.sin(40 * theta(x, y)))
    ax.add_patch(Circle((cx, cy), 44, fc="none", ec=INK, lw=2, alpha=0.8, zorder=6))
    teeth = []
    n = 72
    for i in range(n):
        a0, a1 = 2 * np.pi * i / n, 2 * np.pi * (i + 1) / n
        am = (a0 + a1) / 2 + 0.02
        teeth.append([(cx + 33.6 * np.cos(a0), cy + 33.6 * np.sin(a0)),
                      (cx + 30.6 * np.cos(am), cy + 30.6 * np.sin(am)),
                      (cx + 33.6 * np.cos(a1), cy + 33.6 * np.sin(a1))])
    ax.add_collection(PolyCollection(teeth, facecolors="#6d6f74", edgecolors="#c9ccd1", lw=0.6, zorder=6))
    for i in range(36):
        a = 2 * np.pi * i / 36
        t = np.linspace(0, 1, 10)
        rr = 35 + 8 * t
        aa = a + 0.25 * t
        line(ax, cx + rr * np.cos(aa), cy + rr * np.sin(aa), color="#111", lw=1.4, alpha=0.5, z=6)

    # grinding gap with fine grounds
    a = rng.uniform(0, 2 * np.pi, 500)
    r_ = rng.uniform(28.6, 31, 500)
    ax.scatter(cx + r_ * np.cos(a), cy + r_ * np.sin(a), s=rng.uniform(1, 6, 500), c="#7a4626",
               lw=0, zorder=5)

    # inner conical burr: brighter toward the apex, with spiral flutes
    shaded(Circle((cx, cy), 28, zorder=7),
           lambda x, y: 0.78 - 0.45 * np.hypot(x, y) / 0.6 + 0.12 * np.cos(theta(x, y) - 2.3))
    for i in range(16):
        rr = np.linspace(7, 28, 60)
        aa = 2 * np.pi * i / 16 + 0.06 * (rr - 7) + 0.0014 * (rr - 7) ** 2
        line(ax, cx + rr * np.cos(aa), cy + rr * np.sin(aa), color="#0d0d0f", lw=3.2, alpha=0.75, z=8)
        line(ax, cx + rr * np.cos(aa + 0.05), cy + rr * np.sin(aa + 0.05), color="white", lw=1, alpha=0.25, z=8)
    for i in range(90):
        aa = 2 * np.pi * i / 90
        line(ax, [cx + 24.5 * np.cos(aa), cx + 28 * np.cos(aa)], [cy + 24.5 * np.sin(aa), cy + 28 * np.sin(aa)],
             color="#0d0d0f", lw=1, alpha=0.45, z=8)
    ax.add_patch(Circle((cx, cy), 28, fc="none", ec=INK, lw=1.6, alpha=0.7, zorder=9))
    # retaining nut and hex shaft end
    ax.add_patch(Circle((cx, cy), 7.2, fc="#2a2b30", ec=INK, lw=1.6, zorder=10))
    for rr in (5.6, 6.4):
        ax.add_patch(Circle((cx, cy), rr, fc="none", ec=INK, lw=0.8, alpha=0.4, zorder=10))
    hexa = [(cx + 4 * np.cos(t + 0.3), cy + 4 * np.sin(t + 0.3)) for t in np.arange(6) * np.pi / 3]
    ax.add_patch(Polygon(hexa, closed=True, fc="#111216", ec=accent, lw=1.8, zorder=11))

    # rotation from the crank
    th = np.linspace(np.radians(115), np.radians(25), 80)
    glow(ax, cx + 51 * np.cos(th), cy + 51 * np.sin(th), accent, lw=2.4, z=12)
    arrow(ax, (cx + 51 * np.cos(th[-4]), cy + 51 * np.sin(th[-4])),
          (cx + 51 * np.cos(th[-1]) + 0.5, cy + 51 * np.sin(th[-1]) - 0.8), color=accent, lw=2.4, size=28, z=12)
    text(ax, cx + 45, cy + 12, "CRANK INPUT", size=18, color=accent)

    # beans dropping in from the hopper
    for (bx, by, ba, bs) in [(41, 96, 0.4, 1.15), (52, 103, -0.7, 1.0), (30, 84, 1.2, 1.05),
                             (24, 99, -0.2, 0.95), (63, 96, 2.2, 0.9), (36, 108, 0.9, 0.85),
                             (70, 40, 0.6, 0.7), (86, 70, -1.0, 0.7)]:
        bean(ax, bx, by, ba, bs, z=13)

    # kinematic chain
    chain = ["CRANK HANDLE", "HORIZONTAL SHAFT", "MITER GEARS 1:1", "VERTICAL SHAFT", "CONICAL BURRS"]
    x_c = 136
    ys = np.linspace(88, 32, len(chain))
    line(ax, [x_c, x_c], [ys[0], ys[-1]], color=INK, lw=1.2, alpha=0.4)
    for i, (lab, yy) in enumerate(zip(chain, ys)):
        last = i == len(chain) - 1
        ax.add_patch(Circle((x_c, yy), 1.5, fc=accent if last else DARK, ec=accent if last else INK,
                            lw=1.6, zorder=12))
        text(ax, x_c + 4.5, yy, lab, size=18, color=accent if last else INK)
    text(ax, x_c - 1.5, 97, "DRIVE TRAIN", size=16)

    frame(ax, 1, "HAND-CRANK GRINDER · CONICAL BURR")
    save(fig, "coffee-grinder")


# ----------------------------------------------------------------- 06 lifting mechanism

def lifting():
    accent = "#ffcf40"
    fig, ax = canvas("#3b3006", at=(0.5, 0.45), radius=0.85, strength=0.85)
    ox, oy, s = 15, 30, 1.0        # (0, 0) cm in drawing units, units per cm
    P = np.array([ox + 135 * s, oy])
    A = np.array([ox + 45 * s, oy])
    Lb, La = 130 * s, 90 * s

    def pose(phi):
        u = np.array([-np.cos(phi), np.sin(phi)])
        return P + Lb * u, P + La * u

    phimax = np.arcsin(50 / 130)
    # design space
    ax.add_patch(Rectangle((ox, oy), 150 * s, 50 * s, fc=accent, alpha=0.035, ec="none", zorder=1))
    ax.add_patch(Rectangle((ox, oy), 150 * s, 50 * s, fc="none", ec=INK, lw=1.4, ls=(0, (5, 4)),
                           alpha=0.5, zorder=2))
    hatch_ground(ax, ox - 4, ox + 154 * s, oy, alpha=0.25)
    yd = oy - 9
    line(ax, [ox, ox + 150 * s], [yd, yd], color=DIM, lw=1.2)
    for xx in (ox, ox + 150 * s):
        line(ax, [xx, xx], [yd - 2, yd + 2], color=DIM, lw=1.2)
    text(ax, ox + 75 * s, yd - 4, "150 cm", size=18, ha="center")
    xd = ox + 150 * s + 5
    line(ax, [xd, xd], [oy, oy + 50 * s], color=DIM, lw=1.2)
    for yy in (oy, oy + 50 * s):
        line(ax, [xd - 2, xd + 2], [yy, yy], color=DIM, lw=1.2)
    text(ax, xd + 2, oy + 25 * s, "50 cm", size=18, rotation=90, ha="left")

    # sweep of earlier poses and the path of the load
    for phi in np.radians([3, 8, 13]):
        tip, att = pose(phi)
        line(ax, [P[0], tip[0]], [P[1], tip[1]], color=INK, lw=3, alpha=0.13, z=3)
        line(ax, [A[0], att[0]], [A[1], att[1]], color=INK, lw=2, alpha=0.13, z=3)
    ph = np.linspace(np.radians(1), phimax, 80)
    arc = np.array([pose(p)[0] for p in ph])
    glow(ax, arc[:, 0], arc[:, 1], accent, lw=1.8, z=4, ls=(0, (2, 2.5)))

    # current pose
    phi = np.radians(20)
    tip, att = pose(phi)
    u = (tip - P) / Lb
    nrm = np.array([-u[1], u[0]]) * 2.6
    bar = [P + nrm, tip + nrm, tip - nrm, P - nrm]
    ax.add_patch(Polygon(bar, closed=True, fc="#2b2d33", ec=INK, lw=2, zorder=7))
    line(ax, [P[0] + 0.45 * nrm[0], tip[0] + 0.45 * nrm[0]], [P[1] + 0.45 * nrm[1], tip[1] + 0.45 * nrm[1]],
         color=INK, lw=0.8, alpha=0.35, z=7.5)
    # actuator: cylinder body and rod
    v = att - A
    lv = np.linalg.norm(v)
    uv = v / lv
    nv = np.array([-uv[1], uv[0]])
    body_end = A + uv * lv * 0.58
    ax.add_patch(Polygon([A + 2.4 * nv, body_end + 2.4 * nv, body_end - 2.4 * nv, A - 2.4 * nv],
                         closed=True, fc="#1d1e22", ec=INK, lw=2, zorder=6))
    line(ax, [body_end[0], att[0]], [body_end[1], att[1]], color=INK, lw=3.2, z=6)
    glow(ax, [body_end[0], att[0]], [body_end[1], att[1]], accent, lw=1.4, z=5.5, alpha=0.6)
    for p in (A, att, P):
        ax.add_patch(Circle(p, 1.7, fc=DARK, ec=INK, lw=2, zorder=9))
    for p in (A, P):
        ax.add_patch(Polygon([p, p + [-3, -3.6], p + [3, -3.6]], closed=True, fc="none", ec=INK, lw=1.6, zorder=8))
    # forces
    arrow(ax, att + nv * 0.5, att + uv * 12, color=accent, lw=2.4, size=26, z=10)
    text(ax, att[0] + 6, att[1] + 10, "F = 35.8 kN", size=20, color=accent)
    text(ax, att[0] + 6, att[1] + 5.5, "TOLOMATIC IMA55", size=16, color=DIM)
    ax.add_patch(FancyBboxPatch((tip[0] - 5, tip[1] - 18), 10, 10, boxstyle="round,pad=0,rounding_size=1",
                                fc=accent, ec="none", alpha=0.95, zorder=8))
    line(ax, [tip[0], tip[0]], [tip[1], tip[1] - 8], color=INK, lw=1.6, z=7)
    text(ax, tip[0], tip[1] - 13, "W", size=22, color="#201a00", ha="center", z=9)
    arrow(ax, (tip[0], tip[1] - 19), (tip[0], tip[1] - 27), color=accent, lw=2.4, size=24)
    mid = P + u * 65
    text(ax, mid[0] + 2, mid[1] + 6.5, "L = 130 cm", size=18, color=INK, rotation=-np.degrees(phi), ha="center")

    # tube cross-section
    tx, ty, k = 150, 92, 3.2
    ax.add_patch(Rectangle((tx, ty), 2 * k, 4 * k, fc="#2b2d33", ec=INK, lw=2, zorder=8))
    ax.add_patch(Rectangle((tx + 0.25 * k, ty + 0.25 * k), 1.5 * k, 3.5 * k, fc=BG, ec=INK, lw=1, zorder=8))
    text(ax, tx - 3, ty + 8.5, "4 × 2 × 0.25 in", size=18, ha="right", color=INK)
    text(ax, tx - 3, ty + 3.5, "AL 6061-T6 TUBE", size=16, ha="right")
    text(ax, 11, 98, "DESIGN SPACE", size=18, color=DIM)
    text(ax, 11, 93, "150 × 50 cm", size=18, color=INK)

    frame(ax, 6, "ACTUATOR LIFTING MECHANISM")
    save(fig, "lifting-mechanism")


# ----------------------------------------------------------------- 07 lanternfly separator

def lanternfly(ax, x, y, s=1.0, ang=0.0, z=14):
    ca, sa = np.cos(ang), np.sin(ang)

    def T(px, py):
        return x + (px * ca - py * sa) * s, y + (px * sa + py * ca) * s

    wing = [T(px, py) for px, py in [(-3.6, 0), (-2.4, 1.7), (1.6, 1.9), (3.9, 0.6), (3.9, -0.6),
                                      (1.6, -1.9), (-2.4, -1.7)]]
    red = [T(px, py) for px, py in [(1.2, 0), (3.4, 1.6), (4.3, 0), (3.4, -1.6)]]
    ax.add_patch(Polygon(red, closed=True, fc="#e0382b", ec="none", zorder=z))
    ax.add_patch(Polygon(wing, closed=True, fc="#d9c6b4", ec="#4a3a30", lw=0.8, zorder=z + 0.1))
    for px, py in [(-1.8, 0.8), (-0.9, -0.9), (0.2, 0.9), (-2.6, -0.4), (1.0, -0.2), (0.6, 1.3)]:
        ax.add_patch(Circle(T(px, py), 0.32 * s, fc="#111", ec="none", zorder=z + 0.2))
    ax.add_patch(Circle(T(-4.0, 0), 0.8 * s, fc="#111", ec="none", zorder=z + 0.2))


def separator():
    accent = "#ff5a45"
    fig, ax = canvas("#2e1448", at=(0.45, 0.5), radius=0.85, strength=0.9)
    rng = np.random.default_rng(11)
    x0, x1, yb, yt, ys = 26, 128, 20, 76, 64

    # water with a soft vertical gradient and a wavy surface
    xs = np.linspace(x0 + 0.6, x1 - 0.4, 300)
    surf = ys + 0.5 * np.sin(xs / 3.1) + 0.3 * np.sin(xs / 1.3)
    water = Polygon(np.column_stack([np.r_[xs, x1 - 0.4, x0 + 0.6], np.r_[surf, yb, yb]]), closed=True,
                    fc="none", ec="none", zorder=2)
    ax.add_patch(water)
    grad = np.linspace(0, 1, 200)[:, None, None]
    col = (1 - grad) * np.array(to_rgb("#1a1240")) + grad * np.array(to_rgb("#2c4a86"))
    im = ax.imshow(np.repeat(col, 2, axis=1), extent=[x0, x1, yb, ys + 1], origin="lower", aspect="auto",
                   alpha=0.85, zorder=2)
    im.set_clip_path(water)
    glow(ax, xs, surf, "#9cc7ff", lw=1.6, z=3, alpha=0.8)
    for _ in range(40):
        bx, by = rng.uniform(x0 + 3, x1 - 3), rng.uniform(yb + 12, ys - 3)
        ax.add_patch(Circle((bx, by), rng.uniform(0.2, 0.6), fc="none", ec="#9cc7ff", lw=0.8, alpha=0.35, zorder=3))
    # tank walls
    line(ax, [x0 - 1, x0, x1, x1 + 1], [yt, yb, yb, yt], color=INK, lw=3.4, z=8)
    # bottom drain
    dx = 40
    line(ax, [dx - 3, dx - 3, 8], [yb, 12, 12], color=INK, lw=2.4, z=8)
    line(ax, [dx + 3, dx + 3, 8], [yb, 6, 6], color=INK, lw=2.4, z=8)
    ax.add_patch(Polygon([(20, 6.5), (20, 11.5), (26, 9), (32, 11.5), (32, 6.5), (26, 9)], closed=True,
                         fc=DARK, ec=INK, lw=1.6, zorder=9))
    text(ax, 26, 15.5, "DRAIN", size=16, ha="center")

    def grape(x, y, r=3.1):
        c = ["#5a2d82", "#6b3596", "#7a3fa8", "#4b2470"][rng.integers(4)]
        ax.add_patch(Circle((x, y), r, fc=c, ec="#2a1240", lw=1, zorder=6))
        ax.add_patch(Ellipse((x - r * 0.35, y + r * 0.4), r * 0.7, r * 0.45, angle=30, fc="white",
                             alpha=0.3, ec="none", zorder=6.1))

    # sunk grapes on the floor, a few still sinking, some leaving through the drain
    for row, yy in enumerate((yb + 3.4, yb + 9.0, yb + 14.4)):
        n = (17, 14, 7)[row]
        span = (x0 + 4, x1 - 7) if row < 2 else (x0 + 20, x1 - 30)
        for xx in np.linspace(*span, n):
            grape(xx + rng.uniform(-1.2, 1.2) + (2.8 if row == 1 else 0), yy + rng.uniform(-0.6, 0.6))
    for gx, gy in ((52, 42), (74, 48), (95, 38)):
        grape(gx, gy)
        line(ax, [gx, gx], [gy + 5, gy + 12], color="#c9a6ff", lw=1.4, alpha=0.5, ls=(0, (1.5, 2.5)), z=5)
        arrow(ax, (gx + 5, gy + 2), (gx + 5, gy - 4), color="#c9a6ff", lw=1.6, size=16, alpha=0.8)
    for gx in (13, 17.5):
        grape(gx, 9, 2.4)

    # lanternflies floating on the surface
    for fx, fa in ((40, 0.2), (55, -0.3), (68, 0.4), (83, -0.1), (96, 0.25)):
        lanternfly(ax, fx, ys + 0.9 + 0.5 * np.sin(fx / 3.1), 1.0, fa)

    # paddle wheel skimming the surface over the right wall
    pcx, pcy, pr = 112, 72, 13
    rot = np.radians(12)
    for n in range(6):
        a = rot + n * np.pi / 3
        u = np.array([np.cos(a), np.sin(a)])
        v = np.array([-u[1], u[0]])
        root, end = np.array([pcx, pcy]) + 3 * u, np.array([pcx, pcy]) + pr * u
        line(ax, [root[0], end[0]], [root[1], end[1]], color=INK, lw=2, z=10)
        blade = [end - 1.2 * v - 0.2 * u, end + 1.2 * v - 0.2 * u, end + 1.2 * v - 5.5 * u, end - 1.2 * v - 5.5 * u]
        ax.add_patch(Polygon(blade, closed=True, fc="#2b2d33", ec=INK, lw=1.6, zorder=10))
    ax.add_patch(Circle((pcx, pcy), 3, fc=DARK, ec=INK, lw=2, zorder=11))
    th = np.linspace(np.radians(110), np.radians(200), 60)
    glow(ax, pcx + (pr + 4) * np.cos(th), pcy + (pr + 4) * np.sin(th), accent, lw=2, z=11)
    arrow(ax, (pcx + (pr + 4) * np.cos(th[-4]), pcy + (pr + 4) * np.sin(th[-4])),
          (pcx + (pr + 4) * np.cos(th[-1]) + 0.6, pcy + (pr + 4) * np.sin(th[-1]) + 0.2), color=accent, lw=2, size=22, z=11)
    # crank on the axle
    line(ax, [pcx, pcx + 9], [pcy, pcy + 9], color=INK, lw=3, z=12)
    ax.add_patch(Circle((pcx + 9, pcy + 9), 1.8, fc=accent, ec="none", zorder=12))
    text(ax, pcx + 12.5, pcy + 11, "CRANK", size=16)

    # flicked over the wall into the collection tray
    t = np.linspace(0, 1, 60)
    fx, fy = 118 + 34 * t, 68 + 22 * np.sin(np.pi * t) - 14 * t
    glow(ax, fx, fy, accent, lw=1.4, z=9, alpha=0.7, ls=(0, (2, 2.5)))
    lanternfly(ax, 134, 84.5, 0.9, -0.5)
    lanternfly(ax, 146, 72, 0.9, -1.0)
    line(ax, [144, 145, 169, 170], [56, 49, 49, 56], color=INK, lw=2.4, z=8)
    for tx, ta in ((150, 0.3), (157, -0.4), (163, 0.1)):
        lanternfly(ax, tx, 52, 0.85, ta)
    text(ax, 157, 44, "CAUGHT SLF", size=16, ha="center")

    # labels
    text(ax, 30, 89, "FLOAT  ρ SLF < ρ WATER", size=18, color=INK)
    line(ax, [36, 40], [86, 67.5], color=INK, lw=1, alpha=0.5)
    text(ax, 11, 33, "SINK", size=18, color="#c9a6ff")
    text(ax, 11, 28.5, "ρ GRAPE", size=16, color=DIM)
    text(ax, 11, 24.5, "> ρ WATER", size=16, color=DIM)

    frame(ax, 4, "LANTERNFLY SEPARATOR · FLOTATION", note="≈83% REMOVED · 0% GRAPE LOSS", note_color=accent)
    save(fig, "lanternfly-separator")


# ----------------------------------------------------------------- 08 robotic arm

def robot_arm():
    accent = "#6dffa8"
    red = "#ff5a4f"
    fig, ax = canvas("#0b3a24", at=(0.4, 0.55), radius=0.85, strength=0.85)
    ty = 22.0                       # table top
    S = np.array([50.0, 38.0])      # shoulder joint
    L1, L2, L3 = 30.0, 28.0, 11.0   # upper arm, forearm, wrist to grip center

    def ik(tip):
        """Planar elbow-up inverse kinematics with the gripper pointing down."""
        Wr = np.asarray(tip, float) + [0, L3]
        d = Wr - S
        r = np.hypot(*d)
        c2 = np.clip((r ** 2 - L1 ** 2 - L2 ** 2) / (2 * L1 * L2), -1, 1)
        best = None
        for q2 in (np.arccos(c2), -np.arccos(c2)):
            q1 = np.arctan2(d[1], d[0]) - np.arctan2(L2 * np.sin(q2), L1 + L2 * np.cos(q2))
            E = S + L1 * np.array([np.cos(q1), np.sin(q1)])
            if best is None or E[1] > best[0][1]:
                best = (E, Wr)
        return best

    def ball(c, r, z=12):
        ax.add_patch(Circle(c, r, fc=red, ec="#3a0d0a", lw=1, zorder=z))
        ax.add_patch(Ellipse((c[0] - r * 0.35, c[1] + r * 0.35), r * 0.8, r * 0.5, angle=30,
                             fc="white", alpha=0.35, ec="none", zorder=z + 0.1))

    # path of the carried sphere: lift, carry, set down
    def bez(p0, p1, p2, p3, t):
        t = t[:, None]
        return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3

    r9 = 2.1
    start, end = np.array([28.0, ty + r9]), np.array([100.0, ty + r9])
    up, over = np.array([28.0, 46.0]), np.array([100.0, 46.0])
    curve = bez(up, np.array([28.0, 64.0]), np.array([100.0, 64.0]), over, np.linspace(0, 1, 120))
    path = np.r_[np.linspace(start, up, 30), curve, np.linspace(over, end + [0, 2.5], 30)]
    glow(ax, path[:, 0], path[:, 1], accent, lw=1.8, z=4, alpha=0.85, ls=(0, (2, 2.2)))
    arrow(ax, tuple(end + [0, 6]), tuple(end + [0, 2.6]), color=accent, lw=1.8, size=18, z=5)

    # overhead camera and its field of view
    cam = np.array([67.0, 99.0])
    ax.add_patch(Polygon([cam, (10, ty), (124, ty)], closed=True, fc=accent, alpha=0.03, ec="none", zorder=1))
    for x in (10, 124):
        line(ax, [cam[0], x], [cam[1], ty], color=accent, lw=1.1, alpha=0.35, ls=(0, (4, 4)), z=2)
    ax.add_patch(FancyBboxPatch((61, 100), 12, 5.5, boxstyle="round,pad=0,rounding_size=1",
                                fc=DARK, ec=INK, lw=1.8, zorder=9))
    ax.add_patch(Polygon([(64.6, 100), (69.4, 100), (68.4, 98.2), (65.6, 98.2)], closed=True,
                         fc=DARK, ec=INK, lw=1.4, zorder=9))
    ax.add_patch(Circle((67, 102.75), 1.5, fc=accent, ec="none", alpha=0.9, zorder=10))
    text(ax, 76, 102.75, "RGB CAMERA", size=16)

    # table and sorting tray
    ax.add_patch(Rectangle((8, ty - 3), 118, 3, fc="#14201a", ec=INK, lw=1.8, zorder=5))
    for i, x0 in enumerate((82, 94, 106)):
        line(ax, [x0, x0, x0 + 12, x0 + 12], [ty + 6.5, ty, ty, ty + 6.5], color=INK, lw=2, z=6)
        text(ax, x0 + 6, ty - 6.5, f"{8 + i} mm", size=15, ha="center")
    ball((88, ty + 1.9), 1.9)
    # detected sphere waiting at the source
    src, r10 = np.array([18.0, ty + 2.35]), 2.35
    ball(src, r10)
    bx, by, bw = src[0] - 4.2, src[1] - 4.2, 8.4
    for cx_, cy_, sx, sy in ((bx, by, 1, 1), (bx + bw, by, -1, 1), (bx, by + bw, 1, -1), (bx + bw, by + bw, -1, -1)):
        line(ax, [cx_, cx_ + 1.8 * sx], [cy_, cy_], color=accent, lw=1.8, z=13)
        line(ax, [cx_, cx_], [cy_, cy_ + 1.8 * sy], color=accent, lw=1.8, z=13)
    text(ax, src[0], by + bw + 3, "10 mm", size=15, color=accent, ha="center")

    # ghost poses along the path
    for t in (0.0, 0.16, 0.36, 0.72, 0.86, 1.0):
        tip = path[int(t * (len(path) - 1))]
        E, Wr = ik(tip)
        line(ax, [S[0], E[0], Wr[0], tip[0]], [S[1], E[1], Wr[1], tip[1] + 3], color=INK, lw=2.2,
             alpha=0.13, z=3)

    # base, turntable yaw and shoulder bracket
    ax.add_patch(Polygon([(40, ty), (60, ty), (57, ty + 5), (43, ty + 5)], closed=True, fc=DARK, ec=INK,
                         lw=2, zorder=7))
    ax.add_patch(Rectangle((46.4, ty + 5), 7.2, S[1] - ty - 5, fc="#1c2a24", ec=INK, lw=2, zorder=7))
    th = np.linspace(np.radians(200), np.radians(340), 50)
    line(ax, 50 + 11 * np.cos(th), ty + 3 + 2.6 * np.sin(th), color=accent, lw=1.6, z=8)
    arrow(ax, (50 + 11 * np.cos(th[-3]), ty + 3 + 2.6 * np.sin(th[-3])),
          (50 + 11 * np.cos(th[-1]) + 0.4, ty + 3 + 2.6 * np.sin(th[-1]) + 0.3), color=accent, lw=1.6, size=14)
    text(ax, 63, ty + 2, "θ1", size=18, color=accent)

    # the arm itself, carrying the 9 mm sphere
    tip = curve[60]
    E, Wr = ik(tip)
    for p, q, w in ((S, E, 4.2), (E, Wr, 3.4)):
        line(ax, [p[0], q[0]], [p[1], q[1]], color=INK, lw=w * 7.2 + 4, z=8)
        line(ax, [p[0], q[0]], [p[1], q[1]], color="#1c2a24", lw=w * 7.2, z=8.1)
    g = tip + [0, 4.2]
    line(ax, [Wr[0], g[0]], [Wr[1], g[1]], color=INK, lw=9, z=8)
    line(ax, [g[0] - 4.2, g[0] + 4.2], [g[1], g[1]], color=INK, lw=6, z=8.2)
    for sx in (-1, 1):
        fx = tip[0] + sx * (r9 + 1.2)
        line(ax, [fx, fx], [g[1], tip[1] - 1.8], color=INK, lw=5, z=8.2)
        ax.add_patch(Rectangle((fx - (0.9 if sx > 0 else -0.3) - 0.3, tip[1] - 1.8), 1.2, 3.6,
                               fc=accent, ec="none", zorder=9))
    ball(tip, r9, z=9.5)
    for P, r in ((S, 3.2), (E, 2.6), (Wr, 2.1)):
        ax.add_patch(Circle(P, r, fc=DARK, ec=INK, lw=2.2, zorder=10))
        ax.add_patch(Circle(P, r * 0.35, fc=accent, ec="none", zorder=10.1))
    q1 = np.arctan2(*(E - S)[::-1])
    a = np.linspace(0, q1, 40)
    line(ax, S[0] + 8 * np.cos(a), S[1] + 8 * np.sin(a), color=accent, lw=1.4, alpha=0.8, z=9, ls=(0, (2, 2)))
    text(ax, S[0] + 9.5, S[1] + 3, "θ2", size=18, color=accent)
    text(ax, E[0] - 4, E[1] + 4.5, "θ3", size=18, color=accent, ha="center")
    text(ax, Wr[0] + 4, Wr[1] + 1, "θ4", size=18, color=accent)

    # overhead camera view inset
    ix, iy, iw, ih = 132, 66, 38, 30
    ax.add_patch(Rectangle((ix, iy), iw, ih, fc="#06110b", ec=INK, lw=1.4, zorder=8))
    text(ax, ix, iy + ih + 3.5, "OVERHEAD VIEW", size=15)
    rng = np.random.default_rng(3)
    for mx, my in ((ix + 1.5, iy + 1.5), (ix + iw - 6, iy + 1.5), (ix + 1.5, iy + ih - 6), (ix + iw - 6, iy + ih - 6)):
        ax.add_patch(Rectangle((mx, my), 4.5, 4.5, fc=INK, ec="none", zorder=9))
        ax.add_patch(Rectangle((mx + 0.6, my + 0.6), 3.3, 3.3, fc="#000", ec="none", zorder=9.1))
        for (u, v) in rng.integers(0, 3, (3, 2)):
            ax.add_patch(Rectangle((mx + 0.6 + u * 1.1, my + 0.6 + v * 1.1), 1.1, 1.1, fc=INK, ec="none", zorder=9.2))
    ax.add_patch(Circle((ix + 13, iy + 15), 3, fc="none", ec=INK, lw=1.2, alpha=0.6, zorder=9))
    line(ax, [ix + 13, ix + 21], [iy + 15, iy + 18], color=INK, lw=3, alpha=0.6, z=9)
    for k, (dx, dy, r) in enumerate(((7, 15, 1.4), (21, 18, 1.2), (29, 12, 1.1))):
        ax.add_patch(Circle((ix + dx, iy + dy), r, fc=red, ec="none", zorder=10))
        if k == 0:
            ax.add_patch(Rectangle((ix + dx - 2.6, iy + dy - 2.6), 5.2, 5.2, fc="none", ec=accent, lw=1.4, zorder=10))
    for k in range(3):
        ax.add_patch(Rectangle((ix + 25, iy + 6 + k * 4), 7, 3.6, fc="none", ec=INK, lw=1, alpha=0.6, zorder=9))

    # placement error by set-down method
    methods = [("CAMERA ONLY", 0.668), ("FIRST LEARNED", 0.263), ("FIXED / SIZE", 0.121), ("PER PICKUP", 0.057)]
    text(ax, 132, 56, "MEAN PLACEMENT ERROR", size=15)
    for i, (lab, v) in enumerate(methods):
        yy = 49 - i * 8.5
        last = i == len(methods) - 1
        text(ax, 132, yy + 2.6, lab, size=14, color=accent if last else DIM)
        wv = 26 * v / 0.668
        if last:
            glow(ax, [132, 132 + wv], [yy, yy], accent, lw=5, z=9)
        else:
            line(ax, [132, 132 + wv], [yy, yy], color=INK, lw=6, alpha=0.75, z=9)
        text(ax, 134 + max(wv, 1) + 1, yy, f"{v:.3f}", size=14, color=accent if last else INK)

    frame(ax, 8, "4-DOF ARM · MUJOCO SIMULATION", note="175/175 POSES · MAX 0.813 mm", note_color=accent)
    save(fig, "robotic-arm")


# ----------------------------------------------------------------- 07 fantasy basketball planner

def bball(ax, x, y, r, fc, seam="#1a0c04", lw=1.2, alpha=1.0, z=6):
    """Front view of a basketball: horizontal, vertical and two curved side seams."""
    ax.add_patch(Circle((x, y), r, fc=fc, ec=seam, lw=lw, alpha=alpha, zorder=z))
    line(ax, [x - r, x + r], [y, y], color=seam, lw=lw, alpha=alpha, z=z + 0.1)
    line(ax, [x, x], [y - r, y + r], color=seam, lw=lw, alpha=alpha, z=z + 0.1)
    for s in (-1, 1):
        th = (np.pi if s > 0 else 0.0) + np.linspace(-1.4, 1.4, 120)
        px = x + s * 1.2 * r + 0.95 * r * np.cos(th)
        py = y + 0.95 * r * np.sin(th)
        m = (px - x) ** 2 + (py - y) ** 2 <= r ** 2
        line(ax, px[m], py[m], color=seam, lw=lw, alpha=alpha, z=z + 0.1)


def fantasy():
    accent = "#ff8a1f"
    leather = "#e8731c"
    fig, ax = canvas("#4a2208", at=(0.66, 0.5), radius=0.85, strength=0.85)

    # hoop, front view: backboard, shooter's square, rim and net
    hx, rim_y, rw, rh = 150.0, 75.5, 7.0, 1.7
    ax.add_patch(FancyBboxPatch((134, 73.5), 32, 21, boxstyle="round,pad=0,rounding_size=1",
                                fc=(1, 1, 1, 0.04), ec=INK, lw=2, zorder=2))
    ax.add_patch(Rectangle((144, 77), 12, 8.5, fc="none", ec=INK, lw=1.6, zorder=2.1))
    ax.add_patch(Rectangle((148.2, rim_y), 3.6, 1.6, fc=DARK, ec=INK, lw=1.2, zorder=2.2))
    th = np.linspace(0, np.pi, 60)
    line(ax, hx + rw * np.cos(th), rim_y + rh * np.sin(th), color=accent, lw=2.4, alpha=0.7, z=3)
    levels = [(rim_y, rw), (rim_y - 5.2, 5.6), (rim_y - 10.4, 4.4)]
    pts = []
    for j, (yy, hw) in enumerate(levels):
        xs = hx + hw * np.linspace(-1, 1, 7)
        ys = np.full(7, yy) - (rh * np.sqrt(np.clip(1 - ((xs - hx) / rw) ** 2, 0, 1)) if j == 0 else 0)
        pts.append(np.c_[xs, ys])
    for a, b in zip(pts[:-1], pts[1:]):
        for i in range(7):
            for k in (i - 1, i + 1):
                if 0 <= k < 7:
                    line(ax, [a[i, 0], b[k, 0]], [a[i, 1], b[k, 1]], color=INK, lw=1.2, alpha=0.6, z=4)
        line(ax, [a[0, 0], b[0, 0]], [a[0, 1], b[0, 1]], color=INK, lw=1.2, alpha=0.6, z=4)
        line(ax, [a[-1, 0], b[-1, 0]], [a[-1, 1], b[-1, 1]], color=INK, lw=1.2, alpha=0.6, z=4)
    th = np.linspace(np.pi, 2 * np.pi, 60)
    glow(ax, hx + rw * np.cos(th), rim_y + rh * np.sin(th), accent, lw=2.8, z=5)

    # the shot: a pickup arcing into the hoop
    P0, P1, P2 = np.array([106.0, 56.0]), np.array([126.0, 112.0]), np.array([150.0, 79.0])

    def shot(t):
        t = np.atleast_1d(t)[:, None]
        return (1 - t) ** 2 * P0 + 2 * t * (1 - t) * P1 + t ** 2 * P2

    tr = shot(np.linspace(0, 1, 120))
    glow(ax, tr[:, 0], tr[:, 1], accent, lw=1.6, z=1.5, alpha=0.75, ls=(0, (2, 2.4)))
    R = 7.5
    for t, a in ((0.12, 0.08), (0.25, 0.16)):
        (gx_, gy_), = shot(t)
        bball(ax, gx_, gy_, R, fc=leather, seam="#1a0c04", lw=2, alpha=a, z=6)
    (bx, by), = shot(0.42)
    bball(ax, bx, by, R, fc=leather, seam="#1a0c04", lw=2.6, z=7)
    ax.add_patch(Ellipse((bx - R * 0.38, by + R * 0.42), R * 0.7, R * 0.32, angle=35,
                         fc="white", alpha=0.14, ec="none", zorder=7.5))

    # one week of games: who plays when, and where the open lineup slots are
    days = ["M", "T", "W", "T", "F", "S", "S"]
    roster = [("PG", [1, 0, 1, 0, 1, 0, 1]), ("SG", [1, 0, 1, 0, 1, 1, 0]), ("SF", [1, 1, 0, 0, 1, 0, 1]),
              ("PF", [1, 0, 1, 0, 1, 0, 1]), ("C", [0, 0, 1, 0, 1, 0, 1])]
    drop, slots = "PF", 3
    add = [0, 1, 1, 1, 0, 1, 0]
    count = np.sum([g for p, g in roster if p != drop], axis=0)
    open_ = np.maximum(0, slots - count)
    gx, cw, rh_ = 26, 8.6, 7.0
    col_x = [gx + cw * (i + 0.5) for i in range(7)]
    rows_y = [88 - rh_ * i for i in range(len(roster))]
    y_add, y_open = rows_y[-1] - 10.5, rows_y[-1] - 18.5
    r = 2.6

    text(ax, 14, 103, "WEEK PLAN · 3 LINEUP SLOTS", size=16)
    for x, d, o in zip(col_x, days, open_):
        text(ax, x, 96, d, size=18, ha="center", color=INK if o else DIM)
        if o:
            ax.add_patch(Rectangle((x - cw / 2 + 0.4, y_open - 3.5), cw - 0.8, 96 - 3 - y_open + 3.5,
                                   fc=accent, alpha=0.07, ec="none", zorder=2))
    for (pos, games), y in zip(roster, rows_y):
        dropped = pos == drop
        text(ax, 14, y, pos, size=18, color=DIM if dropped else INK)
        for x, gm in zip(col_x, games):
            if gm and dropped:
                bball(ax, x, y, r, fc="none", seam=DIM, lw=1.2, alpha=0.8, z=5)
            elif gm:
                bball(ax, x, y, r, fc="#9a5222", seam="#1a0c04", lw=1.2, z=5)
            else:
                ax.add_patch(Circle((x, y), 0.45, fc=DIM, alpha=0.4, ec="none", zorder=4))
        if dropped:
            line(ax, [gx - 1, gx + 7 * cw + 1], [y, y], color=INK, lw=1.4, alpha=0.55, z=6)
            text(ax, gx + 7 * cw + 3, y, "DROP", size=16, color=DIM)
    line(ax, [12, gx + 7 * cw + 1], [y_add + 5.2, y_add + 5.2], color=INK, lw=1, alpha=0.25)
    text(ax, 14, y_add, "ADD", size=18, color=accent)
    for x, gm, o in zip(col_x, add, open_):
        if gm and o:
            ax.add_patch(Circle((x, y_add), r * 1.75, fc=accent, alpha=0.16, ec="none", zorder=4))
            bball(ax, x, y_add, r, fc=accent, seam="#1a0c04", lw=1.2, z=5)
        elif gm:
            bball(ax, x, y_add, r, fc="none", seam=accent, lw=1.2, alpha=0.8, z=5)
        else:
            ax.add_patch(Circle((x, y_add), 0.45, fc=DIM, alpha=0.4, ec="none", zorder=4))
    text(ax, gx + 7 * cw + 3, y_add, "3 OF 4 USABLE", size=16, color=accent)
    text(ax, 14, y_open, "OPEN", size=16, color=DIM)
    for x, o in zip(col_x, open_):
        text(ax, x, y_open, str(o), size=18, ha="center", color=accent if o else DIM)

    # forecast accuracy, bottom left
    line(ax, [12, gx + 7 * cw + 1], [35, 35], color=INK, lw=1, alpha=0.25)
    text(ax, 14, 30, "FORECAST · 26,063 HELD-OUT PLAYER-GAMES", size=13)
    text(ax, 14, 24.5, "POINTS ERROR    11.50 vs 12.03", size=14, color=INK)
    text(ax, 14, 19, "PLAY LOG LOSS   0.252 vs 0.483", size=14, color=INK)

    # results, under the hoop
    rx = 112
    text(ax, rx, 58, "GAIN OVER HOLDING", size=16)
    text(ax, rx - 1, 48, "+353", size=96, color=accent)
    text(ax, rx, 38.5, "PTS / WEEK · SIMULATED 10-TEAM LEAGUES", size=14)
    k = 44 / 353
    for (lab, v, hi), yy in zip((("ONE SWAP AT A TIME", 305, False), ("WEEKLY PLAN", 353, True)), (28, 20)):
        text(ax, rx, yy + 3, lab, size=14, color=accent if hi else DIM)
        if hi:
            glow(ax, [rx, rx + v * k], [yy, yy], accent, lw=5, z=8)
        else:
            line(ax, [rx, rx + v * k], [yy, yy], color=INK, lw=6, alpha=0.75, z=8)
        text(ax, rx + v * k + 2, yy, f"+{v}", size=15, color=accent if hi else INK)

    frame(ax, 7, "NBA FANTASY · WEEKLY STREAMING PLAN", note="+48 PTS/WK OVER ONE-SWAP · 95% CI 36–59",
          note_color=accent)
    save(fig, "nba-streaming")


COVERS = {
    "suspension": suspension,
    "wrench": wrench,
    "strandbeest": strandbeest,
    "pump": pump,
    "grinder": grinder,
    "lifting": lifting,
    "separator": separator,
    "robot": robot_arm,
    "fantasy": fantasy,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(COVERS)
    for name in names:
        COVERS[name]()
