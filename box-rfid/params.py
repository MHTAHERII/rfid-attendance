"""Single source of truth for every dimension (mm).  REV E - Exact Fit (73x110mm PCB, 61x100mm Hole Pitch).

Coordinate system (portrait, matching the real assembly)
-------------------------------------------------------
X : across the board  ->  90 mm internal  (-45 .. +45)
Y : along the board   -> 120 mm internal  (-60 .. +60)
Z : 0 = outer REAR face (against the wall); the FRONT PANEL is the removable
    cover at the +Z end.

Read off the real board measurements:
  PCB outer envelope : 73.0 x 110.0 mm
  Hole span Y (Length): Exactly 100.0 mm (from hole 0 to hole 50) -> Y = +-50.0 mm
  Hole span X (Width) : Exactly 61.0 mm -> X = +-30.5 mm
  +Y (top)            : RFID-RC522, antenna spiral on its LEFT half
  -Y (bottom)         : ESP32 dev board (30-pin, mounted on female headers)
  +X (right)          : USB-C connector of the ESP32, ~30 mm below the board centre
  -X/-Y               : green + red 5 mm LEDs (10 mm apart)
"""

# ---- shell (Slim 30mm total outside height) --------------------------------
IX, IY, IH = 90.0, 120.0, 24.0       # internal width / length / height (24mm for slim profile)
WALL, FLOOR, COVER_T = 3.0, 3.0, 3.0
R_OUT, R_IN = 6.0, 3.0

OX, OY = IX + 2 * WALL, IY + 2 * WALL     # 96 x 126 outside
XO, YO = OX / 2, OY / 2                   # +-48 , +-63
XI, YI = IX / 2, IY / 2                   # +-45 , +-60
CX, CY = XI - R_IN, YI - R_IN             # +-42 , +-57  (corner arc centres)

Z_FLOOR_TOP = FLOOR                  # 3.0
Z_WALL_TOP = FLOOR + IH              # 27.0  mating face
Z_COVER_TOP = Z_WALL_TOP + COVER_T   # 30.0  total outside height (3.0 cm slim profile)

# ---- PCB (perfboard, exact 73 x 110 mm outer, 61 x 100 mm hole pitch) ------
PCB_X, PCB_Y, PCB_T = 73.0, 110.0, 1.6
STANDOFF_H = 5.0
STANDOFF_OD = 5.0
STANDOFF_PILOT = 2.2                 # M2.5 self-tapping
# 3 posts land on free corner holes; the 4th (top-left) is covered by the RC522
# overhang, so it is a plain support pad without a screw.
# Exact pitch: X = +-30.5 (61.0mm pitch), Y = +-50.0 (100.0mm pitch)
STANDOFF_SCREW = [(-30.5, -50.0), (30.5, -50.0), (30.5, 50.0)]
STANDOFF_PLAIN = [(-30.5, 50.0)]
STANDOFF_XY = STANDOFF_SCREW + STANDOFF_PLAIN
Z_PCB_BOT = Z_FLOOR_TOP + STANDOFF_H         # 8.0
Z_PCB_TOP = Z_PCB_BOT + PCB_T                # 9.6

# ---- cover screw bosses (corners) -----------------------------------------
BOSS_XY = [(-41.5, -56.5), (41.5, -56.5), (-41.5, 56.5), (41.5, 56.5)]
BOSS_OD, BOSS_PILOT = 8.0, 2.5
COVER_SCREW_D, COVER_CB_D, COVER_CB_DEPTH = 3.3, 6.5, 1.6

# ---- USB-C cutout in the +X (right) wall ----------------------------------
USB_CY = -30.0                       # centre along Y, perfectly matching ESP32
USB_W = 16.0                         # inner opening width along Y
USB_Z0, USB_Z1 = 14.0, 25.0          # 11 mm tall: perfectly centered on ESP32 header height
USB_CHAMFER_W = 18.5                 # outer relief width for cable boot
USB_CHAMFER_Z0, USB_CHAMFER_Z1 = 12.5, 26.0  # outer relief Z range

# ---- wall mounting (rear plate, on the vertical centre line) --------------
MOUNT_XY = [(0.0, -55.0), (0.0, 55.0)]
MOUNT_D, MOUNT_CB_D, MOUNT_CB_Z = 4.5, 9.0, 1.5

# ---- front panel features --------------------------------------------------
LED_D = 5.3                           # 5.3 mm diameter (0.3 mm clearance for FDM)
# Green LED X = -30.5mm, Red LED X = -20.5mm (10mm pitch), Y = -33.0mm
LED_XY = [(-30.5, -33.0), (-20.5, -33.0)]    # green (left) / red (right)
ICON_CX, ICON_CY = -10.0, 25.0        # centred on the RC522 antenna spiral
ICON_W, ICON_H = 32.0, 22.0
ENGRAVE_DEPTH = 0.8
LIP_H, LIP_W, LIP_CLEAR = 2.0, 3.0, 0.3

# ---- component envelopes (reference only: section / assembly views) --------
ESP32 = dict(x0=-17.0, x1=30.0, y0=-43.0, y1=-18.0, h=14.0)
RC522 = dict(x0=-31.0, x1=29.0, y0=5.5, y1=46.5, h=9.0)
RC522_ANTENNA = dict(x0=-30.0, x1=11.0, y0=6.0, y1=44.0)
USB_CONN = dict(x0=26.0, x1=34.0, y0=-33.0, y1=-27.0, z0=18.1, z1=21.5)
