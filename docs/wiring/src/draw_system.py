# PERPLEX system block diagram: sensors -> front end -> hub -> Core2 -> laptop -> server/site/chain
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

out = sys.argv[1]
fig, ax = plt.subplots(figsize=(21.5, 10.5), dpi=150)
ax.set_xlim(0, 214)
ax.set_ylim(0, 105)
ax.axis('off')

C_SENS = '#fde9c9'
C_AFE = '#fff6d6'
C_HUB = '#d8ecf7'
C_CORE = '#dff3e3'
C_PC = '#ece3f6'
C_GRP = '#f4f4f4'


def box(x, y, w, h, title, body='', fc='#fff', tsize=12, bsize=9.5, ec='#333', lw=1.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.4,rounding_size=1.6', fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h - 2.2, title, ha='center', va='top', fontsize=tsize, weight='bold')
    if body:
        ax.text(x + w / 2, y + h - 5.6, body, ha='center', va='top', fontsize=bsize, linespacing=1.35)


def group(x, y, w, h, label):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.6,rounding_size=2.5', fc=C_GRP, ec='#999',
                                lw=1.2, ls='--'))
    ax.text(x + 1.5, y + h + 0.4, label, ha='left', va='bottom', fontsize=13, weight='bold', color='#444')


def arrow(p0, p1, label='', color='#222', lw=1.8, both=False, lpos=0.5, loff=(0, 1.4), lsize=9.5, ha='center'):
    st = '<|-|>' if both else '-|>'
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=st, mutation_scale=16, color=color, lw=lw, zorder=5))
    if label:
        lx = p0[0] + (p1[0] - p0[0]) * lpos + loff[0]
        ly = p0[1] + (p1[1] - p0[1]) * lpos + loff[1]
        ax.text(lx, ly, label, ha=ha, va='bottom', fontsize=lsize, color=color, zorder=6)


ax.text(2, 103, 'PERPLEX: how the hardware works (wiring v5, 5 Dec 2026)', fontsize=18, weight='bold', va='top')
ax.text(2, 98.6, 'Muscle sensors on the forearm band → sensor hub on the band → Core2 watch judges and signs '
        '→ laptop app relays → verifier, site and chain check.', fontsize=11, va='top', color='#333')

# ---------------- band
group(2, 6, 84, 86, 'FOREARM BAND  (5–8 cm below the elbow)')
box(5, 70, 31, 17, '4 × piezo disc', 'MMG: muscle vibration\n2 extensors (top), 2 flexors (palm)\npassive, no supply', C_SENS)
box(5, 47, 31, 18, '4 × LM358 channel', 'protection 10 kΩ, bias to VREF\ngain ×11, pass band ~8–160 Hz\noutput centred at 1.65 V', C_AFE)
box(5, 27, 31, 15, 'FSR + 10 kΩ divider', 'FMG: muscle bulge / grip\non a printed bump, palm side', C_SENS)
box(5, 9, 31, 14, 'Pulse (A7)  ·  Flex (A4)', 'pulse: live wearer, palm side\nflex: finger bend (training label)', C_SENS)
box(45, 27, 38, 60, 'Arduino Nano 33\nBLE Sense Rev2  (hub)',
    '\n\nA0–A3  piezo 1–4\nA6  FSR      A7  pulse\nA4  flex (finger, 47 kΩ divider)\n'
    'onboard BMI270 IMU (forearm motion)\n\nsamples 7 analog channels at 1 kHz\nIMU at 100 Hz\ntimestamps (µs)\n'
    'packs 10 ms frames + CRC\nno radio, no decisions', C_HUB, bsize=10)
box(45, 9, 38, 13, 'VREF 1.65 V  +  3.3 V rail', 'from the hub 3.3 V pin\nfeeds VREF (LM358 bias), FSR, pulse, flex', C_AFE)
arrow((20.5, 70), (20.5, 65.5))
arrow((36.4, 56), (44.6, 60), 'A0–A3', lpos=0.45)
arrow((36.4, 34.5), (44.6, 40), 'A6', lpos=0.45)
arrow((36.4, 16), (44.6, 30), 'A7, A4', lpos=0.4)

# ---------------- grove cable
arrow((83.6, 64), (100.4, 64), 'Grove cable\n→ Port C\nTX/RX crossed\n460 800 baud\n162 B / 10 ms', both=True,
      lpos=0.5, loff=(0, 1.2), lsize=9)
arrow((100.4, 46), (83.6, 46), '5 V → VIN\nGND\n~30 mA (est.)', color='#b30000', lpos=0.5, loff=(0, 1.0), lsize=9)

# ---------------- watch
group(99, 6, 44, 86, 'WRIST: M5Stack Core2 watch')
box(102, 40, 38, 47, 'Core2 (ESP32)  = the judge',
    '\n\nfuses muscle + motion + pulse\nbinds each mouse / click / key event\n'
    '(muscle fires 40–250 ms BEFORE a click;\nmotion MATCHES the cursor)\n\nmuscle key unlock (fuzzy extractor)\n'
    'signs a page every ~1 s (ECDSA P-256)\n\nscreen: HUMAN ✓/✗  OWNER ✓/✗\nvibrates on unbound input',
    C_CORE, bsize=9.8)
box(102, 9, 38, 25, 'Power', 'LiPo 700 mAh in the watch base\nAXP192: 5 V on the Grove port\n'
    '(firmware: setExtOutput(true))\nMPU6886 IMU at the wrist\n(needs the Core2_Ext bottom: check)', '#fde2e2')
arrow((121, 34.6), (121, 39.4), '', color='#b30000')

# ---------------- laptop and beyond
group(150, 44, 62, 48, 'LAPTOP')
box(153, 62, 56, 25, 'Tauri app (Rust)', 'OS-wide mouse / trackpad / key hooks\nreads the "injected" flag\n'
    'sends events to the band, relays signed pages\nfails closed', C_PC)
arrow((140.4, 72), (152.6, 72), 'BLE (CBOR)\nevents ↔ pages', both=True, lpos=0.5, loff=(0, 1.2), lsize=9)
box(172, 47, 37, 11, 'Mouse · trackpad · keys', 'the inputs we prove came from this arm', '#ffffff', tsize=11, bsize=9)
arrow((190.5, 58.4), (190.5, 61.6))
box(153, 22, 26, 15, 'Verifier server', 'checks signatures, chain,\nnonce, cross-match', C_PC, bsize=9)
box(183, 22, 26, 15, 'Exam site + SDK', 'gets a signed verdict\ncan re-check itself', C_PC, bsize=9)
box(153, 4, 56, 12, 'Base Sepolia', 'device registry + Merkle root of pages every ~1 min\nnever biometrics on-chain', C_PC, bsize=9)
arrow((160, 61.6), (160, 37.4), 'signed\npages', lpos=0.55, loff=(1.2, 0), ha='left', lsize=9)
arrow((179.4, 29.5), (182.6, 29.5), both=True)
arrow((166, 21.6), (166, 16.4))

ax.text(2, 1.2, 'Raw muscle signals never leave the band and the laptop (except a consented training mode). '
        'Numbers marked "est." are estimates, to be measured.', fontsize=9.5, color='#555')
fig.savefig(out, bbox_inches='tight', facecolor='white')
print('ok')
