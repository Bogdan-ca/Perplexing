# PERPLEX band, Blender render v2: black background, no shadows, real sizes (1 BU = 1 mm).
# Renders: parts (exploded, labelled), arm (watch + forearm band worn), arm x-ray (see-through).
# Run: blender --background --factory-startup --python band_3d_v2.py -- <out_dir>
import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FONT = None
for f in (r'C:\Windows\Fonts\segoeui.ttf', r'C:\Windows\Fonts\arial.ttf'):
    if os.path.exists(f):
        FONT = bpy.data.fonts.load(f)
        break

# ------------------------------------------------------------------ materials
MATS = {}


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
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    MATS[name] = m
    return m


def set_alpha(m, a):
    m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a


WHITE = mat('core_white', (0.86, 0.87, 0.88), 0.32, coat=0.3)
GLASS = mat('glass', (0.005, 0.005, 0.007), 0.05, coat=1.0)
LCD = mat('lcd', (0.02, 0.05, 0.09), 0.2, emit=0.6)
GREEN_TXT = mat('green_txt', (0.15, 1.0, 0.45), 0.3, emit=6.0)
RED_RING = mat('red_ring', (0.9, 0.15, 0.12), 0.4, emit=1.5)
GREY = mat('m5_grey', (0.42, 0.43, 0.46), 0.45)
BRASS = mat('brass', (0.83, 0.64, 0.33), 0.28, 0.75)
CERAMIC = mat('ceramic', (0.92, 0.91, 0.86), 0.55)
SILVER = mat('silver', (0.78, 0.79, 0.82), 0.22, 0.85)
PCB_BLUE = mat('pcb_blue', (0.03, 0.17, 0.52), 0.45, coat=0.4)
PCB_TEAL = mat('pcb_teal', (0.0, 0.33, 0.40), 0.45, coat=0.4)
PCB_BLACK = mat('pcb_black', (0.02, 0.02, 0.025), 0.45, coat=0.4)
CHIP = mat('chip', (0.015, 0.015, 0.015), 0.55)
PIN = mat('pin', (0.85, 0.80, 0.55), 0.25, 0.9)
HEADER = mat('header', (0.02, 0.02, 0.02), 0.6)
FSR_HEAD = mat('fsr_head', (0.10, 0.09, 0.07), 0.35, coat=0.5)
FSR_TRACE = mat('fsr_trace', (0.75, 0.75, 0.72), 0.3, 0.7)
FSR_TAIL = mat('fsr_tail', (0.35, 0.55, 0.45), 0.35, coat=0.5)
LED = mat('led', (0.1, 1.0, 0.3), 0.3, emit=8.0)
STRAP = mat('strap', (0.04, 0.04, 0.045), 0.75)
BATT = mat('batt', (0.72, 0.73, 0.75), 0.3, 0.7)
WIRE_R = mat('wire_red', (0.85, 0.05, 0.04), 0.45)
WIRE_K = mat('wire_black', (0.02, 0.02, 0.02), 0.45)
CABLE = mat('cable', (0.08, 0.08, 0.09), 0.6)
BB = mat('perfboard', (0.62, 0.42, 0.16), 0.5)
SKIN = mat('skin', (0.78, 0.58, 0.47), 0.55, sss=0.15)
BAND = mat('band_fabric', (0.06, 0.07, 0.09), 0.85)
POD = mat('pod_pla', (0.12, 0.13, 0.15), 0.6)
INK = mat('ink', (0.95, 0.95, 0.97), 0.5, emit=1.2)
ACCENT = mat('accent', (0.25, 0.85, 0.55), 0.5, emit=2.0)
LEAD = mat('leader', (0.6, 0.62, 0.66), 0.5, emit=0.8)

# ------------------------------------------------------------------ collections
COLL = {}


def coll(name):
    c = bpy.data.collections.new(name)
    sc.collection.children.link(c)
    COLL[name] = c
    return c


def use(cname):
    lc = bpy.context.view_layer.layer_collection.children[cname]
    bpy.context.view_layer.active_layer_collection = lc


def link(o):
    bpy.context.view_layer.active_layer_collection.collection.objects.link(o)
    return o

# ------------------------------------------------------------------ primitives


def setmat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def box(dims, loc, m, bevel=0.5, rot=(0, 0, 0), name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL')
        bv.width = bevel
        bv.segments = 4
        bv.limit_method = 'ANGLE'
    bpy.ops.object.shade_smooth()
    try:
        o.data.shade_smooth()
    except Exception:
        pass
    return setmat(o, m)


def cyl(r, h, loc, m, rot=(0, 0, 0), verts=72, name='cyl', bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL')
        bv.width = bevel
        bv.segments = 3
        bv.limit_method = 'ANGLE'
    return setmat(o, m)


def torus(R, r, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=48, minor_segments=12)
    o = bpy.context.object
    bpy.ops.object.shade_smooth()
    return setmat(o, m)


def loft(rings, m, n=64, cap=True, name='loft', subsurf=2, solid=0.0):
    """rings: list of (x, a, b, yc, zc) ellipses perpendicular to X."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vrings = []
    for r in rings:
        x, a, b = r[0], r[1], r[2]
        yc = r[3] if len(r) > 3 else 0
        zc = r[4] if len(r) > 4 else 0
        vr = [bm.verts.new((x, yc + a * math.sin(2 * math.pi * i / n), zc + b * math.cos(2 * math.pi * i / n)))
              for i in range(n)]
        vrings.append(vr)
    for k in range(len(vrings) - 1):
        A, B = vrings[k], vrings[k + 1]
        for i in range(n):
            bm.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
    if cap:
        bm.faces.new(list(reversed(vrings[0])))
        bm.faces.new(vrings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    for p in me.polygons:
        p.use_smooth = True
    if solid:
        s = o.modifiers.new('solid', 'SOLIDIFY')
        s.thickness = solid
        s.offset = 1.0
    if subsurf:
        ss = o.modifiers.new('ss', 'SUBSURF')
        ss.levels = subsurf
        ss.render_levels = subsurf
    return setmat(o, m)


def curve(points, radius, m, name='curve'):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('NURBS')
    sp.points.add(len(points) - 1)
    for p, c in zip(sp.points, points):
        p.co = (c[0], c[1], c[2], 1)
    sp.order_u = 4 if len(points) >= 4 else len(points)
    sp.use_endpoint_u = True
    sp.resolution_u = 24
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(m)
    return o


LABELS = []


def text(body, loc, size=4.0, m=None, align='CENTER', track=True, name='txt'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    if FONT:
        cu.font = FONT
    o = link(bpy.data.objects.new(name, cu))
    o.location = loc
    o.data.materials.append(m or INK)
    if track:
        LABELS.append(o)
    return o


def leader(p0, p1, r=0.25):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = cyl(r, d.length, (p0 + p1) / 2, LEAD, verts=12, name='leader')
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cyl(r * 3, r * 2, p0, LEAD, verts=16, name='leader_dot').rotation_euler = o.rotation_euler
    return o


def part(name, builder, loc=(0, 0, 0), rot=(0, 0, 0)):
    before = set(bpy.data.objects)
    builder()
    new = [o for o in bpy.data.objects if o not in before]
    e = link(bpy.data.objects.new(name, None))
    for o in new:
        if o.parent is None:
            o.parent = e
    e.location = loc
    e.rotation_euler = rot
    return e

# ------------------------------------------------------------------ part builders (origin = centre)


def b_core2(screen_text=True):
    box((54, 54, 16), (0, 0, 0), WHITE, 2.6, name='core2_body')
    box((52.4, 52.4, 0.8), (0, 0, 8.0), GLASS, 0.8, name='core2_glass')
    box((41, 31, 0.2), (0, 6, 8.45), LCD, 0, name='core2_lcd')
    for i in (-1, 0, 1):
        torus(2.2, 0.25, (i * 15, -17.5, 8.45), RED_RING)
    box((4.5, 8.6, 5.8), (-27.6, 12, -2), mat('grove_red', (0.85, 0.12, 0.1), 0.5), 0.4, name='portA')
    box((9, 1.2, 3.4), (0, -27.3, -3), SILVER, 0.5, name='usbc')
    if screen_text:
        t = text('HUMAN', (0, 9, 8.6), 7.0, GREEN_TXT, track=False, name='screen_txt')
        t2 = text('OWNER  ok', (0, 1.5, 8.6), 3.4, GREEN_TXT, track=False, name='screen_txt2')


def b_ext():
    box((54, 54, 13), (0, 0, 0), GREY, 1.6, name='ext_body')
    for i, c in enumerate([(0.95, 0.82, 0.2), (0.82, 0.9, 0.3), (0.2, 0.55, 0.9)]):
        box((4.5, 8.6, 5.8), (27.6, -14 + i * 12, 0), mat(f'grove{i}', c, 0.5), 0.4, name='grove')


def b_base(lugs=True):
    box((54, 54, 6), (0, 0, 0), GREY, 1.6, name='base_body')
    if lugs:
        for sy in (-1, 1):
            cyl(2.2, 26, (0, sy * 29.2, 0), GREY, rot=(0, math.radians(90), 0), verts=32, name='lug')


def b_battery():
    box((40, 30, 5), (0, 0, 0), BATT, 1.5, name='lipo')
    box((6, 3, 1), (-14, 16, 0), WIRE_R, 0.2)


def b_piezo(coated=False, wires=True):
    if coated:
        cyl(13.5, 1.0, (0, 0, 0), SILVER, bevel=0.4, name='piezo_coated')
    else:
        cyl(13.5, 0.22, (0, 0, 0), BRASS, name='piezo_brass')
        cyl(10.0, 0.25, (0, 0, 0.23), CERAMIC, name='piezo_ceramic')
        cyl(8.8, 0.05, (0, 0, 0.38), SILVER, name='piezo_electrode')
    if wires:
        curve([(4, 0, 0.5), (12, 2, 1.5), (22, 6, 2), (30, 8, 2)], 0.45, WIRE_R)
        curve([(11, -3, 0.2), (16, -2, 1.5), (24, 3, 2), (30, 5, 2)], 0.45, WIRE_K)


def b_fsr():
    cyl(10, 0.35, (0, 0, 0), FSR_HEAD, name='fsr_head')
    for r in (3, 5, 7, 9):
        torus(r, 0.12, (0, 0, 0.2), FSR_TRACE)
    box((7, 36, 0.3), (0, -27, 0), FSR_TAIL, 0, name='fsr_tail')
    for sx in (-1.25, 1.25):
        box((0.7, 6, 0.6), (sx, -47, 0), PIN, 0)


def b_pulse(wires=True):
    cyl(8, 1.6, (0, 0, 0), PCB_BLACK, name='pulse_pcb')
    box((2.4, 2.4, 0.9), (0, 0, 1.2), LED, 0.2, name='pulse_led')
    box((3, 3, 1), (0, 0, -1.2), CHIP, 0.2)
    for i, m in enumerate((mat('w_pur', (0.4, 0.1, 0.6), 0.5), WIRE_R, WIRE_K) if wires else ()):
        curve([(-1.5 + i * 1.5, 6, 0), (-1.5 + i * 1.5, 14, 0.5), (-3 + i * 3, 22, 1)], 0.5, m)


def b_lm358():
    box((9.8, 6.4, 3.3), (0, 0, 0), CHIP, 0.3, name='lm358')
    cyl(0.6, 0.2, (-3.6, -2, 1.66), mat('dot', (0.3, 0.3, 0.3), 0.5), verts=16)
    for side in (-1, 1):
        for i in range(4):
            box((0.5, 0.3, 3.6), (-3.81 + i * 2.54, side * 3.5, -2.2), PIN, 0)


def b_nano33():
    box((18, 45, 1.6), (0, 0, 0), PCB_TEAL, 0.3, name='nano33_pcb')
    box((10, 15, 2.0), (0, 5, 1.8), SILVER, 0.3, name='nina_b306')
    box((7.5, 5.5, 2.6), (0, 21, 2.1), SILVER, 0.6, name='micro_usb')
    box((3, 3, 0.9), (4, -8, 1.2), CHIP, 0.1)
    box((2.5, 2.5, 0.9), (-4, -8, 1.2), CHIP, 0.1)
    box((2.5, 1.5, 0.6), (-5, -15, 1.1), LED, 0.1)
    for side in (-1, 1):
        box((2.54, 38.1, 2.5), (side * 7.62, 0, -2.05), HEADER, 0.2)
        for i in range(15):
            box((0.64, 0.64, 8.5), (side * 7.62, -17.78 + i * 2.54, -4.5), PIN, 0)


def b_gy521():
    box((21, 16, 1.6), (0, 0, 0), PCB_BLUE, 0.2, name='gy521_pcb')
    box((4, 4, 0.9), (0, 1, 1.2), CHIP, 0.1)
    box((20.3, 2.54, 2.5), (0, -6.5, -2.05), HEADER, 0.2)
    for i in range(8):
        box((0.64, 0.64, 8.5), (-8.9 + i * 2.54, -6.5, -4.5), PIN, 0)


def b_perf():
    box((50, 30, 1.6), (0, 0, 0), BB, 0.2, name='perfboard')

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
    bg_cam.inputs['Color'].default_value = (0, 0, 0, 1)
    bg_env = nt.nodes.new('ShaderNodeBackground')
    bg_env.inputs['Color'].default_value = (0.55, 0.58, 0.65, 1)
    bg_env.inputs['Strength'].default_value = 0.55
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(bg_env.outputs['Background'], mix.inputs[1])
    nt.links.new(bg_cam.outputs['Background'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])


def sun(rot_deg, energy, color=(1, 1, 1)):
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy = energy
    d.color = color
    d.use_shadow = False
    o = bpy.data.objects.new('sun', d)
    sc.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot_deg]
    return o


world_setup()
sun((40, 0, 25), 2.6)                       # key
sun((60, 0, 200), 0.9, (0.75, 0.82, 1.0))   # cool fill
sun((-70, 0, 160), 2.2, (1.0, 0.9, 0.8))    # warm rim from behind

for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
sc.render.resolution_x = 2400
sc.render.resolution_y = 1400
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
try:
    sc.eevee.taa_render_samples = 64
except Exception:
    pass

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 10000


def look(pos, tgt, lens=50, ortho=None):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens


def aim(labels):
    for o in labels:
        o.constraints.clear()
        c = o.constraints.new('TRACK_TO')
        c.target = cam
        c.track_axis = 'TRACK_Z'
        c.up_axis = 'UP_Y'


def render(fname):
    sc.render.filepath = os.path.join(OUT, fname)
    bpy.ops.render.render(write_still=True)

# ================================================================== SHOPPING: what each item looks like + piezo ends
coll('SHOP')
use('SHOP')
LABELS.clear()
WHITE_PL = mat('white_plastic', (0.9, 0.9, 0.88), 0.45)
HOLE = mat('hole', (0.03, 0.03, 0.03), 0.8)
BEIGE = mat('res_body', (0.80, 0.68, 0.48), 0.5)
COPPER = mat('copper', (0.85, 0.45, 0.25), 0.3, 0.9)
SOLDER = mat('solder', (0.75, 0.76, 0.78), 0.2, 1.0)
GREEN_W = mat('green_wire', (0.05, 0.55, 0.40), 0.45)
YEL_W = mat('yellow_wire', (0.95, 0.80, 0.10), 0.45)
WHT_W = mat('white_wire', (0.9, 0.9, 0.9), 0.45)
CAP_E = mat('cap_elec', (0.05, 0.12, 0.45), 0.35)
CAP_C = mat('cap_cer', (0.85, 0.55, 0.10), 0.45)
HS_RED = mat('hs_red', (0.7, 0.05, 0.05), 0.5)
HS_BLK = mat('hs_blk', (0.03, 0.03, 0.03), 0.5)
HS_BLU = mat('hs_blu', (0.05, 0.2, 0.7), 0.5)
BAND_C = {0: (0.02, 0.02, 0.02), 1: (0.45, 0.22, 0.08), 2: (0.85, 0.05, 0.05), 3: (0.95, 0.45, 0.05),
          4: (0.95, 0.85, 0.05), 5: (0.1, 0.6, 0.1), 'gold': (0.85, 0.65, 0.2)}
BANDM = {k: mat(f'band_{k}', c, 0.4, 0.8 if k == 'gold' else 0) for k, c in BAND_C.items()}


def breadboard(loc):
    x0, y0, z0 = loc
    box((46.5, 35, 8.5), (x0, y0, z0), WHITE_PL, 0.6, name='breadboard')
    box((40, 2.6, 0.4), (x0, y0, z0 + 4.2), HOLE, 0.2)
    for sy in (-1, 1):
        h = box((1.0, 1.0, 0.3), (x0 - 8 * 2.54, y0 + sy * (2.54 * 1.5 + 2.54 * 2) , z0 + 4.2), HOLE, 0)
        a1 = h.modifiers.new('ax', 'ARRAY')
        a1.count = 17
        a1.relative_offset_displace = (2.54, 0, 0)
        a2 = h.modifiers.new('ay', 'ARRAY')
        a2.count = 5
        a2.relative_offset_displace = (0, -2.54 * sy, 0)


def dupont_end(p, d, male, m=HEADER):
    p, d = Vector(p), Vector(d).normalized()
    hb = cyl(1.3, 14, p + d * 7, m, verts=4, name='dupont_housing')
    hb.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    hb.rotation_euler.rotate_axis('Z', math.radians(45))
    if male:
        pn = cyl(0.35, 6, p + d * 17, PIN, verts=4)
        pn.rotation_euler = hb.rotation_euler


def jumper(a, b, m, male_a, male_b, sag=-6):
    a, b = Vector(a), Vector(b)
    mid = (a + b) / 2 + Vector((0, 0, sag))
    da = (a - mid).normalized()
    db = (b - mid).normalized()
    curve([a, a - da * 10, mid, b - db * 10, b], 0.6, m)
    dupont_end(a, da, male_a)
    dupont_end(b, db, male_b)


def resistor(loc, bands, length=24):
    x, y, z = loc
    cyl(1.25, 6.4, (x, y, z), BEIGE, rot=(0, math.radians(90), 0), name='res')
    for i, k in enumerate(bands):
        cyl(1.3, 0.55, (x - 2.2 + i * 1.2 + (0.8 if i == 3 else 0), y, z), BANDM[k], rot=(0, math.radians(90), 0))
    for s in (-1, 1):
        cyl(0.25, length, (x + s * (3.2 + length / 2), y, z), SILVER, rot=(0, math.radians(90), 0), verts=12)


def electrolytic(loc):
    x, y, z = loc
    cyl(2.5, 11, (x, y, z + 5.5), CAP_E, name='elec')
    box((1.2, 0.3, 10), (x, y - 2.45, z + 5.5), WHT_W, 0, name='minus_stripe')
    cyl(2.3, 0.2, (x, y, z + 11.05), SILVER)
    cyl(0.25, 18, (x + 1, y, z - 9), SILVER, verts=12)          # + (long)
    cyl(0.25, 14, (x - 1, y, z - 7), SILVER, verts=12)          # − (short, stripe side)


def ceramic(loc):
    x, y, z = loc
    bpy.ops.mesh.primitive_uv_sphere_add(radius=2.6, location=(x, y, z + 2.6))
    o = bpy.context.object
    o.scale = (1, 0.45, 1)
    bpy.ops.object.shade_smooth()
    setmat(o, CAP_C)
    t = text('104', (x, y - 1.25, z + 2.8), 1.6, CHIP, track=False)
    t.rotation_euler = (math.radians(90), 0, 0)
    for s in (-1, 1):
        cyl(0.25, 14, (x + s * 1.27, y, z - 6.5), SILVER, verts=12)


def header_strip(loc, n=8):
    x, y, z = loc
    box((2.54 * n, 2.5, 2.5), (x, y, z), HEADER, 0.2, name='header')
    for i in range(n):
        cyl(0.33, 11.5, (x - 2.54 * (n - 1) / 2 + i * 2.54, y, z + 0.5), PIN, verts=4)


def heatshrink(loc):
    x, y, z = loc
    for i, m in enumerate((HS_BLK, HS_RED, HS_BLU)):
        cyl(1.6 - i * 0.3, 30, (x, y + i * 5, z), m, rot=(0, math.radians(90), 0), verts=24)


def micro_usb(loc):
    x, y, z = loc
    box((11, 18, 6), (x, y, z), CHIP, 1.5, name='usb_housing')
    box((7, 6, 1.8), (x, y + 11.5, z), SILVER, 0.3, name='micro_b')
    curve([(x, y - 9, z), (x, y - 16, z), (x + 12, y - 24, z), (x + 30, y - 26, z)], 1.6, CABLE)


def grove_dupont(loc):
    x, y, z = loc
    box((10, 5, 8), (x, y, z), WHITE_PL, 0.4, name='grove_housing')
    cols = (CABLE, WIRE_R, WHT_W, YEL_W)
    for i, m in enumerate(cols):
        sx = x - 3 + i * 2
        ex = x - 15 + i * 10
        curve([(sx, y - 2.5, z), (sx, y - 15, z), (ex, y - 35, z), (ex, y - 48, z)], 0.6, m)
        dupont_end((ex, y - 48, z), (0, -1, 0), False)


def solid_wire(loc):
    x, y, z = loc
    curve([(x - 25, y, z), (x - 5, y + 3, z), (x + 15, y - 2, z)], 0.8, GREEN_W)
    cyl(0.32, 6, (x + 18, y - 2, z), COPPER, rot=(0, math.radians(90), 0), verts=12)


# ---- grid of items (x across, y back)
cell = lambda c, r: (c * 85, -r * 75, 0)
items = [
    ((0, 0), lambda p: breadboard(p), 'Mini breadboard 170\n2 bucăți  (ai deja)'),
    ((1, 0), lambda p: jumper((p[0] - 12, p[1], 4), (p[0] + 12, p[1], 4), WIRE_R, True, True), 'Jumper Dupont\ntată–tată  ~10'),
    ((2, 0), lambda p: jumper((p[0] - 12, p[1], 4), (p[0] + 12, p[1], 4), YEL_W, True, False), 'Jumper Dupont\ntată–mamă  ~6'),
    ((3, 0), lambda p: grove_dupont((p[0], p[1] + 40, 4)), 'Cablu Grove → Dupont\n1  (sau tai unul Grove–Grove)'),
    ((0, 1), lambda p: [resistor((p[0], p[1] + 9 * i - 13, 2), b) for i, b in
                        enumerate(([1, 0, 3, 'gold'], [1, 0, 5, 'gold'], [1, 0, 4, 'gold'], [1, 0, 2, 'gold']))],
     'Rezistențe: 10k ×11, 1M ×4\n100k ×4, 1k ×4'),
    ((1, 1), lambda p: [electrolytic((p[0] - 9 + 9 * i, p[1], 9)) for i in range(3)], 'Condensator electrolitic\n10 µF  ×5  (dunga = −)'),
    ((2, 1), lambda p: [ceramic((p[0] - 6 + 12 * i, p[1], 8)) for i in range(2)], 'Condensator ceramic\n100 nF ("104")  ×2'),
    ((3, 1), lambda p: header_strip((p[0], p[1], 3)), 'Pini header tată\npentru capetele piezo'),
    ((0, 2), lambda p: part('lm', b_lm358, (p[0], p[1], 4)), 'LM358 (DIP-8)  ×2'),
    ((1, 2), lambda p: heatshrink((p[0], p[1] - 5, 2)), 'Tub termocontractabil\n(Ø2–3 mm)'),
    ((2, 2), lambda p: solid_wire((p[0], p[1], 2)), 'Fir solid (monofilar)\n(ai pe mosoare)'),
    ((3, 2), lambda p: micro_usb((p[0] - 15, p[1] + 22, 3)), 'Cablu micro-USB\nde DATE  ×1'),
]
for (c, r), build, label in items:
    p = cell(c, r)
    build(p)
    text(label, (p[0], p[1] - 30, 1), 4.6, align='CENTER', track=False)

look((127, -260, 300), (127, -72, 0), ortho=350)
sc.render.resolution_x = 2400
sc.render.resolution_y = 1800
render('parts_to_find.png')
COLL['SHOP'].hide_render = True

# ================================================================== PIEZO ENDS: 3 steps
coll('PEND')
use('PEND')


def piezo_lead(p0, p1, m, stripped=True):
    curve([p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + 3, p0[2]), p1], 0.35, m)
    if stripped:
        d = (Vector(p1) - Vector(p0)).normalized()
        o = cyl(0.22, 4, Vector(p1) + d * 2, COPPER, verts=12)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def step_piezo(x, stage):
    part('pz', lambda: b_piezo(False, False), (x - 32, 0, 0))
    ends = [(x + 4, 2.54 / 2, 0.5), (x + 4, -2.54 / 2, 0.5)]
    piezo_lead((x - 28, 2, 0.4), ends[0], WIRE_R, stripped=(stage == 1))
    piezo_lead((x - 22, -4, 0.4), ends[1], WIRE_K, stripped=(stage == 1))
    if stage == 3:
        box((2.5, 5.08, 2.5), (x + 8, 0, 2.5), HEADER, 0.2)
        for e in ends:
            cyl(0.33, 11.5, (x + 8, e[1], 0.5), PIN, verts=4)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(x + 8, e[1], 4.4))
            setmat(bpy.context.object, SOLDER)
            cyl(0.75, 5, (x + 5, e[1], 2.5), HS_BLK if e[1] < 0 else HS_RED, rot=(0, math.radians(70), 0), verts=20)
    elif stage == 2:
        # 2-pin male header, pins lying along +x, wires soldered on the short side
        box((2.5, 5.08, 2.5), (x + 9, 0, 0.5), HEADER, 0.2)
        for e in ends:
            cyl(0.33, 11.5, (x + 10.5, e[1], 0.5), PIN, rot=(0, math.radians(90), 0), verts=4)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(x + 5.5, e[1], 0.5))
            setmat(bpy.context.object, SOLDER)
            bpy.ops.object.shade_smooth()
            cyl(0.75, 6, (x + 4.5, e[1], 0.5), HS_BLK if e[1] < 0 else HS_RED, rot=(0, math.radians(90), 0), verts=20)


PX0 = 0
step_piezo(PX0, 1)
step_piezo(PX0 + 95, 2)
step_piezo(PX0 + 190, 3)
breadboard((PX0 + 190 + 8 + 2.54 * 8, 2.54 * 3.5, -8))
for x, t in ((PX0 - 10, '1. Dezizolezi 3–4 mm\nla fiecare fir'),
             (PX0 + 85, '2. Cositorești fiecare fir pe un\npin header (sau pe 2 cm fir solid)\n+ tub termocontractabil'),
             (PX0 + 190, '3. Pinii intră direct\nîn breadboard')):
    text(t, (x, -30, 0), 5.0, align='CENTER', track=False)
text('Fără letcon: răsucești firul piezo pe 2 cm de fir solid + bandă izolatoare (doar pentru teste).',
     (PX0 + 95, -52, 0), 4.4, LEAD, align='CENTER', track=False)
sc.render.resolution_x = 2400
sc.render.resolution_y = 1100
look((97, -120, 330), (97, -14, 0), ortho=310)
render('piezo_ends.png')
print('DONE SHOP')
