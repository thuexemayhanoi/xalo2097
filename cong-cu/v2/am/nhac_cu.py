"""Dàn nhạc V2: chơi mẫu nhạc cụ thật VSCO 2 Community Edition (Versilian Studios, CC0) cùng bộ tổng hợp nhỏ của dự án.
Mẫu gốc không nằm trong git; mở gói lần đầu bằng mo_goi(). Mỗi bài xuất bản tổng và từng lớp cộng lại đúng bằng bản tổng."""
import os, json, math, subprocess, zipfile, io, re, hashlib, xml.etree.ElementTree as ET
from functools import lru_cache
import numpy as np
from scipy import signal, ndimage
FS = 48000; TAU = 2 * math.pi; KHO = os.environ.get('XALO_VSCO', os.path.join(os.path.expanduser('~'), '.cache', 'xalo2097-vsco'))
GOI = 'https://s3.amazonaws.com/VersilianStudios/VSCO-2.1-XRNI-20170216.zip'
def mo_goi():
    if os.path.exists(KHO + '/bang.json'): return
    os.makedirs(KHO, exist_ok=True); p = KHO + '/goi.zip'; subprocess.run(['curl', '-sSL', '--fail', '-o', p, GOI], check=True); z = zipfile.ZipFile(p); M = {}
    for n in sorted(z.namelist()):
        if not n.endswith('.xrni'): continue
        ten = os.path.basename(n)[:-5]; y = zipfile.ZipFile(io.BytesIO(z.read(n))); r = ET.fromstring(y.read('Instrument.xml')); F = [a for a in y.namelist() if a.startswith('SampleData/')]; L = []; os.makedirs(f'{KHO}/{ten}', exist_ok=True)
        for i, s in enumerate(r.iter('Sample')):
            f = [a for a in F if re.match(r'SampleData/Sample%02d\b' % i, a)]
            if not f: continue
            m = s.find('Mapping'); fn = f'{ten}/{i:03d}.flac'; open(f'{KHO}/{fn}', 'wb').write(y.read(f[0])); L.append(dict(f=fn, ten=s.findtext('Name'), goc=int(m.findtext('BaseNote')), v0=int(m.findtext('VelocityStart')), v1=int(m.findtext('VelocityEnd'))))
        M[ten] = L
    json.dump(M, open(KHO + '/bang.json', 'w'))
@lru_cache(None)
def bang(): mo_goi(); return json.load(open(KHO + '/bang.json'))
@lru_cache(700)
def tep(f):
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{KHO}/{f}', '-ac', '2', '-ar', str(FS), '-f', 'f32le', 'pipe:1']), '<f4').reshape(-1, 2); m = np.abs(x).max(1); i = int(np.argmax(m > m.max() * .02)); x = x[max(0, i - 96):]
    e = np.sqrt(np.maximum(ndimage.uniform_filter1d((x.astype(float) ** 2).mean(1), 4800), 0)); return (x / (e.max() + 1e-9) * .1).astype(np.float32)
# tên ngắn → (bộ mẫu, bù cao độ, mức, vị trí trái phải, dài hay ngắn)
NC = dict(vn=('ViolinEnsSusVib', 0, 1., -.45, 1), vn_e=('ViolinEnsSusVib-Quiet', 0, .8, -.45, 1), vn_t=('ViolinEnsTrem', 0, .9, -.45, 1), vn_s=('ViolinEnsSpic', 0, 1.1, -.42, 0), vn_p=('ViolinEnsPizz', 0, 1., -.42, 0),
 vl=('SViolinVib', 0, .9, -.2, 1), vl_e=('SViolinVib-Quiet', 0, .8, -.2, 1), vl_s=('SViolinSpic', 0, .8, -.25, 0), va=('ViolaEnsSusVib', 0, .95, .15, 1), va_e=('ViolaEnsSusVib-Quiet', 0, .8, .15, 1), va_t=('ViolaEnsTrem', 0, .85, .15, 1), va_s=('ViolaEnsSpic', 0, 1.1, .12, 0), va_p=('ViolaEnsPizz', 0, 1., .12, 0),
 vc=('CelloEnsSusVib', 0, 1.05, .35, 1), vc_e=('CelloEnsSusVib-Quiet', 0, .85, .35, 1), vc_t=('CelloEnsTrem', 0, .9, .35, 1), vc_s=('CelloEnsSpic', 0, 1.2, .33, 0), vc_p=('CelloEnsPizz', 0, 1.1, .33, 0), cb=('ContrabassSusVB', 0, 1.1, .5, 1), cb_e=('ContrabassSusVB-Quiet', 0, .95, .5, 1), cb_t=('ContrabassTrem', 0, 1., .5, 1), cb_s=('ContrabassSpic', 0, 1.25, .48, 0), cb_p=('ContrabassPizz', 0, 1.2, .48, 0),
 ho=('FHornSus', 0, 1., -.15, 1), ho_s=('FHornStac', 0, 1., -.15, 0), ho_m=('FHornMute', 0, .8, -.15, 1), tp=('TrumpetSus', 0, .8, .2, 1), tp_v=('TrumpetSusVib', 0, .8, .2, 1), tp_s=('TrumpetStac', 0, .8, .2, 0), tp_m=('TrumpetStraightMuteSus', 0, .6, .2, 1), tb=('TromboneSus', 0, .95, .3, 1), tb_s=('TromboneStac', 0, 1., .3, 0), tu=('TubaSus', 0, 1.05, .4, 1), tu_s=('TubaStac', 0, 1.1, .4, 0),
 fl=('FluteSusVib', 0, .7, -.1, 1), fl_x=('FluteExpVib', 0, .75, -.1, 1), fl_s=('FluteStac', 0, .75, -.1, 0), pc=('PiccoloSus', 12, .5, -.05, 1), pc_s=('PiccoloStac', 12, .55, -.05, 0), ob=('OboeSusVib', 0, .65, .05, 1), ob_s=('OboeStac', 0, .7, .05, 0), cl=('ClarinetSus', 0, .8, .12, 1), cl_s=('ClarinetStac', 0, .8, .12, 0), bn=('BassoonVib', 0, .85, .2, 1), bn_l=('BassoonSus', 0, .85, .2, 1), bn_s=('BassoonStac', 0, .9, .2, 0),
 dan=('UprightPiano', 0, 1., 0, 2), dan_m=('VSUpright1', 0, 1., 0, 2), hac=('Harp', 0, .9, -.3, 2), mar=('Marimba', 0, .9, .25, 2), xy=('Xylophone', 12, .55, .3, 2), gl=('Glockenspiel', 0, .45, -.3, 2), ch=('TubularBells', 0, .8, .1, 2), org=('OrganLoud', 0, .8, 0, 1), org_e=('OrganQuiet', 0, .7, 0, 1), org_p=('OrganLoudPedal', 0, 1., 0, 1), ti=('Timpani', 0, 1.2, .1, 2), ti_r=('TimpaniRolls', 0, 1.1, .1, 1))
GO = dict(bd='bdrumnewhit', sn='snare2-hitsn', sn2='snare2-hitns', sr='snare2-rollsn', cr='cymbal-crash1', sc='suscymb1-hit', sc_c='suscymb1-cresc-long', sc_n='suscymb1-cresc-short', sc_v='suscymb1-cresc-median', gong='gonghit', gx='gongscrape', de='anvil_hit1', ph='brakedrum1_hammer', lo='logdrumlo', hi='logdrumhi', tum='tumba-hitn', con='conga-hitn', qui='quinto-hitn', cla='claves1', tam='tamb1-hit', ra='ratchet1-crank', tri='triangle3-hit', bow='suscymb1-bow-2', bow2='suscymb1-bow-4', bell='belltree_stroke1', rub='bassdrum_rub2', lac='sleighbells', cow='cowbell1', ali='alien1')
GM = dict(bd=1.5, sn=.7, sn2=.6, sr=.6, cr=.9, sc=.7, sc_c=.8, sc_n=.8, sc_v=.8, gong=1.1, gx=.7, de=.5, ph=.55, lo=.8, hi=.7, tum=.9, con=.7, qui=.6, cla=.35, tam=.35, ra=.4, tri=.3, bow=.5, bow2=.5, bell=.35, rub=.7, lac=.3, cow=.35, ali=.5)
@lru_cache(None)
def chi_muc(b): L = bang()[b]; return sorted(set(s['goc'] for s in L)), L
def doi_cao(x, r):
    if abs(r - 1) < 1e-4: return x
    n = int(len(x) / r) - 2; q = np.arange(n) * r; i = q.astype(int); u = (q - i)[:, None]; i = np.clip(i, 1, len(x) - 3); a, b, c, d = x[i - 1], x[i], x[i + 1], x[i + 2]; return (b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))).astype(np.float32)
@lru_cache(1500)
def not_goc(b, bu, m, v, vong):
    G, L = chi_muc(b); g = min(G, key=lambda q: (abs(q + bu - m), q)); C = [s for s in L if s['goc'] == g]; D = [s for s in C if s['v0'] <= v <= s['v1']] or [min(C, key=lambda s: min(abs(v - s['v0']), abs(v - s['v1'])))]; return doi_cao(tep(D[vong % len(D)]['f']), 2 ** ((m - g - bu) / 12))
@lru_cache(None)
def go_goc(k):
    L = [s for s in bang()['GM-StylePerc'] if s['ten'].startswith(GO[k])]
    def bac(s):
        m = re.search(r'_v(\d)', s['ten']); return int(m[1]) if m else dict(pp=1, p=2, mp=2, mf=3, f=4, ff=5, fff=6).get(re.sub(r'_?rr\d.*|_?sum.*|_?main.*', '', s['ten']).split('_')[-1], 3)
    B = sorted(set(map(bac, L))); return [[s['f'] for s in L if bac(s) == b] for b in B]
def phong_vang(x, T=2.3, uot=.30, tre=.022, sang=.55, seed=5):
    """Phòng hòa nhạc: đuôi nhiễu hai kênh độc lập, tiếng cao tắt trước."""
    g = np.random.default_rng(seed); n = int(T * 1.25 * FS); t = np.arange(n) / FS; H = np.zeros((n, 2))
    for lo, hi, r, a in ((60, 250, 1.10, .9), (250, 1000, 1., 1.), (1000, 3500, .78, .75), (3500, 9000, .42, .45 * sang / .55)):
        H += signal.sosfilt(signal.butter(2, [lo, hi], 'bandpass', fs=FS, output='sos'), g.standard_normal((n, 2)), axis=0) * np.exp(-6.9 * t / (T * r))[:, None] * a
    H *= np.minimum(1, t / .035)[:, None]
    for _ in range(18): i = int(g.uniform(.008, .085) * FS); H[i, g.integers(2)] += g.choice((-1, 1)) * g.uniform(1., 4.) * math.exp(-i / FS / .05)
    H /= np.sqrt((H ** 2).sum(0).mean()); H = np.concatenate([np.zeros((int(tre * FS), 2)), H]); w = signal.fftconvolve(x, H, axes=0)[:len(x)]; return x + uot * w
class Ban:
    """Một bài: nốt đặt theo phách, xếp vào các lớp. nhip = số phách mỗi phút (số hoặc danh sách (phách, nhịp))."""
    def __init__(s, giay, nhip, seed=1, lop=('trong', 'hoa_am', 'chu_de'), vang=2.3): s.T = giay; s.n = int(giay * FS); s.nh = nhip if isinstance(nhip, list) else [(0, nhip)]; s.g = np.random.default_rng(seed); s.L = {k: np.zeros((s.n, 2), np.float32) for k in lop}; s.K = {k: np.zeros((s.n, 2), np.float32) for k in lop}; s.dem = 0; s.vang = vang; s.dung = set(); s.cat = []; s.ds = []
    def tg(s, p):
        t = 0.
        for i, (a, b) in enumerate(s.nh):
            e = s.nh[i + 1][0] if i + 1 < len(s.nh) else 1e9
            if p <= e: return t + (p - a) * 60 / b
            t += (e - a) * 60 / b
    def _dat(s, x, t, lop, kho=False):
        i = int(t * FS); a = max(0, i); lop = lop if lop in s.L else next(iter(s.L))
        if a >= s.n: return
        x = x[a - i:][:s.n - a]
        if len(x): (s.K if kho else s.L)[lop][a:a + len(x)] += x
    def _pan(s, x, p, rong=.55): m = x.mean(1); d = (x[:, 0] - x[:, 1]) * .5 * rong; a = (np.clip(p, -1, 1) + 1) * math.pi / 4; return np.stack([m * math.cos(a) * 1.41 + d, m * math.sin(a) * 1.41 - d], 1)
    def not_(s, nc, m, p, d, v=80, lop='hoa_am', g=1., hinh=None, lech=1., ra=None, pan=None, kho=False):
        """Một nốt: phách p, dài d phách, lực v (1–127). hinh = các mốc (0–1, mức) để dâng hoặc lùi."""
        s.ds.append((nc, int(m), p, d, lop)); b, bu, mu, pa, loai = NC[nc]; s.dung.add(b); s.dem += 1; t = s.tg(p) + s.g.normal(0, .006) * lech; D = s.tg(p + d) - s.tg(p); v = int(np.clip(v * (1 + s.g.normal(0, .03)), 1, 127)); x = not_goc(b, bu, int(m), v, s.dem); A = mu * g * (v / 100) ** 1.35
        if loai == 1:
            r = ra or .28; n = int((D + r) * FS)
            if len(x) < n:   # nối dài phần ngân
                a = int(.8 * FS); c = max(a + int(.7 * FS), int(len(x) * .72)); c = min(c, len(x) - 1); k = min(int(.35 * FS), (c - a) // 3); w = np.sin(np.linspace(0, math.pi / 2, k))[:, None].astype(np.float32); y = [x[:c].copy()]; giu = x[a:c]
                while sum(map(len, y)) - k * (len(y) - 1) < n: y.append(giu.copy())
                z = y[0]
                for q in y[1:]: z = np.concatenate([z[:-k], z[-k:] * w[::-1] + q[:k] * w, q[k:]])
                x = z
            x = x[:n].copy(); q = int(r * FS); x[-q:] *= (np.linspace(1, 0, q)[:, None] ** 1.6).astype(np.float32)
            if hinh: x = x * np.interp(np.linspace(0, 1, len(x)), [h[0] for h in hinh], [h[1] for h in hinh])[:, None]
        elif loai == 2 and (ra or d < 50): r = ra or 1.4; n = int((D + r) * FS); x = x[:n].copy(); q = min(len(x), int(r * FS)); x[-q:] *= (np.linspace(1, 0, q)[:, None] ** 2).astype(np.float32)
        s._dat(s._pan(x, pa if pan is None else pan) * A, t - (.03 if loai == 1 else 0), lop, kho)
    def go(s, k, p, v=90, lop='trong', g=1., pan=0., cao=0., kho=False):
        B = go_goc(k); s.dung.add('GM-StylePerc'); s.dem += 1; q = B[min(len(B) - 1, int(v / 128 * len(B)))]; x = doi_cao(tep(q[s.dem % len(q)]), 2 ** (cao / 12)); s._dat(s._pan(x, pan, .8) * GM[k] * g * (v / 100) ** 1.4, s.tg(p) + s.g.normal(0, .004), lop, kho)
    def nhip_go(s, k, mau, p, buoc=.5, lan=1, **a):
        """Mẫu gõ dạng chữ: X mạnh, x vừa, o nhẹ, dấu chấm nghỉ."""
        v0 = a.pop('v', 100); [s.go(k, p + (r * len(mau) + i) * buoc, v0 * dict(X=1.12, x=.85, o=.55)[c], **a) for r in range(lan) for i, c in enumerate(mau) if c in 'Xxo']
    def ngat(s, nc, mau, not_, p, buoc=.5, lan=1, v=85, lop='trong', **a):
        """Ostinato: mẫu chữ như trên, nốt chạy vòng theo danh sách."""
        q = 0
        for r in range(lan):
            for i, c in enumerate(mau):
                if c in 'Xxo': s.not_(nc, not_[q % len(not_)], p + (r * len(mau) + i) * buoc, buoc * .95, v * dict(X=1.15, x=.88, o=.6)[c], lop, **a); q += 1
    def hop(s, nc, D, p, v=70, lop='hoa_am', **a):
        """Chuỗi hợp âm: D = [([nốt…], số phách)…]."""
        for N, d in D: [s.not_(nc, m, p, d, v, lop, **a) for m in (N if isinstance(N, (list, tuple)) else [N])]; p += d
        return p
    def giai(s, nc, D, p, v=85, lop='chu_de', bac=0, lien=1.02, **a):
        """Giai điệu: D = [(nốt hoặc None, số phách[, hệ số lực])…]."""
        for e in D:
            if e[0] is not None: s.not_(nc, e[0] + bac, p, e[1] * lien, v * (e[2] if len(e) > 2 else 1), lop, **a)
            p += e[1]
        return p
    def tong_hop(s, m, p, d, lop='hoa_am', g=.1, loai='nen', vao=1.5, ra=2., toi=900, pan=0.):
        """Lớp điện tử của dự án: nền trầm, dải răng cưa mềm, tiếng nhịp máy."""
        t0 = s.tg(p); D = s.tg(p + d) - t0; n = int((D + ra) * FS); t = np.arange(n) / FS; h = 440 * 2 ** ((m - 69) / 12); e = np.minimum(1, t / vao) * np.minimum(1, np.maximum(0, (D + ra - t) / ra)) ** 1.5; o = []
        for c in (0, 1):
            y = np.zeros(n)
            for i, dt in enumerate((-.06, 0, .07)): ph = np.cumsum(np.full(n, h * 2 ** ((dt + .02 * (c * 2 - 1)) / 12) / FS)); y += sum(np.sin(TAU * k * ph + i * 1.7 + c + k) / k ** (1.1 if loai == 'rang' else 1.7) for k in range(1, 12) if k * h < 9000)
            y = signal.sosfilt(signal.butter(2, toi, 'lowpass', fs=FS, output='sos'), y); o.append(y / (np.abs(y).max() + 1e-9))
        x = np.stack(o, 1) * (e * (.85 + .15 * np.sin(TAU * .21 * t + m)))[:, None] * g; s._dat((s._pan(x, pan, 1.)).astype(np.float32), t0, lop)
    def xung(s, m, p, d=.12, lop='trong', g=.1, sac=3., pan=0., tat=.09):
        """Nốt xung điện tử ngắn, lạnh."""
        n = int((tat * 6) * FS); t = np.arange(n) / FS; h = 440 * 2 ** ((m - 69) / 12); y = np.sin(TAU * h * t + sac * np.exp(-t / tat) * np.sin(TAU * h * 2 * t)) * np.exp(-t / tat) * np.minimum(1, t / .002); a = (pan + 1) * math.pi / 4; s._dat((np.stack([y * math.cos(a), y * math.sin(a)], 1) * g * 1.41).astype(np.float32), s.tg(p), lop)
    def tieng(s, x, p, lop='trong', g=1., pan=0., kho=False): a = (pan + 1) * math.pi / 4; s._dat((np.stack([x * math.cos(a), x * math.sin(a)], 1) * 1.41 * g).astype(np.float32), s.tg(p), lop, kho)
    def xong(s, dinh=-4., uot=.32, ra=1.2, vao=.01, can=None):
        """Cộng vang, cân lớp, chặn đỉnh chung; trả về (bản tổng, các lớp)."""
        o = {}
        for k in s.L: y = phong_vang(s.L[k].astype(float), s.vang, uot * (.75 if k == 'trong' else 1.)) + s.K[k]; y = signal.sosfilt(signal.butter(2, 28, 'highpass', fs=FS, output='sos'), y, axis=0); o[k] = y * (can or {}).get(k, 1.)
        z = sum(o.values()); e = np.maximum(ndimage.maximum_filter1d(np.abs(z).max(1), 960), 1e-9); r = np.percentile(np.abs(z).max(1)[np.abs(z).max(1) > 1e-5], 99.6) * 1.12; g = np.minimum(1, r / e); g = ndimage.uniform_filter1d(ndimage.minimum_filter1d(g, 960), 960); f = np.ones(s.n); a = int(vao * FS); b = int(ra * FS); f[:a] = np.linspace(0, 1, a); f[-b:] = np.linspace(1, 0, b) ** 1.5; z = z * (g * f)[:, None]; q = 10 ** (dinh / 20) / np.abs(z).max(); return z * q, {k: v * (g * f)[:, None] * q for k, v in o.items()}
