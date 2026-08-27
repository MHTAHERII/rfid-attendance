"""REV C - Slim & Modern two-piece RFID reader enclosure (30mm profile)."""
import os
import math

import geo as g
from params import *

OUT = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------------------- helper shapes
def tube(cx, cy, od, idd, z0, z1, n=48):
    holes = [g.circle(cx, cy, idd / 2, n)] if idd > 0 else []
    return g.prism(g.circle(cx, cy, od / 2, n), holes, z0, z1)


def corner_pieces(z0, z1):
    """Four filleted corner walls (uniform 3 mm quarter annuli, R6 outside)."""
    tris = []
    for sx, sy, a0 in ((1, -1, -90.0), (1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0)):
        tris += g.prism(g.arc_band(sx * CX, sy * CY, R_IN, R_OUT, a0, a0 + 90.0, 12),
                        [], z0, z1)
    return tris


def straight_walls(z0, z1, usb_gap=False):
    """Four straight wall bars between the corner fillets.
    The +X (right) wall carries the USB-C opening with outer cable boot relief."""
    tris = []
    tris += g.prism(g.box2d(-CX, CX, -YO, -YI), [], z0, z1)      # -Y wall (bottom)
    tris += g.prism(g.box2d(-CX, CX, YI, YO), [], z0, z1)        # +Y wall (top, RFID)
    tris += g.prism(g.box2d(-XO, -XI, -CY, CY), [], z0, z1)      # -X wall (LED side)
    if usb_gap:                                                   # +X wall, split
        y0, y1 = USB_CY - USB_W / 2, USB_CY + USB_W / 2
        cy0, cy1 = USB_CY - USB_CHAMFER_W / 2, USB_CY + USB_CHAMFER_W / 2
        xm = (XI + XO) / 2.0                                      # 46.5 mm mid-wall
        # Inner 1.5mm wall (XI .. xm) with standard USB_W opening
        tris += g.prism(g.box2d(XI, xm, -CY, y0), [], z0, z1)
        tris += g.prism(g.box2d(XI, xm, y1, CY), [], z0, z1)
        # Outer 1.5mm wall (xm .. XO) with wider USB_CHAMFER_W relief opening
        if z0 >= USB_CHAMFER_Z0 and z1 <= USB_CHAMFER_Z1:
            tris += g.prism(g.box2d(xm, XO, -CY, cy0), [], z0, z1)
            tris += g.prism(g.box2d(xm, XO, cy1, CY), [], z0, z1)
        else:
            tris += g.prism(g.box2d(xm, XO, -CY, y0), [], z0, z1)
            tris += g.prism(g.box2d(xm, XO, y1, CY), [], z0, z1)
    else:
        tris += g.prism(g.box2d(XI, XO, -CY, CY), [], z0, z1)
    return tris


# ------------------------------------------------------------- bottom housing
def bottom_housing():
    tris = []
    outer = g.rounded_rect(OX, OY, R_OUT, 0, 0, 14)

    # rear plate in two layers -> wall-screw holes + inside head recesses
    tris += g.prism(outer, [g.circle(x, y, MOUNT_D / 2, 40) for x, y in MOUNT_XY],
                    0.0, MOUNT_CB_Z)
    tris += g.prism(outer, [g.circle(x, y, MOUNT_CB_D / 2, 48) for x, y in MOUNT_XY],
                    MOUNT_CB_Z, FLOOR)

    # walls in three Z bands so the USB window interrupts only the middle band
    for z0, z1, gap in ((FLOOR, USB_Z0, False),
                        (USB_Z0, USB_Z1, True),
                        (USB_Z1, Z_WALL_TOP, False)):
        tris += straight_walls(z0, z1, gap)
        tris += corner_pieces(z0, z1)

    # PCB standoffs: 3 tapped posts + 1 plain support pad (RC522 overhang)
    for x, y in STANDOFF_SCREW:
        tris += tube(x, y, STANDOFF_OD, STANDOFF_PILOT, FLOOR, FLOOR + STANDOFF_H)
    for x, y in STANDOFF_PLAIN:
        tris += tube(x, y, STANDOFF_OD, 0.0, FLOOR, FLOOR + STANDOFF_H)

    # corner bosses for the cover screws (blended into the corner walls)
    for x, y in BOSS_XY:
        tris += tube(x, y, BOSS_OD, BOSS_PILOT, FLOOR, Z_WALL_TOP)
    return tris


# ------------------------------------------------- front panel / removable lid
def rfid_icon():
    """Engraved contactless-card icon over the antenna.
    Returns (card_pocket, island_outer, island_pockets)."""
    cx, cy = ICON_CX, ICON_CY
    card = g.rounded_rect(ICON_W, ICON_H, 3.0, cx, cy, 8)
    island = g.rounded_rect(ICON_W - 4.0, ICON_H - 4.0, 2.0, cx, cy, 8)
    wx = cx - 6.0
    pockets = [g.arc_band(wx, cy, r, r + 1.4, -48.0, 48.0, 16) for r in (3.0, 5.6, 8.2)]
    pockets.append(g.circle(wx - 1.0, cy, 1.2, 20))
    return card, island, pockets


def top_cover():
    tris = []
    outer = g.rounded_rect(OX, OY, R_OUT, 0, 0, 14)
    outer_chamfer = g.rounded_rect(OX - 2.4, OY - 2.4, R_OUT - 1.2, 0, 0, 14)

    leds = [g.circle(x, y, LED_D / 2, 40) for x, y in LED_XY]
    screws = [g.circle(x, y, COVER_SCREW_D / 2, 32) for x, y in BOSS_XY]
    cbores = [g.circle(x, y, COVER_CB_D / 2, 40) for x, y in BOSS_XY]

    z_cb = Z_COVER_TOP - COVER_CB_DEPTH        # 28.4
    z_chamf = Z_COVER_TOP - 1.2                # 28.8
    z_eng = Z_COVER_TOP - ENGRAVE_DEPTH        # 29.2

    # Base panel layers
    tris += g.prism(outer, leds + screws, Z_WALL_TOP, z_cb)
    tris += g.prism(outer, leds + cbores, z_cb, z_chamf)
    tris += g.prism(outer_chamfer, leds + cbores, z_chamf, z_eng)

    # RFID card engraved pocket + island
    card, island, island_pockets = rfid_icon()
    tris += g.prism(outer_chamfer, leds + cbores + [card], z_eng, Z_COVER_TOP)
    tris += g.prism(island, island_pockets, z_eng, Z_COVER_TOP)

    # LED Light-guide tubes on the inner face (extend 6mm down towards PCB to prevent light bleed)
    for x, y in LED_XY:
        tris += tube(x, y, 7.5, LED_D, Z_WALL_TOP - 6.0, Z_WALL_TOP)

    # Register lip: 4 bars, kept clear of the corner bosses
    lx, ly = XI - LIP_CLEAR, YI - LIP_CLEAR
    z0, z1 = Z_WALL_TOP - LIP_H, Z_WALL_TOP
    tris += g.prism(g.box2d(-34, 34, -ly, -ly + LIP_W), [], z0, z1)
    tris += g.prism(g.box2d(-34, 34, ly - LIP_W, ly), [], z0, z1)
    tris += g.prism(g.box2d(-lx, -lx + LIP_W, -46, 46), [], z0, z1)
    tris += g.prism(g.box2d(lx - LIP_W, lx, -46, 46), [], z0, z1)
    return tris


# ------------------------------------------------ reference electronics (views)
def electronics():
    tris = []
    tris += g.prism(g.box2d(-PCB_X / 2, PCB_X / 2, -PCB_Y / 2, PCB_Y / 2), [],
                    Z_PCB_BOT, Z_PCB_TOP)
    for c in (ESP32, RC522):
        tris += g.prism(g.box2d(c["x0"], c["x1"], c["y0"], c["y1"]), [],
                        Z_PCB_TOP, Z_PCB_TOP + c["h"])
    u = USB_CONN
    tris += g.prism(g.box2d(u["x0"], u["x1"], u["y0"], u["y1"]), [], u["z0"], u["z1"])
    for x, y in LED_XY:
        tris += tube(x, y, 5.0, 0, Z_PCB_TOP, Z_COVER_TOP + 0.5, 24)
    return tris


if __name__ == "__main__":
    parts = {"bottom_housing": bottom_housing(), "top_cover": top_cover()}
    for name, tris in parts.items():
        p = os.path.join(OUT, "stl", name + ".stl")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        g.write_stl(p, tris, name)
        print(f"{name:16s} tris={len(tris):6d} vol={g.volume(tris)/1000:8.2f} cm3 "
              f"open_edges={g.check_closed(tris):3d} bbox={tuple(round(v,2) for v in g.bbox(tris))}")
    asm = parts["bottom_housing"] + parts["top_cover"]
    g.write_stl(os.path.join(OUT, "stl", "assembly.stl"), asm, "assembly")
    print("assembly bbox", tuple(round(v, 2) for v in g.bbox(asm)))
