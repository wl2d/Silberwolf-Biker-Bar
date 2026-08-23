#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Silberwolf Bikerbar — Bildwelt.

Erzeugt die Illustrationen unter img/ aus Primitiven. Die Sprache folgt
der Design-Vorlage: helle Leinwand, ein Motiv frei gestellt, Konturen in
Tiefschwarz, genau ein warmer Clay-Ton je Bild. Kein Schlagschatten.

    python3 _make_images.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'img'
OUT.mkdir(exist_ok=True)

INK   = '#000d10'
CLAY  = '#bc7155'
ASH   = '#8e8e95'
PEB   = '#d5d3d4'
WHITE = '#ffffff'

# ---------------------------------------------------------------- Primitive
def g(*kids, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    return f'<g{at}>' + ''.join(kids) + '</g>'

def path(d, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    return f'<path d="{d}"{at}/>'

def circ(cx, cy, r, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    return f'<circle cx="{cx}" cy="{cy}" r="{r}"{at}/>'

def ell(cx, cy, rx, ry, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{at}/>'

def rect(x, y, w, h, r=0, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    rr = f' rx="{r}"' if r else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}"{rr}{at}/>'

def line(x1, y1, x2, y2, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{at}/>'

def poly(pts, **a):
    at = ''.join(f' {k.replace("_","-")}="{v}"' for k, v in a.items())
    p = ' '.join(f'{x},{y}' for x, y in pts)
    return f'<polygon points="{p}"{at}/>'

STROKE = dict(fill='none', stroke=INK, stroke_width=7,
              stroke_linecap='round', stroke_linejoin='round')

def S(w=7, **over):
    d = dict(STROKE); d['stroke_width'] = w; d.update(over); return d


def frame(w, h, body, ground='sky', grain=True):
    """Leinwand + Bodenlinie + Motiv. ground=None laesst den Grund weg —
    fuer Hero-Motive, die frei ueber dem Seitenverlauf stehen."""
    if ground is None:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
                f'width="{w}" height="{h}" role="img" fill="none">{body}</svg>')
    grounds = {
        'sky':    ('#dfe7ec', '#f3efe9'),
        'cream':  ('#f0ece6', '#faf7f3'),
        'stone':  ('#e6e7e8', '#f6f5f3'),
        'dusk':   ('#d8dee4', '#efe9e2'),
    }
    a, b = grounds[ground]
    dots = ''
    if grain:
        pts = []
        seed = w * 7919 + h * 104729
        for i in range(46):
            seed = (seed * 1103515245 + 12345) % 2147483647
            x = seed % w
            seed = (seed * 1103515245 + 12345) % 2147483647
            y = seed % h
            pts.append(circ(x, y, 2, fill=ASH, opacity='0.20'))
        dots = ''.join(pts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img">'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/>'
        f'</linearGradient></defs>'
        f'{rect(0, 0, w, h, fill="url(#bg)")}{dots}{body}</svg>'
    )


def write(name, svg):
    (OUT / f'{name}.svg').write_text(svg, encoding='utf-8')


# ---------------------------------------------------------------- Bausteine
def flames(cx, base, scale=1.0, clay=True):
    s = scale
    f1 = path(f'M{cx} {base} c {-60*s} {-40*s} {-70*s} {-110*s} {-14*s} {-160*s} '
              f'c {-8*s} {40*s} {18*s} {52*s} {30*s} {30*s} '
              f'c {26*s} {46*s} {70*s} {60*s} {40*s} {130*s} Z',
              fill=CLAY if clay else 'none', stroke=INK, stroke_width=6,
              stroke_linejoin='round')
    f2 = path(f'M{cx+58*s} {base} c {-34*s} {-24*s} {-40*s} {-64*s} {-6*s} {-92*s} '
              f'c {-4*s} {24*s} {12*s} {30*s} {18*s} {16*s} '
              f'c {14*s} {26*s} {40*s} {36*s} {22*s} {76*s} Z',
              fill='none', stroke=INK, stroke_width=6, stroke_linejoin='round')
    return f1 + f2


def smoke(x, y, n=3, w=6):
    out = []
    for i in range(n):
        dx = i * 46
        out.append(path(f'M{x+dx} {y} c 26 -34 -26 -62 0 -96 c 24 -32 -22 -56 2 -86',
                        **S(w, stroke=ASH, opacity='0.75')))
    return ''.join(out)


def stringlights(x1, x2, y, sag=70, n=9):
    mid = (x1 + x2) / 2
    wire = path(f'M{x1} {y} Q{mid} {y+sag} {x2} {y}', **S(4, stroke=INK))
    bulbs = []
    for i in range(1, n):
        t = i / n
        bx = x1 + (x2 - x1) * t
        by = y + sag * 2 * t * (1 - t) * 2
        bulbs.append(line(bx, by, bx, by + 16, **S(3)))
        bulbs.append(circ(bx, by + 26, 9, fill=CLAY if i % 3 == 0 else WHITE,
                          stroke=INK, stroke_width=3.5))
    return wire + ''.join(bulbs)


def plate(cx, cy, r):
    return (ell(cx, cy, r, r * 0.30, fill=WHITE, stroke=INK, stroke_width=7) +
            ell(cx, cy, r * 0.74, r * 0.21, fill='none', stroke=PEB, stroke_width=5))


def steak(cx, cy, w=210, clay=True):
    h = w * 0.55
    body = path(f'M{cx-w/2} {cy} c {-6} {-46} {36} {-72} {w*0.30} {-64} '
                f'c {40} {-26} {w*0.46} {-14} {w*0.44} {26} '
                f'c {14} {40} {-24} {70} {-w*0.42} {62} '
                f'c {-52} {16} {-w*0.44} {-6} {-w*0.32} {-24} Z',
                fill=CLAY if clay else WHITE, stroke=INK, stroke_width=7,
                stroke_linejoin='round')
    marks = ''.join(line(cx - 58 + i * 40, cy - 26 + i * 6, cx - 26 + i * 40,
                         cy + 24 + i * 6, **S(6, stroke=INK, opacity='0.65'))
                    for i in range(3))
    bone = path(f'M{cx+w*0.40} {cy-30} c 26 -6 30 34 4 30', **S(6))
    return body + marks + bone


def glass(cx, base, w=88, h=140, fill_ratio=0.55, clay=True):
    top = base - h
    body = path(f'M{cx-w/2} {top} L{cx-w/2+8} {base} L{cx+w/2-8} {base} L{cx+w/2} {top} Z',
                fill=WHITE, stroke=INK, stroke_width=7, stroke_linejoin='round')
    fy = base - h * fill_ratio
    liq = path(f'M{cx-w/2+ (w*0.09)} {fy} L{cx-w/2+8} {base} L{cx+w/2-8} {base} '
               f'L{cx+w/2-(w*0.09)} {fy} Z',
               fill=CLAY if clay else PEB, stroke='none')
    rim = line(cx - w/2, top, cx + w/2, top, **S(7))
    return body + liq + rim


def bed(x, y, w=430, clay=True):
    h = w * 0.42
    frame_ = path(f'M{x} {y+h} L{x} {y+h*0.42} L{x+w} {y+h*0.42} L{x+w} {y+h}',
                  **S(8))
    mattress = rect(x + 10, y + h * 0.42 - 46, w - 20, 46, 10,
                    fill=WHITE, stroke=INK, stroke_width=7)
    quilt = path(f'M{x+10} {y+h*0.42-46} L{x+w*0.52} {y+h*0.42-46} '
                 f'L{x+w*0.52} {y+h*0.42} L{x+10} {y+h*0.42} Z',
                 fill=CLAY if clay else PEB, stroke=INK, stroke_width=6)
    pillow = rect(x + 34, y + h * 0.42 - 86, 118, 46, 16,
                  fill=WHITE, stroke=INK, stroke_width=6)
    head = path(f'M{x} {y+h*0.42} L{x} {y-10} L{x+18} {y-10} L{x+18} {y+h*0.42}',
                **S(8))
    legs = line(x + w, y + h, x + w, y + h + 24, **S(8)) + \
           line(x, y + h, x, y + h + 24, **S(8))
    return frame_ + head + mattress + quilt + pillow + legs


def lamp(x, y, clay=True):
    return (line(x, y, x, y + 150, **S(6)) +
            path(f'M{x-46} {y} L{x+46} {y} L{x+30} {y-56} L{x-30} {y-56} Z',
                 fill=CLAY if clay else WHITE, stroke=INK, stroke_width=6,
                 stroke_linejoin='round'))


def window(x, y, w=250, h=280, clay=False):
    fr = rect(x, y, w, h, 4, fill=WHITE, stroke=INK, stroke_width=8)
    cross = line(x + w/2, y, x + w/2, y + h, **S(6)) + \
            line(x, y + h/2, x + w, y + h/2, **S(6))
    moon = circ(x + w * 0.30, y + h * 0.28, 34, fill=CLAY if clay else PEB,
                stroke='none')
    return fr + moon + cross


def gable(cx, base, w=620, clay=True):
    h = w * 0.62
    roof = path(f'M{cx-w/2-30} {base-h*0.46} L{cx} {base-h} L{cx+w/2+30} {base-h*0.46}',
                **S(9))
    walls = path(f'M{cx-w/2} {base} L{cx-w/2} {base-h*0.50} '
                 f'M{cx+w/2} {base} L{cx+w/2} {base-h*0.50}', **S(9))
    door = path(f'M{cx-96} {base} L{cx-96} {base-190} Q{cx} {base-268} {cx+96} {base-190} '
                f'L{cx+96} {base} Z', fill=CLAY if clay else WHITE,
                stroke=INK, stroke_width=8, stroke_linejoin='round')
    planks = ''.join(line(cx - 60 + i * 40, base, cx - 60 + i * 40, base - 214,
                          **S(4, stroke=INK, opacity='0.55')) for i in range(4))
    beams = path(f'M{cx-w/2} {base-h*0.50} L{cx+w/2} {base-h*0.50}', **S(7))
    return roof + walls + beams + door + planks


def guitar(cx, cy, clay=True):
    body = path(f'M{cx} {cy+120} c -86 0 -110 -54 -84 -96 c -30 -44 6 -92 62 -78 '
                f'c 30 -10 66 6 62 46 c 34 44 6 128 -40 128 Z',
                fill=CLAY if clay else WHITE, stroke=INK, stroke_width=7,
                stroke_linejoin='round')
    neck = rect(cx - 16, cy - 268, 32, 190, 4, fill=WHITE, stroke=INK, stroke_width=7)
    head = rect(cx - 30, cy - 316, 60, 54, 8, fill=INK, stroke=INK, stroke_width=6)
    hole = circ(cx, cy + 28, 30, fill=WHITE, stroke=INK, stroke_width=6)
    strings = ''.join(line(cx - 9 + i * 6, cy - 262, cx - 9 + i * 6, cy + 96,
                           **S(2.5, stroke=INK, opacity='0.6')) for i in range(4))
    return neck + head + body + hole + strings


def amp(x, y, w=280, h=220):
    box = rect(x, y, w, h, 8, fill=WHITE, stroke=INK, stroke_width=8)
    grille = rect(x + 22, y + 46, w - 44, h - 68, 4, fill='none',
                  stroke=INK, stroke_width=5)
    mesh = ''.join(line(x + 22, y + 56 + i * 18, x + w - 22, y + 56 + i * 18,
                        **S(3, stroke=ASH, opacity='0.7'))
                   for i in range((h - 78) // 18))
    knobs = ''.join(circ(x + 40 + i * 34, y + 24, 9, fill=CLAY if i == 1 else WHITE,
                         stroke=INK, stroke_width=4) for i in range(3))
    return box + mesh + grille + knobs


def bike(cx, cy, s=1.0, clay=True):
    r = 92 * s
    w1 = circ(cx - 150 * s, cy, r, fill='none', stroke=INK, stroke_width=9)
    w2 = circ(cx + 150 * s, cy, r, fill='none', stroke=INK, stroke_width=9)
    hub1 = circ(cx - 150 * s, cy, 16 * s, fill=INK)
    hub2 = circ(cx + 150 * s, cy, 16 * s, fill=INK)
    spokes = ''.join(
        line(cx - 150 * s, cy, cx - 150 * s + r * c, cy + r * sn, **S(3, stroke=ASH))
        for c, sn in [(1, 0), (0, 1), (-1, 0), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7)])
    frame_ = path(f'M{cx-150*s} {cy} L{cx-30*s} {cy-70*s} L{cx+80*s} {cy-64*s} '
                  f'L{cx+150*s} {cy} M{cx-30*s} {cy-70*s} L{cx+20*s} {cy} '
                  f'L{cx+150*s} {cy}', **S(9))
    tank = path(f'M{cx-40*s} {cy-76*s} Q{cx+20*s} {cy-116*s} {cx+80*s} {cy-70*s} '
                f'L{cx-10*s} {cy-56*s} Z', fill=CLAY if clay else WHITE,
                stroke=INK, stroke_width=7, stroke_linejoin='round')
    seat = path(f'M{cx+62*s} {cy-84*s} L{cx+140*s} {cy-84*s} L{cx+128*s} {cy-64*s} '
                f'L{cx+66*s} {cy-66*s} Z', fill=INK, stroke=INK, stroke_width=6)
    bars = path(f'M{cx-64*s} {cy-84*s} L{cx-96*s} {cy-140*s} M{cx-132*s} {cy-150*s} '
                f'L{cx-60*s} {cy-150*s}', **S(9))
    pipe = path(f'M{cx+20*s} {cy+10*s} L{cx+150*s} {cy+34*s}', **S(9, stroke=ASH))
    return spokes + w1 + w2 + hub1 + hub2 + frame_ + pipe + tank + seat + bars


def burger(cx, cy, w=300, clay=True):
    h = w * 0.14
    top = path(f'M{cx-w/2} {cy-h*1.2} c 0 -96 {w} -96 {w} 0 Z',
               fill=CLAY if clay else WHITE, stroke=INK, stroke_width=8,
               stroke_linejoin='round')
    seeds = ''.join(ell(cx - w*0.28 + i * (w*0.17), cy - h*1.2 - 40 + (12 if i % 2 else 0),
                        11, 7, fill=WHITE, stroke=INK, stroke_width=3.5)
                    for i in range(4))
    salad = path(f'M{cx-w/2-10} {cy-h*0.1} q 40 -46 78 0 q 40 -46 80 0 q 40 -46 80 0 '
                 f'q 40 -46 78 0 L{cx+w/2+10} {cy+h*0.5} L{cx-w/2-10} {cy+h*0.5} Z',
                 fill=WHITE, stroke=INK, stroke_width=7, stroke_linejoin='round')
    patty = rect(cx - w/2 - 4, cy + h * 0.5, w + 8, h * 1.15, h * 0.5,
                 fill=INK, stroke=INK, stroke_width=6)
    bottom = path(f'M{cx-w/2} {cy+h*1.75} l 0 22 q {w/2} 46 {w} 0 l 0 -22 Z',
                  fill=WHITE, stroke=INK, stroke_width=8, stroke_linejoin='round')
    cheese = path(f'M{cx-w/2-6} {cy+h*0.42} l {w+12} 0 l -24 40 l -60 -12 l -70 22 '
                  f'l -60 -18 Z', fill=WHITE, stroke=INK, stroke_width=6)
    return top + seeds + salad + cheese + patty + bottom


def bottle(x, base, h=250, clay=False):
    w = 84
    body = path(f'M{x-w/2} {base} L{x-w/2} {base-h*0.6} L{x-20} {base-h*0.78} '
                f'L{x-20} {base-h} L{x+20} {base-h} L{x+20} {base-h*0.78} '
                f'L{x+w/2} {base-h*0.6} L{x+w/2} {base} Z',
                fill=WHITE, stroke=INK, stroke_width=7, stroke_linejoin='round')
    label = rect(x - w/2 + 6, base - h * 0.44, w - 12, h * 0.26,
                 fill=CLAY if clay else PEB, stroke=INK, stroke_width=5)
    cap = rect(x - 24, base - h - 20, 48, 22, 4, fill=INK, stroke=INK, stroke_width=5)
    return body + label + cap


def tap(x, base, clay=True):
    col = rect(x - 18, base - 250, 36, 250, 6, fill=WHITE, stroke=INK, stroke_width=7)
    arm = path(f'M{x} {base-250} L{x} {base-286} L{x+110} {base-286} L{x+110} {base-210}',
               **S(9))
    handle = path(f'M{x+110} {base-320} l 26 0 l -6 44 l -14 0 Z',
                  fill=CLAY if clay else INK, stroke=INK, stroke_width=6,
                  stroke_linejoin='round')
    return col + arm + handle


def table(cx, base, w=560, clay=False):
    top = rect(cx - w/2, base - 40, w, 26, 6, fill=WHITE, stroke=INK, stroke_width=8)
    legs = path(f'M{cx-w/2+50} {base-14} L{cx-w/2+80} {base+96} '
                f'M{cx+w/2-50} {base-14} L{cx+w/2-80} {base+96} '
                f'M{cx-w/2+70} {base+50} L{cx+w/2-70} {base+50}', **S(8))
    return top + legs


def turntable(cx, cy, clay=True):
    box = rect(cx - 200, cy - 150, 400, 300, 10, fill=WHITE, stroke=INK, stroke_width=8)
    disc = circ(cx - 30, cy, 112, fill=INK, stroke=INK, stroke_width=6)
    label = circ(cx - 30, cy, 36, fill=CLAY if clay else WHITE, stroke=WHITE,
                 stroke_width=4)
    spin = ''.join(circ(cx - 30, cy, 52 + i * 20, fill='none', stroke=ASH,
                        stroke_width=2, opacity='0.55') for i in range(3))
    arm = path(f'M{cx+150} {cy-96} L{cx+128} {cy-40} L{cx+40} {cy+40}', **S(8))
    pivot = circ(cx + 150, cy - 96, 16, fill=WHITE, stroke=INK, stroke_width=6)
    return box + disc + spin + label + arm + pivot


def road(w, h, clay=True):
    edge = path(f'M{w*0.10} {h} C {w*0.30} {h*0.72} {w*0.14} {h*0.56} {w*0.44} {h*0.42} '
                f'C {w*0.70} {h*0.30} {w*0.56} {h*0.24} {w*0.86} {h*0.20}', **S(10))
    edge2 = path(f'M{w*0.42} {h} C {w*0.60} {h*0.74} {w*0.44} {h*0.58} {w*0.66} {h*0.44} '
                 f'C {w*0.86} {h*0.33} {w*0.76} {h*0.26} {w*0.96} {h*0.22}', **S(10))
    dashes = path(f'M{w*0.26} {h} C {w*0.45} {h*0.73} {w*0.29} {h*0.57} {w*0.55} {h*0.43} '
                  f'C {w*0.78} {h*0.31} {w*0.66} {h*0.25} {w*0.91} {h*0.21}',
                  **S(6, stroke=CLAY if clay else ASH, stroke_dasharray='26 30'))
    return edge + edge2 + dashes


def tree(x, base, s=1.0):
    trunk = line(x, base, x, base - 90 * s, **S(8))
    crown = path(f'M{x} {base-260*s} L{x+70*s} {base-96*s} L{x-70*s} {base-96*s} Z',
                 fill=WHITE, stroke=INK, stroke_width=7, stroke_linejoin='round')
    crown2 = path(f'M{x} {base-320*s} L{x+56*s} {base-186*s} L{x-56*s} {base-186*s} Z',
                  fill=WHITE, stroke=INK, stroke_width=7, stroke_linejoin='round')
    return trunk + crown + crown2


def grill(cx, base, clay=True):
    bowl = path(f'M{cx-190} {base-190} a 190 150 0 0 0 380 0 Z',
                fill=WHITE, stroke=INK, stroke_width=9, stroke_linejoin='round')
    grate = line(cx - 200, base - 190, cx + 200, base - 190, **S(9))
    bars = ''.join(line(cx - 150 + i * 50, base - 190, cx - 150 + i * 50, base - 178,
                        **S(5, stroke=ASH)) for i in range(7))
    legs = path(f'M{cx-120} {base-70} L{cx-170} {base+110} '
                f'M{cx+120} {base-70} L{cx+170} {base+110} '
                f'M{cx} {base-24} L{cx} {base+110}', **S(9))
    wheel = circ(cx + 170, base + 110, 26, fill=CLAY if clay else WHITE,
                 stroke=INK, stroke_width=7)
    return bowl + grate + bars + legs + wheel


def spotlights(w, y, n=3):
    out = []
    for i in range(n):
        x = w * (0.24 + 0.26 * i)
        out.append(poly([(x, y), (x - 120, y + 330), (x + 120, y + 330)],
                        fill=WHITE, opacity='0.55'))
        out.append(rect(x - 34, y - 46, 68, 46, 6, fill=INK, stroke=INK, stroke_width=5))
    return ''.join(out)


def crowd(w, base, n=13):
    out = []
    for i in range(n):
        x = w * 0.08 + i * (w * 0.84 / (n - 1))
        h = 96 + (i * 37 % 60)
        out.append(circ(x, base - h - 30, 26, fill=INK))
        out.append(path(f'M{x-34} {base} q 34 -{h} 68 0 Z', fill=INK))
    return ''.join(out)


def arch(cx, base, clay=True):
    a = path(f'M{cx-210} {base} L{cx-210} {base-220} Q{cx} {base-470} {cx+210} {base-220} '
             f'L{cx+210} {base}', **S(11))
    leaves = ''.join(
        ell(cx - 210 + 420 * (i / 12), base - 220 - 250 * (1 - abs(i / 12 - .5) * 2) ** .8,
            22, 13, fill=CLAY if (i % 4 == 0 and clay) else WHITE,
            stroke=INK, stroke_width=4) for i in range(13))
    return a + leaves


def shelf(cx, base, clay=True):
    rows = []
    for r in range(3):
        y = base - r * 130
        rows.append(line(cx - 260, y, cx + 260, y, **S(9)))
        for i in range(6):
            x = cx - 220 + i * 88
            rows.append(rect(x - 22, y - 96, 44, 96, 6,
                             fill=CLAY if (r == 1 and i == 3 and clay) else WHITE,
                             stroke=INK, stroke_width=5))
            rows.append(rect(x - 9, y - 126, 18, 32, 3, fill=WHITE,
                             stroke=INK, stroke_width=5))
    return ''.join(rows)


def bunting(x1, x2, y, clay=True):
    wire = path(f'M{x1} {y} Q{(x1+x2)/2} {y+56} {x2} {y}', **S(4))
    flags = []
    n = 10
    for i in range(1, n):
        t = i / n
        bx = x1 + (x2 - x1) * t
        by = y + 56 * 2 * t * (1 - t) * 2
        flags.append(poly([(bx - 20, by), (bx + 20, by), (bx, by + 46)],
                          fill=CLAY if i % 3 == 1 and clay else WHITE,
                          stroke=INK, stroke_width=4))
    return wire + ''.join(flags)


def mic(cx, base, clay=True):
    stand = line(cx, base, cx, base - 300, **S(8))
    foot = path(f'M{cx-70} {base} L{cx+70} {base}', **S(10))
    head = ell(cx, base - 336, 40, 52, fill=CLAY if clay else WHITE,
               stroke=INK, stroke_width=7)
    mesh = ''.join(line(cx - 34, base - 360 + i * 16, cx + 34, base - 360 + i * 16,
                        **S(3, stroke=INK, opacity='0.55')) for i in range(4))
    return foot + stand + head + mesh


def sign66(cx, cy, clay=True):
    shield = path(f'M{cx-120} {cy-140} L{cx+120} {cy-140} L{cx+120} {cy+40} '
                  f'Q{cx} {cy+180} {cx-120} {cy+40} Z',
                  fill=WHITE, stroke=INK, stroke_width=9, stroke_linejoin='round')
    txt = (f'<text x="{cx}" y="{cy-70}" text-anchor="middle" font-family="Inter, '
           f'Helvetica Neue, sans-serif" font-weight="700" font-size="40" fill="{INK}" '
           f'letter-spacing="2">ROUTE</text>'
           f'<text x="{cx}" y="{cy+30}" text-anchor="middle" font-family="Inter, '
           f'Helvetica Neue, sans-serif" font-weight="700" font-size="96" fill="{CLAY if clay else INK}">66</text>')
    post = line(cx, cy + 150, cx, cy + 300, **S(9))
    return post + shield + txt


def fireplace(x, base, clay=True):
    box = rect(x, base - 280, 300, 280, 6, fill=WHITE, stroke=INK, stroke_width=8)
    mouth = path(f'M{x+40} {base} L{x+40} {base-160} Q{x+150} {base-240} {x+260} {base-160} '
                 f'L{x+260} {base} Z', fill=INK, stroke=INK, stroke_width=6)
    fl = flames(x + 150, base - 20, 0.52, clay)
    mantel = rect(x - 20, base - 316, 340, 26, 4, fill=WHITE, stroke=INK, stroke_width=7)
    return box + mouth + fl + mantel


def bunkbed(x, y, w=380, clay=True):
    out = [path(f'M{x} {y} L{x} {y+420} M{x+w} {y} L{x+w} {y+420}', **S(9))]
    for k, yy in enumerate([y + 90, y + 300]):
        out.append(rect(x + 8, yy, w - 16, 44, 8, fill=WHITE, stroke=INK, stroke_width=7))
        out.append(rect(x + 14, yy - 4, (w - 16) * 0.45, 48, 8,
                        fill=CLAY if (k == 0 and clay) else PEB, stroke=INK, stroke_width=6))
        out.append(rect(x + 30, yy - 42, 96, 40, 12, fill=WHITE, stroke=INK, stroke_width=6))
    ladder = path(f'M{x+w-70} {y+120} L{x+w-70} {y+400} M{x+w-16} {y+120} L{x+w-16} {y+400}',
                  **S(7))
    rungs = ''.join(line(x + w - 70, y + 160 + i * 60, x + w - 16, y + 160 + i * 60, **S(6))
                    for i in range(4))
    return ''.join(out) + ladder + rungs


def cutlery(cx, cy, clay=False):
    fork = path(f'M{cx} {cy+150} L{cx} {cy-30} M{cx-26} {cy-140} L{cx-26} {cy-56} '
                f'Q{cx} {cy-20} {cx+26} {cy-56} L{cx+26} {cy-140} M{cx} {cy-56} L{cx} {cy-140}',
                **S(8))
    return fork


def knife(cx, cy):
    return path(f'M{cx} {cy+150} L{cx} {cy-20} Q{cx+34} {cy-60} {cx+22} {cy-140} '
                f'Q{cx} {cy-160} {cx} {cy-40}', **S(8))


# ---------------------------------------------------------------- Kompositionen
H = (1600, 1000)   # Hero
C = (1200, 900)    # Karte

def img_hero_grill():
    w, h = H; base = h * 0.76
    body = (smoke(w*0.38, base-300, 3) +
            grill(w*0.50, base) +
            steak(w*0.50, base-224, 260) +
            bottle(w*0.83, base+110, 250) +
            glass(w*0.17, base+110, 110, 180, .6, clay=False) +
            line(0, base+110, w, base+110, **S(5, stroke=PEB)))
    return frame(w, h, body, None)

def img_hero_kueche():
    w, h = H; base = h * 0.74
    body = (plate(w*0.50, base+70, 380) + steak(w*0.50, base+34, 380) +
            cutlery(w*0.24, base+30) + knife(w*0.76, base+30) +
            smoke(w*0.60, base-160, 2) +
            line(0, base+190, w, base+190, **S(5, stroke=PEB)))
    return frame(w, h, body, None)

def img_hero_events():
    w, h = H; base = h * 0.80
    body = (spotlights(w, h*0.06) + amp(w*0.12, base-220, 300, 220) +
            guitar(w*0.50, base-300) + mic(w*0.80, base) +
            crowd(w, base+120) +
            line(0, base, w, base, **S(6, stroke=INK)))
    return frame(w, h, body, None)

def img_hero_scheune():
    w, h = H; base = h * 0.80
    body = (stringlights(w*0.06, w*0.94, h*0.16) + gable(w*0.50, base, 680) +
            tree(w*0.12, base, .8) + tree(w*0.90, base, .7) +
            line(0, base, w, base, **S(6, stroke=INK)))
    return frame(w, h, body, None)

def img_hero_zimmer():
    w, h = H; base = h * 0.78
    body = (window(w*0.66, h*0.16, 300, 330, clay=True) +
            bed(w*0.16, base-200, 520) + lamp(w*0.60, base-330) +
            line(0, base+22, w, base+22, **S(5, stroke=PEB)))
    return frame(w, h, body, None)

def img_card_grill():
    w, h = C; base = h*0.78
    return frame(w, h, smoke(w*0.34, base-250, 2) + grill(w*0.50, base) +
                 flames(w*0.50, base-206, 0.55), 'cream')

def img_card_scheune():
    w, h = C; base = h*0.80
    return frame(w, h, stringlights(w*0.08, w*0.92, h*0.18) +
                 gable(w*0.50, base, 560) + line(0, base, w, base, **S(6)), 'sky')

def img_card_zimmer():
    w, h = C; base = h*0.74
    return frame(w, h, window(w*0.62, h*0.14, 250, 280) + bed(w*0.10, base-160, 440) +
                 lamp(w*0.56, base-280), 'dusk')

def img_card_events():
    w, h = C; base = h*0.80
    return frame(w, h, spotlights(w, h*0.05) + guitar(w*0.50, base-260) +
                 amp(w*0.08, base-200, 240, 200) + crowd(w, base+80), 'dusk')

def img_zimmer_lone():
    w, h = C; base = h*0.76
    return frame(w, h, window(w*0.68, h*0.16, 220, 250) + bed(w*0.10, base-150, 380) +
                 lamp(w*0.60, base-270), 'stone')

def img_zimmer_two():
    w, h = C; base = h*0.76
    return frame(w, h, window(w*0.70, h*0.14, 210, 240) + bed(w*0.06, base-160, 520) +
                 lamp(w*0.62, base-260), 'cream')

def img_zimmer_route():
    w, h = C; base = h*0.78
    return frame(w, h, sign66(w*0.72, h*0.38) + bed(w*0.06, base-150, 430) +
                 lamp(w*0.52, base-260, clay=False), 'sky')

def img_zimmer_pack():
    w, h = C; base = h*0.86
    return frame(w, h, bunkbed(w*0.14, h*0.18, 400) + window(w*0.68, h*0.22, 220, 250) +
                 line(0, base+30, w, base+30, **S(5, stroke=PEB)), 'stone')

def img_zimmer_suite():
    w, h = C; base = h*0.80
    return frame(w, h, fireplace(w*0.60, base) + bed(w*0.04, base-170, 440, clay=False) +
                 line(0, base, w, base, **S(6)), 'dusk')

def img_hof_abend():
    w, h = C; base = h*0.82
    return frame(w, h, stringlights(w*0.04, w*0.96, h*0.16) + bike(w*0.36, base-90, .75) +
                 bike(w*0.76, base-90, .62, clay=False) + line(0, base, w, base, **S(6)), 'dusk')

def img_band_live():
    w, h = C; base = h*0.82
    return frame(w, h, spotlights(w, h*0.04) + amp(w*0.06, base-210, 250, 210) +
                 guitar(w*0.44, base-170) + mic(w*0.80, base) +
                 line(0, base, w, base, **S(6)), 'dusk')

def img_custom_bike():
    w, h = C
    return frame(w, h, bike(w*0.50, h*0.58, 1.0) +
                 line(w*0.10, h*0.80, w*0.90, h*0.80, **S(5, stroke=PEB)), 'stone')

def img_whiskey():
    w, h = C; base = h*0.80
    return frame(w, h, shelf(w*0.50, base-120) + glass(w*0.22, base+70, 96, 150, .5) +
                 line(0, base+70, w, base+70, **S(6)), 'cream')

def img_hochzeit():
    w, h = C; base = h*0.84
    return frame(w, h, arch(w*0.50, base) + glass(w*0.20, base, 70, 120, .45, clay=False) +
                 glass(w*0.82, base, 70, 120, .45, clay=False) + line(0, base, w, base, **S(6)), 'cream')

def img_burger():
    w, h = C
    return frame(w, h, burger(w*0.50, h*0.52, 340) +
                 ell(w*0.50, h*0.80, 260, 34, fill='none', stroke=PEB, stroke_width=6), 'cream')

def img_konzert():
    w, h = C; base = h*0.86
    return frame(w, h, spotlights(w, h*0.02) + crowd(w, base, 15) +
                 line(0, base, w, base, **S(6)), 'dusk')

def img_hausstrecke():
    w, h = C
    return frame(w, h, road(w, h) + tree(w*0.16, h*0.68, .7) + tree(w*0.30, h*0.56, .5) +
                 tree(w*0.84, h*0.44, .45), 'sky')

def img_bier():
    w, h = C; base = h*0.80
    return frame(w, h, tap(w*0.28, base) + glass(w*0.58, base, 170, 290, .72) +
                 bottle(w*0.85, base, 300) + line(0, base, w, base, **S(6)), 'cream')

def img_vinyl():
    w, h = C
    return frame(w, h, turntable(w*0.50, h*0.52) +
                 line(w*0.08, h*0.80, w*0.92, h*0.80, **S(5, stroke=PEB)), 'stone')

def img_sommerfest():
    w, h = C; base = h*0.78
    return frame(w, h, bunting(w*0.04, w*0.96, h*0.14) + table(w*0.50, base, 620) +
                 glass(w*0.30, base-40, 60, 96, .5, clay=False) +
                 glass(w*0.68, base-40, 60, 96, .5) +
                 line(0, base+96, w, base+96, **S(5, stroke=PEB)), 'sky')


IMAGES = {
    'hero-grill':      img_hero_grill,
    'hero-kueche':     img_hero_kueche,
    'hero-events':     img_hero_events,
    'hero-scheune':    img_hero_scheune,
    'hero-zimmer':     img_hero_zimmer,
    'karte-grill':     img_card_grill,
    'karte-scheune':   img_card_scheune,
    'karte-zimmer':    img_card_zimmer,
    'karte-events':    img_card_events,
    'zimmer-lone':     img_zimmer_lone,
    'zimmer-two':      img_zimmer_two,
    'zimmer-route66':  img_zimmer_route,
    'zimmer-pack':     img_zimmer_pack,
    'zimmer-suite':    img_zimmer_suite,
    'hof-abend':       img_hof_abend,
    'band-live':       img_band_live,
    'custom-bike':     img_custom_bike,
    'whiskey':         img_whiskey,
    'hochzeit':        img_hochzeit,
    'burger':          img_burger,
    'konzert':         img_konzert,
    'hausstrecke':     img_hausstrecke,
    'bier':            img_bier,
    'vinyl':           img_vinyl,
    'sommerfest':      img_sommerfest,
}

if __name__ == '__main__':
    for name, fn in IMAGES.items():
        write(name, fn())
    print(f'{len(IMAGES)} Illustrationen in {OUT}')
