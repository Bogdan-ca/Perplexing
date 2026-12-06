"""PERPLEX band: 3D-printed parts, generated and fit-checked.

Parts (1 unit = 1 mm, z = 0 is the print bed):
  pod_base.stl      tray for the 2 mini breadboards (hub + LM358s), with strap slots for the forearm band
  pod_lid.stl       tall cover with open cable notches on every side; prints upside down, no supports
  piezo_holder.stl  holds a 27 mm piezo disc by its rim, brass side out (to the skin); print 4

Run: python pod_parts.py <out_dir>
The script refuses to write anything if a fit check fails.
"""
import math
import sys
import os
import numpy as np
import trimesh
from manifold3d import Manifold, CrossSection, JoinType

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..')
SEG = 96

# ------------------------------------------------------------------ what goes inside (nominal)
BB_X, BB_Y, BB_Z = 47.0, 35.0, 8.5    # mini breadboard, 170 points (17 columns along x)
BB_TOL = 0.8                           # makers differ: allow each breadboard up to +0.8 mm in x and y
NANO_X, NANO_Y = 45.0, 18.0            # Arduino Nano 33 BLE Sense Rev2
HDR, PCB = 2.5, 1.6                    # header plastic under the Nano, PCB thickness
USB_ZC = HDR + PCB + 1.3               # micro-USB centre height above the breadboard top
PLUG_W, PLUG_H = 12.0, 9.0             # a large micro-USB plug body
NANO_Y_OFF = 1.27                      # the Nano sits 1.27 mm off the breadboard centre (rows d and h)
HEADROOM = 24.0                        # free height above the breadboard top for wires, dupont plugs, upright parts

# ------------------------------------------------------------------ pod
GAP_X, GAP_Y = 1.5, 2.0                # free space around the 2 breadboards (each side)
WALL, FLOOR = 2.0, 2.0
BASE_WALL_H = 6.0                      # above the floor: lower than the breadboard, so wires lie over it
R_OUT = 3.0                            # base outer corner radius
FIT = 0.3                              # lid to base clearance (each side)
RIB = 0.45                             # crush ribs inside the lid skirt: 0.15 mm squeeze on the base wall
LID_WALL, LID_TOP = 2.0, 2.0
LID_Z0 = 3.5                           # lid skirt bottom (above the strap flanges)
NOTCH_TOP = 17.0                       # cable notches go up to this height above the breadboard top
NOTCH_W_SIDE, NOTCH_W_END = 22.0, 30.0
STRAP_W, STRAP_T = 62.0, 5.5           # slot: band up to 60 mm wide and ~5 mm thick
FLANGE_T, BAR_W, SLOT_GAP = 3.0, 5.0, 0.7

IN_X = BB_X + 2 * GAP_X
IN_Y = 2 * BB_Y + 2 * GAP_Y
OUT_X, OUT_Y = IN_X + 2 * WALL, IN_Y + 2 * WALL
Z_FLOOR = FLOOR
Z_WALL = FLOOR + BASE_WALL_H
Z_BB = FLOOR + BB_Z                    # breadboard top
LID_IN_X, LID_IN_Y = OUT_X + 2 * FIT, OUT_Y + 2 * FIT
LID_OUT_X, LID_OUT_Y = LID_IN_X + 2 * LID_WALL, LID_IN_Y + 2 * LID_WALL
Z_CEIL = Z_BB + HEADROOM
Z_LID = Z_CEIL + LID_TOP
Z_NOTCH = Z_BB + NOTCH_TOP
SLOT_X0 = LID_OUT_X / 2 + SLOT_GAP     # slot starts outside the lid skirt
SLOT_X1 = SLOT_X0 + STRAP_T
FLANGE_X1 = SLOT_X1 + BAR_W
FLANGE_Y = max(STRAP_W + 2 * 5.0, OUT_Y)


# ------------------------------------------------------------------ helpers
def rrect(w, h, r):
    """Rounded rectangle centred on the origin."""
    r = min(r, w / 2 - 0.01, h / 2 - 0.01)
    if r <= 0:
        return CrossSection.square((w, h), center=True)
    return CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, JoinType.Round, circular_segments=SEG)


def prism(w, h, r, z0, z1, x=0.0, y=0.0):
    return rrect(w, h, r).extrude(z1 - z0).translate((x, y, z0))


def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


def cyl(r, z0, z1, x=0.0, y=0.0, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, r, seg).translate((x, y, z0))


def union(parts):
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out


def notch(w, z0, z1, r=3.0):
    """U-shaped cut in the xz plane, centred on x = 0, open at z0 (extends far below)."""
    cs = rrect(w, (z1 - z0) + 20, r).translate((0, (z1 - z0 + 20) / 2 + z0 - 20))
    return cs  # 2D in (x, z); caller extrudes through the wall


def wall_cut(w, z0, z1, along, at, depth):
    """Cut through a wall. along='x': notch runs along x (wall normal is y)."""
    cs = notch(w, z0, z1)
    m = cs.extrude(depth).translate((0, 0, -depth / 2))   # 2D (x, z-as-y) extruded along z
    m = m.rotate((90, 0, 0))                               # now (x, z) plane, thickness along y
    if along == 'x':
        return m.translate((at[0], at[1], 0))
    return m.rotate((0, 0, 90)).translate((at[0], at[1], 0))


# ------------------------------------------------------------------ base
def make_base():
    body = prism(OUT_X, OUT_Y, R_OUT, 0, Z_WALL)
    cavity = prism(IN_X, IN_Y, 0.0, Z_FLOOR, Z_WALL + 1)   # square inside corners: a breadboard pushed into a corner still fits
    base = body - cavity
    # strap flanges at both x ends: plate with a slot, the band goes under the pod, up the slot, over the bar
    for s in (-1, 1):
        plate = box(OUT_X / 2 - 1.0, FLANGE_X1, -FLANGE_Y / 2, FLANGE_Y / 2, 0, FLANGE_T)
        plate = plate ^ prism(2 * FLANGE_X1, FLANGE_Y, 4.0, -1, FLANGE_T + 1)   # round the outer corners
        slot = prism(STRAP_T, STRAP_W, 1.0, -1, FLANGE_T + 1, x=(SLOT_X0 + SLOT_X1) / 2)
        part = plate - slot
        if s < 0:
            part = part.mirror((1, 0, 0))
        base = base + part
    return base


# ------------------------------------------------------------------ lid (modelled in place, exported flipped)
def make_lid():
    shell = prism(LID_OUT_X, LID_OUT_Y, R_OUT + FIT + LID_WALL, LID_Z0, Z_LID)
    inside = prism(LID_IN_X, LID_IN_Y, R_OUT + FIT, LID_Z0 - 1, Z_CEIL)
    lid = shell - inside
    # crush ribs on the inside of the skirt, where it overlaps the base wall
    ribs = []
    rz1 = Z_WALL + 2.0
    for y in (-(LID_IN_Y / 2 - 9), 0.0, LID_IN_Y / 2 - 9):
        for s in (-1, 1):
            x = s * (LID_IN_X / 2 - RIB / 2)
            ribs.append(box(x - RIB / 2, x + RIB / 2, y - 0.6, y + 0.6, LID_Z0, rz1))
    for x in (-(LID_IN_X / 2 - 8), LID_IN_X / 2 - 8):
        for s in (-1, 1):
            y = s * (LID_IN_Y / 2 - RIB / 2)
            ribs.append(box(x - 0.6, x + 0.6, y - RIB / 2, y + RIB / 2, LID_Z0, rz1))
    lid = lid + union(ribs)
    # cable notches: 2 on each long side (one per breadboard), 1 on each end
    cuts = []
    for s in (-1, 1):
        for yc in (-BB_Y / 2, BB_Y / 2):
            cuts.append(wall_cut(NOTCH_W_SIDE, LID_Z0, Z_NOTCH, 'y', (s * LID_OUT_X / 2, yc), 4 * LID_WALL + 4))
        cuts.append(wall_cut(NOTCH_W_END, LID_Z0, Z_NOTCH, 'x', (0, s * LID_OUT_Y / 2), 4 * LID_WALL + 4))
    lid = lid - union(cuts)
    return lid


# ------------------------------------------------------------------ piezo holder
PZ_D, PZ_POCKET, LEDGE_IN, PZ_OD = 27.0, 27.8, 24.6, 33.0
PZ_BACK, PZ_CAV, PZ_RIM = 2.0, 3.6, 0.25
PZ_H = PZ_BACK + PZ_CAV + PZ_RIM
CHAN_W = 6.0


def make_piezo_holder():
    # outer body with a chamfered front edge, so the disc is what presses on the skin
    body = Manifold.batch_hull([cyl(PZ_OD / 2, 0, PZ_H - 1.2), cyl(PZ_OD / 2 - 1.2, 0, PZ_H)])
    pocket = cyl(PZ_POCKET / 2, PZ_BACK + PZ_CAV, PZ_H + 1)
    cavity = cyl(LEDGE_IN / 2, PZ_BACK, PZ_H + 1)
    chan = box(0, PZ_OD, -CHAN_W / 2, CHAN_W / 2, PZ_BACK, PZ_H + 1)        # wire exit, open to the front
    return body - pocket - cavity - chan


# ------------------------------------------------------------------ contents, for the fit check and the renders
def contents(usb_side=1, nano_off=1, bb_extra=0.0, push=(0.0, 0.0)):
    """Breadboards (+ tolerance), Nano, USB plug and the headroom volume, as one solid."""
    bx, by = BB_X + bb_extra, BB_Y + bb_extra
    px, py = push
    parts = []
    for yc in (-by / 2, by / 2):
        parts.append(box(-bx / 2 + px, bx / 2 + px, yc - by / 2 + py, yc + by / 2 + py, Z_FLOOR, Z_BB))
    ny = -by / 2 + nano_off * NANO_Y_OFF + py
    z0 = Z_BB + HDR
    parts.append(box(-NANO_X / 2 + px, NANO_X / 2 + px, ny - NANO_Y / 2, ny + NANO_Y / 2, z0, z0 + PCB + 3.0))
    # USB plug: from the connector face outwards, far past the pod
    xf = usb_side * (NANO_X / 2 + 1.0 + px * usb_side)
    zc = Z_BB + USB_ZC
    plug = box(0, 40, ny - PLUG_W / 2, ny + PLUG_W / 2, zc - PLUG_H / 2, zc + PLUG_H / 2)
    plug = plug.translate((xf, 0, 0)) if usb_side > 0 else plug.mirror((1, 0, 0)).translate((xf, 0, 0))
    parts.append(plug)
    # wires and upright parts: everything above the breadboards, up to HEADROOM
    parts.append(box(-bx / 2 + px, bx / 2 + px, -by + py, by + py, Z_BB, Z_BB + HEADROOM - 0.01))
    return union(parts)


def overlap(a, b):
    return (a ^ b).volume()


def check(base, lid):
    errs = []

    def need(ok, msg):
        print(('  ok   ' if ok else '  FAIL ') + msg)
        if not ok:
            errs.append(msg)

    print('fit checks')
    lid_closed = lid
    # 1. contents (nominal and oversize, pushed into every corner, USB either end) never touch base or lid
    worst = 0.0
    for extra in (0.0, BB_TOL):
        for usb in (-1, 1):
            for off in (-1, 1):
                free = (IN_X - (BB_X + extra)) / 2, (IN_Y - 2 * (BB_Y + extra)) / 2
                for px in (-free[0], 0, free[0]):
                    for py in (-free[1], 0, free[1]):
                        c = contents(usb, off, extra, (px, py))
                        worst = max(worst, overlap(c, base), overlap(c, lid_closed))
    need(worst < 1e-6, f'breadboards (up to +{BB_TOL} mm), Nano, USB plug and {HEADROOM:.0f} mm of wires fit in every position (overlap {worst:.4f} mm3)')
    # 2. lid slides over the base wall: the shell clears it by FIT, the ribs squeeze it
    shell_only = prism(LID_OUT_X, LID_OUT_Y, R_OUT + FIT + LID_WALL, LID_Z0, Z_LID) - prism(LID_IN_X, LID_IN_Y, R_OUT + FIT, LID_Z0 - 1, Z_CEIL)
    gap = shell_only.min_gap(base, 5.0)
    need(abs(gap - min(FIT, Z_WALL)) < 0.05 or gap >= FIT - 0.02, f'lid skirt clears the base wall by {gap:.2f} mm (ribs squeeze {RIB - FIT:.2f} mm)')
    ribs_in = overlap(lid, base)
    need(0 < ribs_in < 30, f'crush ribs touch the base wall (overlap {ribs_in:.2f} mm3, expected small)')
    # 3. lid sits above the strap flanges, slots are outside the lid
    need(LID_Z0 - FLANGE_T >= 0.5, f'lid skirt is {LID_Z0 - FLANGE_T:.1f} mm above the strap flanges')
    need(SLOT_X0 - LID_OUT_X / 2 >= 0.5, f'strap slot starts {SLOT_X0 - LID_OUT_X / 2:.1f} mm outside the lid')
    # 4. base wall is lower than the breadboard, notches high enough for the USB plug
    need(Z_WALL < Z_BB, f'base wall top {Z_WALL:.1f} mm is below the breadboard top {Z_BB:.1f} mm, so wires lie over it')
    need(Z_BB + USB_ZC + PLUG_H / 2 + 1 <= Z_NOTCH, f'USB plug top {Z_BB + USB_ZC + PLUG_H / 2:.1f} mm is under the notch top {Z_NOTCH:.1f} mm')
    # 5. printable: thin parts
    need(LID_WALL >= 1.6 and WALL >= 1.6 and FLANGE_T >= 2.4, 'walls >= 1.6 mm, flanges >= 2.4 mm')
    if errs:
        sys.exit('fit check failed, nothing written')


def export(m, path, flip=False):
    mesh = m.to_mesh()
    t = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)
    if flip:   # print the lid top-down
        t.apply_transform(trimesh.transformations.rotation_matrix(math.pi, (1, 0, 0)))
        t.apply_translation((0, 0, -t.bounds[0][2]))
    assert t.is_watertight, path
    t.export(path)
    b = t.bounds
    print(f'  {os.path.basename(path):20s} {b[1][0]-b[0][0]:6.1f} x {b[1][1]-b[0][1]:5.1f} x {b[1][2]-b[0][2]:5.1f} mm, {t.volume/1000:5.1f} cm3')


if __name__ == '__main__':
    base, lid, holder = make_base(), make_lid(), make_piezo_holder()
    check(base, lid)
    os.makedirs(OUT, exist_ok=True)
    print('written')
    export(base, os.path.join(OUT, 'pod_base.stl'))
    export(lid, os.path.join(OUT, 'pod_lid.stl'), flip=True)
    export(holder, os.path.join(OUT, 'piezo_holder.stl'))
    # fit test: only the bottom of the lid skirt (with the ribs) held together by a thin frame.
    # ~15 min to print; press it on the base before printing the whole lid.
    z_top = Z_WALL + 3.0
    ring = lid ^ box(-100, 100, -100, 100, LID_Z0 - 1, z_top)
    frame = prism(LID_OUT_X, LID_OUT_Y, R_OUT + FIT + LID_WALL, z_top, z_top + 1.6) - \
        prism(LID_IN_X - 8, LID_IN_Y - 8, R_OUT, z_top - 1, z_top + 3)
    export(ring + frame, os.path.join(OUT, 'pod_lid_fit_test.stl'), flip=True)
    # in-place copies for the renders (lid in its closed position)
    os.makedirs(os.path.join(OUT, 'src', 'inplace'), exist_ok=True)
    export(lid, os.path.join(OUT, 'src', 'inplace', 'lid_closed.stl'))
    import json
    dims = {k: v for k, v in globals().items() if k.isupper() and isinstance(v, (int, float)) and not isinstance(v, bool)}
    with open(os.path.join(OUT, 'src', 'inplace', 'dims.json'), 'w') as f:
        json.dump(dims, f, indent=1)
    print(f'  pod outside: {2 * FLANGE_X1:.1f} x {LID_OUT_Y:.1f} x {Z_LID:.1f} mm (with strap flanges), '
          f'{LID_OUT_X:.1f} x {LID_OUT_Y:.1f} without')
    print(f'  inside: {IN_X:.1f} x {IN_Y:.1f} mm floor, {Z_CEIL - Z_BB:.1f} mm free above the breadboards')
