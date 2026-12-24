"""Tiếng 001–055: động cơ, xe, robot, thủy lực. Mỗi hàm sNNN(A, j) trả sóng mono; B[NNN] = (giây, lặp, số biến thể, không gian, độ ướt, mô tả nghe)."""
from nen_am import *
from functools import partial
B = {}
def lua(vong_phut_dinh): pass
def de(A, t0, dai, j=0, yeu=0.):
    """Mô-tơ đề: rít bánh răng chùng theo từng kỳ nén."""
    n = int(dai * FS); C = Am(dai, False, 900 + j); nh = 8.6 - 1.6 * yeu; k = .5 + .5 * np.sin(TAU * nh * C.t); f = (118 - 22 * yeu) * (1 - .22 * k) * np.minimum(1, C.t / .09 + .35); x = C.mo_to(f, 10, .5, .9, .01) * (.65 + .5 * k); nn = C.loc(np.maximum(0, np.sin(TAU * nh * C.t)) ** 6 * C.on(.8), 60, 420, 1); y = C.loc(x, 90, 5200, 1) + .55 * chuan(nn); clk = C.thep(420, .05, .8, 14, dai=.2); y[:len(clk)] += .8 * clk[:n]; y *= np.minimum(1, C.t / .012) * np.minimum(1, (dai - C.t) / .06); return t0, chuan(y)
def phut_khi(A, t, dai=.55, a=.5, cao=(900, 9000)): n = int(dai * FS); q = np.arange(n) / FS; C = Am(dai, False, int(A.g.integers(1e6))); x = C.loc(C.on(0), *cao) * np.exp(-q / (dai * .33)) * np.minimum(1, q / .004); return t, chuan(x) * a
def may(A, rpm, tai, **k): return A.dong_co(rpm, tai=tai, **k)
def lop_duong(A, nang=1., cao=1800): x = A.loc(A.on(1.), 70, cao, 1) * (1 + .25 * A.cham(1.2, -1, 1)); g = A.loc(np.abs(A.loc(A.on(1.), 200, 900, 1)) ** 2, 30, 2500, 1); return chuan(x) * nang + .12 * chuan(g) * nang
def luot(A, nguon, v=22., h=5., t0=None, c=343.):
    """Nguồn chạy ngang qua người nghe: đổi cao độ, to nhỏ, tối dần khi xa."""
    t0 = A.T * .5 if t0 is None else t0; d = np.sqrt(h * h + (v * (A.t - t0)) ** 2); tre = d / c; tre -= tre.min(); x = np.interp(A.t - tre + tre.max() * 0, np.arange(len(nguon)) / FS, nguon, left=0, right=0); g = h / d; xa = A.loc(x, None, 900, 1); w = np.clip(1.25 - d / (h * 14), .12, 1); return (x * w + xa * (1 - w)) * g ** 1.1
def s001(A, j): t, x = de(A, 0, (1.7, 2.3, 1.4)[j], j, (.2, .7, .4)[j]); A.dat(A.y, .05, x, .8); R0 = (1.45, 1.9, 1.15)[j]; [A.dat(A.y, R0 + .13 * k, nen(Am(.3, False, 50 + j + k).thinh(150, 48, .28, .06) + .4 * Am(.3, False, 60 + j + k).bup(.28, .05, 80, 1600)), .55 / (1 + k)) for k in range(2 + j % 2)]; return A.y
B[1] = (3., False, 3, 'xuong', .10, 'an old truck starter motor cranking, engine fails to start')
def s002(A, j):
    for t, d in ((.1, 1.2), (2.2, 1.7)): _, x = de(A, t, d, j); A.dat(A.y, t, x, .55)
    for t in (1.05, 1.22, 1.5): A.dat(A.y, t, nen(A.thinh(140, 45, .3, .07) + .5 * A.bup(.3, .05, 80, 1500)), .5)
    r = np.interp(A.t, [0, 3.7, 4.3, 5.2, 6.4, 8], [200, 300, 1250, 900, 640, 620]); x = may(A, r, np.interp(A.t, [3.5, 4.2, 5.5, 8], [.9, .8, .35, .25]), go=.6, turbo=.2) * np.interp(A.t, [3.55, 3.95, 8], [0, 1, .85]); return A.y + x
B[2] = (8., False, 3, 'xuong', .12, 'a diesel truck engine starting up and then idling')
s003 = lambda A, j: may(A, 600 + 40 * j + 14 * A.cham(.6, -1, 1), .22, go=.62, tho=1.2); B[3] = (20., True, 2, 'xuong', .07, 'a diesel truck engine idling')
def s004(A, j): k = 4 + j; u = (A.t / 20 * k) % 1; r = np.where(u < .9, 1000 + 1050 * (u / .9) ** .8, 2050 - 1050 * (u - .9) / .1); return may(A, r, np.where(u < .88, .9, .25), go=.4, turbo=1., tho=1.5) + .10 * lop_duong(A)
B[4] = (20., True, 2, 'ngoai', .12, 'a heavy truck accelerating through the gears')
s005 = lambda A, j: may(A, 1950 + 120 * j + 25 * A.cham(.4, -1, 1), .8, go=.3, turbo=1., tho=1.6) * .7 + .34 * lop_duong(A, 1, 2600) + .10 * chuan(A.loc(A.on(1.), 200, 1600, 1) * A.cham(.7, .6, 1)); B[5] = (20., True, 2, 'ngoai', .10, 'a heavy truck driving fast on the highway')
def s006(A, j): r = np.interp(A.t, [0, .9, 1.3, 1.75, 3], [1750, 1950, 1250, 1180, 1500]); tl = np.interp(A.t, [0, .85, .95, 1.6, 1.8, 3], [.8, .85, .05, .05, .75, .9]); y = may(A, r, tl, go=.4, turbo=.8) * (.35 + .65 * tl); A.dat(y, 1.18, A.thep(260 + 50 * j, .06, .7, 24, dai=.5), .55); A.dat(y, 1.42, A.thep(190 + 30 * j, .07, .6, 24, dai=.5), .7); A.dat(y, .98, phut_khi(A, 0, .5, .5)[1], .6); return y
B[6] = (3., False, 3, 'ngoai', .10, 'a truck shifting gears')
def rit_lop(A, f0, ng=1.): f = f0 * (1 + .05 * A.cham(7, -1, 1) + .02 * A.cham(30, -1, 1)); ph = np.cumsum(f) / FS; x = sum(np.sin(TAU * k * ph + 2 * A.cham(20, -1, 1)) / k ** 1.1 for k in (1, 2, 3, 4, 5)); return chuan(A.loc(x * (.7 + .3 * A.cham(25, 0, 1)), 500, 7000, 1) * .8 + .5 * A.quet(A.on(0), f * 1.5, .5)) * ng
def s007(A, j): e = np.interp(A.t, [0, .08, 1.7 + .3 * j, 2.2 + .3 * j, 4], [0, 1, .85, 0, 0]); y = rit_lop(A, (760, 920, 680)[j]) * e * .8 + .5 * lop_duong(A) * np.interp(A.t, [0, 2.2, 2.6, 4], [1, .5, 0, 0]); A.dat(y, 2.25 + .3 * j, phut_khi(A, 0, .9, .8)[1], .7); A.dat(y, 2.2 + .3 * j, A.thep(70, .12, .4, 24, dai=.8), .5); return y
B[7] = (3.6, False, 3, 'pho', .12, 'truck tires screeching, hard braking')
def s008(A, j): r = np.interp(A.t, [0, .7, 1.5 + .2 * j, 4], [620, 610, 160, 60]); y = may(A, r, np.interp(A.t, [0, .7, .9, 4], [.25, .22, .05, 0]), go=.7) * np.interp(A.t, [0, .72, 1.5 + .2 * j, 1.75 + .2 * j, 4], [1, 1, .5, 0, 0]); A.dat(y, 1.62 + .2 * j, A.thep(85, .09, .35, 24, dai=.6), .45); [A.dat(y, t, A.thep(1900 * A.g.uniform(.8, 1.3), .03, .8, 8, dai=.15), .07) for t in A.ngau(2.2, 2.0, 3.8)]; A.dat(y, .68, phut_khi(A, 0, .35, .3)[1], .3); return y
B[8] = (4., False, 3, 'xuong', .12, 'a truck engine shutting off')
def coi(A, F, dai, t0=0., rung=1.):
    C = Am(dai, False, int(A.g.integers(1e6))); e = np.minimum(1, C.t / .05) * np.minimum(1, (dai - C.t) / .10); y = 0
    for f in F: g = f * (1 - .05 * np.exp(-C.t / .035)) * (1 + .003 * C.cham(6, -1, 1)); ph = np.cumsum(g) / FS; y = y + np.tanh(3.2 * (np.sin(TAU * ph) + .45 * np.sin(2 * TAU * ph + .6) + .3 * np.sin(3 * TAU * ph)))
    y = C.formant(y, [(620, 2, .7), (1250, 2.2, 1.), (2500, 2.5, .6)]) + .35 * C.loc(y, 200, 5000, 1) + rung * .12 * C.loc(C.on(0), 900, 7000, 1); return chuan(y * e)
s009 = lambda A, j: (A.dat(A.y, .1, coi(A, ((311, 370, 466), (277, 349, 415), (233, 294, 370))[j], (1.9, 1.2, 2.4)[j])), A.dat(A.y, 1.6, coi(A, (277, 349, 415), 1.1)) if j == 1 else 0, A.y)[-1]; B[9] = (3.2, False, 3, 'ngoai', .25, 'a loud truck air horn')
def s010(A, j): y = sum(may(Am(20, True, 70 + 9 * j + k), 1350 + 110 * k + 40 * j, .6, go=.1, turbo=.3) * Am(20, True, 170 + k).cham(.13, .2, 1) for k in range(5)); return A.loc(chuan(y), 35, 700, 1) + .22 * A.loc(lop_duong(A), 60, 900, 1)
B[10] = (20., True, 2, 'nui', .5, 'a convoy of trucks driving in the distance')
def s011(A, j):
    y = np.zeros(A.n)
    for k in range(5): C = Am(9., False, 300 + 20 * j + k); x = may(C, C.g.uniform(1500, 1900) * np.ones(C.n), .8, go=.35, turbo=.8) * .8 + .7 * lop_duong(C, 1, 3200); A.dat(y, k * 4. + C.g.uniform(-.3, .3), luot(C, x, 19 + 2 * C.g.random(), 4.5) * np.minimum(1, C.t / 1.) * np.minimum(1, (9 - C.t) / 1.))
    return y + .05 * lop_duong(A)
B[11] = (20., True, 2, 'ngoai', .12, 'heavy trucks passing by close on a road')
def s012(A, j): F = [196, 220, 233, 247, 262, 277, 294, 311, 330, 349, 370, 392]; p = [3, 7, 0, 10, 5, 1, 8, 11, 4, 2, 9, 6]; p = p[j * 4:] + p[:j * 4]; [A.dat(A.y, .2 + 1.18 * k + A.g.uniform(-.05, .05), coi(A, (F[i], F[i] * 1.26), 1.35 if k < 11 else 2.2), .85) for k, i in enumerate(p)]; return A.y
B[12] = (17., False, 3, 'nui', .45, 'many different truck horns honking one after another')
s013 = lambda A, j: .55 * A.mo_to(430 + 60 * j + 14 * A.cham(.2, -1, 1), 3, .1, .2) + .75 * lop_duong(A, 1, 1700) + .12 * chuan(A.loc(A.on(1), 300, 2400, 1)); B[13] = (20., True, 2, 'pho', .10, 'an electric car driving quietly, soft tire noise and electric whine')
def s014(A, j): u = A.t / 20; r = 190 + 330 * (.5 - .5 * np.cos(TAU * u * (1 + j))); return sum(A.mo_to(r * (1 + .09 * k), 5, .15, .5) * Am(20, True, 40 + k + 9 * j).cham(.2, .4, 1) for k in range(5)) * .4 + .8 * lop_duong(A, 1, 1500) * (.5 + .5 * r / 520) + .25 * chuan(A.loc(A.on(1.6), 30, 120, 1))
B[14] = (20., True, 2, 'pho', .2, 'electric trucks accelerating together, rising electric motor whine')
def ser(A, t, dai, f0, f1, a=.5, **k): C = Am(dai, False, int(A.g.integers(1e6))); f = np.interp(C.t, [0, dai * .2, dai * .8, dai], [f0 * .6, f1, f1, f0 * .7]); x = C.mo_to(f, k.get('sac', 6), k.get('nhieu', .35), k.get('rang', .6)) * np.minimum(1, C.t / .02) * np.minimum(1, (dai - C.t) / .04); return A.dat(A.y, t, chuan(C.loc(x, 120, 7500, 1)), a)
def bip(A, t, f, dai, a=.5, vuong=.3, ven=.006): q = np.arange(int(dai * FS)) / FS; x = np.sin(TAU * f * q) + vuong * np.sin(3 * TAU * f * q) / 3 + vuong * np.sin(5 * TAU * f * q) / 5; return A.dat(A.y, t, x * np.minimum(1, q / ven) * np.minimum(1, (dai - q) / ven), a)
def s015(A, j): ser(A, .05, .75, 210, 330, .5); [A.dat(A.y, t, A.thep(f, .16, .85, 36, dai=1.2), a) for t, f, a in ((.82, 180 + 30 * j, 1.), (.90, 340, .6), (1.18, 240, .8))]; bip(A, 1.55, 1250, .09, .18); bip(A, 1.72, 1250, .09, .18); return A.y
B[15] = (2.4, False, 3, 'pho', .14, 'a heavy metal clamp locking with a clunk, mechanical lock')
def mot_xi(A, rpm, tai, **k): return A.dong_co(rpm, 1, tai, ong=(.9, .5), giat=.16, deu=0, **k)
def s016(A, j):
    for k in range(2 + j % 2): A.dat(A.y, .1 + .55 * k, chuan(A.quet(Am(.35, False, k).on(.5), np.linspace(300, 900, int(.35 * FS)), 1.) * np.hanning(int(.35 * FS))), .35); A.dat(A.y, .32 + .55 * k, nen(A.thinh(170, 70, .2, .05)), .5)
    t0 = .1 + .55 * (2 + j % 2) - .1; r = np.interp(A.t, [t0, t0 + .5, t0 + 1.3, 4], [900, 3300, 2100, 1900]); return A.y + mot_xi(A, r, .6, go=.45, tho=1.4) * np.interp(A.t, [t0, t0 + .12, 4], [0, 1, .9])
B[16] = (4., False, 3, 'pho', .14, 'a small motorcycle engine kick starting and sputtering')
def lach_cach(A, md, f=(300, 2600), a=1.): y = np.zeros(A.n); [A.dat(y, t, A.thep(math.exp(A.g.uniform(*map(math.log, f))), .035, .75, 10, dai=.2), A.g.uniform(.1, 1) ** 2) for t in A.ngau(md)]; return chuan(y) * a
s017 = lambda A, j: mot_xi(A, 2700 + 300 * A.cham(.5, -1, 1) + 150 * j, .55, go=.4, tho=1.4) * .8 + lach_cach(A, 16, a=.55) + .3 * chuan(A.loc(A.on(1.4), 40, 260, 1) * A.cham(3, 0, 1) ** 2); B[17] = (20., True, 2, 'ngoai', .1, 'a small old motorcycle engine driving on a bumpy road, rattling')
def s018(A, j): u = .5 - .5 * np.cos(TAU * A.t / 20 * 2); y = A.dong_co(1100 + 500 * u + 60 * j, 4, .35, ong=(1.4, .8), go=.45) * .75 + .3 * A.mo_to(300 + 160 * u, 6, .4, .8); q = np.zeros(A.n); [A.dat(q, 10 + .9 * k, (lambda z: np.sin(TAU * 1180 * z) * np.minimum(1, z / .005) * np.minimum(1, (.42 - z) / .005))(np.arange(int(.42 * FS)) / FS)) for k in range(8)]; return y + .14 * q + lach_cach(A, 4, a=.3)
B[18] = (20., True, 2, 'xuong', .18, 'a forklift driving in a warehouse with reversing beeps')
def s019(A, j): _, x = de(A, 0, .9, j, .3); A.dat(A.y, .02, x, .5); r = np.interp(A.t, [.8, 1.5, 4], [260, 900, 720]); return A.y + A.dong_co(r, 2, .55, ong=(1.6, .7), go=.7, giat=.14, tho=.8) * np.interp(A.t, [.8, 1.1, 4], [0, 1, .95])
B[19] = (4., False, 3, 'ngoai', .1, 'an old farm tractor engine starting, chugging')
def s020(A, j): u = A.cham(.35, 0, 1); y = may(A, 1450 + 260 * u + 60 * j, .4 + .5 * u, go=.5) * .7 + .30 * A.mo_to(620 + 420 * A.cham(.5, 0, 1), 4, .5, .3); [A.dat(y, t, Am(2.2, False, int(t * 100)).vun(2.2, 90, 'da', f=(90, 1600), tat=(.006, .05)), .5) for t in (3.2, 9.6, 15.4)]; [A.dat(y, t, A.thep(75, .3, .5, 40, dai=1.6), .6) for t in (2.6, 7.2, 12.4, 18.)]; return y
B[20] = (20., True, 2, 'ngoai', .12, 'an excavator working at a construction site, diesel engine and digging')
def s021(A, j): y = A.dong_co(520 + 30 * j + 20 * A.cham(.3, -1, 1), 8, .85, ong=(4.2, 2.1), go=.45, tho=1.4) * .85 + .3 * chuan(A.loc(A.on(2), 20, 70, 2)); T = 20 / 34; [A.dat(y, k * T, A.thep(130 * A.g.uniform(.9, 1.15), .10, .65, 28, dai=.6), .30 * A.g.uniform(.6, 1.1)) for k in range(34)]; q = np.zeros(A.n); [A.dat(q, k * T * 2 + .2, chuan(rit_lop(Am(.4, False, k), A.g.uniform(900, 1300)) * np.hanning(int(.4 * FS))), .12) for k in range(17)]; return y + q
B[21] = (20., True, 2, 'ngoai', .15, 'a huge bulldozer with clanking tank tracks, deep diesel engine')
def s022(A, j): P = [(0, 2600), (.35, 8200), (.7, 3600), (1.15, 8600), (1.6, 3400), (2.1, 8900), (2.7, 4200), (3.4, 2500)]; r = np.interp(A.t, [p[0] * (1 + .08 * j) for p in P], [p[1] for p in P]); d = np.gradient(r); return A.dong_co(r, 8, np.where(d > 0, .95, .25), ong=(1.1, .55), go=.12, giat=.05, deu=.10, tho=2.)
B[22] = (3.6, False, 3, 'pho', .16, 'a race car engine revving loudly')
def s023(A, j): C = Am(5., False, 11 + j); x = C.dong_co(8300 - 600 * j, 8, .95, ong=(1.1, .55), go=.1, giat=.05, tho=2.) + .4 * lop_duong(C, 1, 5000); D = Am(5., False, 5); y = luot(D, x, (74, 66, 82)[j], 6., 2.4); return y[int(.6 * FS):int(.6 * FS) + A.n]
B[23] = (3.8, False, 3, 'ngoai', .18, 'a race car passing by at high speed')
def s024(A, j): e = nen(A.bup(.5, .035, 60, 12000, len_=.0004) + 1.2 * A.thinh(160, 42, .5, .09), 4); A.dat(A.y, .05, e); A.dat(A.y, .07, phut_khi(A, 0, 1.1, .5, (500, 6500))[1]); [A.dat(A.y, .35 + .115 * k * (1 + .03 * k), A.bup(.09, .02, 120, 1500), .45 * .93 ** k) for k in range(18)]; return A.y
B[24] = (2.8, False, 3, 'pho', .3, 'a tire blowout, loud bang and air hiss')
def nghien(A, md, f, tat=(.002, .010), a=1.): y = np.zeros(A.n); [A.dat(y, t, A.bup(.03, A.g.uniform(*tat), fr * .7, fr * 1.8), A.g.uniform(.1, 1) ** 2) for t in A.ngau(md) for fr in (math.exp(A.g.uniform(*map(math.log, f))),)]; return chuan(y) * a
s025 = lambda A, j: .6 * chuan(A.loc(A.on(.6), 500, 5200, 1) * A.cham(1.5, .5, 1)) + nghien(A, 90, (1500, 7000), a=.9) + .35 * chuan(A.loc(A.on(1.6), 40, 200, 1)) + .15 * chuan(A.quet(A.on(0), 1400 + 700 * A.cham(1., -1, 1), .25)); B[25] = (20., True, 2, 'ngoai', .06, 'tires rolling on ice and packed snow, crunching')
s026 = lambda A, j: .9 * chuan(A.loc(A.on(.4), 700, 8000, 1) * A.cham(2.5, .45, 1)) + nghien(A, 60, (900, 5000), a=.5) + .45 * chuan(A.loc(A.on(1.6), 40, 180, 1) * A.cham(2, .4, 1)); B[26] = (20., True, 2, 'ngoai', .04, 'tires driving on sand and gravel')
def s027(A, j): T = 20 / 46; y = nghien(A, 110, (900, 6500), (.003, .02), .9) + .4 * chuan(A.loc(A.on(1.6), 35, 160, 1)); [A.dat(y, k * T, A.thep(210 * A.g.uniform(.85, 1.2), .07, .8, 24, dai=.4), .35 * A.g.uniform(.5, 1.1)) for k in range(46)]; [A.dat(y, k * T + .1, Am(.5, False, k).vun(.5, 70, 'da', f=(700, 5000), tat=(.002, .012)), .5) for k in range(46)]; return y
B[27] = (20., True, 2, 'ngoai', .1, 'metal tank tracks crunching over ice')
def s028(A, j): A.dat(A.y, .10, A.thep(620 + 90 * j, .05, .85, 18, dai=.4), .7); A.dat(A.y, .17, A.thep(240, .07, .6, 24, dai=.5), .8); f = np.interp(np.linspace(0, 1, int(.7 * FS)), [0, .3, 1], [380, 560 + 60 * j, 430]); C = Am(.7, False, 8 + j); A.dat(A.y, .3, chuan(sum(np.sin(TAU * k * np.cumsum(f * (1 + .03 * C.cham(18, -1, 1))) / FS) / k for k in range(1, 7)) * C.cham(22, 0, 1) ** 2 * np.hanning(C.n)), .30); A.dat(A.y, 1.02, A.thep(95, .10, .35, 24, dai=.6), .55); return A.y
B[28] = (1.9, False, 3, 'pho', .10, 'an old truck door opening with a creak')
def s029(A, j): A.dat(A.y, .12, nen(A.thep(72 + 8 * j, .13, .45, 40, dai=1.) + .8 * A.thinh(120, 55, .4, .07) + .35 * A.bup(.2, .02, 200, 5000), 2.5)); A.dat(A.y, .145, A.thep(820, .035, .85, 16, dai=.3), .45); [A.dat(A.y, .22 + .06 * k, A.thep(1300 + 300 * k, .03, .8, 8, dai=.15), .10) for k in range(3)]; return A.y
B[29] = (1.5, False, 3, 'pho', .14, 'a truck door slamming shut')
def s030(A, j): y = A.mo_to(98 + 6 * j, 8, .3, .4) * .55 * A.bao((0, 0), (.25, 0), (.4, 1), (3.2, 1), (3.4, 0)) + .7 * chuan(A.loc(A.on(.3), 350, 3200, 1) * A.cham(6, .4, 1)) * A.bao((0, 0), (.6, 0), (.8, 1), (3.1, 1), (3.25, 0)) + .35 * chuan(A.bot(90, (300, 1500), .014)) * A.bao((0, 0), (.7, 0), (.9, 1), (3.1, 1), (3.3, 0)); A.dat(y, .12, A.thep(700, .05, .8, 16, dai=.3), .5); A.dat(y, 3.35, A.thep(560, .06, .8, 16, dai=.4), .8); return y
B[30] = (4., False, 3, 'ngoai', .1, 'pumping gasoline at a gas station, fuel pump running')
# ---- robot, thủy lực
def tl(A, t, dai, f0, f1, a=.5):
    """Xi lanh thủy lực: rít dầu qua van + bơm + khởi/dừng có tiếng khựng."""
    C = Am(dai, False, int(A.g.integers(1e6))); f = np.interp(C.t, [0, dai], [f0, f1]); x = 1.1 * C.quet(C.on(0), f, .35) + .45 * C.quet(C.on(0), f * 2.6, .4) + .55 * C.mo_to(f * .22, 6, .1, .5); x = x * (1 + .3 * np.sin(TAU * 47 * C.t)) * np.minimum(1, C.t / .05) * np.minimum(1, (dai - C.t) / .05); A.dat(A.y, t, chuan(C.loc(x, 90, 8000, 1)), a); return A.y
def buoc(A, t, nang, f0, a=1.):
    """Bước chân máy: thịch đất + tấm thép dội + vụn rơi. nang = tấn quy đổi."""
    A.dat(A.y, t, nen(A.thinh(95, 24 + 200 / (nang + 6), .9, .10 + .02 * math.log(nang + 1)) * 1.3 + A.bup(.5, .05, 40, 900) * .8, 2.5), a); A.dat(A.y, t + .004, A.thep(f0, .22 + .03 * math.log(nang + 1), .6, 46, dai=2.), .62 * a); A.dat(A.y, t + .05, A.thep(f0 * 2.7, .12, .8, 24, dai=.9), .28 * a); A.dat(A.y, t + .06, A.vun(1.1, 45, 'da', f=(200, 2600), tat=(.003, .03)), .25 * a); return A.y
def s031(A, j):
    L = [(.2, 1.3, 300, 900), (1.6, 1.5, 420, 1300), (3.3, 1.2, 260, 700), (4.7, 1.7, 500, 1500), (6.6, 1.5, 300, 1100), (8.3, 1.8, 420, 900), (10.4, 1.3, 260, 1300)]
    for k, (t, d, a, b) in enumerate(L): t += .12 * j * math.sin(k); tl(A, t, d, a, b, .42); ser(A, t + .1, d * .8, 150 + 40 * (k % 3), 260 + 60 * (k % 4), .30); A.dat(A.y, t + d, A.thep(110 + 35 * (k % 4), .28, .8, 46, dai=1.8), .85); A.dat(A.y, t + d + .07, A.thep(420 + 90 * (k % 3), .10, .85, 24, dai=.7), .45); A.dat(A.y, t + d * .5, A.thep(700 + 120 * k, .05, .85, 16, dai=.3), .28)
    buoc(A, 12.2, 40, 62, 1.); buoc(A, 12.75, 40, 58, .9); A.dat(A.y, 13.2, phut_khi(A, 0, 1.3, .5)[1]); r = np.interp(A.t, [0, 11, 12.8, 15], [500, 700, 1500, 700]); return A.y + .34 * may(A, r, .5, go=.4)
B[31] = (15., False, 2, 'pho', .2, 'a giant robot transforming, metal plates shifting, servos and hydraulics')
def s032(A, j): ser(A, .02, .35, 260, 420, .3); A.dat(A.y, .38, nen(A.thep(150 + 25 * j, .22, .9, 46, dai=1.4) + .5 * A.thinh(140, 60, .3, .05), 2.)); A.dat(A.y, .47, A.thep(520 + 60 * j, .08, .9, 20, dai=.6), .55); A.dat(A.y, .55, phut_khi(A, 0, .45, .3)[1]); return A.y
B[32] = (1.8, False, 3, 'xuong', .16, 'a heavy metal joint locking into place with a loud clank')
def s033(A, j): tl(A, 0, .42, 700, 380, .25); buoc(A, .45, 45, 70 + 8 * j); A.dat(A.y, .95, phut_khi(A, 0, .4, .16)[1]); return A.y
B[33] = (2.6, False, 3, 'pho', .2, 'a giant robot footstep, heavy metallic stomp')
def s034(A, j): buoc(A, .3, 900, 36 + 4 * j); A.dat(A.y, .3, nen(A.thinh(60, 19, 2.4, .5)), .9); A.dat(A.y, .42, A.vun(2.8, 80, 'da', f=(70, 1800), tat=(.006, .06)), .6); A.dat(A.y, .32, A.thep(27, .9, .35, 60, dai=3.4), .6); return A.y
B[34] = (4., False, 3, 'pho', .4, 'an enormous giant footstep, deep earth shaking impact with debris')
def s035(A, j): ser(A, 0, .20, 420, 640, .22); A.dat(A.y, .22, nen(A.thep(330 + 40 * j, .09, .75, 30, dai=.7) + .6 * A.thinh(180, 85, .2, .04))); A.dat(A.y, .29, A.thep(980, .04, .8, 14, dai=.3), .3); return A.y
B[35] = (1.1, False, 3, 'xuong', .14, 'a small robot footstep, metal foot on the floor')
def s036(A, j): tl(A, .05, 1.7, 260, 900, .5); tl(A, 1.3, 1.3, 420, 760, .4); ser(A, .2, 2.0, 130, 230, .3); [A.dat(A.y, t, A.thep(f, .2, .7, 40, dai=1.2), a) for t, f, a in ((.1, 90, .7), (1.2, 180, .5), (2.65, 105 + 10 * j, .9))]; A.dat(A.y, 2.8, phut_khi(A, 0, .7, .3)[1]); return A.y
B[36] = (3.9, False, 3, 'pho', .18, 'a big robot standing up, hydraulic hiss and servo motors')
def s037(A, j): ser(A, 0, .5, 380, 150, .35); buoc(A, .55, 60, 62 + 6 * j, .7); buoc(A, .95, 160, 44, 1.); [A.dat(A.y, 1.05 + A.g.exponential(.35), A.thep(A.g.uniform(120, 900), .14, .75, 28, dai=1.), .4 * A.g.random()) for _ in range(14)]; A.dat(A.y, 1.05, A.vun(2.2, 45, 'thep', f=(400, 2800)), .4); return A.y
B[37] = (3.8, False, 3, 'pho', .24, 'a big metal robot falling down and crashing on the ground')
s038 = lambda A, j: (tl(A, .06, 1.5 + .3 * j, 380, 1300 + 200 * j, .8), A.dat(A.y, .03, A.thep(300, .06, .7, 20, dai=.4), .35), A.dat(A.y, 1.58 + .3 * j, A.thep(170, .1, .7, 30, dai=.7), .6), A.y)[-1]; B[38] = (2.8, False, 3, 'xuong', .12, 'a hydraulic piston extending')
s039 = lambda A, j: (tl(A, .06, 1.3 + .3 * j, 1300 + 200 * j, 420, .8), A.dat(A.y, 1.36 + .3 * j, A.thep(150, .12, .75, 30, dai=.8), .7), A.dat(A.y, 1.42 + .3 * j, phut_khi(A, 0, .6, .5)[1]), A.y)[-1]; B[39] = (2.8, False, 3, 'xuong', .12, 'a hydraulic piston retracting with air release')
s040 = lambda A, j: chuan(A.loc(A.mo_to(74 + 12 * j + 2 * A.cham(.4, -1, 1), 9, .3, 1.), 60, 4200, 1)) + .12 * lach_cach(A, 6); B[40] = (20., True, 2, 'xuong', .08, 'an electric motor humming slowly')
s041 = lambda A, j: chuan(A.loc(A.mo_to(330 + 60 * j + 6 * A.cham(.6, -1, 1), 8, .5, .8), 150, 11000, 1)); B[41] = (20., True, 2, 'xuong', .08, 'a high speed electric motor whirring')
def s042(A, j): md = (13, 9, 17)[j]; [A.dat(A.y, .08 + k / md + A.g.uniform(-.004, .004), A.thep(620 * A.g.uniform(.9, 1.15), .05, .85, 20, dai=.4), .5 + .5 * (k % 3 == 0)) for k in range(int(2.2 * md))]; return A.y + .22 * chuan(A.loc(A.on(.5), 200, 2500, 1)) * A.bao((0, 0), (.1, 1), (2.2, 1), (2.35, 0))
B[42] = (2.7, False, 3, 'xuong', .15, 'metal gears turning and clicking, ratchet mechanism')
def s043(A, j): ser(A, .02, .42, 300, 520, .4); tl(A, .1, .35, 600, 900, .3); A.dat(A.y, .46, nen(A.thep(260 + 50 * j, .14, .95, 40, dai=1.)), 1.); A.dat(A.y, .50, A.thep(900, .05, .9, 16, dai=.3), .4); return A.y
B[43] = (1.5, False, 3, 'xuong', .14, 'a robotic metal claw clamping shut')
def s044(A, j): ser(A, .05, .55, 340 + 60 * j, 560, .8, nhieu=.25); ser(A, .75, .32, 480, 380, .6, nhieu=.25); A.dat(A.y, 1.08, A.thep(700, .03, .7, 14, dai=.2), .3); return A.y
B[44] = (1.4, False, 3, 'phong', .12, 'a robot servo motor turning')
def s045(A, j): t = A.t; f = 220 + (900 + 200 * j) * em_(t / .45); y = np.sin(TAU * np.cumsum(f) / FS) * A.bao((0, 0), (.03, .6), (.45, 1), (.9, .25), (1.4, 0)); y = y + .5 * np.sin(TAU * np.cumsum(f * 1.5) / FS) * A.bao((0, 0), (.3, .4), (.5, .8), (1.2, 0)) + .25 * A.loc(A.on(0), 3000, 12000, 1) * A.bao((0, 0), (.42, 0), (.45, .7), (.6, 0)); A.dat(y, .02, A.thep(1500, .02, .9, 10, dai=.1), .5); return y
def em_(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
B[45] = (1.5, False, 3, 'phong', .18, 'a sci-fi robot powering up, electronic activation sound')
def s046(A, j): u = .5 - .5 * np.cos(TAU * A.t / 20 * (3 + j)); x = A.formant(A.on(1.2), [(52, 3, 1.4), (96, 4, 1.), (170, 4, .7), (420, 3, .25)]); y = chuan(x) * (.15 + .85 * u ** 1.5) + .28 * chuan(A.quet(A.on(.6), 260 + 380 * u, .8)) * (.1 + u); return y + .20 * A.mo_to(31, 6, .1, .6) + .12 * lach_cach(A, 2.5, (90, 500))
B[46] = (20., True, 2, 'nui', .35, 'slow deep breathing of a giant machine, low rumble')
def s047(A, j): A.y += chuan(A.loc(A.on(2), 18, 90, 2)) * A.bao((0, 0), (3, .5), (9, 1), (15, .9), (19, .2), (21, 0)) * .9; [tl(A, t, 4., 90, 260, .35) for t in (1., 5., 9.5)]; [A.dat(A.y, t, A.thep(f, .8, .35, 60, dai=4.), .7) for t, f in ((2., 34), (6.2, 28), (10.4, 40), (14.6, 25))]; [A.dat(A.y, t, A.vun(4.5, 60, 'da', f=(60, 2200), tat=(.006, .07)), .55) for t in (1.5, 5.5, 9.8, 14.)]; A.dat(A.y, 14.7, nen(A.thinh(60, 18, 3., .7)), 1.); return A.y
B[47] = (21., False, 2, 'nui', .5, 'a mountain sized machine rising, deep rumble, rocks and debris falling')
def s048(A, j): [(ser(A, .28 * k, .18, 300 + 40 * (k % 3), 460, .16), A.dat(A.y, .2 + .28 * k + A.g.uniform(-.015, .015), nen(A.thep(240 * A.g.uniform(.85, 1.2), .09, .75, 30, dai=.7) + .5 * A.thinh(150, 70, .2, .04)), .6 + .3 * (k % 2))) for k in range(6)]; return A.y
B[48] = (2.6, False, 3, 'ngoai', .14, 'a six legged robot walking, quick metallic footsteps')
def s049(A, j): y = .4 * may(A, 480, .7, go=.3) + .3 * chuan(A.loc(A.on(2), 20, 80, 2)); A.y = y; [(buoc(A, 1. + 5 * k + .3 * j, 700, 34 + 3 * (k % 2), 1.), tl(A, 2.6 + 5 * k, 2.6, 140, 420, .3)) for k in range(4)]; [A.dat(A.y, 1.5 + 5 * k, A.vun(2.2, 60, 'cat', f=(300, 3000)), .3) for k in range(4)]; return A.y
B[49] = (20., True, 2, 'ngoai', .35, 'a colossal walking machine, slow massive metal footsteps and hydraulics')
def s050(A, j): y = .5 * chuan(A.loc(A.mo_to(112 + 6 * j, 9, .3, .9), 60, 3500, 1)) + .4 * chuan(A.loc(A.on(1.4), 60, 900, 1) * A.cham(1.5, .5, 1)); T = 20 / 14; [(A.dat(y, k * T, A.thep(95, .14, .6, 30, dai=.8), .45), A.dat(y, k * T + .16, A.thep(95, .14, .6, 30, dai=.8), .35)) for k in range(14)]; C = chuan(rit_lop(A, 1250) * A.cham(.5, 0, 1) ** 3); return y + .16 * C
B[50] = (20., True, 2, 'ngoai', .2, 'a gantry crane moving on rails, metal rumbling and squeaking')
def s051(A, j): f = [27.5, 41.2, 55, 82.4, 110]; ph = lambda q: q * round(q * 20) / (q * 20); y = sum(np.sin(TAU * round(q * 20) / 20 * A.t + i) * A.cham(.15 + .05 * i, .3, 1) / (1 + .35 * i) for i, q in enumerate(f)); return chuan(y) + .3 * chuan(A.formant(A.on(1.4), [(55, 9, 1), (131, 12, .6), (262, 16, .3)]) * A.cham(.3, .3, 1))
B[51] = (20., True, 2, 'ham', .5, 'a deep mysterious low frequency machine hum')
def s052(A, j): f = np.interp(A.t, [0, 1.6, 2.4], [70, 105 + 12 * j, 150]); ph = np.cumsum(f * (1 + .05 * A.cham(9, -1, 1))) / FS; gi = np.maximum(0, np.sin(TAU * ph)) ** 14; y = sum(A.cong(gi + .02 * A.on(0) * gi, q, 26, a) for q, a in ((210, 1.), (347, .9), (590, .8), (1010, .6), (1720, .4), (2900, .2))); y = chuan(y) * A.bao((0, .2), (1.2, .8), (2.1, 1), (2.3, 0), (3, 0)); [A.dat(y, t, A.thep(300, .2, .85, 36, dai=.9), .5) for t in (.9, 1.7)]; A.dat(y, 2.3, A.thep(120, .3, .9, 46, dai=.7), 1.); return y
B[52] = (3., False, 3, 'xuong', .25, 'metal creaking and groaning under stress')
s053 = lambda A, j: (A.dat(A.y, .04, A.thep(800, .03, .85, 14, dai=.2), .4), A.dat(A.y, .05, phut_khi(A, 0, (1.4, .8, 2.2)[j], 1., (700, 12000))[1]), A.y)[-1]; B[53] = (2.5, False, 3, 'xuong', .14, 'a pressure valve releasing steam, air hiss')
def s054(A, j):
    for k in range(4 + j): t = .1 + .42 * k + A.g.uniform(-.05, .05); ser(A, t, .22, 260, A.g.uniform(200, 520), .5, nhieu=.8); A.dat(A.y, t + .2, A.thep(A.g.uniform(300, 700), .05, .9, 20, dai=.3), .7); tia(A, t + .1, .16, .35)
    return A.y
def tia(A, t, dai, a=.6):
    """Tia điện: lách tách dày, gắt."""
    n = int(dai * FS); y = np.zeros(n + 2000); u = 0.
    while u < dai: e = A.bup(.006, .0008 * A.g.uniform(.4, 2.5), 1500, 16000, len_=.0002); i = int(u * FS); y[i:i + len(e)] += e * A.g.uniform(.15, 1) ** 2; u += A.g.exponential(.0035)
    q = np.arange(len(y)) / FS; y = y + .35 * np.sign(np.sin(TAU * 100 * q)) * np.abs(y) ** .5 * .5 * A.g.random(); return A.dat(A.y, t, chuan(y[:n] * np.minimum(1, (dai - q[:n]) / .01)), a)
B[54] = (3., False, 3, 'xuong', .14, 'a broken robot malfunctioning, grinding servo and electric sparks')
def s055(A, j): f = np.interp(A.t, [0, .2, 2.2 + .3 * j], [430, 400, 36]); y = chuan(A.loc(A.mo_to(f, 8, .25, .5), 40, 7000, 1)) * A.bao((0, .8), (.3, .9), (1.6, .6), (2.4 + .2 * j, 0), (3.4, 0)); A.dat(y, 2.35 + .2 * j, A.thep(110, .14, .5, 30, dai=.8), .7); A.dat(y, .1, A.thep(1200, .02, .9, 10, dai=.1), .3); return y
B[55] = (3.4, False, 3, 'xuong', .16, 'a machine powering down, motor winding down to silence')
