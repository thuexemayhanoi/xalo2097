"""Công thức riêng cho 23 tiếng động bị người kiểm trả về lần 1: ghép bản thu CC0 với lớp tổng hợp theo đúng lỗi đã nêu."""
import numpy as np
from thuc import *
import am_1, am_2, am_3
def th(k, A, j): m = next(m for m in (am_1, am_2, am_3) if hasattr(m, f's{k:03d}')); B = type(A)(A.T, A.vong, 7000 + k * 10 + j); z = np.asarray(getattr(m, f's{k:03d}')(B, j), float)[:A.n]; return nho(np.pad(z, (0, A.n - len(z))), -20.)
def chan(x, k=3.2): r = np.sqrt((x ** 2).mean()) * k; return np.tanh(x / r) * r
def nen(A, i, r=1., lo=None, hi=None, a=0, b=None, deu=.6):
    x = lay(i)[int(a * FS):int(b * FS) if b else None]; x = doi(x, r); x = chan(x, 4.5); y = vong(A, x, min(.9, len(x) / FS * .28), 0, deu)
    if lo or hi: y = A.loc(y, lo, hi, 2)
    return nho(y, -20.)
def sk(i, r=1., dai=2., thu=0, lo=None, hi=None, ra=None):
    x = su_kien(sach(doi(lay(i), r), 10.), dai, thu, ra=ra); x = dai_loc(x, lo, hi) if lo or hi else x; return nho(x, -20.)
def song(A, chu, bien, pha=0.): return 10 ** (bien / 40 * np.sin(TAU * A.t / A.T * chu + pha) + 0)   # lên xuống êm, khép kín theo vòng, tổng biên `bien` dB
TAU = 2 * np.pi
def cat_nhieu(A, lo, hi, md=5): return nho(A.loc(A.on(.5), lo, hi, 2) * A.cham(md, .35, 1.), -20.)
def r004(A, j):
    y = 1.1 * th(4, A, j) + .25 * nen(A, '113180', .6)
    if j == 0:
        for k in range(4): A.dat(y, 5 * k + .6, sk('340635', .7 + .03 * k, 4.), .45)
    else: x = lay('331336')[:int(16.5 * FS)]; A.dat(y, 1.6, nho(mep(x, 1.2, 1.4), -20.), .7)
    return y
def r013(A, j): return .8 * th(13, A, j) + .4 * nen(A, '133751', (1., .9)[j], 110, None, deu=.95) + .55 * cat_nhieu(A, 500, 3000, 3)
def r015(A, j):
    y = .6 * th(15, A, j)
    for q in range(3): A.dat(y, .18 + .16 * q, dai_loc(sk('386196', .8 + .05 * q, .2), 600), .3)
    A.dat(y, .8, sk('340632', (.7, .8, .62)[j], 1.4), 1.3); A.dat(y, .8, sk('59317', (.55, .5, .62)[j], 1.2, j), .7); A.dat(y, .8, A.thinh(170, 70, .4, .09), .35); A.dat(y, .83, sk('386196', .7, .8), .3); return y
def r020(A, j):
    y = nen(A, '160679', 1., deu=.6) if j == 0 else nen(A, '406194', 1., a=0, b=8, deu=.95)
    for q, t in enumerate(np.arange(1.2, 19, 3.1)): A.dat(y, t + .4 * j, mep(sk('152657', .8 + .04 * (q % 4), 1.6, 0, 1200), .25, .5), .5)
    return y + .3 * th(20, A, j)
def r022(A, j):
    P = [(0, 3000), (.35, 8600), (.7, 4200), (1.15, 9000), (1.6, 3900), (2.1, 9300), (2.7, 4600), (3.4, 2900)]; r = np.interp(A.t, [p[0] * (1 + .10 * j) for p in P], [p[1] * (1 + .04 * j) for p in P]); w = np.hanning(int(.12 * FS)); w /= w.sum(); d = np.convolve(np.gradient(np.convolve(r, w, 'same')), w, 'same'); tai = .25 + .7 / (1 + np.exp(-d * FS / 1500))
    y = nho(np.asarray(A.dong_co(r, 8, tai, ong=(1.0, .5), go=.12, giat=.05, deu=.10, tho=1.2), float), -20.) * .75
    if j < 2: A.dat(y, .02, sk(('127981', '113180')[j], (1.3, 1.45)[j], 3.4), .9)
    else: A.dat(y, .05, sk('339137', 1.05, 1.9), 1.); A.dat(y, 1.75, sk('339137', 1.16, 1.8), .9)
    return bu(y, (1800, 6, 1.1), (60, -5, .8)) * A.bao((0, 0), (.06, 1), (3.35, 1), (3.6, 0))
def r024(A, j):
    y = th(24, A, j) * .7; A.dat(y, .045, sk('434424', (1.5, 1.35, 1.7)[j], .6, 0, 220, ra=.4), 1.5); e = np.asarray(A.bup(.12, .012, 350, 9000, len_=.0002), float); A.dat(y, .05, e / np.abs(e).max(), .9)
    h = A.loc(A.on(-.2), 900, 9000, 2) * A.bao((0, 0), (.055, 0), (.075, 1), (.6 + .15 * j, .5), (1.6 + .2 * j, .06), (2.4, 0)); y = y + .55 * nho(h, -20.); return bu(y, (45, -8, .9))
def r026(A, j):
    x = A.loc(nen(A, '319395', (1., .9)[j], deu=.7), 420, None, 4); return .55 * nho(x) + .65 * nen(A, ('218301', '152657')[j], (.8, .7)[j], 450, None, deu=.9) + .7 * cat_nhieu(A, 1000, 6000, 7) * song(A, 3, 4, j) + .12 * nen(A, '319395', .8, 60, 200)
def r027(A, j):
    y = .45 * nen(A, '187676', (.95, .85)[j], 90) + .28 * cat_nhieu(A, 700, 5500, 9); so = (118, 98)[j]; T = 20 / so; z = np.zeros(A.n)
    for k in range(so): A.dat(z, k * T + A.g.uniform(-.008, .008), A.thep(230 * A.g.uniform(.85, 1.25), .06, .85, 24, dai=.35), A.g.uniform(.6, 1.1)); A.dat(z, k * T + .05, type(A)(.4, False, k + 900 * j).vun(.3, 60, 'kinh', f=(1000, 6000), tat=(.002, .012)), .35 * A.g.uniform(.4, 1.1))
    return y + 1.15 * nho(z)
def r030(A, j):
    y = np.zeros(A.n); b = A.bao((0, 0), (.45, 0), (.6, 1), (2.95, 1), (3.1, 0)); y += .32 * nen(A, '328752', (.95, 1.05, .88)[j], 90, 2500) * b
    x = nen(A, '406067', (.8, .72, .9)[j], 350, None, deu=.9) * A.bao((0, 0), (.6, 0), (.8, 1), (2.85, 1), (3., 0)); y += .7 * x * (.7 + .3 * A.t / A.T); f = np.interp(A.t, [0, .7, 2.9, 4], [320, 330, 760, 760]) * (1 + .04 * j); y += .5 * nho(A.quet(x, f, .35) * b)
    for t, i, r, a in ((.1, '340632', 1.5, .8), (.2, '386196', .8, .45), (3.08, '386196', .9, .6), (3.2, '340632', 1.7, .8)): A.dat(y, t + .02 * j, sk(i, r * (1 + .05 * j), .35, 0, 180), a)
    return y * A.bao((0, 1), (3.4, 1), (3.7, 0), (4, 0))
def r035(A, j):
    y = np.zeros(A.n); r = (1.15, 1.09, 1.21)[j]; A.dat(y, .12, sk('340732', r, .7, 0, 120), 1.); A.dat(y, .12, A.thep(420 * r, .06, .8, 26, dai=.5), .5); A.dat(y, .135, A.thinh(210, 110, .16, .03), .35)
    B = type(A)(.3, False, 50 + j); s = B.mo_to(np.linspace(260, 420, B.n) * r, 8, .2, .5); A.dat(y, .02, nho(mep(np.asarray(s, float)[:int(.13 * FS)], .02, .03), -20.), .22); A.dat(y, .32 + .02 * j, nho(mep(np.asarray(s, float)[::-1][:int(.16 * FS)], .02, .05), -20.), .16); return y
def r038(A, j):
    y = .8 * th(38, A, j); d = (1.7, 1.5, 1.9)[j]; x = nen(type(A)(d, True, j + 5), '340686', (1.25, 1.4, 1.1)[j], 130, 3500, deu=.8); A.dat(y, .12, mep(x * np.linspace(.5, 1, len(x)), .18, .06), .9)
    f = np.interp(A.t, [0, .12, d + .1, 9], [170, 170, 820, 820]); h = A.quet(A.on(.5), f, .5) * A.bao((0, 0), (.12, 0), (.35, 1), (d, 1), (d + .13, 0)); y += .6 * nho(h); A.dat(y, d + .12, sk('340632', 1.15 + .1 * j, .7), .9); A.dat(y, d + .2, mep(nho(dai_loc(A.g.standard_normal(int(.4 * FS)), 1500, 9000) * np.exp(-np.arange(int(.4 * FS)) / FS / .1)), .01, .1), .3); return y
def r042(A, j):
    b = A.bao((0, 0), (.12, 1), (2.25, 1), (2.45, 0)); m = nen(A, ('395042', '395041', '395042')[j], (.8, .9, 1.1)[j], 180, 2600, a=(0, 0, 3)[j], b=(4, 5, 6.7)[j], deu=.8); md = (13, 9, 17)[j]; g = .55 + .45 * np.clip(np.sin(TAU * md * A.t), 0, 1); y = 1. * m * g * b + .55 * th(42, A, j)
    n = (386205, 386208, 386205)[j]; A.dat(y, .1, sk(n, (.65, .7, .55)[j], 2.2), .35); return chan(y, 3.)
def r057(A, j): return chan(nho(nen(A, '383368', .95, 300, deu=.8) if j == 0 else .8 * nen(A, '244230', 1.35, 350, deu=.95) + .5 * nen(A, '348766', 1., 500, deu=.95)) + .45 * th(57, A, j), 3.)
def r060(A, j):
    y = .55 * th(60, A, j)
    if j < 2: A.dat(y, .05, sk(('386244', '386302')[j], .8, 1.9), 1.)
    else: [A.dat(y, t, mep(sk('386302', r, d), .004, .05), a) for t, r, d, a in ((.05, 1.35, .55, .9), (.75, 1.3, .35, .8), (1.25, 1.42, .7, 1.))]
    return y
def r065(A, j):
    y = .55 * th(65, A, j); L = (('147589', .55, 0), ('340534', .5, 0), ('147589', .48, 1))[j]; A.dat(y, .05, sk(L[0], L[1], 1.5, L[2]), 1.); [A.dat(y, t, sk('386213', r, .9), a) for t, r, a in ((.55, .6, .5), (.95 + .1 * j, .5, .7), (1.25 + .12 * j, .7, .5))]
    t = 1.6 + .12 * j; A.dat(y, t, sk('386213', .42, 1.1), 1.5); A.dat(y, t, A.thep(150, .22, .7, 36, dai=1.), .5); A.dat(y, t, A.thinh(120, 55, .35, .08), .4); return bu(y, (6000, -5, 1.2))
def r066(A, j):
    y = .45 * nho(A.loc(A.mo_to(120 + 14 * j, 8, .3, .9), 80, 3000, 1)) ; T = (20 / 26, 20 / 22)[j]
    for k in range(int(round(20 / T))): A.dat(y, k * T + A.g.uniform(-.02, .02), sk(('386172', '386173')[j], .8 * A.g.uniform(.95, 1.05), .7), A.g.uniform(.7, 1.))
    for k in range(5): A.dat(y, k * 4 + 1.1 + j, sk('386213', .5 + .04 * k, 1.), .4)
    return y + .35 * nen(A, ('395042', '395041')[j], .6, 90, 1800) + .25 * th(66, A, j)
def r067(A, j):
    y = .8 * th(67, A, j); x = nen(type(A)(3., False, 3 + j), '340686', 1.3 + .08 * j, 180, 4000, a=2 * j, deu=.8)
    for k in range(4 if j != 1 else 3): t = .05 + (.62, .8, .58)[j] * k; q = np.arange(int(.36 * FS)) / FS; o = int(.4 * k * FS); A.dat(y, t, mep(x[o:o + len(q)], .06, .08), .55); A.dat(y, t, mep(sk('395041', 1.2 + .1 * k, .3, k % 3, 500, ra=.05), .03, .05), .35); A.dat(y, t + .37, sk('386196', .75, .2, 0, 250), .5)
    return dai_loc(y, 130)
def r069(A, j):
    y = .9 * th(69, A, j); A.dat(y, .06, sk('386196', 1.1 + .06 * j, .16, 0, 500), .7); A.dat(y, .25 + .03 * j, sk('386196', 1.02 + .06 * j, .16, 0, 500), .7); A.dat(y, .5, mep(sk('208718', (1.25, 1.1, 1.4)[j], .5, 0, 200), .12, .1), .45); A.dat(y, .95, sk('340632', (1.7, 1.55, 1.85)[j], .7, 0, 180), .9); A.dat(y, 1.02, sk('265311', .95, .8, j), .45); return y
def r081(A, j):
    x = nen(A, ('165345', '407012')[j], (1.1, .9)[j], 170, 2600, deu=1.); x = nho(bu(x, (550, 7, 1.3), (120, -8, .8))); return x * song(A, 2 + j, 5, j) + .45 * th(81, A, j) + .22 * cat_nhieu(A, 1500, 6000, 2) * song(A, 3, 6, 1 + j)
def r086(A, j):
    y = np.zeros(A.n); K = (((.15, '406071', .42, 1.), (1.35, '406073', .5, .45), (2.1, '406071', .6, .3)), ((.1, '406073', .36, 1.), (.7, '263931', .5, .4), (2.3, '406073', .45, .5)), ((.12, '263931', .5, .8), (.95, '406071', .36, 1.), (2.6, '406073', .55, .35)))[j]
    for t, i, r, a in K: A.dat(y, t, sk(i, r, 1.3, 0, 90, 4500, ra=.7), a); A.dat(y, t, A.thanh(A.g.uniform(500, 900), .10, .6, .8), .18 * a)
    return y * A.bao((0, 1), (3.2, 1), (4., .0))
def r095(A, j): return 1. * nho(chan(nen(A, ('341556', '319184')[j], (.85, .8)[j], 45, (700, 620)[j], deu=.9), 3.)) + .3 * nho(A.loc(A.on(1.2), 60, 190, 2) * song(A, 2, 3)) + .10 * nho(np.sin(TAU * np.round(A.T * (98, 87)[j]) / A.T * A.t) + .5 * np.sin(TAU * np.round(A.T * (196.4, 174.6)[j]) / A.T * A.t)) + .10 * nen(A, '344573', 1., 300, 5000, deu=.8)
def r099(A, j): return nen(A, '223127', 1., deu=.3) if j == 0 else nen(A, '427085', 1., 150, deu=.55) + .4 * nen(A, '348830', 1., 120, deu=.8)
def r103(A, j):
    x = nen(A, ('350578', '407014')[j], (.8, .6)[j], 90, (1100, 900)[j], deu=.9) * song(A, 2 + j, 7, 2 * j); return x + .20 * cat_nhieu(A, 2500, 8000, 3) * song(A, 3, 8, 1 + j) + .3 * th(103, A, j) + .09 * nen(A, ('424871', '398004')[j], 1., 2000, deu=.8)
# ---- thay các bản thu có giấy phép không còn chắc trên trang gốc (45659, 146205, 228610, 114049) và sửa nhóm 109–162
def r039(A, j):
    if j < 2: y = np.zeros(A.n); A.dat(y, .05, sk(('340647', '340711')[j], (.8, .85)[j], 2.6), 1.)
    else: y = np.zeros(A.n); A.dat(y, .05, sk('341199', .72, 2.4), 1.)
    A.dat(y, 1.7, sk('398077', 1., 1.), .6); return y + .8 * th(39, A, j)
def r112(A, j):
    i, r = (('376797', 1.), ('335181', .95), ('74924', 1.))[j]; y = np.zeros(A.n); t = .04; so = (5, 6, 4)[j]; b = (.62, .5, .78)[j]
    for k in range(so): A.dat(y, t, sk(i, r * A.g.uniform(.94, 1.06), .5, k, 90, ra=.15), A.g.uniform(.65, 1.1)); t += b * A.g.uniform(.86, 1.14)
    B = type(A)(A.T, False, 40 + j); return y + .22 * (.0 + th(112, B, j)) * (A.t < t)
def r113(A, j):
    x = nen(A, '181572', (1., .92)[j], 60, deu=.4); return x if j == 0 else .8 * x + .45 * th(113, A, j)
def r114(A, j):
    i, r = (('381656', 1.), ('60380', .95), ('208689', .9))[j]; x = lay(i); x = doi(dai_loc(x, 220, 12000), r); e, n = bao_db(x, .1); m = int(2.3 * FS / n); q = [np.std(e[a:a + m]) - .4 * np.mean(e[a:a + m]) for a in range(0, max(1, len(e) - m), 2)]; a = int(np.argmin(q)) * 2 * n
    y = np.zeros(A.n); A.dat(y, .02, nho(mep(chan(x[a:a + int(2.3 * FS)], 3.5), .05, .3), -20.), 1.); return y + .25 * th(114, A, j)
def r116(A, j):
    y = np.zeros(A.n); A.dat(y, .06, sk('386196', (1.5, 1.4, 1.65)[j], .12, 0, 700, ra=.05), .8); h = int(.28 * FS); A.dat(y, .075, mep(nho(dai_loc(A.g.standard_normal(h), 2500, 12000) * np.exp(-np.arange(h) / FS / .07)), .002, .08), .5)
    x = sk(('391752', '119460', '391767')[j], (1.25, .9, 1.1)[j], .95, j, 500, ra=.12); A.dat(y, .42, mep(x, .08, .1), 1.)
    for q in range(9): A.dat(y, .45 + .095 * q + A.g.uniform(-.02, .02), dai_loc(sk('386196', 1.7 + .05 * q, .06), 1500), .22 * A.g.uniform(.4, 1.))
    A.dat(y, 1.45 + .05 * j, A.thep(980 + 90 * j, .05, .9, 22, dai=.4), .6); A.dat(y, 1.46 + .05 * j, sk(('119461', '119462', '119460')[j], 1.1, .35, 0, 300), .6); return y
def r149(A, j):
    y = np.zeros(A.n); t = .1; so = (6, 5, 7)[j]; T_ = []
    for k in range(so):
        g = 1 - .09 * k; T_.append(t); A.dat(y, t, sk('340632', (.9, .8, 1.)[j] * (1 - .03 * k), .8), g); A.dat(y, t + .012, sk('249931', .55, .3, 0, 150), .8 * g); A.dat(y, t + .02, A.thinh(110, 50, .3, .06), .3 * g); t += A.g.uniform(.4, .78 if j != 1 else .9)
        if t > 3.3: break
    m = np.zeros(A.n); muc = 1.
    for k, u in enumerate(T_): a = int(u * FS); b = int(T_[k + 1] * FS) if k + 1 < len(T_) else A.n; m[a:b] = 1 - (k + 1) / len(T_)
    m[:int(T_[0] * FS)] = 1; w = np.hanning(int(.02 * FS)); m = np.convolve(m, w / w.sum(), 'same'); hum = sum(np.sin(TAU * 50 * q * A.t + q) / q for q in (1, 2, 3, 4, 6, 8)); return y + .45 * nho(hum) * m
def r161(A, j):
    y = np.zeros(A.n); A.dat(y, .05, sk(('340711', '340647', '341200')[j], (.8, .85, .8)[j], 3.), .7); return y + 1.4 * th(161, A, j)
def r135(A, j): y = np.zeros(A.n); A.dat(y, .04, sk(('177556', '162265', '434430')[j], (.95, 1., .7)[j], 3.8), 1.); return y + (.6, .5, .6)[j] * th(135, A, j)
