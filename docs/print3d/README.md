# 3D-printed parts (6 Dec 2026)

| File | Qty | What it is | Print |
|---|---|---|---|
| `pod_base.stl` | 1 | Tray for the 2 mini breadboards (hub + LM358s), with 2 strap slots (band up to 60 mm wide, 5 mm thick) | As is, floor on the bed |
| `pod_lid.stl` | 1 | Cover with open cable notches on all 4 sides, 24 mm free above the breadboards. Push-fit on the base (crush ribs) | Already flipped: top on the bed |
| `pod_lid_fit_test.stl` | optional | Only the bottom 7.5 mm of the lid skirt (with the ribs) on a thin frame. Press it on the base to check the fit before the full lid | Already flipped |
| `piezo_holder.stl` | 1 per disc + spares | Holds a 27 mm piezo disc by its rim, brass side out (to the skin), air behind the ceramic, channel for the wires | As is, back on the bed |
| `piezo_holder_x2.stl` | plate | 2 holders side by side | As is |
| `pod_base_lid_plate.stl` | plate | Base and lid side by side | As is |
| `pod_all_plate.stl` | plate | Base, lid and 2 spare holders | As is |

All of them print in PLA without supports: 0.2 mm layers, 3 walls, 15–20 % infill.

**Sizes:**
- Pod outside: 58.6 × 82.6 × 36.5 mm, or 81 mm wide with the strap ears.
- Pod inside: a 50 × 74 mm floor, which leaves 1.5–2 mm around 2 breadboards of 47 × 35 mm.
- Holder: Ø 33 mm, 5.8 mm high.

**Fit check.** `src/pod_parts.py` checks every combination below and writes nothing if any of them collides with the base or the lid:
- the 2 breadboards at nominal size and at +0.8 mm;
- each pushed into every corner;
- the Nano;
- a large micro-USB plug at either end;
- a 24 mm block of wires above the breadboards.

That check is in software only. Nobody has yet tried a real disc in a printed holder or the printed lid on the printed base.

## Ready-to-print files (Original Prusa MK4S)

These are sliced for an Original Prusa MK4S with the HF 0.4 nozzle (its stock nozzle), PrusaSlicer 2.9.7, `0.20mm SPEED @MK4S HF0.4`, `Prusament PLA @MK4S HF0.4`, 3 perimeters, 20 % infill. They start with Prusa's own start G-code (printer and nozzle check, bed mesh). Copy one to the printer's USB stick and pick it on the screen. The times are PrusaSlicer's estimates, without the ~4 min of heating and probing.

| File | Plate | Time | PLA |
|---|---|---|---|
| `suporti_piezo_x2_MK4S.bgcode` | 2 holders | 11 min | 6 g |
| `perplex_doar_cutia_baza_26m.bgcode` | base | 26 min | 17 g |
| `perplex_doar_capacul_40m.bgcode` | lid | 40 min | 22 g |
| `perplex_cutie_baza_si_capac_1h06m.bgcode` | base + lid | 1 h 06 min | 39 g |
| `perplex_tot_cutie_capac_2suporti_1h17m.bgcode` | base + lid + 2 holders | 1 h 17 min | 46 g |

For another printer, slice the STLs yourself.

## Renders

`render/*.png` shows the parts with the breadboards, the Nano, the wiring and the band in place.

`render/unde_pui_piezo_antebrat.png` shows where the 2 discs go in the 2-disc build:
- P1 on the extensors, on the back of the forearm;
- P2 on the flexors, on the palm side;
- both 5–8 cm below the elbow.

## Regenerate

```
python src/pod_parts.py .          # STLs + fit check (needs trimesh, manifold3d)
python src/plates.py .             # the 3 plate STLs
blender --background --factory-startup --python src/render_pod.py -- .
python src/annotate.py .
python src/placement_diagram.py .  # the forearm diagram (matplotlib)
```

`render_pod.py` writes the raw renders to `render/raw/`, and `annotate.py` reads them from there. They are not in git (14 MB), so run Blender before `annotate.py`.

To change a size, edit the constants at the top of `src/pod_parts.py` (for example `HEADROOM`, `GAP_X`, `GAP_Y`, `STRAP_W`) and run the commands again.

To slice from the command line with the Prusa system profiles:
1. Flatten them into one config. The CLI's `--printer-profile` fell back to a default printer when we tried it, so we do not use it.
   ```
   python src/flatten_preset.py "C:/Program Files/Prusa3D/PrusaSlicer/resources/profiles/PrusaResearch.ini" mk4s.ini "printer:Original Prusa MK4S HF0.4 nozzle" "print:0.20mm SPEED @MK4S HF0.4" "filament:Prusament PLA @MK4S HF0.4"
   ```
2. Slice:
   ```
   prusa-slicer-console --load mk4s.ini --perimeters 3 --fill-density 20% --center 125,105 --export-gcode --output pod_base_lid.bgcode pod_base_lid_plate.stl
   ```
3. Check that the G-code contains the printer check `M862.3 P "MK4S"`, about 30 lines from the top. To read it, set `binary_gcode = 0` in the ini.
