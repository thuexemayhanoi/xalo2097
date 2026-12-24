"""Công thức riêng cho 23 tiếng động bị người kiểm trả về lần 1: ghép bản thu CC0 với lớp tổng hợp theo đúng lỗi đã nêu."""
import numpy as np
from thuc import *
import am_1, am_2, am_3
def th(k, A, j):
    m = next((m for m in (am_1, am_2, am_3) if hasattr(m, f's{k:03d}')), None)
    if m is None: return np.zeros(A.n)   # món không có lớp tổng hợp riêng
    B = type(A)(A.T, A.vong, 7000 + k * 10 + j); z = np.asarray(getattr(m, f's{k:03d}')(B, j), float)[:A.n]; return nho(np.pad(z, (0, A.n - len(z))), -20.)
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
def r013(A, j): return .9 * nen(A, ('280204', '280204')[j], (.72, .9)[j], 85, None, a=(0, 4)[j], deu=.9) + .35 * nen(A, '133751', (1., .9)[j], 110, None, deu=.95) + .22 * th(13, A, j) + .13 * cat_nhieu(A, 500, 3000, 3)
def r015(A, j):
    y = .3 * th(15, A, j)
    for q in range(3): A.dat(y, .18 + (.16, .13, .2)[j] * q, dai_loc(sk('386196', .95 + .06 * q, .2), 400), .4)
    A.dat(y, .8, sk('340632', (.95, 1.05, .85)[j], 1.2), .8); A.dat(y, .8, sk('59317', (.95, .85, 1.05)[j], 1.2, j), .9); A.dat(y, .8, sk('386196', (.7, .78, .63)[j], .9), .8); A.dat(y, .8, A.thinh(170, 70, .3, .06), .16); return y
def r020(A, j):
    y = nen(A, '160679', 1., deu=.6) if j == 0 else nen(A, '406194', 1., a=0, b=8, deu=.95)
    for q, t in enumerate(np.arange(1.2, 19, 3.1)): A.dat(y, t + .4 * j, mep(sk('152657', .8 + .04 * (q % 4), 1.6, 0, 1200), .25, .5), .5)
    return y + .3 * th(20, A, j)
def r022(A, j):
    P = [(0, 3000), (.35, 8600), (.7, 4200), (1.15, 9000), (1.6, 3900), (2.1, 9300), (2.7, 4600), (3.4, 2900)]; r = np.interp(A.t, [p[0] * (1 + .10 * j) for p in P], [p[1] * (1 + .04 * j) for p in P]); w = np.hanning(int(.12 * FS)); w /= w.sum(); d = np.convolve(np.gradient(np.convolve(r, w, 'same')), w, 'same'); tai = .25 + .7 / (1 + np.exp(-d * FS / 1500))
    y = nho(np.asarray(A.dong_co(r, 8, tai, ong=(1.0, .5), go=.12, giat=.05, deu=.10, tho=1.2), float), -20.) * .3
    if j == 2: y = y * .25
    if j < 2: A.dat(y, .02, sk(('127981', '113180')[j], (1.15, 1.2)[j], 3.4), 1.)
    else: A.dat(y, .05, sk('339137', 1., 1.95), 1.2); A.dat(y, 1.72, sk('339137', 1.12, 1.8), 1.1)
    return bu(y, (1800, 4, 1.1), (60, -5, .8)) * A.bao((0, 0), (.06, 1), (3.35, 1), (3.6, 0))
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
    f = np.interp(A.t, [0, .12, d + .1, 9], [170, 170, 820, 820]); h = A.quet(A.on(.5), f, .5) * A.bao((0, 0), (.12, 0), (.35, 1), (d, 1), (d + .13, 0)); y += .6 * nho(h); A.dat(y, d + .12, sk('340632', 1.25 + .1 * j, .5), .5); A.dat(y, d + .2, mep(nho(dai_loc(A.g.standard_normal(int(.4 * FS)), 1500, 9000) * np.exp(-np.arange(int(.4 * FS)) / FS / .1)), .01, .1), .3); return y
def r042(A, j):
    b = A.bao((0, 0), (.12, 1), (2.25, 1), (2.45, 0)); m = nen(A, ('395042', '395041', '395042')[j], (.8, .9, 1.1)[j], 200, 2200, a=(0, 0, 3)[j], b=(4, 5, 6.7)[j], deu=.8); md = (13, 9, 17)[j]; g = .55 + .45 * np.clip(np.sin(TAU * md * A.t), 0, 1); y = .42 * m * g * b + .3 * th(42, A, j)
    x = lay(('386208', '376195', '386202')[j]); x = nho(vong(type(A)(2.3, True, j + 1), chan(x), min(.05, len(x) / FS * .2)), -20.); A.dat(y, .1, mep(x, .02, .1), 1.); return chan(y, 3.5)
def r057(A, j): return chan(nho(nen(A, '383368', .95, 300, deu=.8) if j == 0 else .7 * nen(A, '244230', 1.35, 900, deu=.95) + .7 * nen(A, '348766', 1., 900, deu=.95)) + .45 * th(57, A, j), 3.)
def r060(A, j):
    y = .55 * th(60, A, j)
    if j < 2: A.dat(y, .05, sk(('386244', '386302')[j], .8, 1.9), 1.)
    else: [A.dat(y, t, mep(sk('386302', r, d), .004, .05), a) for t, r, d, a in ((.05, 1.35, .55, .9), (.75, 1.3, .35, .8), (1.25, 1.42, .7, 1.))]
    return y
def r065(A, j):
    y = .22 * th(65, A, j); L = (('340534', .75, 0), ('156193', .6, 0), ('147589', .85, 0))[j]; A.dat(y, .05, sk(L[0], L[1], 1.7, L[2]), 1.); [A.dat(y, t, sk('340534', r, .9), a) for t, r, a in ((.55, .85, .45), (.95 + .1 * j, .65, .6), (1.25 + .12 * j, .9, .45))]
    t = 1.6 + .12 * j; A.dat(y, t, sk('340534', .55, 1.1), 1.2); A.dat(y, t, sk('386213', .5, 1.1), .9); A.dat(y, t, A.thep(150, .18, .7, 36, dai=.8), .28); return y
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
    y = .5 * th(69, A, j); A.dat(y, .06, sk('386196', 1.1 + .06 * j, .16, 0, 500), .7); A.dat(y, .25 + .03 * j, sk('386196', 1.02 + .06 * j, .16, 0, 500), .7); A.dat(y, .5, mep(sk('208718', (1.25, 1.1, 1.4)[j], .5, 0, 200), .12, .1), .45); A.dat(y, .95, sk('340632', (1.7, 1.55, 1.85)[j], .7, 0, 180), .9); A.dat(y, 1.02, sk('265311', .95, 1., j), .8); return y
def r081(A, j):
    x = nen(A, ('165345', '407012')[j], (1.1, .9)[j], 170, 2600, deu=1.); x = nho(bu(x, (550, 7, 1.3), (120, -8, .8))); return x * song(A, 2 + j, 5, j) + .45 * th(81, A, j) + .22 * cat_nhieu(A, 1500, 6000, 2) * song(A, 3, 6, 1 + j)
def r086(A, j):
    y = np.zeros(A.n); K = (((.15, '422633', .75, 1.), (1.5, '405634', .75, .4), (2.3, '422633', .95, .3)), ((.1, '405634', .7, 1.), (.8, '263931', .9, .45), (2.2, '405634', .85, .5)), ((.12, '263931', .95, .9), (1.1, '422633', .7, .8), (2.6, '405634', .9, .35)))[j]
    for t, i, r, a in K: A.dat(y, t, sk(i, r, 1., 0, 150, 9000, ra=.5), a)
    return y * A.bao((0, 1), (3.2, 1), (4., .0))
def r095(A, j): return 1. * nen(A, ('319184', '341556')[j], (.75, .95)[j], 60, (1500, 1200)[j], deu=.9) + (.6, .85)[j] * nen(A, '344573', (.75, .95)[j], 150, 6000, deu=.8) + .06 * nho(A.loc(A.on(1.2), 60, 190, 2) * song(A, 2, 3)) + .025 * nho(np.sin(TAU * np.round(A.T * (98, 87)[j]) / A.T * A.t))
def r099(A, j): return nen(A, '223127', 1., deu=.3) if j == 0 else nen(A, '427085', 1., 150, deu=.55) + .4 * nen(A, '348830', 1., 120, deu=.8)
def r103(A, j):
    x = nen(A, ('350578', '407014')[j], (.8, .6)[j], 90, (1100, 900)[j], deu=.9) * song(A, 2 + j, 7, 2 * j); return x + .20 * cat_nhieu(A, 2500, 8000, 3) * song(A, 3, 8, 1 + j) + .3 * th(103, A, j) + .09 * nen(A, ('424871', '398004')[j], 1., 2000, deu=.8)
# ---- thay các bản thu có giấy phép không còn chắc trên trang gốc (45659, 146205, 228610, 114049) và sửa nhóm 109–162
def r039(A, j):
    if j < 2: y = np.zeros(A.n); A.dat(y, .05, sk(('340647', '340711')[j], (.8, .85)[j], 2.6), 1.)
    else: y = np.zeros(A.n); A.dat(y, .05, sk('341199', .72, 2.4), 1.)
    A.dat(y, 1.7, sk('398077', 1., 1.), .6); return y + .8 * th(39, A, j)
def r112(A, j):
    i, r = (('376797', 1.), ('74924', 1.), ('353799', .9))[j]; y = np.zeros(A.n); t = .04; so = (5, 6, 4)[j]; b = (.62, .5, .78)[j]
    for k in range(so): A.dat(y, t, sk(i, r * A.g.uniform(.94, 1.06), .5, k, 90, ra=.15), A.g.uniform(.65, 1.1)); t += b * A.g.uniform(.86, 1.14)
    B = type(A)(A.T, False, 40 + j); return y + .22 * (.0 + th(112, B, j)) * (A.t < t)
def r113(A, j):
    x = nen(A, '181572', (1., .92)[j], 60, deu=.4); return x if j == 0 else .8 * x + .45 * th(113, A, j)
def r114(A, j):
    i, r = (('381656', 1.), ('60380', .95), ('208689', .9))[j]; x = lay(i); x = doi(dai_loc(x, 220, 12000), r); e, n = bao_db(x, .1); m = int(2.3 * FS / n); q = [np.std(e[a:a + m]) - .4 * np.mean(e[a:a + m]) for a in range(0, max(1, len(e) - m), 2)]; a = int(np.argmin(q)) * 2 * n
    y = np.zeros(A.n); A.dat(y, .02, nho(mep(chan(x[a:a + int(2.3 * FS)], 3.5), .05, .3), -20.), 1.); return y + .12 * th(114, A, j)
def r116(A, j):
    y = np.zeros(A.n); A.dat(y, .06, sk('386196', (1.5, 1.4, 1.65)[j], .12, 0, 700, ra=.05), .7); h = int(.28 * FS); A.dat(y, .075, mep(nho(dai_loc(A.g.standard_normal(h), 2500, 12000) * np.exp(-np.arange(h) / FS / .07)), .002, .08), .4)
    A.dat(y, .40, mep(sk('391752', (1.25, 1.1, 1.4)[j], .95, j, 400, ra=.12), .08, .1), .7); A.dat(y, .42, sk(('119462', '119461', '119460')[j], 1., 1., 0, 200, ra=.1), .9)
    A.dat(y, 1.45 + .05 * j, A.thep(980 + 90 * j, .05, .9, 22, dai=.4), .3); A.dat(y, 1.46 + .05 * j, sk(('119461', '119460', '119462')[j], 1.05, .4, 1, 200), .7); return y
def r149(A, j):
    y = np.zeros(A.n); t = .1; T_ = []
    while t < 3.35:
        k = len(T_); g = 1 - .1 * k; T_.append(t); A.dat(y, t, sk('249931', (.62, .55, .7)[j] * (1 - .03 * k), .5), 1.1 * g); A.dat(y, t + .004, sk('340632', (1.1, 1., 1.2)[j], .35), .4 * g); A.dat(y, t, A.thinh(120, 55, .25, .05), .22 * g); t += A.g.uniform(.45, 1.05)
    m = np.zeros(A.n); [m.__setitem__(slice(int(u * FS), int(T_[k + 1] * FS) if k + 1 < len(T_) else A.n), 1 - (k + 1) / len(T_)) for k, u in enumerate(T_)]; m[:int(T_[0] * FS)] = 1; w = np.hanning(int(.02 * FS)); m = np.convolve(m, w / w.sum(), 'same')
    hum = sum(np.sin(TAU * 50 * q * A.t + q) / q for q in (1, 2, 3, 4, 6, 8)); return y + .5 * nho(hum) * m
def r161(A, j):
    y = np.zeros(A.n); A.dat(y, .05, sk(('340711', '340647', '341200')[j], (.8, .85, .8)[j], 3.), .7); return y + 1.4 * th(161, A, j)
def r135(A, j): y = np.zeros(A.n); A.dat(y, .04, sk(('258195', '162265', '434430')[j], (.9, 1., .7)[j], 3.8), 1.); return y + (.6, .5, .6)[j] * th(135, A, j)
def r047(A, j):
    y = 1.2 * th(47, A, j); x = doi(lay('237974'), (.75, .66)[j]); y[:len(x[:A.n])] += nho(mep(x[:A.n], .8, 2.5), -20.); [A.dat(y, t + .7 * j, sk('164764', r, 5., q), a) for q, (t, r, a) in enumerate(((3.5, .5, .5), (9.5, .42, .7), (14.8, .55, .45)))]; A.dat(y, 14.5, sk('401630', .5, 4.), .8); return y
def r132(A, j):
    y = (.7, .9, .8)[j] * th(132, A, j); L = ((.25, '245581', .75, 5., 1.), (1.8, '164764', .6, 5., .5)), ((.2, '401630', .8, 3., .8), (.9, '164747', .6, 4., .5), (1.6, '164764', .52, 6., .9)), ((.25, '136629', .6, 4., .9), (1.6, '164764', .7, 5., .6)); [A.dat(y, t, sk(i, r, dd), a) for t, i, r, dd, a in L[j]]; return y
def r107(A, j):
    i, r = (('349138', .85), ('234303', 1.), ('341200', .8))[j]; y = np.zeros(A.n); A.dat(y, .05, sk(i, r, 2.6), 1.); A.dat(y, 2.6, sk('315935', (.8, .8, .72)[j], 1.2), .9); return y + .35 * th(107, A, j)
def r177(A, j):
    y = np.zeros(A.n); i, r = (('340632', .7), ('315935', .55), ('340632', .58))[j]; A.dat(y, .05, sk(i, r, 2.4), 1.); A.dat(y, .3, sk('351312', .7, 2.), .4); return y + (.0, .5, .3)[j] * th(177, A, j)
def r179(A, j): return nen(A, '352418', (.85, 1.)[j], 35, (900, None)[j], deu=.8) + (.7, .0)[j] * th(179, A, j)
def r192(A, j):
    y = np.zeros(A.n); i, r = (('123816', .9), ('376799', .9), ('222468', .95))[j]; A.dat(y, .02, mep(sk(i, r, 2.8, 0, 60, ra=.8), .25, .8), 1.); x = nen(A, '240333', (.95, 1., .9)[j], 200, deu=.9) * A.bao((0, 0), (.9, 0), (1.5, 1), (2.4, .7), (3.3, 0)); return y + .6 * x + .3 * th(192, A, j)
def r200(A, j):
    y = .35 * nho(np.asarray(A.loc(A.on(.4), (200, 260)[j], (800, 1100)[j], 2), float) * A.cham(.4, .3, 1.)) + .25 * nho(np.sin(TAU * (56, 72)[j] * A.t) + .4 * np.sin(TAU * (112, 180)[j] * A.t + 1))
    for t in ((3.1, 11.7), (6.4, 9.2, 16.8))[j]: A.dat(y, t, A.thep((420, 310)[j], .12, .5, 20, dai=.6), .05)
    return y
def r205(A, j):
    y = (1., .55)[j] * th(205, A, j); b = A.bao((0, 0), (1.2, .5), (2.4, 1), (4., .7), (5.7, 0)); y += .5 * nen(type(A)(A.T, False, 60 + j), '97605', (.8, .65)[j], 300)[:A.n] * b
    A.dat(y, .2, sk('237974', (.55, .7)[j], 5.), (.6, .3)[j]); A.dat(y, 1.9 + .3 * j, sk(('341178', '410343')[j], (.5, .42)[j], 3.), (.5, .9)[j]); return y * A.bao((0, 1), (5.3, 1), (5.9, 0), (6, 0))
def r034(A, j):
    y = .55 * th(34, A, j); i, r = (('401630', .8), ('372086', .8), ('401630', .62))[j]; A.dat(y, .08, sk(i, r, 3.4, (0, 0, 1)[j]), 1.); A.dat(y, .12, A.thinh(70, 26, 1.1, .22), .8); A.dat(y, .3, sk('164764', (.6, .7, .52)[j], 3., j), .4); return y
def r108(A, j):
    y = np.zeros(A.n); i, r = (('315935', .5), ('48980', .42), ('340632', .55))[j]; A.dat(y, .05, sk(i, r, 3.4), 1.); A.dat(y, .06, A.thinh(85, 38, .9, .2), .3); return y + (.0, .0, .5)[j] * th(108, A, j)
def r138(A, j):
    i, r = (('164764', 1.), ('245681', 1.), ('164764', .75))[j]; y = np.zeros(A.n); A.dat(y, .04, sk(i, r, 3.6, (0, 0, 1)[j]), 1.); return y + .45 * th(138, A, j)
def r202(A, j):
    y = np.zeros(A.n); A.dat(y, .02, sk('389706', (1., .8, 1.25)[j], .9), (.8, .9, .7)[j]); return y + 1. * th(202, A, j)
# ---- thay ba bản thu của tác giả đã đổi giấy phép sang cấm thương mại (146249, 146234, 146209)
def r044(A, j):
    y = np.zeros(A.n); i, r = (('333080', 1.15), ('50895', 1.), ('386097', 1.2))[j]; A.dat(y, .03, sk(i, r, 1.25), (.55, .8, .8)[j]); return y + .9 * th(44, A, j)
def r055(A, j):
    y = np.zeros(A.n); i, r = (('340684', .85), ('271658', .8), ('340684', .68))[j]; A.dat(y, .02, mep(sk(i, r, 3.3, 0, 60), .01, .5), (.8, 1., .8)[j]); return y + .6 * th(55, A, j)
def r106(A, j):
    y = np.zeros(A.n); i, r = (('383828', 1.), ('154725', 1.), ('383828', .84))[j]; A.dat(y, .02, sk(i, r, 3.8, (0, 0, 1)[j]), 1.)
    if j == 2: [A.dat(y, .3 + .19 * q, dai_loc(sk('386196', 1.1 + .05 * (q % 4), .12), 500), .16 * A.g.uniform(.5, 1.)) for q in range(16)]
    return y + (.25, .25, .4)[j] * th(106, A, j)
# ---- sửa lần cuối theo người kiểm lần 2: bớt lớp tổng hợp che tiếng thật, bỏ 131385, 245581, 144321 (ghép từ bản có giấy phép khác) và 341199 (có giọng loa)
def nguyen(i, r=1., a=0, b=None, lo=None, hi=None, vao=.02, ra=.15):   # lấy liền một đoạn, không cắt theo sự kiện
    x = lay(i)[int(a * FS):int(b * FS) if b else None]; x = doi(x, r); x = dai_loc(x, lo, hi) if lo or hi else x; return mep(nho(x, -20.), vao, ra)
def r013(A, j): return bu(nen(A, '280204', (.72, .76)[j], 130, None, a=(0, 5)[j], deu=.9), (2000, 4, .7)) + .6 * th(13, A, j)
_r022 = r022
def r022(A, j):
    if j == 1: return _r022(A, j)
    y = np.zeros(A.n)
    if j == 0: A.dat(y, .02, mep(sk('127981', 1.15, 1.85), .01, .3), 1.); A.dat(y, 1.55, mep(sk('127981', 1.04, 2.), .18, .3), 1.)
    else: A.dat(y, .02, nguyen('339137', 1., vao=.02, ra=.2), 1.)
    return bu(y, (1800, 3, 1.1), (60, -5, .8)) * A.bao((0, 0), (.04, 1), (3.35, 1), (3.6, 0))
def r038(A, j):
    y = .12 * th(38, A, j); d = (1.7, 1.5, 1.9)[j]; x = nguyen('340648', (1., 1.12, .9)[j], 0, None, 110, None, .1, .1); n = int(d * FS); x = x[:n] if len(x) >= n else vong(type(A)(d, False, j), x); A.dat(y, .1, mep(x * np.linspace(.6, 1, len(x)), .12, .06), 1.)
    A.dat(y, d + .1, sk('340632', 1.15 + .1 * j, .6), .75); A.dat(y, d + .16, mep(nho(dai_loc(A.g.standard_normal(int(.4 * FS)), 1500, 9000) * np.exp(-np.arange(int(.4 * FS)) / FS / .1)), .01, .1), .22); return y
def r039(A, j):
    y = np.zeros(A.n); A.dat(y, .05, sk(('340647', '340711', '340647')[j], (.8, .85, .7)[j], 2.6), 1.); A.dat(y, (1.7, 1.7, 1.5)[j], sk(('398077', '398077', '388568')[j], (1., 1., .95)[j], 1.2), (.6, .6, .9)[j]); return y + (.8, .8, .3)[j] * th(39, A, j)
def r042(A, j):
    b = A.bao((0, 0), (.12, 1), (2.25, 1), (2.45, 0)); m = nen(A, ('395042', '395041', '395042')[j], (.8, .9, 1.1)[j], 200, 2200, a=(0, 0, 3)[j], b=(4, 5, 6.7)[j], deu=.8); md = (13, 9, 17)[j]; y = .42 * m * (.55 + .45 * np.clip(np.sin(TAU * md * A.t), 0, 1)) * b
    x = lay(('386208', '376195', '386202')[j]); x = nho(vong(type(A)(2.3, True, j + 1), chan(x), min(.05, len(x) / FS * .2)), -20.); A.dat(y, .1, mep(x, .02, .1), 1.); return chan(y, 3.5)
def r065(A, j):
    y = np.zeros(A.n); r0 = (.6, .66, .54)[j]
    for q, (t, a) in enumerate(((.05, .7), (.5, .55), (.95, .6), (1.3, .5))): A.dat(y, t + .05 * j * (q % 2), sk('340534', r0 * (1. + .07 * (q % 3)), 1.2), a)
    if j == 1: A.dat(y, .05, mep(sk('156193', .8, 1.6, 0, 120), .05, .2), .9)
    t = 1.6 + .12 * j; A.dat(y, t, sk('340534', r0 * .9, 1.4), 1.15); A.dat(y, t, sk('386213', .55, 1.1, 0, 70), .7); return y
def r067(A, j):
    y = .3 * th(67, A, j); n = 3 if j == 1 else 4; b = (.62, .8, .58)[j]; x = nguyen('340652', (.8, .7, .9)[j], 0, None, 110, None)
    for k in range(n):
        t = .05 + b * k; o = int((.35 * k * FS)) % max(1, len(x) - int(.45 * FS)); A.dat(y, t, mep(x[o:o + int(.42 * FS)], .05, .08), 1.); A.dat(y, t + .4, sk('386196', .8, .18, 0, 250), .4)
    return dai_loc(y, 110)
def r081(A, j): x = nen(A, '165345', (.95, .8)[j], 90, None, a=(0, 6)[j], deu=.9); return x * song(A, 2 + j, 5, j) + .12 * cat_nhieu(A, 1500, 6000, 2) * song(A, 3, 6, 1 + j)
def r086(A, j):
    y = np.zeros(A.n); K = (((.05, '135446', 1., 1.), (1.9, '405634', .8, .25)), ((.05, '135446', .85, 1.), (2.1, '135445', .8, .3)), ((.05, '135445', .8, 1.), (1.6, '405634', .8, .35)))[j]
    for t, i, r, a in K: A.dat(y, t, sk(i, r, 1.6, 0, 90, None, ra=.3), a)
    return y * A.bao((0, 1), (3.2, 1), (3.75, .0))
def r103(A, j): return nen(A, '165345', (.8, .68)[j], 80, 2500, a=(0, 6)[j], deu=.95) * song(A, 2 + j, 6, 2 * j) + (.42, .36)[j] * nen(A, '320061', (1., .92)[j], 1500, None, a=(0, 4)[j], deu=.95) * song(A, 3, 4, 1 + j)
def r112(A, j): r, a = ((1., .5), (.95, 2.6), (1.05, 8.))[j]; y = np.zeros(A.n); A.dat(y, .02, nguyen('244591', r, a, a + 3.2 * r, 150, None, .04, .35), 1.); return chan(y, 3.6)
_r132 = r132
def r132(A, j):
    if j: return _r132(A, j)
    y = .7 * th(132, A, 0); [A.dat(y, t, sk(i, r, dd, q), a) for t, i, r, dd, q, a in ((.25, '136629', .5, 4., 0, .9), (.8, '164747', .75, 5., 1, .7), (1.8, '164764', .6, 5., 0, .6))]; return y
# ---- lần sửa thứ ba: chọn theo tai máy đo trung bình cả vòng lặp; 130 bỏ 159197 (ghép nhiều tiếng không ghi nguồn)
def ru_dien(A, p0=0., f0=520, bien=.32):   # tiếng rít mô-tơ điện lên xuống theo tốc độ, khép kín theo vòng
    f = f0 * (1 + bien * np.sin(TAU * A.t / A.T + p0) + .08 * np.sin(TAU * 3 * A.t / A.T + 1.3)); y = np.zeros(A.n)
    for h, a in ((1, .5), (2.02, 1.), (3.03, .55), (4.98, .35), (7.1, .18)): q = f * h; q = q * np.round(q.mean() * A.T) / (q.mean() * A.T); y += a * np.sin(TAU * np.cumsum(q) / FS + h) * (.75 + .25 * A.cham(1.2, .35, 1.))
    return nho(y * (f / f0) ** 2, -20.)
def r013(A, j): i, g, p = (('133751', .2, 2.), ('258002', .6, 4.))[j]; return nen(A, i, 1., 110, None, deu=.9) * (1 + .32 * np.sin(TAU * A.t / A.T + p)) ** 1.5 + g * ru_dien(A, p)
def r038(A, j):
    r, d = ((.9, 1.7), (1.05, 1.5), (.82, 1.9))[j]; y = .12 * th(38, A, j); x = chan(nguyen('340648', r, 0, None, 110, None, .1, .1), 2.); n = int((d + .08) * FS); x = x[:n] if len(x) >= n else vong(type(A)(d + .08, False, j), x); A.dat(y, .1, mep(x * np.linspace(.6, 1, len(x)), .12, .05), 2.5)
    A.dat(y, d + .1, sk('340632', 1.15 + .1 * j, .6), .75); A.dat(y, d + .16, mep(nho(dai_loc(A.g.standard_normal(int(.4 * FS)), 1500, 9000) * np.exp(-np.arange(int(.4 * FS)) / FS / .1)), .01, .1), .22); return y
def r067(A, j):   # cần kích đạp xuống từng nhát rồi xả hơi ngắn, chung một nhịp
    y = np.zeros(A.n); r, b, n, a = ((.95, .7, 4, .2), (.88, .82, 3, .12), (1.08, .62, 4, .12))[j]
    for k in range(n): A.dat(y, .05 + b * k, mep(sk('126043', r * (1 + .03 * k), .45, k % 2, 120, ra=.06), .02, .06), 1.); A.dat(y, .05 + b * k + .4, mep(sk('388565', 1.2 * (1 + .03 * k), .2, k % 2, 800, ra=.06), .02, .06), a)
    return y
def r086(A, j):
    y = np.zeros(A.n); K = (((.05, 1., 1.), (1.9, .8, .25)), ((.3, .9, 1.), (2.2, 1.1, .22)), ((.05, 1.1, 1.), (1.3, .85, .3)))[j]
    for q, (t, r, a) in enumerate(K): A.dat(y, t, sk('405634' if j == 0 and q else '135446', r, 1.6, 0, 90, None, ra=.3), a)
    return dai_loc(y * A.bao((0, 1), (3., 1), (3.5, 0)), None, 3500)
def r112(A, j): r, a = ((1., 7.), (.93, 5.85), (1.07, 7.6))[j]; y = np.zeros(A.n); A.dat(y, .02, nguyen('244591', r, a, a + 2.9 * r, 250, None, .04, .3), 1.); return chan(y, 3.6)
def r130(A, j):
    y = np.zeros(A.n); K = (((.03, '209996', .85, 1.), (.35, '376463', 1., .5)), ((.03, '209996', 1.1, 1.),), ((.03, '376463', .9, .8), (.12, '209996', .95, .8)))[j]; [A.dat(y, t, sk(i, r, 2.), a) for t, i, r, a in K]; return y
