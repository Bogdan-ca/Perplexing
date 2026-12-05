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

# ================================================================== SCENE A: parts, exploded
coll('PARTS')
use('PARTS')
LABELS.clear()


def side_label(z, txt, size=4.4):
    leader((-27.5, -27.5, z), (-40, -27.5, z), 0.22)
    LABELS.append(text(txt, (-42, -27.5, z), size, align='RIGHT'))


part('core2', b_core2, (0, 0, 80))
part('ext', b_ext, (0, 0, 50))
part('battery', b_battery, (0, 0, 28))
part('base', b_base, (0, 0, 8))
text('M5Stack Core2   54 × 54 × 16 mm', (0, 0, 102), 5.0)
side_label(50, 'Ext.Port module  54 × 54 × ~13 mm')
side_label(28, 'LiPo 700 mAh  ~40 × 30 × 5 mm')
side_label(8, 'Watch base  54 × 54 × ~6 mm')

X0 = 95
for x, y, c, n in [(X0, -30, False, 'Piezo 1'), (X0 + 38, -30, False, 'Piezo 2'),
                   (X0, 12, False, 'Piezo 3'), (X0 + 38, 12, True, 'Piezo 4 (coated)')]:
    part(n, lambda c=c: b_piezo(c), (x, y, 30))
    text(n + '   Ø27 mm', (x, y, 41), 4.0)
part('fsr', b_fsr, (X0 + 82, -12, 30))
text('FSR   Ø20 + 38 mm tail', (X0 + 82, -12, 42), 4.0)
part('pulse', b_pulse, (X0 + 82, 22, 30))
text('Pulse   Ø16 mm', (X0 + 82, 22, 40), 4.0)
part('lm358a', b_lm358, (X0 - 6, 58, 32))
part('lm358b', b_lm358, (X0 + 12, 58, 32))
text('2× LM358   10 × 6.4 mm', (X0 + 3, 58, 42), 4.0)
part('gy521', b_gy521, (X0 + 50, 60, 34))
text('GY-521 (optional)   21 × 16 mm', (X0 + 50, 60, 46), 4.0)
part('nano33', b_nano33, (X0 + 112, 58, 34), (0, 0, math.radians(90)))
text('Nano 33 BLE Sense Rev2 (hub)   45 × 18 mm', (X0 + 112, 58, 50), 4.0)
box((50, 1.2, 1.2), (X0 + 25, -100, 10), INK, 0, name='scalebar')
text('50 mm', (X0 + 25, -100, 16), 4.4)

aim(LABELS)
look((-190, -440, 360), (85, 0, 35), 50)
render('band_parts_3d.png')
COLL['PARTS'].hide_render = True

# ================================================================== SCENE B: worn on the arm
coll('ARM')
use('ARM')
LABELS.clear()

# forearm profile (x along the arm; wrist x=0, elbow x~255; palm down, +z = back of the forearm = extensors)
PROF = [(-14, 30, 18), (0, 29, 19), (20, 30, 20), (45, 32, 22), (80, 35, 25.5), (120, 38.5, 29),
        (160, 41.5, 32.5), (200, 44, 35.5), (235, 45, 37.5), (260, 44, 38.5), (300, 43, 40)]


def arm_ab(x):
    for (x0, a0, b0), (x1, a1, b1) in zip(PROF, PROF[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0)
            return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
    return PROF[-1][1], PROF[-1][2]


def surf(x, th_deg, off=0.0):
    a, b = arm_ab(x)
    th = math.radians(th_deg)
    n = Vector((0, math.sin(th) / a, math.cos(th) / b)).normalized()
    p = Vector((x, a * math.sin(th), b * math.cos(th)))
    return p + n * off, n


loft([(-30, 30, 17)] + [(x, a, b) for x, a, b in PROF], SKIN, n=72, name='forearm')
loft([(8, 28, 18), (-14, 30, 18), (-30, 37, 16), (-55, 42, 15), (-80, 43, 14), (-96, 41, 12.5),
      (-100, 36, 9)], SKIN, n=64, name='palm')


def finger(base, length, r, droop=8, name='finger'):
    bx, by, bz = base
    rings = [(bx, r * 0.95, r * 0.85, by, bz)]
    for t in (0.2, 0.45, 0.7, 0.9, 1.0):
        rr = r * (1 - 0.18 * t) * (0.55 if t == 1.0 else 1.0)
        rings.append((bx - length * t, rr, rr * 0.88, by, bz - droop * t * t))
    return loft(rings, SKIN, n=32, name=name)


finger((-95, -27, 1), 58, 7.0, name='pinky')
finger((-97, -9.5, 2), 78, 8.0, name='ring')
finger((-97, 9.5, 2), 84, 8.4, name='middle')
finger((-95, 27, 1), 76, 8.0, name='index')
th = finger((0, 0, 0), 64, 9.5, droop=4, name='thumb')
th.location = (-30, 34, -6)
th.rotation_euler = (0, 0, math.radians(-40))

# ---- watch on the wrist (closed stack; strap goes round the wrist, lugs across the arm)
WX = 18
a_w, b_w = arm_ab(WX)
loft([(WX - 12, a_w + 1.2, b_w + 1.2), (WX + 12, a_w + 1.2, b_w + 1.2)], STRAP, n=72, cap=False,
     name='strap', subsurf=1, solid=2.4)
zb = b_w + 3.6
part('watch_base', lambda: b_base(lugs=True), (WX, 0, zb + 3))
part('watch_ext', b_ext, (WX, 0, zb + 6 + 6.5))
part('watch_core2', b_core2, (WX, 0, zb + 19 + 8))
WATCH_TOP = zb + 35

# ---- forearm band 60 mm wide, 5-8 cm below the elbow
BX0, BX1 = 165, 225
loft([(x, arm_ab(x)[0] + 1.6, arm_ab(x)[1] + 1.6) for x in range(BX0, BX1 + 1, 10)], BAND, n=72, cap=False,
     name='band', subsurf=1, solid=3.2)


def place(builder, x, th_deg, off, spin=0, name='s'):
    from mathutils import Quaternion
    p, n = surf(x, th_deg, off)
    e = part(name, builder, p)
    e.rotation_mode = 'QUATERNION'
    e.rotation_quaternion = n.to_track_quat('Z', 'X') @ Quaternion((0, 0, 1), math.radians(spin))
    return p


PX = 183
SP = {
    'Piezo 1': (place(lambda: b_piezo(False, False), PX, -32, 0.6, 90, 'Piezo 1'), -32),
    'Piezo 2': (place(lambda: b_piezo(False, False), PX, 32, 0.6, 90, 'Piezo 2'), 32),
    'Piezo 3': (place(lambda: b_piezo(False, False), PX, 148, 0.6, 90, 'Piezo 3'), 148),
    'Piezo 4': (place(lambda: b_piezo(True, False), PX, -148, 0.8, 90, 'Piezo 4'), -148),
    'FSR': (place(b_fsr, 210, 180, 0.4, 0, 'FSR'), 180),
    'Pulse': (place(lambda: b_pulse(False), 211, 140, 1.0, 0, 'Pulse'), 140),
}

# ---- hub pod on top of the band (Nano 33 BLE Sense + 2x LM358)
a_p, b_p = arm_ab(195)
PODZ = b_p + 1.6 + 3.2 + 8
box((58, 30, 15), (195, 0, PODZ), POD, 4.0, name='hub_pod')
part('pod_nano', b_nano33, (195, 4, PODZ + 1.5), (0, 0, math.radians(90)))
part('pod_lm1', b_lm358, (185, -10, PODZ - 1))
part('pod_lm2', b_lm358, (205, -10, PODZ - 1))

# ---- Grove cable: pod -> Core2 Port C (blue, on the Ext.Port, elbow side)
cpts = [(166, 0, PODZ - 2)]
for x in (150, 120, 90, 62):
    cpts.append((x, 4, arm_ab(x)[1] + 4.5))
cpts += [(WX + 45, 9, zb + 13), (WX + 31, 10, zb + 12.5)]
curve(cpts, 1.9, CABLE, name='grove_cable')

# ---- sensor wires under the band: round the arm to the top, then up into the pod
WIRES = []
WCOL = {'Piezo 1': WIRE_R, 'Piezo 2': WIRE_R, 'Piezo 3': WIRE_R, 'Piezo 4': WIRE_R,
        'FSR': mat('wire_y', (0.95, 0.75, 0.1), 0.5), 'Pulse': mat('w_pur2', (0.55, 0.2, 0.85), 0.5)}
for k, (p, th0) in SP.items():
    x = p.x
    steps = max(2, int(abs(th0) / 12))
    pts = [tuple(surf(x, th0 * (1 - i / steps), 2.4)[0]) for i in range(steps + 1)]
    pts.append((x + (195 - x) * 0.4, 0, PODZ - 6))
    WIRES.append(curve(pts, 0.55, WCOL[k], name='wire'))

# ---- view 1: 3/4, everything opaque, callouts
coll('CALL3D')
use('CALL3D')
CALL = []


def callout(anchor, label_pos, txt, size=5.0):
    leader(anchor, label_pos)
    CALL.append(text(txt, Vector(label_pos) + Vector((0, 0, 5)), size, INK))


callout((WX, 0, WATCH_TOP), (WX - 40, -40, WATCH_TOP + 45), 'Core2 = the watch (brain, BLE, screen)')
callout((195, 0, PODZ + 7.5), (230, -40, PODZ + 60), 'Hub pod: Nano 33 BLE Sense + 2× LM358')
callout((110, 4, arm_ab(110)[1] + 4.5), (110, -70, 95), '1 Grove cable to Port C (4 wires)')
callout((195, -arm_ab(195)[0] - 3, 0), (240, -110, 10), 'Band 60 mm, 5–8 cm below the elbow')
aim(CALL)
for w in WIRES:
    w.hide_render = True
look((-120, -520, 330), (100, 0, 20), 42)
render('band_on_arm.png')
COLL['CALL3D'].hide_render = True

# ---- views 2 and 3: top (back of forearm) and palm side, band see-through, flat labels
set_alpha(BAND, 0.28)
set_alpha(POD, 0.35)
for w in WIRES:
    w.hide_render = False


def flat_labels(cname, items, up):
    coll(cname)
    use(cname)
    s = 1 if up else -1                      # image-up direction in world Y
    for anchor, (lx, ly), txt in items:
        a = Vector(anchor)
        l = Vector((lx, ly, a.z))
        leader(a, l, 0.4)
        t = text(txt, l + Vector((0, 5 * s * (1 if ly * s > 0 else -1), 0)), 6.0, ACCENT, track=False)
        t.rotation_euler = (0, 0, 0) if up else (math.pi, 0, 0)
    return COLL[cname]


lift = lambda p, dz: (p.x, p.y, p.z + dz)
top = flat_labels('TOPLAB', [
    (lift(SP['Piezo 1'][0], 2), (150, -110), 'Piezo 1 → A0 (extensors)'),
    (lift(SP['Piezo 2'][0], 2), (150, 110), 'Piezo 2 → A1 (extensors)'),
    ((195, 0, PODZ + 8), (262, 110), 'Hub pod (Nano 33 + 2× LM358)'),
    ((WX, 0, WATCH_TOP), (WX, 110), 'Core2 watch'),
    ((90, 4, arm_ab(90)[1] + 7), (80, -110), 'Grove cable → Port C'),
], True)
top.hide_render = False
palm_lights = sun((180, 0, 0), 0.0)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 520
cam.location = (60, 0, 500)
cam.rotation_euler = (0, 0, 0)
render('band_on_arm_top.png')
top.hide_render = True

palm = flat_labels('PALMLAB', [
    (lift(SP['Piezo 3'][0], -2), (140, 110), 'Piezo 3 → A2 (flexors)'),
    (lift(SP['Piezo 4'][0], -2), (140, -110), 'Piezo 4 → A3 (flexors)'),
    (lift(SP['FSR'][0], -2), (255, -110), 'FSR → A6 (on a bump)'),
    (lift(SP['Pulse'][0], -2), (255, 110), 'Pulse → A7 (shield from light)'),
], False)
palm.hide_render = False
palm_lights.data.energy = 2.6
cam.location = (60, 0, -500)
cam.rotation_euler = (math.pi, 0, 0)
render('band_on_arm_palm.png')

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'band_parts.blend'))
print('DONE', sc.render.engine)
