# PERPLEX band: renders of the printed parts with everything inside (1 BU = 1 mm).
# Needs the STLs from pod_parts.py. Writes raw renders + label anchors (pixel coords) to <print3d>/render/.
# Run: blender --background --factory-startup --python render_pod.py -- <print3d_dir>
import bpy, bmesh, math, sys, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

D = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
OUT = os.path.join(D, 'render', 'raw')
os.makedirs(OUT, exist_ok=True)
globals().update(json.load(open(os.path.join(D, 'src', 'inplace', 'dims.json'))))
ONLY = sys.argv[sys.argv.index('--') + 2:] or None

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ------------------------------------------------------------------ materials
def mat(name, rgb, rough=0.5, metal=0.0, alpha=1.0, emit=0.0, coat=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
    if emit:
        b.inputs['Emission Color'].default_value = (*rgb, 1)
        b.inputs['Emission Strength'].default_value = emit
    return m


BASE_M = mat('pla_base', (0.06, 0.065, 0.075), 0.55)
LID_M = mat('pla_lid', (0.55, 0.58, 0.62), 0.5)
HOLDER_M = mat('pla_holder', (0.10, 0.36, 0.55), 0.5)
BBW = mat('breadboard', (0.92, 0.92, 0.89), 0.6)
HOLE = mat('hole', (0.02, 0.02, 0.02), 0.8)
PCB_TEAL = mat('pcb_teal', (0.0, 0.33, 0.40), 0.45, coat=0.4)
SILVER = mat('silver', (0.78, 0.79, 0.82), 0.22, 0.85)
HEADER = mat('header', (0.02, 0.02, 0.02), 0.6)
CHIP = mat('chip', (0.03, 0.03, 0.03), 0.55)
PIN = mat('pin', (0.85, 0.80, 0.55), 0.25, 0.9)
RES = mat('resistor', (0.80, 0.68, 0.50), 0.5)
CAPM = mat('ceramic_cap', (0.85, 0.62, 0.12), 0.45)
LED = mat('led', (0.1, 1.0, 0.3), 0.3, emit=6.0)
BRASS = mat('brass', (0.83, 0.64, 0.33), 0.28, 0.75)
CERAMIC = mat('ceramic', (0.92, 0.91, 0.86), 0.55)
SOLDER = mat('solder', (0.75, 0.76, 0.78), 0.2, 0.9)
SKIN = mat('skin', (0.78, 0.58, 0.47), 0.55, sss=0.1)
BAND = mat('band', (0.10, 0.11, 0.14), 0.85)
USBM = mat('usb_plug', (0.05, 0.05, 0.05), 0.5)
W = {k: mat('w_' + k, c, 0.45) for k, c in {
    'red': (0.85, 0.05, 0.04), 'black': (0.015, 0.015, 0.015), 'yellow': (0.95, 0.75, 0.05),
    'white': (0.9, 0.9, 0.9), 'blue': (0.05, 0.25, 0.85), 'green': (0.05, 0.6, 0.2),
    'orange': (0.95, 0.4, 0.05), 'purple': (0.45, 0.12, 0.65)}.items()}
BANDC = [mat('band_' + str(i), c, 0.4) for i, c in enumerate([(0.5, 0.25, 0.05), (0.02, 0.02, 0.02), (0.9, 0.4, 0.05), (0.85, 0.7, 0.1)])]


# ------------------------------------------------------------------ helpers
def link(o, coll=None):
    (coll or sc.collection).objects.link(o)
    return o


def setmat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def box(dims, loc, m, bevel=0.3, rot=(0, 0, 0), name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL')
        bv.width = bevel
        bv.segments = 3
        bv.limit_method = 'ANGLE'
    return setmat(o, m)


def cyl(r, h, loc, m, rot=(0, 0, 0), verts=48, name='cyl'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    return setmat(o, m)


def sphere(r, loc, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return setmat(o, m)


def curve(points, radius, m, name='wire', order=4):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('NURBS')
    sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points):
        p.co = (c[0], c[1], c[2], 1)
    sp.order_u = min(order, len(points))
    sp.use_endpoint_u = True
    sp.resolution_u = 16
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(m)
    return o


def import_stl(path, m, name):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = name
    setmat(o, m)
    return o


def cut(obj, x0, x1, y0, y1, z0, z1):
    """Boolean away a box from obj (for cutaways)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    c = bpy.context.object
    c.scale = (x1 - x0, y1 - y0, z1 - z0)
    c.hide_render = True
    c.hide_viewport = True
    md = obj.modifiers.new('cut', 'BOOLEAN')
    md.operation = 'DIFFERENCE'
    md.object = c
    md.solver = 'EXACT'
    return c


def group(objs, name):
    e = link(bpy.data.objects.new(name, None))
    for o in objs:
        if o.parent is None:
            o.parent = e
    return e


def collect(fn, *a, **k):
    before = set(bpy.data.objects)
    fn(*a, **k)
    return [o for o in bpy.data.objects if o not in before]


# ------------------------------------------------------------------ breadboard geometry
ROWY = {'a': 13.97, 'b': 11.43, 'c': 8.89, 'd': 6.35, 'e': 3.81, 'f': -3.81, 'g': -6.35, 'h': -8.89, 'i': -11.43, 'j': -13.97}
YC2, YC1 = BB_Y / 2, -BB_Y / 2           # breadboard 2 (LM358s) at +y, breadboard 1 (Arduino) at -y


def hole(h, yc):
    """'g5' -> (x, y, z) of that hole's top on the breadboard centred at yc."""
    r, c = h[0], int(h[1:])
    return Vector(((c - 9) * 2.54, yc + ROWY[r], Z_BB))


def breadboard(yc):
    box((BB_X, BB_Y, BB_Z), (0, yc, Z_FLOOR + BB_Z / 2), BBW, 0.5, name='breadboard')
    me = bpy.data.meshes.new('holes')
    bm = bmesh.new()
    s = 0.45
    for c in range(1, 18):
        for r in ROWY:
            p = hole(f'{r}{c}', yc)
            v = [bm.verts.new((p.x + dx, p.y + dy, Z_BB + 0.02)) for dx, dy in ((-s, -s), (s, -s), (s, s), (-s, s))]
            bm.faces.new(v)
    bm.to_mesh(me)
    bm.free()
    setmat(link(bpy.data.objects.new('holes', me)), HOLE)
    box((BB_X - 3, 1.4, 0.1), (0, yc, Z_BB + 0.02), HOLE, 0, name='groove')


def nano(yc):
    ny = yc + (ROWY['d'] + ROWY['h']) / 2
    z0 = Z_BB + HDR
    box((NANO_X, NANO_Y, PCB), (0, ny, z0 + PCB / 2), PCB_TEAL, 0.3, name='nano_pcb')
    for r in 'dh':
        y = yc + ROWY[r]
        box((38.1, 2.5, HDR), (0, y, Z_BB + HDR / 2), HEADER, 0.2, name='header')
        for c in range(2, 17):
            cyl(0.55, 0.5, ((c - 9) * 2.54, y, z0 + PCB + 0.2), SOLDER, verts=12)
    box((5.5, 7.5, 2.6), (NANO_X / 2 - 5.5 / 2 + 1.0, ny, z0 + PCB + 1.3), SILVER, 0.4, name='micro_usb')
    box((15, 10, 2.0), (-13, ny, z0 + PCB + 1.0), SILVER, 0.3, name='nina_module')
    box((3, 3, 0.9), (4, ny + 3, z0 + PCB + 0.45), CHIP, 0.1)
    box((2.5, 2.5, 0.9), (4, ny - 4, z0 + PCB + 0.45), CHIP, 0.1)
    box((1.6, 0.9, 0.5), (15, ny - 6, z0 + PCB + 0.25), LED, 0.1)


def lm358(xc, yc):
    box((9.8, 6.4, 3.3), (xc, yc, Z_BB + 0.7 + 1.65), CHIP, 0.3, name='lm358')
    cyl(0.7, 0.2, (xc - 3.6, yc + 1.6, Z_BB + 0.7 + 3.3), mat('dot', (0.25, 0.25, 0.25), 0.5), verts=16)
    for side in (-1, 1):
        for i in range(4):
            box((0.5, 0.6, 1.2), (xc - 3.81 + i * 2.54, yc + side * 3.6, Z_BB + 0.6), PIN, 0)


def res_body(p, axis, m=RES):
    o = cyl(1.15, 6.0, p, m, rot=axis, verts=24, name='res')
    for k, col in enumerate(('brown', 'black', 'yellow')):
        mm = {'brown': BANDC[0], 'black': BANDC[1], 'yellow': BANDC[3]}[col]
        d = Vector((0, 0, 1))
        d.rotate(o.rotation_euler)
        cyl(1.22, 0.6, Vector(p) + d * (-1.8 + k * 1.1), mm, rot=axis, verts=24)


def part_upright(a, b, kind):
    top = Z_BB + 8.0
    if kind == 'C' or kind == 'CE':
        mid = (a + b) / 2
        d = cyl(2.1, 1.5, (mid.x, mid.y, Z_BB + 5.5), CAPM, rot=(math.radians(90), 0, 0), verts=32, name='cap')
        for p in (a, b):
            curve([(p.x, p.y, Z_BB - 0.5), (p.x, p.y, Z_BB + 2.5), (mid.x + (p.x - mid.x) * 0.4, mid.y, Z_BB + 4.5)], 0.25, PIN, order=3)
        return
    res_body((a.x, a.y, Z_BB + 1.2 + 3.0), (0, 0, 0))
    curve([(a.x, a.y, top - 1.8), (a.x, a.y, top + 0.6), (b.x, b.y, top + 0.6), (b.x, b.y, Z_BB + 4), (b.x, b.y, Z_BB - 0.5)], 0.25, PIN)


def part_lay(a, b):
    mid = (a + b) / 2
    d = b - a
    ang = math.atan2(d.y, d.x)
    res_body((mid.x, mid.y, Z_BB + 1.4), (0, math.radians(90), ang))
    for p in (a, b):
        curve([(p.x, p.y, Z_BB - 0.5), (p.x, p.y, Z_BB + 1.2), (mid.x + (p.x - mid.x) * 0.6, mid.y + (p.y - mid.y) * 0.6, Z_BB + 1.4)], 0.25, PIN, order=3)


def part_flex(a, b, kind):
    mid = (a + b) / 2
    h = Z_BB + 6.5
    curve([(a.x, a.y, Z_BB - 0.5), (a.x, a.y, Z_BB + 3), (mid.x, mid.y, h + 1), (b.x, b.y, Z_BB + 3), (b.x, b.y, Z_BB - 0.5)], 0.25, PIN)
    if kind == 'RG':
        d = b - a
        res_body((mid.x, mid.y, h), (0, math.radians(90), math.atan2(d.y, d.x)))
    else:
        cyl(2.1, 1.5, (mid.x, mid.y, h + 1.5), CAPM, rot=(math.radians(90), 0, math.atan2((b - a).y, (b - a).x)), verts=32)


def jumper(a, b, m, h=2.5):
    pts = [(a.x, a.y, Z_BB - 0.5), (a.x, a.y, Z_BB + h), ((a.x + b.x) / 2, (a.y + b.y) / 2, Z_BB + h + 1.0), (b.x, b.y, Z_BB + h), (b.x, b.y, Z_BB - 0.5)]
    curve(pts, 0.45, m)


def dupont(p):
    box((2.5, 2.5, 14), (p.x, p.y, Z_BB + 7), HEADER, 0.3, name='dupont')
    return Vector((p.x, p.y, Z_BB + 14))


def exit_wire(p, m, exit_pt, out_pt, end_pt, plug=False, low=3.0):
    """Wire from a hole, out through a notch, away from the pod."""
    s = dupont(p) if plug else Vector((p.x, p.y, Z_BB + low))
    up = s + Vector((0, 0, 3.5 if plug else 0))
    pts = [(p.x, p.y, Z_BB - 0.5) if not plug else tuple(s), tuple(up), tuple(exit_pt), tuple(out_pt), tuple(end_pt)]
    curve(pts, 0.55, m)


# parts on breadboard 2 (same list as docs/wiring/src/breadboard_layout.py)
P = [
    ('R', 'g3', 'g4', 'v'), ('C', 'h3', 'h4', 'v'), ('RG', 'i4', 'i6', 'flex'), ('R', 'j5', 'j8', 'lay'),
    ('R', 'd4', 'd5', 'v'), ('C', 'c4', 'c5', 'v'), ('RG', 'b5', 'b7', 'flex'), ('R', 'a6', 'a8', 'lay'),
    ('R', 'g12', 'g13', 'v'), ('C', 'h12', 'h13', 'v'), ('RG', 'j13', 'h15', 'flex'), ('R', 'i14', 'i11', 'lay'),
    ('R', 'h8', 'h9', 'v'), ('R', 'i8', 'i7', 'v'), ('CE', 'g8', 'g7', 'v'),
    ('C', 'd3', 'g6', 'flex'), ('C', 'd12', 'g15', 'flex'),
]
J = [('h6', 'h7'), ('f7', 'e7'), ('f8', 'e8'), ('c8', 'g11'), ('b3', 'b12'), ('j15', 'f16'),
     ('d7', 'h16'), ('c13', 'c14'), ('d15', 'd16'), ('e16', 'g16')]
JCOL = ['green', 'blue', 'orange', 'orange', 'red', 'black', 'black', 'blue', 'black', 'black']


def contents(usb=False, outside=True):
    """Everything that sits in the pod, in its closed position. Returns label anchors."""
    A = {}
    breadboard(YC1)
    breadboard(YC2)
    nano(YC1)
    lm358(-11.43, YC2)
    lm358(11.43, YC2)
    for kind, ha, hb, mount in P:
        a, b = hole(ha, YC2), hole(hb, YC2)
        if mount == 'v':
            part_upright(a, b, kind)
        elif mount == 'lay':
            part_lay(a, b)
        else:
            part_flex(a, b, kind)
    for (ha, hb), c in zip(J, JCOL):
        jumper(hole(ha, YC2), hole(hb, YC2), W[c])
    # hub -> LM358 board: VIN, GND, 3V3 and the 3 outputs (via 1k) back to A0..A2
    for (fa, tb, c) in (('a2', 'a3', 'red'), ('a3', 'j16', 'black'), ('a15', 'j9', 'orange'),
                        ('a13', 'i3', 'yellow'), ('a12', 'b4', 'green'), ('a11', 'j12', 'blue')):
        a, b = hole(fa, YC1), hole(tb, YC2)
        h = 4.5 if b.y - a.y > 12 else 2.0
        jumper(a, b, W[c], h=h if tb[0] in 'ij' else 7.5)
    A['bb1'] = hole('j9', YC1) + Vector((0, 2, 0))
    A['bb2'] = hole('a9', YC2) + Vector((0, -1, 0))
    A['nano'] = Vector((-13, YC1 - 1.27, Z_BB + HDR + PCB + 2))
    A['lm358'] = Vector((11.43, YC2, Z_BB + 4))
    A['upright'] = hole('g3', YC2) + Vector((0, 0, 8.6))
    if not outside:
        return A
    xo = LID_OUT_X / 2
    yo = LID_OUT_Y / 2
    zx = Z_BB + 6
    # piezo wires: P1 out the +y end, P2 out the -x side, P3 out the +x side (pairs red + black)
    for (r, k), ex, out, end in (
            (('g5', 'i16'), Vector((-3, yo, zx)), Vector((-4, yo + 14, zx - 2)), Vector((-10, yo + 45, -8))),
            (('d6', 'c7'), Vector((-xo, YC2 + 2, zx)), Vector((-xo - 14, YC2 + 4, zx - 3)), Vector((-xo - 45, YC2 + 10, -10))),
            (('g14', 'i15'), Vector((xo, YC2 - 2, zx)), Vector((xo + 14, YC2 - 2, zx - 3)), Vector((xo + 45, YC2 + 6, -10)))):
        for i, (h, m) in enumerate(((r, W['red']), (k, W['black']))):
            dd = Vector((1.4 * i, 1.4 * i, 0)) if ex.y != yo else Vector((1.4 * i, 0, 0))
            exit_wire(hole(h, YC2), m, ex + dd, out + dd, end + dd * 2)
    A['piezo'] = Vector((-4, yo + 14, zx - 2))
    # Grove cable to the watch: VIN, GND (row c) and TX1, RX0 (row i), dupont plugs, out the -x side
    for i, (h, c) in enumerate((('c2', 'red'), ('c3', 'black'), ('i2', 'white'), ('i3', 'yellow'))):
        p = hole(h, YC1)
        ex = Vector((-xo, YC1 - 4 + i * 2.0, Z_BB + 11))
        exit_wire(p, W[c], ex, ex + Vector((-16, 0, -2)), Vector((-xo - 70, YC1 - 30 + i * 1.6, -6)), plug=True)
    A['grove'] = Vector((-xo - 16, YC1 - 1, Z_BB + 9))
    # pulse sensor: A7 (col 6), 3V3 (col 15), GND (col 3), row b, dupont plugs, out the -y end
    for i, (h, c) in enumerate((('b6', 'purple'), ('b15', 'red'), ('b3', 'black'))):
        p = hole(h, YC1)
        ex = Vector((-2 + i * 2.2, -yo, Z_BB + 12))
        exit_wire(p, W[c], ex, ex + Vector((0, -16, -3)), Vector((-6 + i * 2, -yo - 50, -10)), plug=True)
    A['pulse'] = Vector((0, -yo - 14, Z_BB + 9))
    if usb:
        ny = YC1 - 1.27
        zc = Z_BB + USB_ZC
        x0 = NANO_X / 2 + 1.0
        box((6.5, 7.0, 2.4), (x0 + 3.0, ny, zc), SILVER, 0.3, name='usb_metal')
        box((16, 10.5, 7.5), (x0 + 6.5 + 8, ny, zc), USBM, 1.5, name='usb_plug')
        curve([(x0 + 22, ny, zc), (x0 + 40, ny, zc), (x0 + 60, ny - 5, zc - 10), (x0 + 75, ny - 20, -15)], 1.6, USBM)
        A['usb'] = Vector((x0 + 12, ny, zc + 4))
    return A


# ------------------------------------------------------------------ band and arm
ARM_A, ARM_B, ARM_ZC = 52.0, 36.0, -38.0


def arm():
    bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=2, vertices=128, location=(0, 0, ARM_ZC), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    o.scale = (ARM_A, ARM_B, 110)
    bpy.ops.object.shade_smooth()
    return setmat(o, SKIN)


def catmull(pts, n=10):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector(P[j]) for j in (i - 1, i, i + 1, i + 2))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(pts[-1]))
    return out


def band(width=60.0, t=1.8):
    xs = (SLOT_X0 + SLOT_X1) / 2
    bar = SLOT_X1 + BAR_W / 2
    right = [(0, -t / 2), (xs - 3.5, -t / 2), (xs, 0.6), (xs, FLANGE_T + 0.2), (xs + 2.5, FLANGE_T + t / 2 + 0.2),
             (bar, FLANGE_T + t / 2), (SLOT_X1 + BAR_W + 1.5, FLANGE_T - 0.5)]
    # then down onto the arm surface
    for ang in (12, 0, -15, -35, -60):
        a = math.radians(ang)
        right.append(((ARM_A + t / 2 + 0.5) * math.cos(a), ARM_ZC + (ARM_B + t / 2 + 0.5) * math.sin(a)))
    left = [(-x, z) for x, z in reversed(right[1:])]
    pts2 = catmull([(x, 0.0, z) for x, z in left + right], 8)
    me = bpy.data.meshes.new('band')
    bm = bmesh.new()
    rows = []
    for p in pts2:
        rows.append([bm.verts.new((p.x, y, p.z)) for y in (-width / 2, width / 2)])
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new('band', me))
    s = o.modifiers.new('solid', 'SOLIDIFY')
    s.thickness = t
    s.offset = 0
    for p in me.polygons:
        p.use_smooth = True
    return setmat(o, BAND)


# ------------------------------------------------------------------ world, lights, render
def world_setup():
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    lp = nt.nodes.new('ShaderNodeLightPath')
    bg_cam = nt.nodes.new('ShaderNodeBackground')
    bg_cam.inputs['Color'].default_value = (0.012, 0.013, 0.016, 1)
    bg_env = nt.nodes.new('ShaderNodeBackground')
    bg_env.inputs['Color'].default_value = (0.6, 0.63, 0.7, 1)
    bg_env.inputs['Strength'].default_value = 0.7
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(bg_env.outputs['Background'], mix.inputs[1])
    nt.links.new(bg_cam.outputs['Background'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])


def sun(rot_deg, energy, color=(1, 1, 1), shadow=False):
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy = energy
    d.color = color
    d.use_shadow = shadow
    d.angle = math.radians(8)
    o = link(bpy.data.objects.new('sun', d))
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    return o


world_setup()
sun((35, 0, 30), 3.0, shadow=True)
sun((60, 0, 210), 1.0, (0.75, 0.82, 1.0))
sun((-70, 0, 160), 2.0, (1.0, 0.9, 0.8))
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = 2400
sc.render.resolution_y = 1500
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
try:
    sc.eevee.taa_render_samples = 64
except Exception:
    pass
cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
sc.camera = cam
cam.data.clip_end = 5000
ANCHORS = {}


def look(pos, tgt, lens=50):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'
    cam.data.lens = lens


def shoot(name, anchors):
    bpy.context.view_layer.update()
    px = {}
    for k, p in anchors.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        px[k] = [v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y]
    ANCHORS[name] = px
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', name)


def clear_scene():
    keep = {cam}
    for o in list(bpy.data.objects):
        if o not in keep and o.type != 'LIGHT':
            bpy.data.objects.remove(o, do_unlink=True)


def want(n):
    return ONLY is None or n in ONLY


BASE_STL = os.path.join(D, 'pod_base.stl')
LID_STL = os.path.join(D, 'src', 'inplace', 'lid_closed.stl')
HOLD_STL = os.path.join(D, 'piezo_holder.stl')

# 1. exploded: lid lifted, everything inside visible
if want('pod_exploded'):
    base = import_stl(BASE_STL, BASE_M, 'base')
    lid = import_stl(LID_STL, LID_M, 'lid')
    LIFT = 72
    lid.location.z = LIFT
    A = contents(usb=True)
    A['lid'] = Vector((-LID_OUT_X / 2, 0, Z_LID + LIFT - 6))
    A['notch'] = Vector((LID_OUT_X / 2, YC2, LID_Z0 + LIFT + 10))
    A['slot'] = Vector((-(SLOT_X0 + SLOT_X1) / 2, -STRAP_W / 2 + 6, FLANGE_T))
    A['base'] = Vector((-OUT_X / 2, YC1 + 10, Z_WALL - 2))
    look((215, -270, 280), (0, 6, 54), 50)
    shoot('pod_exploded', A)
    clear_scene()

# 2. cutaway: lid closed, front half cut off, to show the free height inside
if want('pod_cutaway'):
    base = import_stl(BASE_STL, BASE_M, 'base')
    lid = import_stl(LID_STL, LID_M, 'lid')
    cut(lid, -100, 100, -100, -2.0, -10, 100)
    A = contents(usb=True)
    A['ceil'] = Vector((-LID_IN_X / 2 + 4, -2.0, Z_CEIL))
    A['bbtop'] = Vector((-LID_IN_X / 2 + 4, -2.0, Z_BB))
    A['wall'] = Vector((-OUT_X / 2 + 1, YC1 - 10, Z_WALL))
    A['skirt'] = Vector((LID_OUT_X / 2, 6.5, LID_Z0 + 14))
    look((120, -230, 120), (0, 0, 16), 58)
    shoot('pod_cutaway', A)
    clear_scene()

# 3. on the arm: closed, band through the slots, wires out of the notches
if want('pod_on_arm'):
    base = import_stl(BASE_STL, BASE_M, 'base')
    lid = import_stl(LID_STL, LID_M, 'lid')
    A = contents(usb=False)
    arm()
    band()
    A['band'] = Vector((SLOT_X1 + BAR_W / 2, -20, FLANGE_T + 1.8))
    A['grove'] = Vector((-72, -31, 7))
    A['piezo'] = Vector((LID_OUT_X / 2 + 12, YC2 - 2, Z_BB + 3))
    look((190, -230, 150), (0, 0, 0), 50)
    shoot('pod_on_arm', A)
    clear_scene()

# 4. piezo holder: empty, with the disc, and cut in half
if want('piezo_holder'):
    A = {}
    zl = PZ_BACK + PZ_CAV                    # ledge height: the brass rests here

    def disc(x, wires=True):
        cyl(PZ_D / 2, 0.22, (x, 0, zl + 0.11), BRASS, verts=96, name='brass')
        cyl(10.0, 0.25, (x, 0, zl - 0.125), CERAMIC, verts=96, name='ceramic')
        cyl(8.8, 0.05, (x, 0, zl - 0.27), SILVER, verts=96, name='electrode')
        sphere(0.75, (x + 8.3, 0.0, zl - 0.95), SOLDER)
        sphere(0.7, (x + 10.9, 1.4, zl - 0.85), SOLDER)
        if wires:
            curve([(x + 8.3, 0, zl - 1.2), (x + 13, -0.8, zl - 1.8), (x + 20, -0.8, zl - 1.8), (x + 34, -4, 0.5)], 0.55, W['red'])
            curve([(x + 10.9, 1.4, zl - 1.1), (x + 14, 1.2, zl - 1.8), (x + 20, 1.2, zl - 1.8), (x + 34, 0.5, 0.5)], 0.55, W['black'])

    h1 = import_stl(HOLD_STL, HOLDER_M, 'holder_empty')
    h1.location.x = -40
    h1.rotation_euler.z = math.radians(-35)
    objs = collect(import_stl, HOLD_STL, HOLDER_M, 'holder_disc') + collect(disc, 0)
    g = group(objs, 'with_disc')
    g.rotation_euler.z = math.radians(-90)
    h3 = import_stl(HOLD_STL, HOLDER_M, 'holder_cut')
    h3.location.x = 40
    before = set(bpy.data.objects)
    disc(40, wires=False)
    for o in set(bpy.data.objects) - before:
        if o.type == 'MESH':
            cut(o, 0, 100, -50, 0, -10, 20)
    cut(h3, 0, 100, -50, 0, -10, 20)
    A['ledge'] = Vector((-40 - 13.0 * math.cos(math.radians(35)), 13.0 * math.sin(math.radians(35)), zl))
    A['cavity'] = Vector((-40 - 4, -4, PZ_BACK))
    A['chan'] = Vector((-40 + (PZ_OD / 2 - 1) * math.cos(math.radians(-35)), (PZ_OD / 2 - 1) * math.sin(math.radians(-35)), zl))
    A['brass'] = Vector((-5, 4, zl + 0.3))
    A['wires'] = Vector((-1.0, -24, 1.5))
    A['cut_cav'] = Vector((40 - 5, 0, PZ_BACK + 1.2))
    A['cut_cer'] = Vector((40 + 5, 0, zl - 0.15))
    A['back'] = Vector((40 + 12, 0, 0.3))
    look((0, -118, 88), (0, -4, -2), 45)
    shoot('piezo_holder', A)
    clear_scene()

AJ = os.path.join(OUT, 'anchors.json')
old = json.load(open(AJ)) if os.path.exists(AJ) else {'views': {}}
old['views'].update(ANCHORS)
old['size'] = [sc.render.resolution_x, sc.render.resolution_y]
with open(AJ, 'w') as f:
    json.dump(old, f, indent=1)
print('done')
