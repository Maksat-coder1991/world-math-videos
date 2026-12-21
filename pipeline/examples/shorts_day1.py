import sys, math
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from engine import *

Y = (255, 216, 77); WH = (255, 255, 255); RED = (255, 99, 99); GRN = (110, 231, 160); BLU = (125, 211, 252)

def num(c, s, x, y, size, col=WH, sc=1, a=1):
    text(c, s, x, y, size, col, sc, a, stroke=8, font=ANTON)

def col_op(c, a_, op, b_, res, lt, showres_at, y0=560):
    """column arithmetic"""
    x = W / 2 + 60
    num(c, a_, x, y0, 170, WH, back(lt / .3))
    num(c, op + ' ' + b_, x - 45, y0 + 190, 170, BLU, back((lt - .3) / .3))
    if lt > .5: c.rectangle(x - 330, y0 + 300, 600, 12); c.set_source_rgba(1, 1, 1, min(1, (lt - .5) / .3)); c.fill()
    if lt > showres_at: num(c, res, x, y0 + 420, 190, Y, back((lt - showres_at) / .35))

# ---------------- 1089 trick
def ov_trick(c, B, lt, T, S):
    k = B['k']
    if k == 'hook':
        text(c, 'THE', W / 2, 520, 90, WH, back(lt / .3), font=ANTON)
        num(c, '1089', W / 2, 720, 300, Y, back((lt - .2) / .4))
        text(c, 'TRICK', W / 2, 930, 110, WH, back((lt - .4) / .3), font=ANTON)
    elif k == 'pick':
        text(c, 'any 3-digit number', W / 2, 420, 60, BLU, back(lt / .3), font=FB)
        text(c, 'first & last digits differ by 2+', W / 2, 500, 46, WH, back((lt - .4) / .3), font=FX)
        if lt > 3.6:
            s = back((lt - 3.6) / .35)
            num(c, '5', W / 2 - 170, 760, 300, Y, s); num(c, '3', W / 2, 760, 300, WH, s); num(c, '2', W / 2 + 170, 760, 300, Y, s)
    elif k == 'flip':
        p = ease(lt / .9)
        num(c, '3', W / 2, 760, 300, WH)
        num(c, '5', W / 2 - 170 + 340 * p, 760 - 160 * math.sin(p * math.pi), 300, Y)
        num(c, '2', W / 2 + 170 - 340 * p, 760 + 160 * math.sin(p * math.pi), 300, Y)
        text(c, 'FLIP IT', W / 2, 460, 90, BLU, back(lt / .3), font=ANTON)
    elif k == 'sub': col_op(c, '532', '-', '235', '297', lt, 1.6)
    elif k == 'flip2':
        p = ease(lt / .9)
        num(c, '9', W / 2, 760, 300, WH)
        num(c, '2', W / 2 - 170 + 340 * p, 760 - 160 * math.sin(p * math.pi), 300, Y)
        num(c, '7', W / 2 + 170 - 340 * p, 760 + 160 * math.sin(p * math.pi), 300, Y)
        text(c, 'FLIP AGAIN', W / 2, 460, 90, BLU, back(lt / .3), font=ANTON)
    elif k == 'add': col_op(c, '297', '+', '792', '', lt, 99)
    elif k == 'res':
        col_op(c, '297', '+', '792', '1089', 2, 0)
        s = back(lt / .4)
        for i in range(16):
            a = i / 16 * 2 * math.pi; r = 200 + 260 * ease(lt / .8)
            c.arc(W / 2 + 60 + r * math.cos(a), 980 + r * math.sin(a), 10 * (1 - ease(lt / 1.2)), 0, 2 * math.pi); fill(c, '#ffd84d', 1 - ease(lt / 1.2))
    elif k == 'why':
        vals = ['198', '297', '396', '495', '594', '693', '792', '891']
        for i, v in enumerate(vals):
            x = W / 2 - 230 + (i % 2) * 460; y = 380 + (i // 2) * 175; s = back((lt - i * .12) / .3)
            text(c, v[0], x - 72, y, 130, WH, s, stroke=6, font=ANTON)
            text(c, v[1], x, y, 130, Y if lt > 2.2 else WH, s, stroke=6, font=ANTON)
            text(c, v[2], x + 72, y, 130, WH, s, stroke=6, font=ANTON)
        if lt > 5.0: text(c, 'outer digits always = 9', W / 2, 1110, 56, GRN, back((lt - 5) / .3), stroke=6, font=FB)
    elif k == 'cta':
        num(c, '???', W / 2, 640, 260, Y, back(lt / .4))
        text(c, 'Try your own number', W / 2, 900, 70, WH, back((lt - .3) / .3), stroke=6, font=FB)
        text(c, 'comment your result!', W / 2, 1000, 56, BLU, back((lt - .6) / .3), stroke=6, font=FB)

TRICK = dict(d='trick', music='pluck', overlay=ov_trick, cap_y=1420,
             shots=dict(hook=[('notebook', 0, 1)], pick=[('#101828', 0, 1)], flip=[('#101828', 0, 1)], sub=[('#0f2a2a', 0, 1)],
                        flip2=[('#101828', 0, 1)], add=[('#2a1440', 0, 1)], res=[('#2a1440', 0, 1)], why=[('#101828', 0, 1)], cta=[('notebook', 4, 1)]))

# ---------------- 360 degrees
def ov_circle(c, B, lt, T, S):
    k = B['k']
    if k == 'hook':
        s = back(lt / .4); text(c, '360°', W / 2, 640, 260, Y, s, stroke=10, font=ANTON)
        if lt > 3.4: text(c, 'not 100', W / 2 - 200, 880, 70, RED, back((lt - 3.4) / .3), stroke=6, font=FB, rot=-.08)
        if lt > 4.6: text(c, 'not 1000', W / 2 + 200, 880, 70, RED, back((lt - 4.6) / .3), stroke=6, font=FB, rot=.08)
    elif k == 'bab':
        text(c, 'BABYLON', W / 2, 560, 140, WH, back(lt / .4), stroke=8, font=ANTON)
        text(c, 'base 60', W / 2, 720, 100, Y, back((lt - 2.4) / .4), stroke=8, font=ANTON)
    elif k == 'sun':
        cx, cy, r = W / 2, 700, 230
        c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .8); c.set_line_width(6); c.stroke()
        p = ease(lt / (B['d'] + .2))
        a = -math.pi / 2 + p * 2 * math.pi * 0.986
        c.arc(cx + r * math.cos(a), cy + r * math.sin(a), 34, 0, 2 * math.pi); fill(c, '#ffd84d')
        text(c, f'day {int(p * 360)}', cx, cy - 20, 80, WH, stroke=6, font=ANTON)
        text(c, '≈ 1° per day', cx, cy + 70, 56, Y, stroke=6, font=FB)
    elif k == 'div':
        text(c, '24', W / 2, 620, 300, Y, back(lt / .4), stroke=10, font=ANTON)
        text(c, 'divisors', W / 2, 840, 90, WH, back((lt - .3) / .3), stroke=7, font=ANTON)
    elif k == 'list':
        for n in range(1, 11):
            x = W / 2 - 360 + ((n - 1) % 5) * 180; y = 520 + ((n - 1) // 5) * 230; s = back((lt - n * .12) / .3)
            col = RED if n == 7 else GRN
            c.save(); c.translate(x, y); c.scale(s, s); rr(c, -75, -90, 150, 180, 26); c.set_source_rgba(*[v / 255 for v in col], .9); c.fill(); c.restore()
            text(c, str(n), x, y, 110, (20, 20, 30), s, font=ANTON)
            if n == 7 and lt > 2.6:
                p = ease((lt - 2.6) / .3); line(c, [(x - 70, y - 70), (x - 70 + 140 * p, y - 70 + 140 * p)], '#ffffff', 14)
        text(c, '360 ÷ n = whole number', W / 2, 1000, 58, WH, back((lt - 1.4) / .3), stroke=6, font=FB)
    elif k == 'use':
        lab = ['8 slices = 45°', '90° corners', 'N-E-S-W = 90°']
        i = min(2, int(lt / (B['d'] / 3 + .07)))
        text(c, lab[i], W / 2, 600, 100, Y, back((lt - i * B['d'] / 3) / .3), stroke=8, font=ANTON)
    elif k == 'end':
        text(c, '360°', W / 2, 640, 260, Y, back(lt / .4), stroke=10, font=ANTON)
        text(c, 'since ancient Babylon', W / 2, 860, 64, WH, back((lt - .4) / .3), stroke=6, font=FB)

CIRCLE = dict(d='circle', music='pad', overlay=ov_circle, cap_y=1420,
              shots=dict(hook=[('clock', 0, 1)], bab=[('ruins', 0, 1)], sun=[('lake', 0, 1)], div=[('compass', 0, 1)],
                         list=[('#0f172a', 0, 1)], use=[('pizza', 0, .34), ('design', 2, .33), ('compass', 4, .33)], end=[('ruins', 6, 1)]))

# ---------------- rule of 72
def chart(c, rate, lt, x0=140, y0=1050, w=800, h=420, col='#6ee7a0', debt=False):
    yrs = 72 / rate; p = ease(lt / 2.2)
    c.rectangle(x0, y0 - h, w, h); c.set_source_rgba(0, 0, 0, .45); c.fill()
    line(c, [(x0, y0 - h * .9), (x0 + w, y0 - h * .9)], '#ffffff', 3, .35)
    pts = []
    for i in range(int(60 * p) + 1):
        t = i / 60 * yrs; v = (1 + rate / 100) ** t
        pts.append((x0 + i / 60 * w, y0 - h * (v - .8) * .75))
    if len(pts) > 1: line(c, pts, col, 10)
    text(c, '×1', x0 + 50, y0 - h * .15 - 34, 44, WH, font=FB)
    if p > .95: text(c, '×2', x0 + w - 60, y0 - h * .9 - 40, 64, Y, back((lt - 2.1) / .3), font=FB)
    text(c, f'{yrs:.0f} years', x0 + w - 130, y0 + 50, 54, WH, alpha=min(1, p * 2), font=FB)

def ov_r72(c, B, lt, T, S):
    k = B['k']
    if k == 'hook':
        text(c, '×2', W / 2, 620, 300, Y, back(lt / .4), stroke=10, font=ANTON)
        text(c, 'how fast?', W / 2, 840, 90, WH, back((lt - .3) / .3), stroke=7, font=ANTON)
    elif k == 'name':
        text(c, 'THE RULE OF', W / 2, 560, 110, WH, back(lt / .3), stroke=6, font=ANTON)
        text(c, '72', W / 2, 800, 360, Y, back((lt - .3) / .4), stroke=10, font=ANTON)
    elif k == 'how':
        rr(c, 100, 470, 880, 330, 40); c.set_source_rgba(0, 0, 0, .55); c.fill()
        text(c, '72 ÷ rate', W / 2, 580, 130, Y, back(lt / .3), font=ANTON)
        text(c, '= years to double', W / 2, 720, 74, WH, back((lt - 1.2) / .3), font=FB)
    elif k in ('six', 'eight'):
        r = 6 if k == 'six' else 8
        text(c, f'72 ÷ {r} = {72 // r}', W / 2, 460, 130, Y, back(lt / .3), stroke=8, font=ANTON)
        chart(c, r, lt)
    elif k == 'debt':
        text(c, 'CREDIT CARD', W / 2, 420, 90, WH, back(lt / .3), stroke=7, font=ANTON)
        text(c, '24%', W / 2, 560, 160, RED, back((lt - .4) / .3), stroke=8, font=ANTON)
        if lt > 2.0: chart(c, 24, lt - 2.0, col='#ff6b6b')
    elif k == 'calc':
        text(c, '72 ÷ 24', W / 2, 620, 200, WH, back(lt / .3), stroke=8, font=ANTON)
        text(c, '= 3 years', W / 2, 850, 150, RED, back((lt - 1.9) / .3), stroke=8, font=ANTON)
    elif k == 'end':
        text(c, '72', W / 2, 640, 300, Y, back(lt / .4), stroke=10, font=ANTON)
        text(c, 'remember it', W / 2, 860, 80, WH, back((lt - .4) / .3), stroke=7, font=FB)

R72 = dict(d='r72', music='lofi', overlay=ov_r72, cap_y=1420,
           shots=dict(hook=[('coins', 0, 1)], name=[('#0b1f17', 0, 1)], how=[('graph', 0, 1)], six=[('saving', 0, 1)], eight=[('plant', 0, 1)],
                      debt=[('city', 0, 1)], calc=[('#2a0f0f', 0, 1)], end=[('graph', 6, 1)]))

VIDS = dict(trick=TRICK, circle=CIRCLE, r72=R72)
def make(name):
    v = VIDS[name]
    return Short(v['d'], v['shots'], v['overlay'], music=v['music'], cap_y=v['cap_y'])

if __name__ == '__main__':
    name, mode = sys.argv[1], sys.argv[2]
    S = make(name)
    if mode == 'prep':
        S.base()
        sfx = [('pop', b['t0'] - .1, .3) for b in S.B]
        if name == 'trick': sfx += [('ding', S.B[6]['t0'] + .1, .4)]
        if name == 'r72': sfx += [('ding', S.B[6]['t0'] + 1.9, .35)]
        S.audio(sfx); print(name, 'DUR', S.DUR)
    elif mode == 'stills':
        ts = [b['t0'] + min(b['d'] * .7, 3.5) for b in S.B]; S.stills(ts, f'{name}_st.jpg')
    else:
        print('frames', S.render(sys.argv[3]))
