"""REV B dimensioned technical drawings: 5 sheets, PNG + multi-page PDF."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Arc, Circle, Rectangle

import geo as g
from params import *

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")
os.makedirs(OUT, exist_ok=True)

INK, DIMC, HID = "#1b2430", "#b3261e", "#8a94a6"


def poly(ax, pts, **kw):
    kw.setdefault("color", INK)
    kw.setdefault("lw", 1.2)
    xs = [p[0] for p in pts] + [pts[0][0]]
    ys = [p[1] for p in pts] + [pts[0][1]]
    ax.plot(xs, ys, **kw)


def hole(ax, x, y, d, color=INK, ls="-", cross=True):
    ax.add_patch(Circle((x, y), d / 2, fill=False, ec=color, lw=1.0, ls=ls))
    if cross:
        ax.plot([x - d / 2 - 1.6, x + d / 2 + 1.6], [y, y], color=DIMC, lw=0.4)
        ax.plot([x, x], [y - d / 2 - 1.6, y + d / 2 + 1.6], color=DIMC, lw=0.4)


def dim_h(ax, x0, x1, y, text, tick=2.0, fs=8, above=True):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=DIMC,
                                                      lw=0.8, shrinkA=0, shrinkB=0))
    for x in (x0, x1):
        ax.plot([x, x], [y - tick, y + tick], color=DIMC, lw=0.6)
    ax.text((x0 + x1) / 2, y + (1.5 if above else -1.5), text, ha="center",
            va="bottom" if above else "top", fontsize=fs, color=DIMC)


def dim_v(ax, y0, y1, x, text, tick=2.0, fs=8, right=True):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=DIMC,
                                                      lw=0.8, shrinkA=0, shrinkB=0))
    for y in (y0, y1):
        ax.plot([x - tick, x + tick], [y, y], color=DIMC, lw=0.6)
    ax.text(x + (1.5 if right else -1.5), (y0 + y1) / 2, text, rotation=90,
            ha="left" if right else "right", va="center", fontsize=fs, color=DIMC)


def leader(ax, x, y, tx, ty, text, fs=8):
    ax.annotate(text, xy=(x, y), xytext=(tx, ty), fontsize=fs, color=DIMC,
                ha="left" if tx >= x else "right", va="center",
                arrowprops=dict(arrowstyle="-", color=DIMC, lw=0.7))


def sheet(title, sub, landscape=True):
    fig, ax = plt.subplots(figsize=(11.7, 8.3) if landscape else (8.3, 11.7), dpi=150)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=12.5, fontweight="bold", color=INK, loc="left")
    fig.text(0.012, 0.022,
             "RFID READER ENCLOSURE - REV B (fitted to reference photo)  |  ESP32 + RC522  |  "
             "mm  |  PLA / PETG / ASA, non-metallic  |  1:1 on A3",
             fontsize=7.5, color="#5b6472")
    fig.text(0.988, 0.022, sub, fontsize=7.5, color="#5b6472", ha="right")
    return fig, ax


def save(fig, name, pdf):
    p = os.path.join(OUT, name)
    fig.savefig(p, facecolor="white", bbox_inches="tight")
    pdf.savefig(fig, facecolor="white")
    plt.close(fig)
    print("wrote", p)


HATCH = dict(fill=True, fc="#dbe2ea", ec=INK, lw=1.0, hatch="////")


def box(ax, x0, x1, z0, z1, **kw):
    st = dict(HATCH)
    st.update(kw)
    ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, **st))


# ------------------------------------------------------------------- sheet 1
def sheet_front(pdf):
    fig, ax = sheet("SHEET 1 / 5  -  FRONT PANEL (TOP COVER), OUTSIDE FACE",
                    "view along -Z")
    poly(ax, g.rounded_rect(OX, OY, R_OUT, 0, 0, 16))
    poly(ax, g.rounded_rect(IX, IY, R_IN, 0, 0, 16), color=HID, lw=0.6, ls="--")

    a = RC522_ANTENNA
    ax.add_patch(Rectangle((a["x0"], a["y0"]), a["x1"] - a["x0"], a["y1"] - a["y0"],
                           fill=False, ec=HID, ls=":", lw=0.8))
    ax.text((a["x0"] + a["x1"]) / 2, a["y1"] - 2, "RC522 antenna zone (keep clear)",
            fontsize=7, color=HID, ha="center")

    poly(ax, g.rounded_rect(ICON_W, ICON_H, 3, ICON_CX, ICON_CY, 8), lw=0.9)
    poly(ax, g.rounded_rect(ICON_W - 4, ICON_H - 4, 2, ICON_CX, ICON_CY, 8), lw=0.6)
    for r in (3.0, 4.5, 5.6, 7.1, 8.2, 9.7):
        ax.add_patch(Arc((ICON_CX - 6, ICON_CY), 2 * r, 2 * r, theta1=-48, theta2=48,
                         color=INK, lw=0.8))
    ax.add_patch(Circle((ICON_CX - 7, ICON_CY), 1.3, fill=False, ec=INK, lw=0.8))

    for x, y in LED_XY:
        hole(ax, x, y, LED_D)
    for x, y in BOSS_XY:
        hole(ax, x, y, COVER_CB_D, color=HID, ls="--", cross=False)
        hole(ax, x, y, COVER_SCREW_D)

    dim_h(ax, -XO, XO, -YO - 16, "96.0  (90.0 internal)")
    dim_v(ax, -YO, YO, XO + 18, "126.0  (120.0 internal)")
    dim_h(ax, -XO, LED_XY[0][0], -YO - 7, "19.0", fs=7)
    dim_h(ax, LED_XY[0][0], LED_XY[1][0], LED_XY[0][1] - 8, "9.0", fs=7)
    dim_v(ax, -YO, LED_XY[0][1], -XO - 8, "31.0", fs=7, right=False)
    dim_h(ax, 0, ICON_CX, YO + 6, "10.0 left of centre", fs=7)
    dim_v(ax, 0, ICON_CY, XO + 6, "25.0", fs=7)
    dim_h(ax, BOSS_XY[0][0], BOSS_XY[1][0], YO + 14, "83.0 screw pitch", fs=7)
    dim_v(ax, BOSS_XY[0][1], BOSS_XY[2][1], -XO - 20, "113.0", fs=7, right=False)

    leader(ax, LED_XY[1][0] + 2.6, LED_XY[1][1], 12, -46,
           "2x O5.2 THRU - green (left) + red 5 mm LED")
    leader(ax, BOSS_XY[1][0] + 3.3, BOSS_XY[1][1], 16, 68,
           "4x O3.3 THRU, O6.5 x 1.6 counterbore - M3 x 12")
    leader(ax, ICON_CX + ICON_W / 2, ICON_CY, 24, 44,
           "engraved contactless icon, 0.8 deep,\ncentred on the antenna spiral")
    leader(ax, -XO + 5, YO - 6, -44, 70, "R6 external fillet, 3.0 wall")

    ax.set_xlim(-92, 92)
    ax.set_ylim(-90, 84)
    save(fig, "10_drawing_front_panel.png", pdf)


# ------------------------------------------------------------------- sheet 2
def sheet_plan(pdf):
    fig, ax = sheet("SHEET 2 / 5  -  BOTTOM HOUSING, PLAN VIEW (cover removed)",
                    "view along -Z")
    poly(ax, g.rounded_rect(OX, OY, R_OUT, 0, 0, 16))
    poly(ax, g.rounded_rect(IX, IY, R_IN, 0, 0, 16))
    ax.add_patch(Rectangle((-PCB_X / 2, -PCB_Y / 2), PCB_X, PCB_Y, fill=False,
                           ec=HID, ls="--", lw=0.9))
    for c, lbl, ty in ((ESP32, "ESP32 dev board", "mid"), (RC522, "RFID-RC522", "bot"),
                       (RC522_ANTENNA, "antenna zone", "top")):
        ax.add_patch(Rectangle((c["x0"], c["y0"]), c["x1"] - c["x0"], c["y1"] - c["y0"],
                               fill=False, ec=HID, ls=":", lw=0.8))
        yy = {"mid": (c["y0"] + c["y1"]) / 2, "bot": c["y0"] + 2.5, "top": c["y1"] - 3.0}[ty]
        ax.text((c["x0"] + c["x1"]) / 2, yy, lbl, fontsize=7,
                color=HID, ha="center", va="center")
    for x, y in LED_XY:
        ax.add_patch(Circle((x, y), 2.5, fill=False, ec=HID, ls=":", lw=0.8))
    for x, y in STANDOFF_SCREW:
        ax.add_patch(Circle((x, y), STANDOFF_OD / 2, fill=False, ec=INK, lw=1.0))
        hole(ax, x, y, STANDOFF_PILOT)
    for x, y in STANDOFF_PLAIN:
        ax.add_patch(Circle((x, y), STANDOFF_OD / 2, fill=False, ec=INK, lw=1.0))
    for x, y in BOSS_XY:
        ax.add_patch(Circle((x, y), BOSS_OD / 2, fill=False, ec=INK, lw=1.0))
        hole(ax, x, y, BOSS_PILOT)
    for x, y in MOUNT_XY:
        hole(ax, x, y, MOUNT_D)
        ax.add_patch(Circle((x, y), MOUNT_CB_D / 2, fill=False, ec=HID, ls="--", lw=0.8))
    ax.add_patch(Rectangle((XI, USB_CY - USB_W / 2), WALL, USB_W, fill=False,
                           ec=DIMC, lw=1.4))

    dim_h(ax, -XI, XI, -YO - 14, "90.0 internal")
    dim_v(ax, -YI, YI, XO + 16, "120.0 internal")
    dim_h(ax, -29, 29, 30, "58.0 post pitch", fs=7)
    dim_v(ax, -46, 46, -22, "92.0", fs=7)
    dim_v(ax, -YI, USB_CY, XO + 6, "29.0", fs=7)
    dim_h(ax, -XI, -PCB_X / 2, YI + 5, "10.0", fs=7)
    dim_v(ax, PCB_Y / 2, YI, -XI + 8, "10.0", fs=7)

    leader(ax, -29 - 2.5, -46, -70, -72,
           "3x post O5.0 x 6.0 H with O2.2 pilot (M2.5)\n+ 1x plain support pad (top left,\ncovered by the RC522 overhang)")
    leader(ax, BOSS_XY[3][0] + 4, BOSS_XY[3][1], 18, 76,
           "4x corner boss O8.0, O2.5 pilot, full 35 mm height")
    leader(ax, XO, USB_CY, 62, -30, "USB-C opening 16.0 x 12.0")
    leader(ax, MOUNT_XY[1][0], MOUNT_XY[1][1] + 4.5, -60, 74,
           "2x wall screw O4.5 with O9.0 x 1.5 recess")

    ax.set_xlim(-92, 92)
    ax.set_ylim(-90, 86)
    save(fig, "11_drawing_plan.png", pdf)


# ------------------------------------------------------------------- sheet 3
def sheet_section_a(pdf):
    fig, ax = sheet("SHEET 3 / 5  -  SECTION A-A THROUGH THE USB-C CONNECTOR AND THE LEDs  (Y = -31)",
                    "X-Z plane, looking towards +Y")
    box(ax, -XO, XO, 0, FLOOR)
    box(ax, -XO, -XI, 0, Z_WALL_TOP)
    box(ax, XI, XO, 0, USB_Z0)
    box(ax, XI, XO, USB_Z1, Z_WALL_TOP)
    box(ax, -XO, XO, Z_WALL_TOP, Z_COVER_TOP, fc="#c9d3de")
    lx = XI - LIP_CLEAR
    box(ax, -lx, -lx + LIP_W, Z_WALL_TOP - LIP_H, Z_WALL_TOP, fc="#c9d3de")
    box(ax, lx - LIP_W, lx, Z_WALL_TOP - LIP_H, Z_WALL_TOP, fc="#c9d3de")

    for x, _ in STANDOFF_SCREW[:2]:      # posts at Y = -46, behind the cut
        ax.add_patch(Rectangle((x - STANDOFF_OD / 2, FLOOR), STANDOFF_OD, STANDOFF_H,
                               fill=False, ec=HID, ls="--", lw=0.8))
    ax.add_patch(Rectangle((-PCB_X / 2, Z_PCB_BOT), PCB_X, PCB_T, fc="#2f7d32", ec=INK, lw=0.8))
    ax.add_patch(Rectangle((ESP32["x0"], Z_PCB_TOP), ESP32["x1"] - ESP32["x0"], ESP32["h"],
                           fc="#4f5b6b", ec=INK, lw=0.8, alpha=0.9))
    ax.text((ESP32["x0"] + ESP32["x1"]) / 2, Z_PCB_TOP + ESP32["h"] / 2, "ESP32",
            fontsize=7, color="white", ha="center", va="center")
    u = USB_CONN
    ax.add_patch(Rectangle((u["x0"], u["z0"]), u["x1"] - u["x0"], u["z1"] - u["z0"],
                           fc="#9aa4b1", ec=INK, lw=0.8))
    ax.text(u["x0"] - 1, (u["z0"] + u["z1"]) / 2, "USB-C", fontsize=7, ha="right", va="center")
    for x, _ in LED_XY:
        ax.add_patch(Rectangle((x - 2.5, Z_PCB_TOP), 5.0, Z_WALL_TOP - Z_PCB_TOP,
                               fc="#9ad3a0", ec=INK, lw=0.8))

    dim_v(ax, 0, Z_COVER_TOP, XO + 20, "41.0 overall")
    dim_v(ax, FLOOR, Z_WALL_TOP, XO + 10, "35.0 internal", fs=7)
    dim_v(ax, 0, FLOOR, -XO - 6, "3.0", fs=7, right=False)
    dim_v(ax, FLOOR, Z_PCB_BOT, -XO - 16, "6.0 standoff", fs=7, right=False)
    dim_v(ax, USB_Z0, USB_Z1, -XO - 28, "12.0 USB window", fs=7, right=False)

    leader(ax, 0, Z_PCB_BOT + PCB_T / 2, -14, -12, "perfboard 70 x 100 x 1.6")
    leader(ax, LED_XY[0][0], Z_WALL_TOP - 4, -60, 50,
           "5 mm LEDs reach the panel;\nO5.2 holes give 0.1 mm clearance per side")
    leader(ax, XI, (USB_Z0 + USB_Z1) / 2, 60, 50,
           "USB-C plug enters from outside;\ncover stays closed")

    ax.set_xlim(-92, 92)
    ax.set_ylim(-18, 60)
    save(fig, "12_drawing_section_A.png", pdf)


# ------------------------------------------------------------------- sheet 4
def sheet_section_b(pdf):
    fig, ax = sheet("SHEET 4 / 5  -  SECTION B-B THROUGH THE RC522 ANTENNA  (X = -10)",
                    "Y-Z plane, looking towards +X")
    box(ax, -YO, YO, 0, FLOOR)
    box(ax, -YO, -YI, 0, Z_WALL_TOP)
    box(ax, YI, YO, 0, Z_WALL_TOP)
    box(ax, -YO, YO, Z_WALL_TOP, Z_COVER_TOP, fc="#c9d3de")
    ly = YI - LIP_CLEAR
    box(ax, -ly, -ly + LIP_W, Z_WALL_TOP - LIP_H, Z_WALL_TOP, fc="#c9d3de")
    box(ax, ly - LIP_W, ly, Z_WALL_TOP - LIP_H, Z_WALL_TOP, fc="#c9d3de")

    for y in (-46, 46):
        ax.add_patch(Rectangle((y - STANDOFF_OD / 2, FLOOR), STANDOFF_OD, STANDOFF_H,
                               fill=False, ec=HID, ls="--", lw=0.8))
    ax.add_patch(Rectangle((-PCB_Y / 2, Z_PCB_BOT), PCB_Y, PCB_T, fc="#2f7d32", ec=INK, lw=0.8))
    for c, lbl in ((ESP32, "ESP32"), (RC522, "RC522")):
        ax.add_patch(Rectangle((c["y0"], Z_PCB_TOP), c["y1"] - c["y0"], c["h"],
                               fc="#4f5b6b", ec=INK, lw=0.8, alpha=0.9))
        ax.text((c["y0"] + c["y1"]) / 2, Z_PCB_TOP + c["h"] / 2, lbl, fontsize=7,
                color="white", ha="center", va="center")
    a = RC522_ANTENNA
    ax.plot([a["y0"], a["y1"]], [Z_PCB_TOP + RC522["h"] + 0.6] * 2, color=DIMC, lw=1.6)
    ax.text((a["y0"] + a["y1"]) / 2, Z_PCB_TOP + RC522["h"] + 2, "antenna", fontsize=7,
            color=DIMC, ha="center")

    dim_v(ax, 0, Z_COVER_TOP, YO + 18, "41.0 overall")
    dim_v(ax, FLOOR, Z_WALL_TOP, YO + 8, "35.0 internal", fs=7)
    dim_v(ax, Z_PCB_TOP + RC522["h"], Z_WALL_TOP, 52, "20.4 air gap", fs=7)
    dim_v(ax, Z_WALL_TOP, Z_COVER_TOP, 30, "3.0 panel", fs=7)
    dim_v(ax, FLOOR, Z_PCB_BOT, -YO - 8, "6.0", fs=7, right=False)
    dim_h(ax, -PCB_Y / 2, PCB_Y / 2, -12, "100.0 PCB", fs=7, above=False)

    leader(ax, 25, Z_COVER_TOP, 70, 54,
           "read path: 3.0 mm plastic only.\nNo metal, no screws, no ribs above the antenna")
    leader(ax, 46, Z_PCB_BOT, -66, -14,
           "top-left post is a plain pad:\nthe RC522 overhangs that PCB hole")

    ax.set_xlim(-100, 100)
    ax.set_ylim(-20, 60)
    save(fig, "13_drawing_section_B.png", pdf)


# ------------------------------------------------------------------- sheet 5
def sheet_rear(pdf):
    fig, ax = sheet("SHEET 5 / 5  -  REAR VIEW (WALL SIDE) + RIGHT WALL ELEVATION (USB-C)",
                    "view along +Z / -X")
    poly(ax, g.rounded_rect(OX, OY, R_OUT, -40, 0, 16))
    ax.add_patch(Rectangle((-40 - PCB_X / 2, -PCB_Y / 2), PCB_X, PCB_Y, fill=False,
                           ec=HID, ls="--", lw=0.9))
    ax.text(-40, 0, "PCB footprint\n(keep-out for wall screws)", fontsize=7, color=HID,
            ha="center", va="center")
    for x, y in MOUNT_XY:
        hole(ax, x - 40, y, MOUNT_D)
        ax.add_patch(Circle((x - 40, y), MOUNT_CB_D / 2, fill=False, ec=HID, ls="--", lw=0.8))
    dim_v(ax, MOUNT_XY[0][1], MOUNT_XY[1][1], -40 + 12, "110.0", fs=8)
    dim_h(ax, -40 - XO, -40 + XO, -YO - 12, "96.0")
    dim_v(ax, -YO, YO, -40 - XO - 12, "126.0", right=False)
    leader(ax, -40, MOUNT_XY[1][1] + 4.5, -40, YO + 14,
           "2x O4.5 THRU, O9.0 x 1.5 recess inside\n(screw heads stay 6 mm below the PCB plane)")

    # right wall elevation: horizontal axis = Y, vertical = Z
    ox, oz = 60, -50
    poly(ax, [(ox - YO, oz), (ox + YO, oz), (ox + YO, oz + Z_COVER_TOP),
              (ox - YO, oz + Z_COVER_TOP)])
    ax.plot([ox - YO, ox + YO], [oz + Z_WALL_TOP] * 2, color=HID, lw=0.6, ls="--")
    ax.add_patch(Rectangle((ox + USB_CY - USB_W / 2, oz + USB_Z0), USB_W,
                           USB_Z1 - USB_Z0, fill=False, ec=DIMC, lw=1.5))
    dim_h(ax, ox + USB_CY - USB_W / 2, ox + USB_CY + USB_W / 2, oz + USB_Z1 + 3, "16.0", fs=7)
    dim_v(ax, oz + USB_Z0, oz + USB_Z1, ox + USB_CY + 14, "12.0", fs=7)
    dim_v(ax, oz, oz + USB_Z0, ox - YO - 8, "11.0", fs=7, right=False)
    dim_h(ax, ox + USB_CY, ox, oz - 8, "31.0 below centre", fs=7, above=False)
    ax.text(ox - YO, oz + Z_COVER_TOP + 5, "RIGHT WALL (+X) ELEVATION - USB-C OPENING",
            fontsize=9, fontweight="bold", color=INK)

    ax.set_xlim(-115, 135)
    ax.set_ylim(-72, 92)
    save(fig, "14_drawing_rear_usb.png", pdf)


if __name__ == "__main__":
    for f in os.listdir(OUT):
        if f.startswith(("09_", "10_", "11_", "12_")) and f.endswith(".png") and "drawing" in f:
            os.remove(os.path.join(OUT, f))
    with PdfPages(os.path.join(OUT, "technical_drawing.pdf")) as pdf:
        sheet_front(pdf)
        sheet_plan(pdf)
        sheet_section_a(pdf)
        sheet_section_b(pdf)
        sheet_rear(pdf)
    print("wrote technical_drawing.pdf")
