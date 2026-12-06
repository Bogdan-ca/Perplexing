"""Lays the printable parts out on print plates (one STL per plate, parts side by side, on z = 0).

Run after pod_parts.py:  python src/plates.py <print3d_dir>
Writes piezo_holder_x2.stl, pod_base_lid_plate.stl and pod_all_plate.stl. Needs trimesh.
"""
import os
import sys

import trimesh

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))


def load(name):
    return trimesh.load(os.path.join(D, name))


def put(m, x, y):
    """Copy of m with its bounding box starting at (x, y, 0)."""
    m = m.copy()
    m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]])
    return m


def row(names, gap):
    out, x = [], 0.0
    for n in names:
        m = put(load(n), x, 0)
        out.append(m)
        x = m.bounds[1][0] + gap
    return out


def save(parts, name):
    plate = trimesh.util.concatenate(parts)
    plate.export(os.path.join(D, name))
    print(f'wrote {name}: {plate.extents[0]:.1f} x {plate.extents[1]:.1f} x {plate.extents[2]:.1f} mm')


save(row(['piezo_holder.stl', 'piezo_holder.stl'], 10), 'piezo_holder_x2.stl')
save(row(['pod_base.stl', 'pod_lid.stl'], 15), 'pod_base_lid_plate.stl')

# base and lid in a row, two spare holders stacked in a column next to them
parts = row(['pod_base.stl', 'pod_lid.stl'], 12)
x, y = parts[-1].bounds[1][0] + 12, 0.0
for _ in range(2):
    h = put(load('piezo_holder.stl'), x, y)
    parts.append(h)
    y = h.bounds[1][1] + 12
save(parts, 'pod_all_plate.stl')
