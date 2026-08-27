# REV B - parametric CadQuery rebuild of the enclosure -> STEP (+ STL) export.
#
# The delivered STL files were produced by the self-contained mesh kernel in this
# package (geo.py / model.py); no CAD kernel is installed in the sandbox.
# Run this script wherever CadQuery is available to get true B-rep STEP files
# with identical geometry:
#
#     pip install cadquery
#     python build_step.py
#
# Outputs: bottom_housing.step, top_cover.step, assembly.step (+ STLs).

import cadquery as cq

# ---- parameters (mm), identical to params.py (REV B) ------------------------
IX, IY, IH = 90.0, 120.0, 35.0
WALL, FLOOR, COVER_T = 3.0, 3.0, 3.0
R_OUT, R_IN = 6.0, 3.0
OX, OY = IX + 2 * WALL, IY + 2 * WALL
Z_WALL_TOP = FLOOR + IH

STANDOFF_H, STANDOFF_OD, STANDOFF_PILOT = 6.0, 5.0, 2.2
STANDOFF_SCREW = [(-29, -46), (29, -46), (29, 46)]
STANDOFF_PLAIN = [(-29, 46)]
BOSS_XY = [(-41.5, -56.5), (41.5, -56.5), (-41.5, 56.5), (41.5, 56.5)]
BOSS_OD, BOSS_PILOT = 8.0, 2.5
COVER_SCREW_D, COVER_CB_D, COVER_CB_DEPTH = 3.3, 6.5, 1.6
USB_CY, USB_W, USB_Z0, USB_Z1 = -31.0, 16.0, 11.0, 23.0
MOUNT_XY, MOUNT_D, MOUNT_CB_D, MOUNT_CB_Z = [(0, -55), (0, 55)], 4.5, 9.0, 1.5
LED_D, LED_XY = 5.2, [(-29, -32), (-20, -32)]
ICON_CX, ICON_CY, ICON_W, ICON_H, ENGRAVE = -10.0, 25.0, 32.0, 22.0, 0.8
LIP_H, LIP_W, LIP_CLEAR = 2.0, 3.0, 0.3

WP = 'XY'


def bottom_housing():
    b = cq.Workplane(WP).rect(OX, OY).extrude(Z_WALL_TOP).edges('|Z').fillet(R_OUT)
    pocket = (cq.Workplane(WP).workplane(offset=FLOOR).rect(IX, IY)
              .extrude(IH).edges('|Z').fillet(R_IN))
    b = b.cut(pocket)
    # USB-C window in the +X wall
    b = b.cut(cq.Workplane(WP).workplane(offset=USB_Z0)
              .center(IX / 2 + WALL / 2, USB_CY)
              .rect(WALL * 3, USB_W).extrude(USB_Z1 - USB_Z0))
    for x, y in STANDOFF_SCREW:
        b = b.union(cq.Workplane(WP).workplane(offset=FLOOR).center(x, y)
                    .circle(STANDOFF_OD / 2).extrude(STANDOFF_H))
        b = b.cut(cq.Workplane(WP).workplane(offset=FLOOR).center(x, y)
                  .circle(STANDOFF_PILOT / 2).extrude(STANDOFF_H))
    for x, y in STANDOFF_PLAIN:
        b = b.union(cq.Workplane(WP).workplane(offset=FLOOR).center(x, y)
                    .circle(STANDOFF_OD / 2).extrude(STANDOFF_H))
    for x, y in BOSS_XY:
        b = b.union(cq.Workplane(WP).workplane(offset=FLOOR).center(x, y)
                    .circle(BOSS_OD / 2).extrude(IH))
        b = b.cut(cq.Workplane(WP).workplane(offset=FLOOR).center(x, y)
                  .circle(BOSS_PILOT / 2).extrude(IH))
    for x, y in MOUNT_XY:
        b = b.cut(cq.Workplane(WP).center(x, y).circle(MOUNT_D / 2).extrude(FLOOR))
        b = b.cut(cq.Workplane(WP).workplane(offset=MOUNT_CB_Z).center(x, y)
                  .circle(MOUNT_CB_D / 2).extrude(FLOOR - MOUNT_CB_Z))
    return b


def top_cover():
    c = (cq.Workplane(WP).workplane(offset=Z_WALL_TOP).rect(OX, OY)
         .extrude(COVER_T).edges('|Z').fillet(R_OUT))
    lx, ly = IX / 2 - LIP_CLEAR, IY / 2 - LIP_CLEAR
    bars = ((68, LIP_W, 0, -ly + LIP_W / 2), (68, LIP_W, 0, ly - LIP_W / 2),
            (LIP_W, 92, -lx + LIP_W / 2, 0), (LIP_W, 92, lx - LIP_W / 2, 0))
    for w, h, cx, cy in bars:
        c = c.union(cq.Workplane(WP).workplane(offset=Z_WALL_TOP - LIP_H)
                    .center(cx, cy).rect(w, h).extrude(LIP_H))
    for x, y in LED_XY:
        c = c.cut(cq.Workplane(WP).workplane(offset=Z_WALL_TOP - LIP_H).center(x, y)
                  .circle(LED_D / 2).extrude(COVER_T + LIP_H))
    for x, y in BOSS_XY:
        c = c.cut(cq.Workplane(WP).workplane(offset=Z_WALL_TOP).center(x, y)
                  .circle(COVER_SCREW_D / 2).extrude(COVER_T))
        c = c.cut(cq.Workplane(WP).workplane(offset=Z_WALL_TOP + COVER_T - COVER_CB_DEPTH)
                  .center(x, y).circle(COVER_CB_D / 2).extrude(COVER_CB_DEPTH))
    z = Z_WALL_TOP + COVER_T - ENGRAVE
    frame = (cq.Workplane(WP).workplane(offset=z).center(ICON_CX, ICON_CY)
             .rect(ICON_W, ICON_H).extrude(ENGRAVE).edges('|Z').fillet(3)
             .cut(cq.Workplane(WP).workplane(offset=z).center(ICON_CX, ICON_CY)
                  .rect(ICON_W - 4, ICON_H - 4).extrude(ENGRAVE).edges('|Z').fillet(2)))
    c = c.cut(frame)
    wx = ICON_CX - 6
    for r in (3.0, 5.6, 8.2):
        ring = (cq.Workplane(WP).workplane(offset=z).center(wx, ICON_CY)
                .circle(r + 1.5).circle(r).extrude(ENGRAVE))
        wedge = (cq.Workplane(WP).workplane(offset=z).center(wx, ICON_CY)
                 .polyline([(0, 0), (18, 20), (18, -20)]).close().extrude(ENGRAVE))
        c = c.cut(ring.intersect(wedge))
    c = c.cut(cq.Workplane(WP).workplane(offset=z).center(wx - 1, ICON_CY)
              .circle(1.3).extrude(ENGRAVE))
    return c


if __name__ == '__main__':
    b, c = bottom_housing(), top_cover()
    cq.exporters.export(b, 'bottom_housing.step')
    cq.exporters.export(c, 'top_cover.step')
    cq.exporters.export(b, 'bottom_housing.stl')
    cq.exporters.export(c, 'top_cover.stl')
    cq.Assembly().add(b, name='bottom_housing').add(c, name='top_cover').save('assembly.step')
    print('STEP + STL written')
