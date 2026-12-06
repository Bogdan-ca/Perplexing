"""Resolve PrusaSlicer vendor-bundle inheritance and write one flat .ini per preset.
usage: python flatten_preset.py <bundle.ini> <out.ini> <section_type>:<name> [...]"""
import sys, re
bundle, out, wanted = sys.argv[1], sys.argv[2], sys.argv[3:]
sections, cur = {}, None
for line in open(bundle, encoding='utf-8'):
    line = line.rstrip('\n')
    m = re.match(r'^\[(\w+):(.+)\]\s*$', line)
    if m:
        cur = (m.group(1), m.group(2)); sections[cur] = {}; continue
    if cur and '=' in line and not line.lstrip().startswith('#'):
        k, v = line.split('=', 1); sections[cur][k.strip()] = v.strip()
def resolve(kind, name, depth=0):
    sec = sections[(kind, name)]
    res = {}
    for p in [x.strip() for x in sec.get('inherits', '').split(';') if x.strip()]:
        res.update(resolve(kind, p.strip('"'), depth + 1))
    res.update({k: v for k, v in sec.items() if k != 'inherits'})
    return res
merged = {}
for w in wanted:
    kind, name = w.split(':', 1)
    r = resolve(kind, name)
    r[{'printer': 'printer_settings_id', 'print': 'print_settings_id', 'filament': 'filament_settings_id'}[kind]] = name
    for drop in ('renamed_from', 'alias', 'compatible_printers', 'compatible_printers_condition', 'compatible_prints', 'compatible_prints_condition', 'visible'):
        r.pop(drop, None)
    merged.update(r)
open(out, 'w', encoding='utf-8').write(''.join(f'{k} = {v}\n' for k, v in merged.items()))
print('wrote', len(merged), 'keys; printer_model =', merged.get('printer_model'), '; bed_shape =', merged.get('bed_shape'))
