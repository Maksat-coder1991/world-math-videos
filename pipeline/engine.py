"""Generic 9:16 Shorts engine: voice beats + backgrounds (stock clip or colour) + cairo overlays + word captions + music."""
import json, math, os, subprocess, sys
import numpy as np, cairocffi as cairo, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
BASE = os.path.dirname(os.path.abspath(__file__))
ASPECT = os.environ.get('ASPECT', '9:16')          # '9:16' for Shorts, '16:9' for long videos
W, H = (1080, 1920) if ASPECT == '9:16' else (1920, 1080)
FPS, SR = 30, 44100
FB = f'{BASE}/fonts/Nunito_900Black.ttf'
FX = f'{BASE}/fonts/Nunito_800ExtraBold.ttf'
ANTON = f'{BASE}/fonts/anton-latin-400-normal.woff'
CLIPS = os.environ.get('CLIPS', f'{BASE}/clips')     # stock clips named mx_<name>.mp4
pi = math.pi

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x):
    x = max(0, min(1, x)); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
_tc = {}
def textsurf(s, size, col, font, stroke, scol, maxw):
    key = (s, size, col, font, stroke, scol, maxw)
    if key in _tc: return _tc[key]
    f = ImageFont.truetype(font, size); lines = []
    if maxw:
        cur = ''
        for w_ in s.split(' '):
            tt = (cur + ' ' + w_).strip()
            if f.getlength(tt) > maxw and cur: lines.append(cur); cur = w_
            else: cur = tt
        lines.append(cur)
    else: lines = s.split('\n')
    lh = int(size * 1.15); tw = int(max(f.getlength(l) for l in lines)) + 2 * stroke + 8
    im = Image.new('RGBA', (tw, lh * len(lines) + 2 * stroke + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text(((tw - f.getlength(l)) / 2, stroke + 4 + i * lh), l, font=f, fill=tuple(col) + (255,), stroke_width=stroke, stroke_fill=tuple(scol) + (255,))
    a = np.array(im).astype(np.float32); a[:, :, :3] *= a[:, :, 3:4] / 255
    bgra = np.ascontiguousarray(a[:, :, [2, 1, 0, 3]].astype(np.uint8))
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, im.width, im.height)
    _tc[key] = (surf, bgra); return _tc[key]
def text(c, s, x, y, size, col=(255, 255, 255), sc=1.0, alpha=1.0, stroke=0, scol=(15, 12, 30), font=FB, maxw=None, rot=0):
    if sc <= 0.01 or alpha <= 0.01: return
    surf, _ = textsurf(s, size, col, font, stroke, scol, maxw)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.set_source_surface(surf, -surf.get_width() / 2, -surf.get_height() / 2); c.paint_with_alpha(alpha); c.restore()
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def rr(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, pi / 2)
    c.arc(x + r, y + h - r, r, pi / 2, pi); c.arc(x + r, y + r, r, pi, 3 * pi / 2); c.close_path()
def fill(c, col, a=1): c.set_source_rgba(*rgb(col), a); c.fill()
def line(c, pts, col, w, a=1):
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    c.set_source_rgba(*rgb(col), a); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

class Short:
    def __init__(self, d, shots, overlay, music='lofi', gap=0.3, extra=None, cap_y=None, title_tag=None):
        self.d = d; self.META = json.load(open(f'{d}/meta.json')); self.shots = shots; self.overlay = overlay
        self.music = music; extra = extra or {}
        t = 0.4; self.B = []
        for i, (k, txt, du) in enumerate(self.META):
            t += extra.get(k, 0)
            self.B.append(dict(i=i, k=k, txt=txt, d=du, t0=t, t1=t + du)); t += du + gap
        self.DUR = round(t - gap + 1.6, 2); self.cap_y = cap_y or (H - 500 if H > W else H - 130)
        self._words(); self.title_tag = title_tag
    def beat(self, T):
        cur = self.B[0]
        for b in self.B:
            if T >= b['t0'] - 0.2: cur = b
        return cur
    def _words(self):
        W_ = []
        for B in self.B:
            y, sr = sf.read(f"{self.d}/l{B['i']}.wav"); hop = sr // 100
            e = np.array([np.sqrt(np.mean(y[k:k + hop] ** 2)) for k in range(0, len(y), hop)]) > 0.015
            segs = []; st = None; gap = 0; last = 0
            for k, v in enumerate(list(e) + [False] * 40):
                if v:
                    if st is None: st = k
                    gap = 0; last = k
                elif st is not None:
                    gap += 1
                    if gap >= 18: segs.append((st / 100, (last + 1) / 100)); st = None
            words = B['txt'].split(); tot = sum(b - a for a, b in segs)
            ch = np.cumsum([len(w) + 1 for w in words]); ch = ch / ch[-1]
            acc = np.cumsum([b - a for a, b in segs]) / tot; acc0 = np.concatenate([[0], acc[:-1]])
            def at(fr):
                for (a, b), c0, c1 in zip(segs, acc0, acc):
                    if fr <= c1 + 1e-9: return a + (fr - c0) / max(1e-6, c1 - c0) * (b - a)
                return segs[-1][1]
            prev = 0
            for w, cc in zip(words, ch): W_.append((w, B['t0'] + at(prev), B['t0'] + at(cc))); prev = cc
        self.CH = []; cur = []
        for w in W_:
            cur.append(w)
            if len(cur) >= 3 or w[0][-1] in '.,?!:' or sum(len(x[0]) for x in cur) > 15: self.CH.append(cur); cur = []
        if cur: self.CH.append(cur)
        self.CH = [(c_[0][1], c_[-1][2], ' '.join(x[0] for x in c_)) for c_ in self.CH]
        self.ENV = {}
        for B in self.B:
            y, sr = sf.read(f"{self.d}/l{B['i']}.wav"); hop = sr // FPS
            self.ENV[B['i']] = [float(np.sqrt(np.mean(y[k:k + hop] ** 2))) for k in range(0, len(y), hop)]

    # ---------- background segments
    def base(self):
        sw = [0.0] + [b['t0'] - 0.2 for b in self.B[1:]] + [self.DUR]
        os.makedirs(f'{self.d}/seg', exist_ok=True); lst = []; n = 0
        for k, B in enumerate(self.B):
            a, b = sw[k], sw[k + 1]; shots = self.shots[B['k']]; t = a
            for j, sh in enumerate(shots):
                clip, off, share = sh[:3]; cx = sh[3] if len(sh) > 3 else .5
                d = (b - a) * share if j < len(shots) - 1 else b - t
                out = f'{self.d}/seg/{n:02d}.mp4'; n += 1
                if clip.startswith('#'):
                    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'color=c=0x{clip[1:]}:s={W}x{H}:r=30:d={d:.3f}']
                else:
                    z0, z1 = (1.0, 1.08) if n % 2 else (1.08, 1.0)
                    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{cx}:(ih-{H})/2,fps=30,"
                          f"scale=w='trunc({W}*({z0}+({z1}-{z0})*t/{d:.3f})/2)*2':h=-2:eval=frame,crop={W}:{H},setsar=1")
                    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '-1', '-ss', str(off), '-i', f'{CLIPS}/mx_{clip}.mp4', '-t', f'{d:.3f}', '-vf', vf, '-an']
                subprocess.run(cmd + ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', out], check=True)
                lst.append(out); t += d
        open(f'{self.d}/seg.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in lst))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{self.d}/seg.txt', '-c', 'copy', f'{self.d}/base.mp4'], check=True)

    # ---------- audio
    def audio(self, sfx=()):
        N = int(self.DUR * SR); voice = np.zeros(N, np.float32)
        for B in self.B:
            a, _ = sf.read(f"{self.d}/l{B['i']}.wav"); s = int(B['t0'] * SR); voice[s:s + len(a)] += a[:N - s]
        rng = np.random.default_rng(len(self.d)); mus = np.zeros(N, np.float32)
        m2f = lambda m: 440 * 2 ** ((m - 69) / 12)
        def nt(f, st, du, amp, kind):
            s = int(st * SR); n = min(int(du * SR), N - s)
            if n <= 0: return
            x = np.arange(n) / SR
            if kind == 'pl': w = (np.sin(2 * pi * f * x) + .3 * np.sin(4 * pi * f * x)) * np.exp(-x * 7)
            elif kind == 'ep': w = (np.sin(2 * pi * f * x) + .3 * np.sin(4 * pi * f * x) * np.exp(-x * 5)) * np.exp(-x * 1.3) * np.minimum(1, x * 60)
            elif kind == 'pad': w = (np.sin(2 * pi * f * x) + .6 * np.sin(2 * pi * f * 1.004 * x) + .3 * np.sin(4 * pi * f * x)) * np.minimum(1, x / .8) * np.minimum(1, (du - x) / .8)
            elif kind == 'b': w = np.sin(2 * pi * f * x) * np.exp(-x * 1.8) * np.minimum(1, x * 50)
            elif kind == 'k': w = np.sin(2 * pi * (50 + 90 * np.exp(-x * 30)) * x) * np.exp(-x * 9)
            mus[s:s + n] += amp * w
        if self.music == 'pluck':
            BPM = 104; Bt = 60 / BPM; prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]; pat = [0, 1, 2, 1, 2, 1, 0, 2]
            bt = 0; bar = 0
            while bt < self.DUR:
                ch = prog[bar % 4]
                for q in range(8): nt(m2f(ch[pat[q]] + 12), bt + q * Bt / 2, .5, .09, 'pl')
                nt(m2f(ch[0] - 24), bt, Bt * 2, .16, 'b'); nt(m2f(ch[0] - 24), bt + 2 * Bt, Bt * 2, .14, 'b')
                for q in (0, 2): nt(0, bt + q * Bt, .3, .25, 'k')
                bt += 4 * Bt; bar += 1
        elif self.music == 'pad':
            prog = [[50, 57, 62, 65], [46, 53, 58, 62], [43, 50, 55, 58], [45, 52, 57, 61]]; L_ = 4.0; bt = 0; bar = 0
            while bt < self.DUR:
                for m in prog[bar % 4]: nt(m2f(m), bt, L_ + .8, .05, 'pad')
                for q in range(4): nt(m2f(prog[bar % 4][(q * 2) % 4] + 24), bt + q, .8, .035, 'pl')
                bt += L_; bar += 1
        else:
            BPM = 82; Bt = 60 / BPM; prog = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]; bt = 0; bar = 0
            while bt < self.DUR:
                ch = prog[bar % 4]
                for j, m in enumerate(ch): nt(m2f(m), bt + j * .02, Bt * 4, .07, 'ep')
                nt(m2f(ch[0] - 24), bt, Bt * 2, .18, 'b'); nt(m2f(ch[0] - 24), bt + Bt * 2.5, Bt * 1.5, .14, 'b')
                for q in (0, 2.5): nt(0, bt + q * Bt, .4, .3, 'k')
                for q in (1, 3):
                    s = int((bt + q * Bt) * SR); n = min(int(.18 * SR), N - s)
                    if n > 0: mus[s:s + n] += .06 * rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 25)
                bt += 4 * Bt; bar += 1
        from scipy.ndimage import uniform_filter1d
        from scipy.signal import lfilter, butter
        tt = np.arange(N) / SR; lev = np.minimum(1, tt / .6) * np.clip((self.DUR - tt) / 1.5, 0, 1)
        venv = uniform_filter1d(np.abs(voice), int(.3 * SR)); duck = uniform_filter1d(1 - .5 * np.clip(venv / .05, 0, 1), int(.2 * SR))
        mix = voice + mus * lev * .6 * duck
        for B in self.B[1:]:
            s = int((B['t0'] - .25) * SR); n = int(.35 * SR)
            w = lfilter(*butter(2, [500 / (SR / 2), 4000 / (SR / 2)], 'band'), rng.standard_normal(n)) * np.sin(np.linspace(0, pi, n))
            if s + n < N: mix[s:s + n] += .1 * w
        def tone(f, d, dec): x = np.arange(int(d * SR)) / SR; return np.sin(2 * pi * f * x) * np.exp(-x * dec)
        S_ = dict(pop=lambda: np.sin(2 * pi * (300 + 2500 * np.arange(int(.12 * SR)) / SR) * np.arange(int(.12 * SR)) / SR) * np.exp(-np.arange(int(.12 * SR)) / SR * 30),
                  ding=lambda: tone(1318, 1.2, 3) + .6 * tone(1976, 1.2, 4), tick=lambda: tone(1800, .05, 60))
        for kind, t_, amp in sfx:
            w = S_[kind](); s = int(t_ * SR)
            if s + len(w) < N: mix[s:s + len(w)] += amp * w
        mix = mix / np.max(np.abs(mix)) * .89
        sf.write(f'{self.d}/mix.wav', mix.astype(np.float32), SR, subtype='PCM_16')

    # ---------- composite
    def talk(self, T):
        for B in self.B:
            if B['t0'] <= T < B['t1']:
                e = self.ENV[B['i']]; return min(1, e[min(int((T - B['t0']) * FPS), len(e) - 1)] / .07)
        return 0
    def frame(self, T, rgb_):
        a = np.empty((H, W, 4), np.uint8); a[:, :, :3] = rgb_[:, :, ::-1]; a[:, :, 3] = 255
        s2 = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s2)
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, .35); g.add_color_stop_rgba(.22, 0, 0, 0, 0)
        g.add_color_stop_rgba(.55, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .6); c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
        B = self.beat(T); lt = T - (B['t0'] - .2)
        self.overlay(c, B, lt, T, self)
        for a0, b0, txt in self.CH:
            if a0 - .05 <= T < b0 + .2:
                sc_ = .85 + .15 * back((T - a0 + .05) / .18)
                yel = any(ch.isdigit() for ch in txt)
                text(c, txt, W / 2, self.cap_y, 82 if H > W else 66, (255, 216, 77) if yel else (255, 255, 255), sc_, stroke=9, scol=(10, 10, 20), maxw=W - 140)
                break
        if self.title_tag:
            text(c, self.title_tag, W / 2, 150, 44, (255, 255, 255), alpha=.85, stroke=5, font=FX)
        c.rectangle(0, H - 8, W * T / self.DUR, 8); c.set_source_rgba(1, .85, .3, .9); c.fill()
        if T < .3: c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0, 1 - T / .3); c.fill()
        if T > self.DUR - .8: c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0, min(1, (T - self.DUR + .8) / .8)); c.fill()
        s2.flush(); return a[:, :, [2, 1, 0]]
    def stills(self, ts, out):
        imgs = []
        for t in ts:
            raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', str(t), '-i', f'{self.d}/base.mp4', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
            imgs.append(Image.fromarray(self.frame(t, np.frombuffer(raw, np.uint8).reshape(H, W, 3)).copy()).resize((W // 5, H // 5)))
        m = Image.new('RGB', (W // 5 * len(imgs), H // 5))
        for i, im in enumerate(imgs): m.paste(im, (W // 5 * i, 0))
        m.save(out)
    def render(self, out):
        rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', f'{self.d}/base.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        wr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                               '-i', f'{self.d}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                               '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
        f = 0; fs = W * H * 3
        while True:
            buf = rd.stdout.read(fs)
            if len(buf) < fs: break
            wr.stdin.write(np.ascontiguousarray(self.frame(f / FPS, np.frombuffer(buf, np.uint8).reshape(H, W, 3))).tobytes()); f += 1
        wr.stdin.close(); wr.wait(); return f
