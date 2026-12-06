# Mini breadboard (170) layout for 3 piezo channels: checked against the schematic (net by net), drawn as 4 build steps,
# together with the Arduino's breadboard and every wire between the two.
# Run: python docs/wiring/src/breadboard_render.py  -> docs/wiring/breadboard/pas1..4.png
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
import breadboard_layout as L

errs, used, parts, jumpers = L.check()
assert not errs, errs

def Y(r):  # rows a..e -> 0..4 ; f..j -> 7..11 (the centre channel is 3 steps wide)
    i = L.ROWS.index(r)
    return i if i < 5 else i + 2
def XY(h): return (h[0], Y(h[1]))

# build list: (step, text, kind, holes) ; holes in the same notation as layout.py
B = [
 ('Alimentare', None),
 (1, 'fir ROȘU: VIN (Arduino) → a3', 'w5', ('a3', 'VIN')),
 (2, 'fir NEGRU: GND (Arduino) → j16', 'wg', ('j16', 'GND')),
 (3, 'fir PORTOCALIU: 3.3V (Arduino) → j9', 'w3', ('j9', '3.3V')),
 (4, 'fir roșu b3 → b12 (5V la al doilea cip)', 'j5', ('b3', 'b12')),
 (5, '100 nF („104”) d3 → g6, peste cipul 1', 'c', ('d3', 'g6')),
 (6, '100 nF („104”) d12 → g15, peste cipul 2', 'c', ('d12', 'g15')),
 (7, 'fir negru h6 → h7', 'jg', ('h6', 'h7')),
 (8, 'fir negru f7 → e7 (peste canal)', 'jg', ('f7', 'e7')),
 (9, 'fir negru j15 → f16', 'jg', ('j15', 'f16')),
 (10, 'fir negru e16 → g16 (peste canal)', 'jg', ('e16', 'g16')),
 (11, 'fir negru d7 → h16 (GND stânga ↔ dreapta)', 'jg', ('d7', 'h16')),
 (12, 'fir d15 → d16 (jumătatea nefolosită a cipului 2)', 'jx', ('d15', 'd16')),
 (13, 'fir c13 → c14 (jumătatea nefolosită a cipului 2)', 'jx', ('c13', 'c14')),
 ('VREF (măsoară 1,6–1,7 V în coloana 8)', None),
 (14, '10 kΩ h8 → h9', 'r', ('h8', 'h9')),
 (15, '10 kΩ i8 → i7', 'r', ('i8', 'i7')),
 (16, '10 µF: + în g8, − (dunga) în g7', 'ce', ('g8', 'g7')),
 (17, 'fir mov f8 → e8 (peste canal)', 'jv', ('f8', 'e8')),
 (18, 'fir mov c8 → g11', 'jv', ('c8', 'g11')),
 ('Canal 1: P1 → A0', None),
 (19, 'Rf 100 kΩ g3 → g4', 'r', ('g3', 'g4')),
 (20, '10 nF („103”) h3 → h4 (opțional)', 'c', ('h3', 'h4')),
 (21, 'Rg (10 kΩ + 10 µF lipite): 10 kΩ în i4, − în i6', 'rg', ('i4', 'i6')),
 (22, '1 MΩ culcat j5 → j8', 'r', ('j5', 'j8')),
 (23, '1 kΩ + fir: i3 → A0 (Arduino)', 'out', ('i3', 'A0')),
 (24, 'P1: roșu (10 kΩ) în g5, negru în i16', 'pz', ('g5', 'i16')),
 ('Canal 2: P2 → A1', None),
 (25, 'Rf 100 kΩ d4 → d5', 'r', ('d4', 'd5')),
 (26, '10 nF („103”) c4 → c5 (opțional)', 'c', ('c4', 'c5')),
 (27, 'Rg (10 kΩ + 10 µF): 10 kΩ în b5, − în b7', 'rg', ('b5', 'b7')),
 (28, '1 MΩ a6 → a8 (în picioare)', 'r', ('a6', 'a8')),
 (29, '1 kΩ + fir: b4 → A1 (Arduino)', 'out', ('b4', 'A1')),
 (30, 'P2: roșu (10 kΩ) în d6, negru în c7', 'pz', ('d6', 'c7')),
 ('Canal 3: P3 → A2', None),
 (31, 'Rf 100 kΩ g12 → g13', 'r', ('g12', 'g13')),
 (32, '10 nF („103”) h12 → h13 (opțional)', 'c', ('h12', 'h13')),
 (33, 'Rg (10 kΩ + 10 µF): 10 kΩ în j13, − în h15', 'rg', ('j13', 'h15')),
 (34, '1 MΩ culcat i14 → i11', 'r', ('i14', 'i11')),
 (35, '1 kΩ + fir: j12 → A2 (Arduino)', 'out', ('j12', 'A2')),
 (36, 'P3: roșu (10 kΩ) în g14, negru în i15', 'pz', ('g14', 'i15')),
]

# every hole in the build list must be exactly the checked layout
on_board = lambda s: s[0] in L.ROWS and s[1:].isdigit()
listed = sorted(L.H(h) for it in B if it[1] is not None for h in it[3] if on_board(h))
checked = sorted(h for h, who in used.items() if not who.startswith('U'))
assert listed == checked, (set(listed) ^ set(checked))

COL = {'w5': '#e53935', 'j5': '#e53935', 'wg': '#222222', 'jg': '#222222', 'w3': '#fb8c00', 'jv': '#8e24aa', 'jx': '#9e9e9e',
       'r': '#c8a165', 'c': '#ff9800', 'ce': '#1e88e5', 'rg': '#6d4c41', 'out': '#2e7d32', 'pz': '#d81b60'}
OFF = {5: (0.0, -0.9), 6: (0.0, -0.9), 11: (0.3, -0.2), 18: (0.4, -0.6), 4: (0, -0.55), 9: (0.55, 0.2), 10: (0.75, 0),
       21: (0, 0.45), 27: (0, -0.45), 33: (0.2, 0.45), 22: (0, 0.5), 34: (0, 0.5), 16: (0, -0.55), 15: (0, 0), 14: (0, -0.5),
       17: (0.5, 0), 28: (0, -0.5)}
PZ_BADGE = {24: (-0.6, 0.55), 30: (-0.6, -0.55), 36: (-0.6, 0.55)}

# ---- breadboard 1: the Arduino, drawn below breadboard 2, seen from the top with the USB to the right.
# Official top view (docs.arduino.cc ABX00069 pinout), USB up: left column D13, 3V3, AREF, A0..A7, +5V, RST, GND, VIN;
# right column D12..D2, GND, RST, RX, TX. Turned 90 deg clockwise (USB right) the left column becomes the top row.
DY = 19.0                                   # vertical offset of breadboard 1 in the drawing
ARD_TOP = ['VIN', 'GND', 'RST', '+5V', 'A7', 'A6', 'A5', 'A4', 'A3', 'A2', 'A1', 'A0', 'AREF', '3V3', 'D13']   # columns 2..16, row d
ARD_BOT = ['TX1', 'RX0', 'RST', 'GND', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10', 'D11', 'D12']   # columns 2..16, row h
TOPCOL = {n: 2 + i for i, n in enumerate(ARD_TOP)}
BOTCOL = {n: 2 + i for i, n in enumerate(ARD_BOT)}
# where each wire from breadboard 2 lands: a free hole in the pin's column, row a
ARD = {'VIN': TOPCOL['VIN'], 'GND': TOPCOL['GND'], '3.3V': TOPCOL['3V3'], 'A0': TOPCOL['A0'], 'A1': TOPCOL['A1'], 'A2': TOPCOL['A2']}
PIN_OF = {'VIN': 'VIN', 'GND': 'GND', '3.3V': '3V3', 'A0': 'A0', 'A1': 'A1', 'A2': 'A2'}
LANE = {'A2': 13.3, 'A0': 13.9, '3.3V': 14.5, 'GND': 15.1, 'VIN': 15.7, 'A1': 16.3}   # horizontal runs between the boards
LEFT = {'VIN': (-2.0, -1.0), 'A1': (-2.6, -1.6)}     # wires leaving the top of breadboard 2 go round its left side
EXT_BADGE = {1: (-1.0, 5.5), 2: (7.0, 15.1), 3: (10.0, 14.5), 23: (5.0, 13.9), 29: (-1.6, 8.5), 35: (11.5, 13.3)}
GROVE = [  # (colour, outline, Arduino column, row, lane x, label) : the cable from the watch, already in place
    ('#e53935', None, TOPCOL['VIN'], 'c', -1.35, 'roșu → VIN'),
    ('#222222', None, TOPCOL['GND'], 'c', -1.10, 'negru → GND'),
    ('#ffffff', '#666666', BOTCOL['TX1'], 'i', -0.85, 'alb → TX1'),
    ('#fdd835', '#9e8600', BOTCOL['RX0'], 'i', -0.60, 'galben → RX0'),
]
PIN_HL = {'VIN': '#e53935', 'GND': '#222222', '3V3': '#fb8c00', 'A0': '#2e7d32', 'A1': '#2e7d32', 'A2': '#2e7d32',
          'TX1': '#ffffff', 'RX0': '#fdd835'}

STAGES, cur = [], None
for it in B:
    if it[1] is None:
        cur = [it[0], []]; STAGES.append(cur)
    else:
        cur[1].append(it)
# power + VREF are one stage
STAGES = [['Etapa 1: alimentare și VREF', STAGES[0][1] + STAGES[1][1]]] + \
         [[f'Etapa {k + 2}: ' + s[0], s[1]] for k, s in enumerate(STAGES[2:])]
TESTS = ['Test: alimentează Arduino-ul (de la ceas sau pe USB, nu ambele). Multimetrul între o gaură liberă din coloana 8 și GND (coloana 16) trebuie să arate 1,6–1,7 V.',
         'Test: LM358 are nevoie de 5V, deci Arduino-ul merge DE LA CEAS (firul roșu în VIN, fără USB la Arduino), iar ceasul pe USB la laptop. Spune-mi și citesc A0: în repaus ~2048; când bați ușor în P1 trebuie să sară.',
         'Test: la fel, pe A1, cu P2.',
         'Test: la fel, pe A2, cu P3.']
ARD_NOTES = [
    'Fiecare pin al Arduino-ului are un șir de găuri legate cu el (aceeași coloană, aceeași jumătate). Firul intră în orice gaură liberă din șirul pinului.',
    'Numele pinilor sunt scrise pe placă. Dacă Arduino-ul tău stă întors (USB în stânga), nu-l muta: caută pinul după nume.',
    'Deja pus, doar verifică: cablul Grove de la ceas. Roșu → VIN și negru → GND (bucata de 2 pini, sus); alb → TX1 și galben → RX0 (bucata de 2 pini, jos).',
    'Nu folosi pinul +5V. Cât timp roșul e în VIN, Arduino-ul NU stă și pe USB.',
]

def plot_wire(ax, pts, col, lw, al, outline=None, z=6):
    xs, ys = zip(*pts)
    if outline:
        ax.plot(xs, ys, color=outline, lw=lw + 1.6, alpha=al, zorder=z, solid_joinstyle='round', solid_capstyle='round')
    ax.plot(xs, ys, color=col, lw=lw, alpha=al, zorder=z + 0.1, solid_joinstyle='round', solid_capstyle='round')

def board(ax, y0, used_holes, hidden_rows=()):
    ax.add_patch(FancyBboxPatch((0.2, y0 - 0.8), 17.6, 12.6, boxstyle='round,pad=0.1', fc='#f5f5f0', ec='#999'))
    ax.add_patch(Rectangle((0.3, y0 + 4.6), 17.4, 1.8, fc='#e0e0da', ec='none'))
    for c in range(1, 18):
        ax.text(c, y0 - 1.25, str(c), ha='center', va='center', fontsize=11, color='#555')
        ax.text(c, y0 + 12.25, str(c), ha='center', va='center', fontsize=11, color='#555')
        for r_ in L.ROWS:
            if r_ in hidden_rows: continue
            ax.add_patch(Rectangle((c - 0.17, y0 + Y(r_) - 0.17), 0.34, 0.34, fc='#444' if (c, r_) in used_holes else '#c4c4c4', ec='none'))
    for r_ in L.ROWS:
        ax.text(-0.15, y0 + Y(r_), r_, ha='center', va='center', fontsize=12, color='#555')
        ax.text(18.15, y0 + Y(r_), r_, ha='center', va='center', fontsize=12, color='#555')

def draw(stage_idx):
    fig = plt.figure(figsize=(20, 23), dpi=100)
    ax = fig.add_axes([0.01, 0.01, 0.6, 0.98])
    ax.set_xlim(-2.2, 18.6); ax.set_ylim(DY + 15.2, -4.6); ax.set_aspect('equal'); ax.axis('off')
    done = [it for s in STAGES[:stage_idx + 1] for it in s[1]]
    ext_done = {it[3][1] for it in done if not on_board(it[3][1])}

    # ---------- breadboard 2 (chips)
    holes = {L.H(h) for it in done for h in it[3] if on_board(h)} | set(L.PINS.values())
    board(ax, 0.0, holes)
    for name, c0 in (('LM358\n#1', 3), ('LM358\n#2', 12)):
        ax.add_patch(FancyBboxPatch((c0 - 0.45, 4.25), 3.9, 2.5, boxstyle='round,pad=0.05', fc='#263238', ec='black', zorder=3))
        ax.add_patch(Circle((c0 - 0.45, 5.5), 0.3, fc='#e0e0da', ec='none', zorder=4))
        ax.text(c0 + 0.45, 5.5, name, color='white', ha='center', va='center', fontsize=8.5, zorder=5)
        for i in range(4):
            ax.text(c0 + i, 6.45, str(i + 1), color='#ffeb3b', ha='center', va='center', fontsize=8, zorder=5)
            ax.text(c0 + i, 4.55, str(8 - i), color='#ffeb3b', ha='center', va='center', fontsize=8, zorder=5)
    ax.text(8.2, -4.0, 'Breadboard 2 (cipurile), văzut de sus: literele a–e sus, coloana 1 în stânga, crestătura cipurilor spre stânga',
            ha='center', fontsize=12.5, weight='bold')

    # ---------- breadboard 1 (Arduino)
    a_holes = {(c, 'd') for c in range(2, 17)} | {(c, 'h') for c in range(2, 17)}
    a_holes |= {(ARD[b], 'a') for b in ext_done} | {(g[2], g[3]) for g in GROVE}
    board(ax, DY, a_holes, hidden_rows='efg')
    ax.add_patch(FancyBboxPatch((1.45, DY + 2.5), 15.1, 7.0, boxstyle='round,pad=0.05', fc='#00838f', ec='#004d52', lw=1.5, zorder=3))
    ax.add_patch(Rectangle((16.45, DY + 5.25), 1.25, 1.5, fc='#b0bec5', ec='#546e7a', lw=1.5, zorder=4))
    ax.text(17.08, DY + 6.0, 'USB', ha='center', va='center', fontsize=8, rotation=90, zorder=5, weight='bold', color='#263238')
    ax.add_patch(Rectangle((2.1, DY + 4.55), 3.3, 2.9, fc='#cfd8dc', ec='#90a4ae', zorder=4))
    ax.text(3.75, DY + 6.0, 'nRF52840', ha='center', va='center', fontsize=8, zorder=5, color='#37474f')
    ax.text(11.0, DY + 6.0, 'Arduino Nano 33\nBLE Sense Rev2', ha='center', va='center', fontsize=10.5, color='white', weight='bold', zorder=5)
    used_pins = {PIN_OF[b] for b in ext_done} | {'TX1', 'RX0', 'VIN', 'GND'}
    for row, names, ytxt, va in (('d', ARD_TOP, DY + 3.45, 'top'), ('h', ARD_BOT, DY + 8.55, 'bottom')):
        for i, n in enumerate(names):
            c = 2 + i
            ax.add_patch(Rectangle((c - 0.2, DY + Y(row) - 0.2), 0.4, 0.4, fc='#d4af37', ec='#7a5f00', zorder=5))
            hl = PIN_HL.get(n) if (n in used_pins and not (n == 'GND' and row == 'h')) else None
            kw = dict(ha='center', va=va, rotation=90, fontsize=8.5 if hl else 7.5, zorder=6, weight='bold' if hl else 'normal')
            if hl:
                light = hl in ('#ffffff', '#fdd835')
                ax.text(c, ytxt, n, color='black' if light else 'white',
                        bbox=dict(boxstyle='round,pad=0.18', fc=hl, ec='black' if light else 'white', lw=0.8), **kw)
            else:
                ax.text(c, ytxt, n, color='#e0f2f1', **kw)
    ax.text(8.2, DY + 13.5, 'Breadboard 1 (Arduino), văzut de sus: USB spre dreapta, pinii A0–A7 spre breadboard-ul 2',
            ha='center', fontsize=12.5, weight='bold')

    # Grove cable from the watch (already there): 2 pins on top (VIN, GND), 2 pins below (TX1, RX0)
    gal = 1.0 if stage_idx == 0 else 0.3
    for row in ('c', 'i'):
        cols = [g[2] for g in GROVE if g[3] == row]
        ax.add_patch(Rectangle((min(cols) - 0.42, DY + Y(row) - 0.3), max(cols) - min(cols) + 0.84, 0.6, fc='#212121' if gal == 1 else '#9e9e9e', ec='none', zorder=8))
    for k, (col, outl, c, row, lx, lab) in enumerate(GROVE):
        y = DY + Y(row) + (-0.12 if k % 2 == 0 else 0.12)
        plot_wire(ax, [(c, DY + Y(row)), (min(g[2] for g in GROVE) - 0.42, y), (lx, y), (lx, DY + 13.0)], col, 3, gal, outline=outl or ('#000' if col == '#222222' else None), z=7)
        ax.add_patch(Circle((c, DY + Y(row)), 0.17, fc=col, ec=outl or 'white', lw=1, zorder=9, alpha=gal))
    ax.text(-0.98, DY + 14.3, 'cablul Grove\n→ ceas (Port C)', ha='center', va='center', fontsize=10, weight='bold', alpha=gal)

    def badge(x, y, n, col):
        ax.add_patch(Circle((x, y), 0.37, fc='white', ec=col, lw=2.2, zorder=10))
        ax.text(x, y, str(n), ha='center', va='center', fontsize=9, weight='bold', zorder=11)

    for it in done:
        n, txt, kind, (a, b) = it
        new = it in STAGES[stage_idx][1]
        al = 1.0 if new else 0.22
        col = COL[kind]
        xa, ya = XY(L.H(a))
        if not on_board(b):           # wire to the Arduino
            xt, yt, lane = ARD[b], DY + Y('a'), LANE[b]
            if ya < 5:
                ytop, xl = LEFT[b]
                pts = [(xa, ya), (xa, ytop), (xl, ytop), (xl, lane), (xt, lane), (xt, yt)]
            else:
                pts = [(xa, ya), (xa, lane), (xt, lane), (xt, yt)]
            plot_wire(ax, pts, col, 3, al)
            for x, y in ((xa, ya), (xt, yt)):
                ax.add_patch(Circle((x, y), 0.17, fc=col, ec='none', zorder=7, alpha=al))
            if kind == 'out':          # the 1 kOhm soldered at the breadboard-2 end
                d = -1 if ya < 5 else 1
                ax.plot([xa, xa], [ya + d * 0.12, ya + d * 0.62], color='#c8a165', lw=7, alpha=al, zorder=7.5, solid_capstyle='butt')
                ax.text(xa + 0.3, ya + d * 0.4, '1k', fontsize=8, va='center', alpha=al, zorder=8, weight='bold')
            if new:
                badge(*EXT_BADGE[n], n, col)
            continue
        xb, yb = XY(L.H(b))
        if kind == 'pz':
            p = (n - 18) // 6
            for (x, y), t in (((xa, ya), f'P{p}+'), ((xb, yb), f'P{p}−')):
                ax.add_patch(Circle((x, y), 0.42, fc=col, ec='white', lw=1.5, zorder=8, alpha=al))
                ax.text(x, y, t, ha='center', va='center', fontsize=7.5, color='white', weight='bold', zorder=9, alpha=al)
            if new:
                dx, dy = PZ_BADGE[n]; badge(xa + dx, ya + dy, n, col)
            continue
        dist = abs(xa - xb) + abs(ya - yb)
        rad = 0.0
        if kind.startswith('j') and dist > 3: rad = 0.22
        if kind == 'rg': rad = 0.35
        if n == 4: rad = -0.12
        lw = 3 if kind.startswith(('j', 'w')) else 5.5
        ax.annotate('', xy=(xb, yb), xytext=(xa, ya), arrowprops=dict(arrowstyle='-', color=col, lw=lw, alpha=al,
                    connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0), zorder=6)
        for x, y in ((xa, ya), (xb, yb)):
            ax.add_patch(Circle((x, y), 0.17, fc=col, ec='none', zorder=7, alpha=al))
        if kind == 'ce':
            ax.text(xa + 0.22, ya - 0.3, '+', fontsize=13, weight='bold', color=col, zorder=9, alpha=al)
        if kind == 'rg':
            ax.text(xb + 0.2, yb - 0.35, '−', fontsize=13, weight='bold', color=col, zorder=9, alpha=al)
        if new:
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            if dist <= 1.01 and ya == yb: my += -0.55 if ya < 5 else 0.55
            dx, dy = OFF.get(n, (0, 0))
            badge(mx + dx, my + dy, n, col)

    # ---------- text on the right
    tx = fig.add_axes([0.62, 0.01, 0.37, 0.98]); tx.axis('off')
    H_IN = 0.98 * fig.get_figheight()
    step = lambda inches: inches / H_IN
    import textwrap
    y = 0.985
    tx.text(0, y, STAGES[stage_idx][0], fontsize=19, weight='bold', va='top'); y -= step(0.55)
    if stage_idx == 0:
        for line in ['Fără curent cât montezi: scoate mufa Grove din ceas.',
                     'Breadboard 2: LM358 #1 în coloanele 3–6, #2 în 12–15,',
                     'peste canalul din mijloc (rândurile e și f), crestătura spre stânga.']:
            tx.text(0, y, line, fontsize=13, va='top'); y -= step(0.3)
        y -= step(0.15)
    for it in STAGES[stage_idx][1]:
        n, txt, kind, _ = it
        tx.text(0.02, y - step(0.11), str(n), fontsize=9.5, weight='bold', ha='center', va='center',
                bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec=COL[kind], lw=2))
        tx.text(0.055, y, txt, fontsize=13.5, va='top'); y -= step(0.36)
    y -= step(0.2)
    for line in textwrap.wrap(TESTS[stage_idx], 60):
        tx.text(0, y, line, fontsize=13, va='top', color='#1b5e20', weight='bold'); y -= step(0.3)

    # notes next to breadboard 1
    y = 1 - (DY - 1.5 + 4.6) / (DY + 15.2 + 4.6)
    tx.text(0, y, 'Breadboard 1: Arduino', fontsize=16, weight='bold', va='top'); y -= step(0.45)
    for note in ARD_NOTES:
        for k, line in enumerate(textwrap.wrap(note, 64)):
            tx.text(0.0 if k == 0 else 0.025, y, ('• ' if k == 0 else '') + line, fontsize=12.5, va='top'); y -= step(0.27)
        y -= step(0.1)
    fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'breadboard', f'pas{stage_idx + 1}.png')
    fig.savefig(fn, facecolor='white'); plt.close(fig)
    return fn

for k in range(len(STAGES)):
    print(draw(k))
