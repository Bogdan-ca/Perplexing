import sys
import schemdraw
import schemdraw.elements as elm

out = sys.argv[1]


def txt(xy, s, size=10, ha='left', va='center', font=None):
    kw = dict(fontsize=size, halign=ha, valign=va)
    if font:
        kw['font'] = font
    return elm.Label().at(xy).label(s, **kw)


with schemdraw.Drawing(show=False) as d:
    d.config(fontsize=12)

    # ---------------- Shared VREF (build once)
    txt((-3.0, 7.0), 'A. Shared VREF  (build ONCE)', 14)
    elm.Vdd().at((0, 3.6)).label('3V3 from Core2')
    elm.Resistor().down().at((0, 3.6)).label('10 kΩ', loc='bottom')
    vref = elm.Dot()
    elm.Line().right(1.0).at(vref.center)
    elm.Tag(width=2.6).right().label('VREF 1.65 V')
    elm.Resistor().down().at(vref.center).label('10 kΩ', loc='bottom')
    elm.Ground()
    elm.Line().left(1.8).at(vref.center)
    elm.Capacitor(polar=True).down().label('10 µF')
    elm.Line().right(1.8)
    txt((-3.0, -4.2), 'VREF goes to the 1 MΩ of\nall 4 piezo channels.', 10)

    # ---------------- One piezo channel
    X = 8.0
    txt((X - 3.0, 7.0), 'B. One piezo channel  (build it 4 times, see table)', 14)
    elm.Crystal().up(2.5).at((X, -0.5)).label('Piezo', loc='bottom')
    elm.Ground().at((X, -0.5))
    txt((X - 0.4, -0.3), 'black wire\n(brass side)', 10, ha='right')
    txt((X - 0.4, 1.7), 'red wire', 10, ha='right')
    elm.Resistor().right().at((X, 2.0)).label('10 kΩ (protection)')
    inp = elm.Dot()
    elm.Resistor().up(2.2).at(inp.center).label('1 MΩ')
    elm.Line().left(0.6)
    elm.Tag(width=1.5).left().label('VREF')

    op = elm.Opamp(leads=True).right().flip().anchor('in2').at(inp.center)
    plus, minus = op.in2, op.in1
    txt((op.out[0] + 0.4, op.out[1] + 2.6), 'LM358 pins:\n half A:  + = 3,  − = 2,  out = 1\n half B:  + = 5,  − = 6,  out = 7\n pin 8 = 5V,  pin 4 = GND', 10, va='top')
    txt((op.center[0] - 0.55, op.center[1]), '½ LM358', 10)

    top, bot = (op.vd, op.vs) if op.vd[1] > op.vs[1] else (op.vs, op.vd)
    elm.Line().up(0.4).at(top)
    elm.Vdd().label('5V  (pin 8)')
    elm.Line().down(0.4).at(bot)
    elm.Ground()
    txt((bot[0] + 0.3, bot[1] - 0.5), 'GND (pin 4)', 9)

    # feedback network
    elm.Line().down(2.6).at(minus)
    n2 = elm.Dot()
    rf = elm.Resistor().right().tox(op.out).label('Rf 100 kΩ')
    elm.Line().up().toy(op.out)
    elm.Line().down(1.6).at(n2.center)
    n3 = elm.Dot()
    elm.Capacitor().right().tox(op.out).label('10 nF (optional)', loc='bottom')
    elm.Line().up().toy(rf.end)
    elm.Resistor().down().at(n3.center).label('Rg 10 kΩ', loc='bottom')
    elm.Capacitor(polar=True).down().label('10 µF', loc='bottom')
    elm.Ground()

    elm.Dot().at(op.out)
    elm.Line().right(1.2).at(op.out)
    elm.Resistor().right().label('1 kΩ')
    elm.Tag(width=3.6).right().label('Core2 pin (table)')

    notes = (
        'Channel   Piezo position         LM358 half          Core2 pin\n'
        'Piezo 1   top of forearm, A      U1 A (out1 -2 +3)   G36 (Port B)\n'
        'Piezo 2   top of forearm, B      U1 B (out7 -6 +5)   G35 (M-Bus)\n'
        'Piezo 3   palm side, A           U2 A (out1 -2 +3)   G32 (Port A)\n'
        'Piezo 4   palm side, B           U2 B (out7 -6 +5)   G33 (Port A)\n'
        '\n'
        'Gain = 1 + Rf/Rg = 11. At rest the output sits at 1.65 V (middle of the ADC).\n'
        'Each LM358 chip: pin 8 -> 5V, pin 4 -> GND, 100 nF between pin 8 and pin 4.\n'
        'Never wire a piezo straight to the Core2: a hard tap makes tens of volts.\n'
        'Electrolytic 10 µF: the + leg goes UP (towards VREF / Rg), the - leg to GND.'
    )
    txt((-3.0, -9.6), notes, 11, va='top', font='monospace')

    d.save(out, dpi=160, transparent=False)
