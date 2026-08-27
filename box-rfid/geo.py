"""Tiny 2.5D solid modelling kernel: polygon (with holes) -> extruded prism -> binary STL.

All units are millimetres. Right-handed coords, Z up.
"""
import math
import struct

EPS = 1e-9


# ---------------------------------------------------------------- 2D polygons
def dedupe(pts):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > 1e-7 or abs(p[1] - out[-1][1]) > 1e-7:
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-7 and abs(out[0][1] - out[-1][1]) < 1e-7:
        out.pop()
    return out


def signed_area(poly):
    s = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return 0.5 * s


def as_ccw(poly):
    return list(poly) if signed_area(poly) > 0 else list(poly)[::-1]


def as_cw(poly):
    return list(poly) if signed_area(poly) < 0 else list(poly)[::-1]


def circle(cx, cy, r, n=64):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def rounded_rect(w, h, r=0.0, cx=0.0, cy=0.0, n=10):
    if r <= EPS:
        return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
                (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    x1, x0 = cx + w / 2 - r, cx - w / 2 + r
    y1, y0 = cy + h / 2 - r, cy - h / 2 + r
    pts = []
    for ax, ay, a0 in ((x1, y0, -90.0), (x1, y1, 0.0), (x0, y1, 90.0), (x0, y0, 180.0)):
        for i in range(n + 1):
            a = math.radians(a0 + 90.0 * i / n)
            pts.append((ax + r * math.cos(a), ay + r * math.sin(a)))
    return dedupe(pts)


def box2d(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arc_band(cx, cy, r_in, r_out, a0, a1, n=18):
    """Curved band between two radii, angles in degrees."""
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r_out * math.cos(a), cy + r_out * math.sin(a)))
    for i in range(n, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + r_in * math.cos(a), cy + r_in * math.sin(a)))
    return dedupe(pts)


# ------------------------------------------------------- triangulation (earcut)
def _on_seg(a, b, p):
    return (min(a[0], b[0]) - 1e-12 <= p[0] <= max(a[0], b[0]) + 1e-12 and
            min(a[1], b[1]) - 1e-12 <= p[1] <= max(a[1], b[1]) + 1e-12)


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def _proper_intersect(p1, p2, p3, p4):
    """True if segments p1p2 and p3p4 cross (shared endpoints ignored)."""
    for q in (p3, p4):
        if (abs(q[0] - p1[0]) < 1e-9 and abs(q[1] - p1[1]) < 1e-9) or \
           (abs(q[0] - p2[0]) < 1e-9 and abs(q[1] - p2[1]) < 1e-9):
            return False
    d1 = _cross(p3, p4, p1)
    d2 = _cross(p3, p4, p2)
    d3 = _cross(p1, p2, p3)
    d4 = _cross(p1, p2, p4)
    if ((d1 > 1e-12 and d2 < -1e-12) or (d1 < -1e-12 and d2 > 1e-12)) and \
       ((d3 > 1e-12 and d4 < -1e-12) or (d3 < -1e-12 and d4 > 1e-12)):
        return True
    return False


def _segment_clear(a, b, loops):
    for loop in loops:
        n = len(loop)
        for i in range(n):
            if _proper_intersect(a, b, loop[i], loop[(i + 1) % n]):
                return False
    return True


def eliminate_holes(outer, holes):
    poly = list(as_ccw(outer))
    hs = [list(as_cw(h)) for h in holes]
    hs.sort(key=lambda h: -max(p[0] for p in h))
    for hole in hs:
        k = max(range(len(hole)), key=lambda i: (hole[i][0], hole[i][1]))
        hole = hole[k:] + hole[:k]
        start = hole[0]
        best = None
        for j, p in enumerate(poly):
            d = (p[0] - start[0]) ** 2 + (p[1] - start[1]) ** 2
            if best is not None and d >= best[0]:
                continue
            if _segment_clear(start, p, [poly] + [h for h in hs if h is not hole]):
                best = (d, j)
        if best is None:
            raise RuntimeError("no visible bridge vertex found for hole")
        j = best[1]
        poly = poly[:j + 1] + hole + [hole[0]] + poly[j:]
    return poly


def _point_in_tri(p, a, b, c):
    for q in (a, b, c):
        if abs(p[0] - q[0]) < 1e-9 and abs(p[1] - q[1]) < 1e-9:
            return False
    d1 = _cross(a, b, p)
    d2 = _cross(b, c, p)
    d3 = _cross(c, a, p)
    return d1 > 1e-12 and d2 > 1e-12 and d3 > 1e-12


def earcut(poly):
    idx = list(range(len(poly)))
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 20000:
        guard += 1
        n = len(idx)
        found = False
        for k in range(n):
            i0, i1, i2 = idx[(k - 1) % n], idx[k], idx[(k + 1) % n]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if _cross(a, b, c) <= 1e-12:
                continue
            ok = True
            for m in idx:
                if m in (i0, i1, i2):
                    continue
                if _point_in_tri(poly[m], a, b, c):
                    ok = False
                    break
            if ok:
                tris.append((i0, i1, i2))
                idx.pop(k)
                found = True
                break
        if not found:  # drop a degenerate vertex to keep going
            dropped = False
            for k in range(len(idx)):
                i0, i1, i2 = idx[(k - 1) % len(idx)], idx[k], idx[(k + 1) % len(idx)]
                if abs(_cross(poly[i0], poly[i1], poly[i2])) < 1e-10:
                    idx.pop(k)
                    dropped = True
                    break
            if not dropped:
                raise RuntimeError("earcut stalled")
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


# --------------------------------------------------------------------- solids
def prism(outer, holes=(), z0=0.0, z1=1.0):
    """Closed triangle soup for a polygon-with-holes extruded from z0 to z1."""
    outer = as_ccw(dedupe(outer))
    holes = [as_cw(dedupe(h)) for h in holes]
    poly = eliminate_holes(outer, holes) if holes else list(outer)
    tris = []
    for i, j, k in earcut(poly):
        A, B, C = poly[i], poly[j], poly[k]
        tris.append(((A[0], A[1], z1), (B[0], B[1], z1), (C[0], C[1], z1)))
        tris.append(((A[0], A[1], z0), (C[0], C[1], z0), (B[0], B[1], z0)))
    for loop in [outer] + holes:
        n = len(loop)
        for i in range(n):
            p, q = loop[i], loop[(i + 1) % n]
            tris.append(((p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1)))
            tris.append(((p[0], p[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)))
    return tris


def translate(tris, dx=0.0, dy=0.0, dz=0.0):
    return [tuple((x + dx, y + dy, z + dz) for (x, y, z) in t) for t in tris]


def volume(tris):
    v = 0.0
    for a, b, c in tris:
        v += (a[0] * (b[1] * c[2] - c[1] * b[2])
              - a[1] * (b[0] * c[2] - c[0] * b[2])
              + a[2] * (b[0] * c[1] - c[0] * b[1])) / 6.0
    return v


def check_closed(tris):
    """Every directed edge must have exactly one opposite twin."""
    edges = {}
    q = 1e6
    for tri in tris:
        k = [(round(p[0] * q), round(p[1] * q), round(p[2] * q)) for p in tri]
        for i in range(3):
            e = (k[i], k[(i + 1) % 3])
            edges[e] = edges.get(e, 0) + 1
    bad = 0
    for (a, b), c in edges.items():
        if edges.get((b, a), 0) != c:
            bad += 1
    return bad


def bbox(tris):
    xs = [p[0] for t in tris for p in t]
    ys = [p[1] for t in tris for p in t]
    zs = [p[2] for t in tris for p in t]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def write_stl(path, tris, name="solid"):
    with open(path, "wb") as f:
        f.write(struct.pack("<80sI", name.encode()[:80].ljust(80, b" "), len(tris)))
        for a, b, c in tris:
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            f.write(struct.pack("<12f H", nx / m, ny / m, nz / m,
                                *a, *b, *c, 0))
    return path
