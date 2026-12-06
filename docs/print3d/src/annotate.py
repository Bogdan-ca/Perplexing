"""Adds Romanian callouts to the Blender renders. Reads render/raw/*.png + anchors.json, writes render/*.png.
Run: python annotate.py <print3d_dir>"""
import json
import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg

D = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
RAW = os.path.join(D, 'render', 'raw')
A = json.load(open(os.path.join(RAW, 'anchors.json')))
dims = json.load(open(os.path.join(D, 'src', 'inplace', 'dims.json')))
g = lambda k: dims[k]

SIZE = (f"exterior {g('LID_OUT_X'):.0f} × {g('LID_OUT_Y'):.0f} × {g('Z_LID'):.0f} mm "
        f"({2 * g('FLANGE_X1'):.0f} mm lățime cu urechile pentru bandă)")

VIEWS = {
    'pod_exploded': {
        'title': 'Cutia pentru cele 2 breadboard-uri (capacul ridicat)',
        'sub': SIZE,
        'labels': [
            ('lid', 'CAPAC: se printează cu susul în jos', (90, 330)),
            ('notch', 'decupaje pentru fire\npe toate cele 4 laturi', (1760, 330)),
            ('bb2', 'breadboard 2: cipurile LM358', (1760, 640)),
            ('piezo', 'firele de la piezo', (1760, 800)),
            ('usb', 'USB: doar când reflashuiești\nArduino-ul', (1760, 1120)),
            ('grove', 'cablul Grove spre ceas', (90, 680)),
            ('slot', 'fantă pentru bandă\n(până la 6 cm lățime)', (90, 1000)),
            ('bb1', 'breadboard 1: Arduino', (90, 1330)),
        ]},
    'pod_cutaway': {
        'title': 'Cutia închisă, tăiată pe jumătate: ce loc rămâne',
        'sub': 'firele și piesele au 24 mm liberi deasupra breadboard-ului',
        'dim': ('bbtop', 'ceil', '24 mm liberi\npentru fire și\nmufe dupont', (430, 470)),
        'labels': [
            ('upright', 'rezistențele în picioare:\n~9 mm înălțime', (1120, 170)),
            ('usb', 'mufa USB trece\nprin decupaj', (1850, 600)),
            ('wall', 'peretele bazei e mai jos decât breadboard-ul:\nfirele trec peste el', (90, 1130)),
            ('bb1', 'breadboard-ul are adeziv pe spate:\nlipește-l pe fundul cutiei', (880, 1330)),
        ]},
    'pod_on_arm': {
        'title': 'Pe antebraț',
        'sub': 'banda trece pe sub cutie și iese prin cele 2 fante',
        'labels': [
            ('band', 'bandă elastică / velcro,\npână la 6 cm lățime, max 5 mm grosime', (1600, 1150)),
            ('piezo', 'firele ies prin decupaje', (1750, 300)),
            ('grove', 'Grove spre ceas', (150, 380)),
            ('pulse', 'senzorul de puls', (150, 1000)),
        ]},
    'piezo_holder': {
        'title': 'Suport pentru piezo (printează 3 + 1 de rezervă)',
        'sub': 'Ø 33 mm, 5.8 mm înălțime. Discul de 27 mm intră cu alama în sus (spre piele), cu firele în canal.',
        'labels': [
            ('ledge', 'treaptă: discul stă\ndoar pe margine', (70, 250)),
            ('cavity', 'gol pentru lipituri', (70, 1060)),
            ('chan', 'canal pentru fire', (520, 1180)),
            ('brass', 'alama spre piele', (980, 230)),
            ('cut_cav', 'în spate e aer:\ndiscul se poate îndoi', (1500, 980)),
            ('back', 'spatele e plat: lipește-l\npe interiorul benzii', (1820, 1180)),
        ],
        'captions': [((360, 1400), 'gol'), ((1200, 1400), 'cu discul pus'), ((2020, 1400), 'tăiat pe jumătate')]},
}

BOX = dict(boxstyle='round,pad=0.45', fc='#1b2030', ec='#7d879c', lw=1.6)
for name, v in VIEWS.items():
    raw = os.path.join(RAW, name + '.png')
    if not os.path.exists(raw):
        continue
    img = mpimg.imread(raw)
    h, w = img.shape[:2]
    fig = plt.figure(figsize=(w / 100, h / 100), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.imshow(img)
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)
    ax.axis('off')
    P = A['views'][name]
    ax.text(70, 70, v['title'], color='white', fontsize=34, fontweight='bold', va='top')
    ax.text(70, 135, v['sub'], color='#aeb6c6', fontsize=22, va='top')
    for key, txt, pos in v['labels']:
        x, y = P[key]
        ax.annotate(txt, xy=(x, y), xytext=pos, color='white', fontsize=21, va='top', bbox=BOX,
                    arrowprops=dict(arrowstyle='-', color='#d6dce8', lw=2.0, shrinkA=0, shrinkB=0))
        ax.plot([x], [y], 'o', ms=11, mfc='#46d482', mec='white', mew=1.5)
    if 'dim' in v:
        a, b, txt, pos = v['dim']
        ax.annotate('', xy=P[b], xytext=P[a], arrowprops=dict(arrowstyle='<|-|>', color='#46d482', lw=3.5, mutation_scale=28))
        ax.text(*pos, txt, color='#46d482', fontsize=24, fontweight='bold', va='top', bbox=dict(boxstyle='round,pad=0.45', fc='#1b2030', ec='#46d482', lw=1.6))
    for (x, y), txt in v.get('captions', []):
        ax.text(x, y, txt, color='#aeb6c6', fontsize=26, ha='center')
    out = os.path.join(D, 'render', name + '.png')
    fig.savefig(out, dpi=100)
    plt.close(fig)
    print('wrote', out)
