# Blender script: PERPLEX watch + band parts at real size (1 Blender unit = 1 mm).
# Run: blender --background --factory-startup --python band_3d.py -- <out_dir>
import bpy, sys, math, os
from mathutils import Vector

out_dir = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

MATS = {}


def mat(name, rgb, rough=0.5, metal=0.0, alpha=1.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    MATS[name] = m
    return m


def setmat(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    return o


def box(name, dims, loc, m, bevel=0.6, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bv = o.modifiers.new('bv', 'BEVEL')
        bv.width = bevel
        bv.segments = 3
    return setmat(o, m)


def cyl(name, r, h, loc, m, rot=(0, 0, 0), verts=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    o.name = name
    bpy.ops.object.shade_smooth()
    return setmat(o, m)


LABELS = []
TOP_LABELS = []


def label(text, loc, size=3.6, top=None, top_size=4.2):
    if top is not None:
        TOP_LABELS.append(_mk(text, (top[0], top[1], 40), top_size))
    o = _mk(text, loc, size)
    LABELS.append(o)
    return o


def _mk(text, loc, size):
    cu = bpy.data.curves.new('lbl', 'FONT')
    cu.body = text
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'BOTTOM'
    o = bpy.data.objects.new('lbl_' + text.split('\n')[0][:20], cu)
    sc.collection.objects.link(o)
    o.location = loc
    o.data.materials.append(mat('ink', (0.02, 0.02, 0.03), 0.8))
    return o


# ---------- materials
WHITE = mat('white', (0.85, 0.86, 0.86), 0.35)
GREY = mat('grey', (0.45, 0.46, 0.48), 0.45)
SCREEN = mat('screen', (0.01, 0.01, 0.012), 0.08)
BRASS = mat('brass', (0.80, 0.62, 0.30), 0.3, 1.0)
CERAMIC = mat('ceramic', (0.78, 0.78, 0.74), 0.6)
SILVER = mat('silver', (0.7, 0.7, 0.72), 0.25, 1.0)
PCB_BLUE = mat('pcb_blue', (0.05, 0.18, 0.55), 0.5)
PCB_BLACK = mat('pcb_black', (0.03, 0.03, 0.035), 0.5)
CHIP = mat('chip', (0.02, 0.02, 0.02), 0.6)
PIN = mat('pin', (0.75, 0.75, 0.7), 0.25, 1.0)
FSR_M = mat('fsr', (0.08, 0.08, 0.06), 0.4)
FSR_TAIL = mat('fsr_tail', (0.25, 0.45, 0.35), 0.4)
GREEN_LED = mat('led', (0.1, 0.9, 0.2), 0.3)
STRAP = mat('strap', (0.06, 0.06, 0.07), 0.8)
BATT = mat('batt', (0.75, 0.72, 0.62), 0.4, 0.6)
BB = mat('breadboard', (0.93, 0.93, 0.90), 0.6)
FLOOR = mat('floor', (0.80, 0.82, 0.86), 0.9)
GRID = mat('grid', (0.62, 0.65, 0.72), 0.9)

# ---------- floor + 10 mm grid
FZ = -22
bpy.ops.mesh.primitive_plane_add(size=1, location=(30, 0, FZ - 0.2))
fl = bpy.context.object
fl.scale = (700, 500, 1)
setmat(fl, FLOOR)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=34, y_subdivisions=22, size=1, location=(30, 0, FZ))
g = bpy.context.object
g.scale = (340, 220, 1)
bpy.ops.object.transform_apply(scale=True)
w = g.modifiers.new('wf', 'WIREFRAME')
w.thickness = 0.35
setmat(g, GRID)
gl = _mk('grid = 10 mm', (-120, -100, FZ + 0.1), 5)

# ---------- the watch, exploded (Core2 on top, Ext.Port, watch base, battery)
# Core2 54x54x16 (M5 spec). Others: approximate, measure before the final print.
Z_BASE, Z_BATT, Z_EXT, Z_CORE = 3, 20, 42, 74
box('watch_base', (54, 54, 6), (0, 0, Z_BASE), GREY, 1.5)
for sy in (-1, 1):
    cyl('lug_bar', 2.2, 26, (0, sy * 29, Z_BASE), GREY, rot=(0, math.radians(90), 0), verts=32)
    # strap halves, bent down like on a wrist
    s = box('strap', (24, 70, 2.2), (0, sy * (29 + 33), Z_BASE - 12), STRAP, 0.8,
            rot=(sy * math.radians(-22), 0, 0))
box('battery_700mAh', (40, 30, 5), (0, 0, Z_BATT), BATT, 1.2)
box('ext_port', (54, 54, 13), (0, 0, Z_EXT), GREY, 1.5)
for i, c in enumerate([(0.95, 0.85, 0.2), (0.85, 0.9, 0.35), (0.25, 0.6, 0.9)]):
    box('grove', (8, 4, 6), (-27.5 - 1.5, -12 + i * 12, Z_EXT), mat(f'grove{i}', c, 0.5), 0.4)
box('core2', (54, 54, 16), (0, 0, Z_CORE), WHITE, 2.0)
box('screen', (44, 34, 0.6), (0, 4, Z_CORE + 8.1), SCREEN, 0.4)
box('portA_red', (4, 8, 6), (27.5 + 1.5, 10, Z_CORE - 2), mat('red', (0.85, 0.1, 0.1), 0.5), 0.4)

label('M5Stack Core2  54 x 54 x 16 mm', (0, 0, Z_CORE + 18), top=(0, -62))
TOP_LABELS.append(_mk('stack ~45 mm tall when closed', (0, -70, 40), 4.2))
label('Ext.Port  54 x 54 x ~13 mm (measure!)', (-62, 0, Z_EXT), 3.2)
label('LiPo 700 mAh  ~40 x 30 x 5 mm', (-62, 0, Z_BATT), 3.2)
label('Watch base  54 x 54 x ~6 mm, strap 24 mm', (-62, 0, Z_BASE), 3.2)

# ---------- parts floating in the air (right side): the forearm band contents
Z = 26
# 4 piezo discs: 27 mm brass, 20 mm ceramic
piezo_pos = [(85, -32), (122, -32), (85, 2), (122, 2)]
names = ['Piezo 1', 'Piezo 2', 'Piezo 3', 'Piezo 4']
for (x, y), n in zip(piezo_pos, names):
    if n == 'Piezo 4':
        cyl(n, 13.5, 0.8, (x, y, Z), SILVER)
        label(n + ' (coated)\n27 mm', (x, y, Z + 3), top=(x, y - 20))
    else:
        cyl(n, 13.5, 0.4, (x, y, Z), BRASS)
        cyl(n + '_ceramic', 10, 0.3, (x, y, Z + 0.35), CERAMIC)
        label(n + '\n27 mm', (x, y, Z + 3), top=(x, y - 20))

# FSR: ~20 mm round head + 7 x 38 mm tail (approx.)
fx, fy = 160, -32
cyl('FSR_head', 10, 0.35, (fx, fy, Z), FSR_M)
box('FSR_tail', (7, 38, 0.3), (fx, fy - 28, Z), FSR_TAIL, 0)
label('FSR  ~20 mm head\n+ 38 mm tail', (fx, fy, Z + 3), top=(fx + 24, fy - 22))

# Pulse sensor: 16 mm disc, 3 mm
px, py = 160, 8
cyl('pulse', 8, 3, (px, py, Z), PCB_BLACK)
cyl('pulse_led', 1.6, 0.8, (px, py, Z + 1.8), GREEN_LED, verts=24)
label('Pulse  16 mm, 3 mm', (px, py, Z + 4), top=(px, py - 14))

# GY-521: 21 x 16 x 1.6 PCB
gx, gy = 85, 40
box('GY521', (21, 16, 1.6), (gx, gy, Z), PCB_BLUE, 0.2)
box('MPU6050', (4, 4, 0.9), (gx, gy, Z + 1.2), CHIP, 0.1)
for i in range(8):
    box('gy_pin', (0.64, 0.64, 8), (gx - 8.9 + i * 2.54, gy - 6.5, Z - 3.5), PIN, 0)
label('GY-521 (optional)  21 x 16 mm', (gx, gy, Z + 6), top=(gx, gy - 15))

# 2x LM358 DIP-8: 9.8 x 6.4 x 3.3 body
for k, lx in enumerate((114, 130)):
    ly = 40
    box(f'LM358_{k}', (9.8, 6.4, 3.3), (lx, ly, Z), CHIP, 0.3)
    for side in (-1, 1):
        for i in range(4):
            box('dip_pin', (0.5, 0.25, 3.5), (lx - 3.81 + i * 2.54, ly + side * 3.6, Z - 2.5), PIN, 0)
label('2x LM358  10 x 6.4 mm', (122, 40, Z + 5), top=(122, 28))

# Arduino Nano ESP32 (hub): 45 x 18 x 1.6 PCB + module + USB-C, pins below
ax, ay = 162, 44
box('NanoESP32', (18, 45, 1.6), (ax, ay, Z), PCB_BLUE, 0.2)
box('nora_module', (10, 14, 2.2), (ax, ay + 4, Z + 1.9), SILVER, 0.2)
box('usb_c', (9, 7.5, 3.2), (ax, ay + 20, Z + 2.4), SILVER, 0.5)
for side in (-1, 1):
    for i in range(15):
        box('nano_pin', (0.64, 0.64, 8), (ax + side * 7.62, ay - 17.8 + i * 2.54, Z - 3.5), PIN, 0)
label('Nano 33 BLE Sense (hub)\n45 x 18 mm', (ax, ay, Z + 4), top=(ax, ay - 30))

# Mini breadboard 47 x 35 x 8.5 (to buy) - or a 50 x 70 perfboard
bx, by = 122, 82
box('mini_breadboard', (47, 35, 8.5), (bx, by, Z - 2), BB, 0.8)
label('Mini breadboard  47 x 35 x 8.5 mm\n(or perfboard)', (bx, by, Z + 5), top=(bx, by - 27))

# ---------- labels face the camera
def aim_labels(cam):
    for o in LABELS:
        o.constraints.clear()
        c = o.constraints.new('TRACK_TO')
        c.target = cam
        c.track_axis = 'TRACK_Z'
        c.up_axis = 'UP_Y'

# ---------- light + world
bpy.ops.object.light_add(type='SUN', location=(0, 0, 300), rotation=(math.radians(35), math.radians(10), math.radians(30)))
sun = bpy.context.object
sun.data.energy = 2.4
sun.data.angle = math.radians(8)
world = bpy.data.worlds.new('w')
sc.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (1, 1, 1, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.55

# ---------- render settings
engine_set = False
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        sc.render.engine = eng
        engine_set = True
        break
    except TypeError:
        pass
if not engine_set:
    sc.render.engine = 'CYCLES'
sc.render.resolution_x = 2200
sc.render.resolution_y = 1400
sc.render.film_transparent = False
try:
    sc.view_settings.view_transform = 'AgX'
except Exception:
    pass

# ---------- camera 1: 3/4 view
cam_data = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
target = Vector((60, 15, 20))


def look(cam, pos, tgt, ortho, scale):
    cam.location = pos
    d = (Vector(tgt) - Vector(pos))
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho:
        cam.data.ortho_scale = scale
    else:
        cam.data.lens = scale
    cam.data.clip_end = 5000


look(cam, (60 - 260, 15 - 400, 20 + 300), Vector((50, 10, 25)), False, 50)
aim_labels(cam)
for o in TOP_LABELS:
    o.hide_render = True
sc.render.filepath = os.path.join(out_dir, 'band_parts_3d.png')
bpy.ops.render.render(write_still=True)

# ---------- camera 2: top view (true footprint, for designing the sleeve)
look(cam, (50, 10, 400), (50, 10.001, 0), True, 320)
for o in LABELS:
    o.hide_render = True
for o in TOP_LABELS:
    o.hide_render = False
gl.location = (-110, -95, 40)
sc.render.filepath = os.path.join(out_dir, 'band_parts_top.png')
bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out_dir, 'band_parts.blend'))
print('DONE engine', sc.render.engine)
