"""Mini breadboard (170 points) layout for 3 piezo channels, checked against the schematic, then drawn."""
import sys
ROWS = 'abcdefghij'
TOP = set('abcde')

def strip(h):
    c, r = h
    return (c, 'T' if r in TOP else 'B')

def H(s):  # 'c4' style -> (col,row): 'g5' = column 5 row g
    return (int(s[1:]), s[0])

# ---- chips: notch on the left. pins 1-4 on row f (left->right), pins 8-5 on row e (left->right)
def chip(name, c0):
    pins = {}
    for i in range(4):
        pins[f'{name}.{i+1}'] = (c0 + i, 'f')
        pins[f'{name}.{8-i}'] = (c0 + i, 'e')
    return pins

PINS = {}
PINS.update(chip('U1', 3))
PINS.update(chip('U2', 12))

# ---- parts: (label, kind, holeA, holeB, netA, netB, mount)  mount: 'v' upright/adjacent, 'lay' flat (covers holes in between), 'flex'
# holeB may be None for parts whose other end leaves the board (ext).
P = [
 # channel A (U1 half A: out 1, in- 2, in+ 3)
 ('Rf 100k',   'R', 'g3', 'g4', 'OUT_A', 'INN_A', 'v'),
 ('10nF',      'C', 'h3', 'h4', 'OUT_A', 'INN_A', 'v'),
 ('1k + fir A0','EXT', 'i3', None, 'OUT_A', 'A0', 'ext'),
 ('Rg 10k+10uF','RG', 'i4', 'i6', 'INN_A', 'GND', 'flex'),
 ('P1 rosu',   'PZ', 'g5', None, 'INP_A', 'piezo', 'ext'),
 ('1M',        'R', 'j5', 'j8', 'INP_A', 'VREF', 'lay'),
 # channel B (U1 half B: out 7, in- 6, in+ 5)
 ('Rf 100k',   'R', 'd4', 'd5', 'OUT_B', 'INN_B', 'v'),
 ('10nF',      'C', 'c4', 'c5', 'OUT_B', 'INN_B', 'v'),
 ('1k + fir A1','EXT', 'b4', None, 'OUT_B', 'A1', 'ext'),
 ('Rg 10k+10uF','RG', 'b5', 'b7', 'INN_B', 'GND', 'flex'),
 ('P2 rosu',   'PZ', 'd6', None, 'INP_B', 'piezo', 'ext'),
 ('1M',        'R', 'a6', 'a8', 'INP_B', 'VREF', 'lay'),
 # channel C (U2 half A)
 ('Rf 100k',   'R', 'g12', 'g13', 'OUT_C', 'INN_C', 'v'),
 ('10nF',      'C', 'h12', 'h13', 'OUT_C', 'INN_C', 'v'),
 ('1k + fir A2','EXT', 'j12', None, 'OUT_C', 'A2', 'ext'),
 ('Rg 10k+10uF','RG', 'j13', 'h15', 'INN_C', 'GND', 'flex'),
 ('P3 rosu',   'PZ', 'g14', None, 'INP_C', 'piezo', 'ext'),
 ('1M',        'R', 'i14', 'i11', 'INP_C', 'VREF', 'lay'),
 # piezo blacks
 ('P1 negru',  'PZ', 'i16', None, 'GND', 'piezo', 'ext'),
 ('P2 negru',  'PZ', 'c7', None, 'GND', 'piezo', 'ext'),
 ('P3 negru',  'PZ', 'i15', None, 'GND', 'piezo', 'ext'),
 # VREF divider
 ('10k',       'R', 'h8', 'h9', 'VREF', '3V3', 'v'),
 ('10k',       'R', 'i8', 'i7', 'VREF', 'GND', 'v'),
 ('10uF',      'CE', 'g8', 'g7', 'VREF', 'GND', 'v'),
 # decoupling, diagonal over each chip: pin 8 -> pin 4
 ('100nF',     'C', 'd3', 'g6', '5V', 'GND', 'flex'),
 ('100nF',     'C', 'd12', 'g15', '5V', 'GND', 'flex'),
 # wires from the hub
 ('5V (VIN)',  'EXT', 'a3', None, '5V', 'hub', 'ext'),
 ('3V3',       'EXT', 'j9', None, '3V3', 'hub', 'ext'),
 ('GND',       'EXT', 'j16', None, 'GND', 'hub', 'ext'),
]
# jumpers: (holeA, holeB)
J = [
 ('h6', 'h7'),    # U1 GND strip -> GND strip 7 (bottom)
 ('f7', 'e7'),    # GND bottom 7 -> GND top 7
 ('f8', 'e8'),    # VREF bottom 8 -> VREF top 8
 ('c8', 'g11'),   # VREF top 8 -> VREF strip 11 (bottom)
 ('b3', 'b12'),   # 5V U1 pin 8 -> U2 pin 8
 ('j15', 'f16'),  # U2 GND -> GND strip 16 (bottom)
 ('d7', 'h16'),   # left GND -> right GND
 ('c13', 'c14'),  # U2 half B unused: in- to out (follower)
 ('d15', 'd16'),  # U2 half B unused: in+ to GND (top 16)
 ('e16', 'g16'),  # GND top 16 -> GND bottom 16
]
# expected nets of the chip pins
CHIPNET = {'U1.1':'OUT_A','U1.2':'INN_A','U1.3':'INP_A','U1.4':'GND','U1.8':'5V','U1.7':'OUT_B','U1.6':'INN_B','U1.5':'INP_B',
           'U2.1':'OUT_C','U2.2':'INN_C','U2.3':'INP_C','U2.4':'GND','U2.8':'5V','U2.7':'U2B','U2.6':'U2B','U2.5':'GND'}

def check():
    errs = []
    used = {}
    def use(h, who):
        if h in used: errs.append(f'hole {h} used twice: {used[h]} and {who}')
        used[h] = who
    for p, h in PINS.items(): use(h, p)
    parts = []
    for lab, kind, a, b, na, nb, mount in P:
        ha = H(a); hb = H(b) if b else None
        use(ha, lab); 
        if hb: use(hb, lab)
        parts.append((lab, kind, ha, hb, na, nb, mount))
    jumpers = [(H(a), H(b)) for a, b in J]
    for a, b in jumpers: use(a, 'jumper'); use(b, 'jumper')
    # covered holes under flat parts
    for lab, kind, ha, hb, na, nb, mount in parts:
        if mount == 'lay':
            if ha[1] != hb[1]: errs.append(f'{lab}: flat part must stay in one row')
            lo, hi = sorted([ha[0], hb[0]])
            for c in range(lo + 1, hi):
                if (c, ha[1]) in used: errs.append(f'{lab} lies over used hole {(c, ha[1])} ({used[(c, ha[1])]})')
        if mount == 'v' and hb and abs(ha[0]-hb[0]) + abs(ROWS.index(ha[1])-ROWS.index(hb[1])) > 1:
            errs.append(f'{lab}: upright part spans more than 1 step {ha}->{hb}')
    # connectivity: union-find on strips
    par = {}
    def f(x):
        par.setdefault(x, x)
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    def u(a, b): par[f(a)] = f(b)
    for a, b in jumpers: u(strip(a), strip(b))
    term = []  # (node, expected net, who)
    for p, h in PINS.items(): term.append((f(strip(h)), CHIPNET[p], p))
    for lab, kind, ha, hb, na, nb, mount in parts:
        term.append((f(strip(ha)), na, lab + ' end1'))
        if hb: term.append((f(strip(hb)), nb, lab + ' end2'))
    bynet, bynode = {}, {}
    for node, net, who in term:
        bynet.setdefault(net, set()).add(node)
        bynode.setdefault(node, set()).add(net)
    for net, nodes in bynet.items():
        if len(nodes) > 1: errs.append(f'net {net} is split over {len(nodes)} groups')
    for node, nets in bynode.items():
        if len(nets) > 1: errs.append(f'short: nets {sorted(nets)} meet at {node}')
    # every strip with something in it must belong to a known net
    return errs, used, parts, jumpers

if __name__ == '__main__':
    errs, used, parts, jumpers = check()
    print('\n'.join(errs) if errs else 'OK: every net connected, no shorts, no hole used twice, no part lying over a used hole')
    # free holes per strip
    cnt = {}
    for h in used: cnt[strip(h)] = cnt.get(strip(h), 0) + 1
    print('holes used per strip:', sorted(((k, v) for k, v in cnt.items()), key=lambda x: (x[0][1], x[0][0])))
