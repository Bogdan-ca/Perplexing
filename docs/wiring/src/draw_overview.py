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


def ic(pins_top_to_bottom, size, at, title, side='R', anchor=None):
    # schemdraw lists side pins bottom -> top, so reverse
    pins = [elm.IcPin(name=n, side=side, anchorname=a) for n, a in reversed(pins_top_to_bottom)]
    e = elm.Ic(pins=pins, size=size, pinspacing=0.8, leadlen=0.6).right()
    if anchor:
        e = e.anchor(anchor)
    return e.at(at).label(title, loc='top', fontsize=12)


with schemdraw.Drawing(show=False) as d:
    d.config(fontsize=11)

    txt((-12, 11.4), 'MYOSIG forearm band: how everything connects  (v4, 5 Dec 2026)', 16)
    txt((-12, 10.6), 'Arduino Nano 33 BLE Sense Rev2 = sensor hub on the band. Same name on two tags = connect those two points with a wire.', 11)

    # ---------------- Nano ESP32 hub
    lp = [('VIN (5V in)', 'VBUS'), ('GND', 'GNDL'), ('RX0  (D0)', 'RX'), ('TX1  (D1)', 'TX')]
    rp = [('3.3V', 'V33'), ('A0', 'A0'), ('A1', 'A1'), ('A2', 'A2'), ('A3', 'A3'),
          ('A6', 'A6'), ('A7', 'A7'), ('A4  (SDA)', 'A4'), ('A5  (SCL)', 'A5')]
    pins = [elm.IcPin(name=n, side='L', anchorname=a) for n, a in reversed(lp)]
    pins += [elm.IcPin(name=n, side='R', anchorname=a) for n, a in reversed(rp)]
    hub = elm.Ic(pins=pins, size=(5.6, 8.0), pinspacing=0.8, leadlen=0.7).right().at((0, 0)).label(
        'Arduino Nano 33 BLE Sense Rev2\n(nRF52840, 3.3 V, pins NOT 5 V tolerant)\nSENSOR HUB on the band', loc='top', fontsize=12)
    tag_right(hub.V33, '3V3', 1.6)
    tag_right(hub.A0, 'PIEZO1')
    tag_right(hub.A1, 'PIEZO2')
    tag_right(hub.A2, 'PIEZO3')
    tag_right(hub.A3, 'PIEZO4')
    tag_right(hub.A6, 'FSR')
    tag_right(hub.A7, 'PULSE')
    tag_right(hub.A4, 'SDA', 1.6)
    tag_right(hub.A5, 'SCL', 1.6)

    # ---------------- Core2 Port C, pins aligned with the hub's left pins
    cp = [('5V', 'V5'), ('GND', 'G'), ('G14 (TX)', 'TX'), ('G13 (RX)', 'RX')]
    core = elm.Ic(pins=[elm.IcPin(name=n, side='R', anchorname=a) for n, a in reversed(cp)],
                  size=(3.4, 4.2), pinspacing=0.8, leadlen=0.5).right().anchor('V5').at(
                  (hub.VBUS[0] - 8.0, hub.VBUS[1])).label(
        'M5Stack Core2\n(at the wrist)\nPort C, blue Grove', loc='top', fontsize=12)
    elm.Line().at(core.V5).to(hub.VBUS).color('red')
    elm.Line().at(core.G).to(hub.GNDL)
    elm.Line().at(core.TX).to(hub.RX).color('goldenrod')
    elm.Line().at(core.RX).to(hub.TX).color('gray')
    txt((core.V5[0] + 0.2, core.V5[1] + 0.22), 'red', 9, color='red')
    txt((core.G[0] + 0.2, core.G[1] + 0.22), 'black', 9)
    txt((core.TX[0] + 0.2, core.TX[1] + 0.22), 'yellow or white*', 9, color='goldenrod')
    txt((core.RX[0] + 0.2, core.RX[1] + 0.22), 'white or yellow*', 9, color='gray')
    dv = elm.Dot().at((hub.VBUS[0] - 1.6, hub.VBUS[1]))
    elm.Line().up(1.0).at(dv.center)
    elm.Tag(width=1.6).up().label('5V')

    txt((-12, -2.0),
        'One Grove cable, Core2 Port C -> hub: red = 5V, black = GND, the two signal wires cross over\n'
        '(Core2 TX -> hub RX0, Core2 RX -> hub TX1). * Grove colour of G13/G14 not verified: if no data arrives,\n'
        'swap the pins in firmware. Core2 firmware: M5.Power.setExtOutput(true) so Grove 5V stays on.\n'
        'Unplug the red 5V wire while the hub is on its own USB cable (programming).' + '\n'
        'Never put 5 V on an A/D pin of the hub. The hub has its own IMU (BMI270) and PDM mic on board.', 10, va='top')

    # ---------------- lower row: the sensors
    Y = -6.4
    txt((-12, Y + 0.6), 'Sensors on the forearm band', 13)

    # FSR divider
    fx = -10.5
    elm.Vdd().at((fx, Y - 0.8)).label('3V3')
    elm.ResistorVar().down().at((fx, Y - 0.8)).label('FSR', loc='bottom')
    fn = elm.Dot()
    tag_right(fn.center, 'FSR', 1.6, 0.6)
    elm.Resistor().down().at(fn.center).label('10 kΩ', loc='bottom')
    elm.Ground()
    txt((fx - 1.0, Y - 8.6), 'FSR: press harder ->\nhigher voltage.', 9, va='top')

    # Pulse sensor
    pls = ic([('S', 'S'), ('+', 'P'), ('−', 'M')], (2.0, 2.6), (-5.5, Y - 4.2), 'Pulse\nsensor')
    tag_right(pls.S, 'PULSE', 1.8, 0.6)
    tag_right(pls.P, '3V3', 1.6, 0.6)
    tag_right(pls.M, 'GND', 1.6, 0.6)
    txt((-5.5, Y - 5.0), 'Read S, +, − on the back\n(wire colours vary).', 9, va='top')

    # GY-521
    gx = 1.5
    gy = ic([('VCC', 'VCC'), ('GND', 'GND'), ('SCL', 'SCL'), ('SDA', 'SDA'), ('AD0', 'AD0')],
            (2.2, 4.0), (gx, Y - 3.2), 'GY-521 (optional)\n(MPU6050)')
    tag_right(gy.VCC, '3V3', 1.6, 0.6)
    tag_right(gy.GND, 'GND', 1.6, 0.6)
    tag_right(gy.SCL, 'SCL', 1.6, 0.6)
    tag_right(gy.SDA, 'SDA', 1.6, 0.6)
    txt((gy.AD0[0] + 0.3, gy.AD0[1]), 'not connected', 9)
    txt((gx, Y - 4.0), 'Optional: the hub already has a BMI270 IMU.\nOn A4/A5 -> address 0x68. INT, XDA, XCL: n.c.', 9, va='top')

    # Piezo pointer
    txt((8.5, Y - 0.2),
        'PIEZO1..4: each piezo goes through its own\n'
        'LM358 channel first (see piezo_channel.png).\n\n'
        'LM358 U1 + U2 power: pin 8 -> tag 5V,\n'
        'pin 4 -> GND, 100 nF between pins 8 and 4.\n\n'
        'VREF (1.65 V) is made from the hub 3V3.\n\n'
        'GND tag = the hub GND = Core2 GND.', 10, va='top')

    d.save(out, dpi=150, transparent=False)
