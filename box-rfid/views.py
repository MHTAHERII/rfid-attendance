"""REV B orthographic shaded renders (painter's algorithm + back-face culling)."""
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

import model as m
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
os.makedirs(OUT, exist_ok=True)

C_BOTTOM = np.array([0.42, 0.47, 0.55])
C_COVER = np.array([0.62, 0.66, 0.72])
C_ELEC = np.array([0.10, 0.42, 0.25])


def arr(tris):
    return np.asarray(tris, dtype=float)


def clip_halfspace(T, axis, limit, keep_less=True):
    out = []
    for tri in T:
        pts = []
        for i in range(3):
            a, b = tri[i], tri[(i + 1) % 3]
            da = (limit - a[axis]) if keep_less else (a[axis] - limit)
            db = (limit - b[axis]) if keep_less else (b[axis] - limit)
            if da >= 0:
                pts.append(a)
            if (da > 0 and db < 0) or (da < 0 and db > 0):
                t = da / (da - db)
                pts.append(a + t * (b - a))
        for i in range(1, len(pts) - 1):
            out.append([pts[0], pts[i], pts[i + 1]])
    return np.asarray(out, dtype=float) if out else np.zeros((0, 3, 3))


def render(ax, bodies, view_dir, up, light=(-0.35, -0.5, 0.8), cull=True):
    w = np.array(view_dir, float)
    w /= np.linalg.norm(w)
    up = np.array(up, float)
    right = np.cross(up, w)
    right /= np.linalg.norm(right)
    up2 = np.cross(w, right)
    L = np.array(light, float)
    L /= np.linalg.norm(L)

    polys, cols, depth = [], [], []
    for T, base in bodies:
        if len(T) == 0:
            continue
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        ln = np.linalg.norm(n, axis=1)
        ln[ln == 0] = 1
        n = n / ln[:, None]
        if cull:
            vis = (n @ w) > 1e-6
            T, n = T[vis], n[vis]
        if len(T) == 0:
            continue
        shade = 0.30 + 0.70 * np.clip(n @ L, 0, 1)
        u, v = T @ right, T @ up2
        d = (T @ w).mean(axis=1)
        dn = (d - d.min()) / max(d.max() - d.min(), 1e-6)
        shade = shade * (0.88 + 0.12 * dn)
        for k in range(len(T)):
            polys.append(np.column_stack([u[k], v[k]]))
            cols.append(np.clip(base * shade[k] + 0.14 * shade[k], 0, 1))
            depth.append(d[k])
    order = np.argsort(depth)
    ax.add_collection(PolyCollection([polys[i] for i in order],
                                     facecolors=[cols[i] for i in order],
                                     edgecolors="none"))
    allu = np.concatenate([p[:, 0] for p in polys])
    allv = np.concatenate([p[:, 1] for p in polys])
    ax.set_xlim(allu.min() - 6, allu.max() + 6)
    ax.set_ylim(allv.min() - 6, allv.max() + 6)
    ax.set_aspect("equal")
    ax.axis("off")


def figure(title, bodies, view_dir, up, fname, note=None, cull=True):
    fig, ax = plt.subplots(figsize=(8.0, 8.0), dpi=150)
    render(ax, bodies, view_dir, up, cull=cull)
    ax.set_title(title, fontsize=12, fontweight="bold", color="#222222")
    if note:
        ax.text(0.5, -0.02, note, transform=ax.transAxes, ha="center", va="top",
                fontsize=8.5, color="#555555")
    fig.tight_layout()
    p = os.path.join(OUT, fname)
    fig.savefig(p, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


if __name__ == "__main__":
    bottom, cover, elec = arr(m.bottom_housing()), arr(m.top_cover()), arr(m.electronics())
    asm = [(bottom, C_BOTTOM), (cover, C_COVER)]
    ISO = (0.95, -1.0, 0.8)

    figure("1 - ISOMETRIC VIEW (assembled)", asm, ISO, (0, 0, 1), "01_isometric.png",
           "Portrait 96 x 126 x 41 mm housing. Front panel with the engraved reader icon faces out; USB-C opening on the right wall.")

    figure("2 - EXPLODED ISOMETRIC VIEW",
           [(bottom, C_BOTTOM), (elec, C_ELEC), (cover + np.array([0, 0, 32.0]), C_COVER)],
           ISO, (0, 0, 1), "02_exploded.png",
           "Bottom housing + 4 standoffs, perfboard as photographed (RC522 top, ESP32 bottom, LEDs lower-left), removable front panel.")

    figure("3 - FRONT VIEW (front panel, looking along -Z)", asm, (0, 0, 1), (0, 1, 0),
           "03_front.png",
           "Engraved contactless icon over the antenna spiral (upper left), 2x O5.2 LED holes lower-left, 4 counterbored M3 screws.")

    figure("4 - REAR VIEW (wall side, looking along +Z)", asm, (0, 0, -1), (0, 1, 0),
           "04_rear.png",
           "2x O4.5 wall-mounting holes on the vertical centre line, 110 mm apart, outside the PCB footprint.")

    figure("5 - TOP VIEW (upper wall, RFID end)", asm, (0, 1, 0), (0, 0, 1),
           "05_top.png", "Plain closed wall at the RFID end - no metal and no fasteners near the antenna.")

    figure("6 - BOTTOM VIEW (lower wall)", asm, (0, -1, 0), (0, 0, 1),
           "06_bottom.png", "Closed lower wall; the two bottom standoffs sit behind it, below the ESP32.")

    figure("7 - RIGHT SIDE VIEW (USB-C wall)", asm, (1, 0, 0), (0, 0, 1),
           "07_right_usb.png",
           "16 x 12 mm USB-C opening, centred 31 mm below the housing centre, aligned with the ESP32 connector.")

    sec = [(clip_halfspace(bottom, 1, 0.0), C_BOTTOM),
           (clip_halfspace(elec, 1, 0.0), C_ELEC),
           (clip_halfspace(cover, 1, 0.0), C_COVER)]
    figure("8 - SECTION VIEW (cut at Y = 0, ESP32 half)", sec, ISO, (0, 0, 1),
           "08_section_3d.png",
           "PCB on 6 mm standoffs, ESP32 USB-C aligned with the wall opening, both LEDs reaching the front panel.", cull=False)

    figure("9 - INTERNAL PLAN VIEW (cover removed)", [(bottom, C_BOTTOM), (elec, C_ELEC)],
           (0, 0, 1), (0, 1, 0), "09_internal_plan.png",
           "70 x 100 mm perfboard on 4 posts (3 tapped + 1 plain pad under the RC522 overhang), 10 mm clearance all round.")
