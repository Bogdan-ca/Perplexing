"""Draws render/unde_pui_piezo_antebrat.png: where piezo 1 and piezo 2 go on the forearm (2-disc build).

P1 on the extensors (back of the forearm), P2 on the flexors (palm side), both 5-8 cm below the elbow.
Labels are in Romanian, like the other renders. Run: python src/placement_diagram.py <print3d_dir>
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, FancyBboxPatch, Polygon, FancyArrowPatch

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SKIN, EDGE, MUS, BRASS, G, INK, SUB = '#f1d9c6', '#8a6a55', '#e07a6a', '#c9a35a', '#1f9d55', '#1b2030', '#55607a'
L = 250.0  # wrist (x = 0) to elbow (x = L), mm; the drawing is roughly to scale


def half(x):
    """Half-width of the forearm, widest over the muscle bellies near the elbow."""
    return 27 + 15 * (x / L) + 7 * np.exp(-((x - 185) / 45) ** 2)


def arm(ax, thumb_up):
    x = np.linspace(0, L, 200)
    ua = np.linspace(L, 330, 40)  # start of the upper arm
    outline = np.c_[np.r_[x, ua, ua[::-1], x[::-1]],
                    np.r_[half(x), np.full_like(ua, half(L) + 2), -np.full_like(ua, half(L) + 2), -half(x)[::-1]]]
    ax.add_patch(Polygon(outline, fc=SKIN, ec=EDGE, lw=2, zorder=1))
    ax.add_patch(FancyBboxPatch((-95, -40), 95, 80, boxstyle='round,pad=0,rounding_size=18', fc=SKIN, ec=EDGE, lw=2, zorder=2))
    lens = [60, 78, 82, 70] if thumb_up else [70, 82, 78, 60]
    for yy, ln in zip([-30, -10, 10, 30], lens):
        ax.add_patch(FancyBboxPatch((-95 - ln, yy - 8), ln + 10, 16, boxstyle='round,pad=0,rounding_size=8',
                                    fc=SKIN, ec=EDGE, lw=2, zorder=1.5))
    ty = 1 if thumb_up else -1
    ax.add_patch(Polygon([(-20, 30 * ty), (-62, 62 * ty), (-74, 52 * ty), (-45, 22 * ty)], closed=True,
                         fc=SKIN, ec=EDGE, lw=2, zorder=1.4))
    ax.add_patch(FancyBboxPatch((-6, -30), 12, 60, boxstyle='round,pad=0,rounding_size=4', fc='#d9bfae', ec='none', zorder=2.1))
    ax.plot([L, L], [-half(L), half(L)], color=EDGE, lw=2, ls=(0, (6, 4)), zorder=2)
    ax.text(0, -half(0) - 36, 'încheietura', ha='center', va='top', fontsize=15, color=SUB)
    ax.text(L + 40, -half(L) - 14, 'cotul', ha='center', va='top', fontsize=15, color=SUB)


def place(ax, label, how, thumb_up, title, muscle_txt):
    arm(ax, thumb_up)
    ax.add_patch(Ellipse((178, 0), 120, 52, fc=MUS, ec='none', alpha=0.35, zorder=2.5))
    ax.text(178, half(178) + 6, muscle_txt, ha='center', va='bottom', fontsize=13, color='#a5473a', zorder=6)
    cx = L - 65  # disc centre, 65 mm below the elbow
    ax.add_patch(Circle((cx, 0), 13.5, fc=BRASS, ec='#8c6d2c', lw=2, zorder=4))
    ax.add_patch(Circle((cx, 0), 10, fc='#ece8e0', ec='#b9b2a5', lw=1, zorder=4.1))
    ax.add_patch(Circle((cx, 0), 21, fc='none', ec=G, lw=4, zorder=4.2))
    ax.text(cx, 0, label, ha='center', va='center', fontsize=17, fontweight='bold', color=INK, zorder=5)
    y = -half(L) - 46
    ax.add_patch(FancyArrowPatch((cx, y), (L, y), arrowstyle='<|-|>', mutation_scale=18, color=G, lw=2.5))
    ax.plot([cx, cx], [y, -21], color=G, lw=1.5, ls=':')
    ax.plot([L, L], [y, -half(L)], color=G, lw=1.5, ls=':')
    ax.text((cx + L) / 2, y - 6, '5–8 cm\n(4 degete lipite)', ha='center', va='top', fontsize=14, color=G, fontweight='bold')
    ax.text(-265, 148, title, fontsize=22, fontweight='bold', color=INK, va='top')
    ax.text(-265, 120, how, fontsize=15, color=SUB, va='top')
    ax.set_xlim(-270, 340)
    ax.set_ylim(-125, 152)
    ax.set_aspect('equal')
    ax.axis('off')


fig, axs = plt.subplots(3, 1, figsize=(13, 16), gridspec_kw={'height_ratios': [1, 1, 0.45]})
fig.patch.set_facecolor('white')
place(axs[0], 'P1', 'Palma pe masă. Discul stă la mijlocul brațului, pe mușchiul care se umflă când RIDICI degetele.',
      False, 'P1: pe dosul antebrațului', 'mușchii care ridică degetele')
place(axs[1], 'P2', 'Palma în sus. Discul stă la mijlocul părții moi, pe mușchiul care se umflă când STRÂNGI pumnul.',
      True, 'P2: pe partea palmei', 'mușchii care strâng degetele')
ax = axs[2]
ax.axis('off')
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
steps = [('Cum găsești locul exact (1 minut):', 18, 'bold', INK, 'normal', 0.97),
         ('1.  Pune 4 degete lipite sub cot: acolo e zona. Nu la încheietură (acolo sunt doar tendoane).', 16, 'normal', INK, 'normal', 0.78),
         ('2.  Pune cealaltă mână pe braț. Ridică degetele (P1) sau strânge pumnul (P2).\n'
          '     Unde simți că se umflă, acolo pui discul.', 16, 'normal', INK, 'normal', 0.6),
         ('3.  Fă un punct cu pixul. Alama discului spre piele, banda strânsă peste el.', 16, 'normal', INK, 'normal', 0.33),
         ('Mâna dreaptă (cea cu mouse-ul). Cercul verde = locul discului.', 15, 'normal', SUB, 'italic', 0.14)]
for s, fs, fw, c, st, y in steps:
    ax.text(0.02, y, s, fontsize=fs, fontweight=fw, color=c, style=st, va='top', linespacing=1.5)
plt.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01, hspace=0.02)
out = os.path.join(D, 'render', 'unde_pui_piezo_antebrat.png')
fig.savefig(out, dpi=110)
print('wrote', out)
