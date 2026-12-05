import sys
import schemdraw
import schemdraw.elements as elm

out = sys.argv[1]


def txt(xy, s, size=10, ha='left', va='center', font=None, color=None):
    kw = dict(fontsize=size, halign=ha, valign=va)
    if font:
        kw['font'] = font
    if color:
        kw['color'] = color
    return elm.Label().at(xy).label(s, **kw)


def tag_right(at, name, w=2.2, ln=0.8):
    elm.Line().right(ln).at(at)
    elm.Tag(width=w).right().label(name)


def ic(pins_top_to_bottom, size, at, title, anchor=None):
    # schemdraw lists side pins bottom -> top, so reverse
    pins = [elm.IcPin(name=n, side='R', anchorname=a) for n, a in reversed(pins_top_to_bottom)]
    e = elm.Ic(pins=pins, size=size, pinspacing=0.8, leadlen=0.6).right()
    if anchor:
        e = e.anchor(anchor)
    return e.at(at).label(title, loc='top', fontsize=12)


with schemdraw.Drawing(show=False) as d:
    d.config(fontsize=11)

    txt((-1, 9.6), 'MYOSIG forearm band: how everything connects  (v2, 5 Dec 2026)', 16)
    txt((-1, 8.8), 'Everything goes to the Core2. Same name on two tags = connect those two points with a wire.', 11)

    # ---------------- Core2
    core = ic([('3V3', 'V33'), ('5V', 'V5'),
               ('G36  (Port B)', 'P36'), ('G35  (M-Bus)', 'P35'),
               ('G32  (Port A)', 'P32'), ('G33  (Port A)', 'P33'),
               ('G21  SDA (internal I2C)', 'P21'), ('G22  SCL (internal I2C)', 'P22'), ('GND', 'G')],
              (6.4, 8.0), (0, 0), 'M5Stack Core2  (at the wrist)')
    tag_right(core.V33, '3V3', 1.6)
    tag_right(core.V5, '5V', 1.6)
    elm.Line().right(0.8).at(core.G)
    elm.Ground().right()
    txt((core.G[0] + 1.3, core.G[1] - 0.2), '= tag GND', 9)
    tag_right(core.P36, 'PIEZO1')
    tag_right(core.P35, 'PIEZO2')
    tag_right(core.P32, 'PIEZO3')
    tag_right(core.P33, 'PIEZO4')
    tag_right(core.P21, 'SDA', 1.6)
    tag_right(core.P22, 'SCL', 1.6)

    txt((11.2, 7.2),
        'Notes\n'
        '- G32/G33 are Port A pins, used here as analog inputs.\n'
        '  Do NOT start I2C on Port A in firmware.\n'
        '- SDA/SCL = the Core2 internal I2C (G21/G22). Already on it:\n'
        '  AXP192 0x34, touch 0x38, RTC 0x51, MPU6886 0x68.\n'
        '  So: GY-521 -> 0x69 (AD0 to 3V3), ADS1115 -> 0x48.\n'
        '- 5V and 3V3: from the Core2 M-Bus / Grove.\n'
        '  Firmware: M5.Power.setExtOutput(true) on battery.\n'
        '- Where each pin comes out physically (Grove port,\n'
        '  DIP switch, M-Bus header) is still to be checked\n'
        '  on the grey Ext.Port module.\n'
        '- Do not use G34 (Core2 mic) or G25/G26 for analog.', 10, va='top')

    # ---------------- lower row: the sensors
    Y = -3.2
    txt((-1, Y + 1.6), 'Sensors on the forearm band', 13)

    # ADS1115
    ads = ic([('VDD', 'VDD'), ('GND', 'GND'), ('SCL', 'SCL'), ('SDA', 'SDA'),
              ('ADDR', 'ADDR'), ('A0', 'A0'), ('A1', 'A1'), ('A2, A3', 'A23')],
             (2.6, 6.4), (0, Y - 7.5), 'ADS1115\n(TO BUY, ~25 lei)')
    tag_right(ads.VDD, '3V3', 1.6, 0.6)
    tag_right(ads.GND, 'GND', 1.6, 0.6)
    tag_right(ads.SCL, 'SCL', 1.6, 0.6)
    tag_right(ads.SDA, 'SDA', 1.6, 0.6)
    tag_right(ads.ADDR, 'GND', 1.6, 0.6)
    tag_right(ads.A0, 'FSR', 1.6, 0.6)
    tag_right(ads.A1, 'PULSE', 1.8, 0.6)
    txt((ads.A23[0] + 0.3, ads.A23[1]), 'free (spare)', 9)
    txt((0, Y - 8.6), 'ADDR to GND -> address 0x48.', 9, va='top')

    # FSR divider
    fx = 7.5
    elm.Vdd().at((fx, Y - 0.8)).label('3V3')
    elm.ResistorVar().down().at((fx, Y - 0.8)).label('FSR', loc='bottom')
    fn = elm.Dot()
    tag_right(fn.center, 'FSR', 1.6, 0.6)
    elm.Resistor().down().at(fn.center).label('10 kΩ', loc='bottom')
    elm.Ground()
    txt((fx - 1.0, Y - 8.6), 'FSR: press harder ->\nhigher voltage.', 9, va='top')

    # Pulse sensor
    pls = ic([('S', 'S'), ('+', 'P'), ('−', 'M')], (2.0, 2.6), (12.0, Y - 4.2), 'Pulse\nsensor')
    tag_right(pls.S, 'PULSE', 1.8, 0.6)
    tag_right(pls.P, '3V3', 1.6, 0.6)
    tag_right(pls.M, 'GND', 1.6, 0.6)
    txt((12.0, Y - 5.0), 'Read S, +, − on the back\n(wire colours vary).', 9, va='top')

    # GY-521
    gx = 19.0
    gy = ic([('VCC', 'VCC'), ('GND', 'GND'), ('SCL', 'SCL'), ('SDA', 'SDA'), ('AD0', 'AD0')],
            (2.2, 4.0), (gx, Y - 3.2), 'GY-521\n(MPU6050)')
    tag_right(gy.VCC, '3V3', 1.6, 0.6)
    tag_right(gy.GND, 'GND', 1.6, 0.6)
    tag_right(gy.SCL, 'SCL', 1.6, 0.6)
    tag_right(gy.SDA, 'SDA', 1.6, 0.6)
    tag_right(gy.AD0, '3V3', 1.6, 0.6)
    txt((gx, Y - 4.0), 'AD0 to 3V3 -> address 0x69\n(0x68 is taken by the Core2 IMU).\nINT, XDA, XCL: not connected.', 9, va='top')

    # Piezo pointer
    txt((12.0, Y - 7.0),
        'PIEZO1..4: each piezo goes through\n'
        'its own LM358 channel first\n'
        '(see piezo_channel.png).\n'
        'LM358 power: pin 8 -> tag 5V,\n'
        'pin 4 -> GND, 100 nF across them.', 10, va='top')

    d.save(out, dpi=150, transparent=False)
