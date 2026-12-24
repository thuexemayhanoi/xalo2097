"""Tiếng 056–145: xưởng, thời tiết, cửa hầm, sinh hoạt, va chạm và phá hủy."""
from nen_am import *
from am_1 import tl, ser, buoc, tia, phut_khi, lach_cach, nghien, rit_lop, lop_duong, may, coi, luot, bip, em_, B as B1
import am_1
B = {}
def lien(A, e, dai):   # cắt/kéo dài đoạn cho đủ
    n = int(dai * FS); return np.pad(e, (0, max(0, n - len(e))))[:n]
def s056(A, j): y = np.zeros(A.n); [A.dat(y, t, A.bup(.012, .0018 * A.g.uniform(.4, 2.2), 900, 15000, len_=.0002), A.g.uniform(.1, 1) ** 2) for t in A.ngau(170)]; bat = (A.cham(.35, 0, 1) > .22).astype(float); bat = np.convolve(np.r_[bat[-2400:], bat, bat[:2400]], np.ones(1200) / 1200, 'same')[2400:-2400]; return (chuan(y) + .30 * chuan(A.loc(A.on(0), 1500, 11000, 1) * (.6 + .4 * np.sign(np.sin(TAU * 100 * A.t))) * A.cham(14, .4, 1)) + .20 * np.tanh(3 * np.sin(TAU * 100 * A.t)) * .5) * (.05 + .95 * bat)
B[56] = (20., True, 2, 'xuong', .1, 'arc welding, electric crackling and buzzing')
s057 = lambda A, j: chuan(A.loc(A.on(-.3), 1800, 16000, 1) * (.85 + .15 * A.cham(40, -1, 1))) + .35 * chuan(A.quet(A.on(0), 5200 + 700 * j + 500 * A.cham(1.5, -1, 1), .15)) + .25 * chuan(A.loc(A.on(1), 200, 900, 1)) + .3 * nghien(A, 120, (2000, 9000)); B[57] = (20., True, 2, 'xuong', .1, 'a plasma torch cutting metal, loud hissing jet')
def s058(A, j): tl_ = A.cham(.45, 0, 1); f = 420 - 120 * tl_ + 20 * j; y = .5 * A.mo_to(f, 14, .5, .3) + chuan(A.quet(A.on(0), 3300 + 1700 * tl_, 1.1) * (1 + .5 * np.sin(TAU * np.cumsum(np.full(A.n, 140.)) / FS))) * (.12 + .88 * tl_ ** 2); return y + .25 * chuan(A.quet(A.on(0), 6400 + 800 * tl_, .12)) * tl_
B[58] = (20., True, 2, 'xuong', .1, 'an angle grinder grinding steel')
def s059(A, j): [A.dat(A.y, t, A.thep(430 + 40 * j, .16, .95, 40, dai=1.1) + .5 * A.thanh(1650 + 90 * j, .18, .9, 1.), a) for t, a in ((.05, .9), (.62, 1.), (1.2, .85), (1.78, .95))[:3 + j % 2]]; return A.y
B[59] = (2.8, False, 3, 'xuong', .16, 'a hammer hitting metal')
def s060(A, j):
    d = (1.1, .8, 1.5)[j]; n = int(d * 21); y = .35 * chuan(A.loc(A.on(0), 700, 9000, 1)) * A.bao((0, 0), (.05, 0), (.08, 1), (d, 1), (d + .1, 0), (4, 0)); [A.dat(y, .12 + k / 21, A.thep(560 * A.g.uniform(.97, 1.03), .035, .95, 26, dai=.2), .8) for k in range(n)]; A.dat(y, d + .1, phut_khi(A, 0, .4, .4)[1]); return y
B[60] = (2.2, False, 3, 'xuong', .14, 'a pneumatic impact wrench')
def s061(A, j): [[A.dat(A.y, .1 + .72 * h + .034 * k + A.g.uniform(-.004, .004), A.thep(2300 * A.g.uniform(.94, 1.06), .012, .95, 10, dai=.08), .35 + .3 * A.g.random()) for k in range(9 + j)] for h in range(3)]; return A.y + .05 * chuan(A.loc(A.on(.5), 500, 4000, 1))
B[61] = (2.4, False, 3, 'xuong', .12, 'a ratchet wrench clicking')
def nay(A, t, f, tat, a=1., he=.62, dau=.32, nh=9, kieu='thanh'):
    """Vật rơi nảy: khoảng nảy ngắn dần."""
    d = dau
    for k in range(nh): A.dat(A.y, t, A.thanh(f * A.g.uniform(.97, 1.03), tat, .95, tat * 6) if kieu == 'thanh' else A.thep(f * A.g.uniform(.96, 1.05), tat, .9, 24, dai=tat * 7), a * A.g.uniform(.7, 1.1)); t += d; d *= he; a *= .72
    return t
def s062(A, j): nay(A, .06, 3400 - 350 * j, .055, 1., .66, .20); nay(A, .30, 4300, .04, .55, .62, .16); [A.dat(A.y, .95 + .05 * k, A.thanh(3300, .03, .95, .15), .12 * .9 ** k) for k in range(10)]; return A.y
B[62] = (1.8, False, 3, 'xuong', .18, 'a metal bolt dropping and bouncing on a concrete floor')
def s063(A, j): f = 62 + 10 * j; [A.dat(A.y, t, A.thep(f * 1.5, .5, .85, 70, dai=2.6) + .5 * A.bup(.2, .02, 200, 7000), a) for t, a in ((.05, 1.), (.31, .7), (.47, .5), (.57, .38), (.635, .3), (.68, .22), (.715, .16))]; return A.y + 0
B[63] = (3., False, 3, 'xuong', .22, 'a large sheet of metal falling on the floor, loud clang')
def keo(A, F, e, xoc=60): gi = np.zeros(A.n); [A.dat(gi, t, A.bup(.01, .002, 400, 9000), A.g.uniform(.1, 1)) for t in A.ngau(xoc * 3)]; x = gi + .12 * A.loc(A.on(0), 400, 9000, 1); y = sum(A.cong(x, f, 22, a) for f, a in F); return chuan(chuan(y) + .5 * chuan(x)) * e
def s064(A, j): e = A.bao((0, 0), (.1, .9), (1.2, .7), (1.35, .15), (1.6, 1), (2.8, .8), (3, 0), (4, 0)); return keo(A, [(310 + 30 * j, 1), (520, .9), (870, .9), (1430, .8), (2350, .7), (3800, .5)], e)
B[64] = (3.2, False, 3, 'xuong', .16, 'dragging a heavy metal sheet across a concrete floor, scraping')
def xich(A, t0, t1, md, a=.6): [A.dat(A.y, t, A.thanh(A.g.uniform(1500, 3600), .035, .9, .2) + .5 * A.thep(900, .03, .85, 14, dai=.2), a * A.g.uniform(.25, 1)) for t in A.ngau(md, t0, t1)]; return A.y
def s065(A, j): xich(A, .05, 1.1 + .2 * j, 32); y = am_1.s052(A2 := Am(3., False, 77 + j), j); A.dat(A.y, .9, chuan(y[:int(1.6 * FS)]), .3); A.dat(A.y, 1.2 + .2 * j, A.thep(240, .12, .85, 30, dai=.8), .9); return A.y
B[65] = (2.8, False, 3, 'xuong', .16, 'a heavy chain rattling and pulled tight')
def s066(A, j): y = .4 * chuan(A.loc(A.mo_to(140 + 10 * j, 8, .3, .9), 80, 4000, 1)); A.y = y; T = 20 / 130; [A.dat(A.y, k * T, A.thanh(2300 * A.g.uniform(.9, 1.1), .02, .9, .12) + .5 * A.thep(1000, .02, .8, 12, dai=.12), .5 * A.g.uniform(.5, 1)) for k in range(130)]; return A.y
B[66] = (20., True, 2, 'xuong', .14, 'a chain hoist lifting, chain clicking')
def s067(A, j): [(tl(A, .05 + .62 * k, .34, 300, 520, .45), A.dat(A.y, .42 + .62 * k, A.thep(520, .04, .8, 18, dai=.3), .55)) for k in range(4)]; A.dat(A.y, 2.4, A.thep(110, .2, .5, 36, dai=1.), .4); return A.y
B[67] = (3., False, 3, 'xuong', .12, 'pumping a hydraulic floor jack')
def s068(A, j): return A.dong_co(840 + 40 * j, 2, .5, ong=(.7, .4), go=.9, giat=.05) * .8 + .35 * chuan(A.loc(A.mo_to(49, 10, .2, .1), 40, 2500, 1)) + .25 * chuan(A.loc(A.on(.3), 900, 7000, 1))
B[68] = (20., True, 2, 'xuong', .14, 'an air compressor running')
def s069(A, j): A.dat(A.y, .08, A.thep(1500, .025, .9, 14, dai=.2), .7); A.dat(A.y, .26, A.thep(1350, .025, .9, 14, dai=.2), .7); A.dat(A.y, .5, chuan(keo(Am(.45, False, 5 + j), [(700, 1), (1300, .7), (2100, .6)], np.hanning(int(.45 * FS)))), .3); A.dat(A.y, .98, A.thep(330 + 40 * j, .10, .8, 30, dai=.7), .8); [A.dat(A.y, t, A.thanh(A.g.uniform(1800, 4200), .04, .9, .25), .25 * A.g.random()) for t in A.ngau(18, .98, 1.4)]; return A.y
B[69] = (1.9, False, 3, 'xuong', .12, 'opening a metal toolbox with latches')
def s070(A, j): [A.dat(A.y, t, A.thanh(A.g.uniform(1100, 4600), A.g.uniform(.02, .09), .9, .5) + .4 * A.thep(A.g.uniform(400, 900), .03, .85, 14, dai=.3), A.g.uniform(.1, .9) ** 1.5) for t in A.ngau(20, .05, 2.8)]; return A.y + .12 * chuan(A.loc(A.on(0), 1200, 7000, 1) * A.cham(5, 0, 1) ** 2)
B[70] = (3.1, False, 3, 'xuong', .1, 'rummaging through metal tools in a toolbox')
def s071(A, j): t = A.cham(.4, 0, 1); f = 260 - 60 * t + 20 * j; return .7 * A.mo_to(f, 12, .5, .9) + .6 * chuan(A.quet(A.on(0), 2600 + 900 * t, .6) * (1 + .6 * np.sin(TAU * 34 * A.t))) * t + .3 * chuan(rit_lop(A, 2900)) * (t > .75) * t
B[71] = (20., True, 2, 'xuong', .1, 'a power drill drilling into metal')
def s072(A, j): y = np.zeros(A.n); T = (.36, .42, .30)[j]; [A.dat(y, .05 + k * T, chuan(A3.quet(A3.on(0), np.linspace(1900 + 900 * (k % 2), 2900 - 900 * (k % 2), A3.n), .8) * np.hanning(A3.n) * (1 + .7 * np.sign(np.sin(TAU * 210 * A3.t)))), .9 if k % 2 == 0 else .5) for k in range(int(3 / T)) for A3 in (Am(T * .92, False, k + 9 * j),)]; return y
B[72] = (3.2, False, 3, 'xuong', .1, 'sawing metal with a hacksaw')
def s073(A, j): y = .5 * np.tanh(2 * np.sin(TAU * 100 * A.t)) * A.bao((0, 0), (.1, 1), (3, .8), (4, 0)) * .5; [A.dat(y, .25 + A.g.exponential(.22), A.thep(A.g.uniform(250, 1500), .06, .9, 20, dai=.4), A.g.uniform(.2, 1)) for _ in range(26 + 6 * j)]; A.dat(y, .55, A.thep(95, .25, .8, 46, dai=1.4), 1.); return y
B[73] = (2.8, False, 3, 'xuong', .2, 'scrap metal pieces clanging together, pulled by an electromagnet')
s074 = lambda A, j: chuan(A.loc(A.on(1.7), 30, 420, 1) * A.cham(5, .5, 1)) + .4 * chuan(A.loc(A.on(.8), 300, 2600, 1) * A.cham(8, .3, 1)) + .35 * nghien(A, 7, (400, 2400), (.003, .02)); B[74] = (20., True, 2, 'xuong', .25, 'a roaring furnace burning')
def s075(A, j): tl(A, 0, 3.2, 260, 480, .35); [A.dat(A.y, t, A.thep(A.g.uniform(90, 420), .10, .7, 40, dai=.8) + .5 * A.bup(.15, .03, 200, 5000), A.g.uniform(.3, 1)) for t in A.ngau(9, .5, 3.)]; [A.dat(A.y, t, A.vun(.5, 60, 'kinh', f=(2500, 8000)), .5) for t in (.9, 1.7)]; C = am_1.s052(Am(3., False, j + 3), j); A.dat(A.y, .4, C, .6); return A.y
B[75] = (3.8, False, 3, 'xuong', .2, 'a car being crushed in a scrapyard press, crunching metal')
s076 = lambda A, j: .55 * A.dong_co(1500, 2, .6, ong=(.9, .5), go=.4) + .6 * nghien(A, 150, (900, 7000), (.002, .012)) + .45 * chuan(A.quet(A.on(0), 1300 + 500 * A.cham(.8, -1, 1), .8) * (1 + .7 * np.sin(TAU * 21 * A.t))); B[76] = (20., True, 2, 'ngoai', .12, 'drilling into ice with a power auger')
def s077(A, j): e = A.bao((0, 0), (.2, 0), (.35, 1), (2.6, .9), (3, 0), (4, 0)); return chuan(A.bot(75, (130 + 20 * j, 620), .035, bao=e, len_=.7)) + .16 * chuan(A.loc(A.on(1), 200, 1300, 1) * A.cham(9, .2, 1)) * e
B[77] = (3.2, False, 3, 'phong', .1, 'pouring thick oil, glugging')
def s078(A, j): A.dat(A.y, .08, A.thep(520 + 50 * j, .05, .8, 20, dai=.4), .9); C = Am(1.1, False, 4 + j); f = np.linspace(420, 620, C.n) * (1 + .05 * C.cham(14, -1, 1)); A.dat(A.y, .3, chuan(sum(np.sin(TAU * k * np.cumsum(f) / FS) / k for k in range(1, 8)) * C.cham(24, 0, 1) ** 3 * np.hanning(C.n)), .4); A.dat(A.y, 1.4, A.thep(140, .10, .6, 30, dai=.7), .7); return A.y
B[78] = (2.3, False, 3, 'xuong', .1, 'opening a car hood with a creak')
def s079(A, j): A.dat(A.y, .1, nen(A.thep(88 + 8 * j, .12, .7, 46, dai=1.) + .6 * A.thinh(130, 60, .3, .06) + .4 * A.bup(.2, .02, 300, 6000), 2.2)); A.dat(A.y, .13, A.thep(900, .04, .9, 16, dai=.3), .5); return A.y
B[79] = (1.5, False, 3, 'xuong', .14, 'slamming a car hood shut')
def s080(A, j): [A.dat(A.y, t, A.thep(f, d, .55, 26, dai=2.), a) for t, f, d, a in ((.15, 170 + 20 * j, .35, .9), (.8 + .2 * j, 300, .2, .4), (1.9, 120, .5, .7))]; C = am_1.s052(Am(3., False, j + 13), j); A.dat(A.y, .6, C, .35); return A.y
B[80] = (3.6, False, 3, 'ham', .3, 'metal structure popping and groaning in the cold')
# ---- thời tiết
def gio(A, f0, f1, manh=1., rit=0., q=.7, toc=.25):
    u = A.cham(toc, 0, 1); x = chuan(A.quet(A.on(.5), f0 + (f1 - f0) * u, q) * (.35 + .65 * u)); y = x + .5 * chuan(A.loc(A.on(1.6), 40, 260, 1) * (.4 + .6 * A.cham(toc * 1.6, 0, 1)))
    if rit: y = y + rit * chuan(sum(A.quet(A.on(0), k * (620 + 420 * u), .10) for k in (1, 1.52)) * u ** 2)
    return y * manh
s081 = lambda A, j: gio(A, 260, 620, toc=.18) + .10 * chuan(A.loc(A.on(0), 2500, 8000, 1) * A.cham(.5, 0, 1) ** 2); B[81] = (20., True, 2, 'ngoai', .05, 'gentle wind blowing over an open field')
s082 = lambda A, j: gio(A, 420, 1200, rit=.9, toc=.3); B[82] = (20., True, 2, 'xuong', .2, 'wind whistling through a gap')
s083 = lambda A, j: gio(A, 240, 900, rit=.25, toc=.45); B[83] = (20., True, 2, 'nui', .3, 'strong wind howling in the mountains')
s084 = lambda A, j: gio(A, 420, 1500, rit=.35, toc=.6) + .45 * chuan(A.loc(A.on(0), 2500, 11000, 1) * A.cham(1.2, .3, 1)); B[84] = (20., True, 2, 'ngoai', .1, 'a blizzard, howling snow storm wind')
def chan(A, t, kieu, a=1.):
    """Một bước chân: gót rồi mũi."""
    if kieu == 'tuyet': [A.dat(A.y, t + d, A.vun(.34, 420, 'cat', giam=.6, f=(500, 3800), a=(.1, 1), tat=(.002, .010)), a * g) for d, g in ((0, 1.), (.16, .7))]
    elif kieu == 'cat': [A.dat(A.y, t + d, chuan(C.loc(C.on(0), 700, 7000, 1) * np.hanning(C.n) ** .7 * C.cham(60, .3, 1)), a * g) for d, g, C in ((0, .9, Am(.20, False, int(t * 97))), (.17, .7, Am(.26, False, int(t * 98))))]
    elif kieu == 'thep': A.dat(A.y, t, A.thep(210 * A.g.uniform(.9, 1.1), .11, .65, 34, dai=.8) + .5 * A.bup(.06, .008, 600, 6000), a); A.dat(A.y, t + .12, A.thep(330, .08, .6, 24, dai=.5), a * .45)
    else: A.dat(A.y, t, A.bup(.09, .010, 140, 3800, len_=.0008) + .5 * A.thinh(150, 80, .09, .02), a); A.dat(A.y, t + .13, A.bup(.08, .014, 500, 6500), a * .38)
    return A.y
def s085(A, j): [chan(A, .1 + .62 * k + A.g.uniform(-.03, .03), 'tuyet', A.g.uniform(.8, 1)) for k in range(5)]; return A.y
B[85] = (3.4, False, 3, 'ngoai', .03, 'footsteps crunching in snow')
def nut_bang(A, t, a=1., f=(900, 240)):
    """Băng nứt: tiếng 'pìu' tán sắc, cao tới trước."""
    C = Am(.5, False, int(A.g.integers(1e6))); q = C.t; fr = f[1] + (f[0] * 5 - f[1]) * np.exp(-q / .02); x = np.sin(TAU * np.cumsum(fr) / FS) * np.exp(-q / .07); A.dat(A.y, t, chuan(x + .5 * C.bup(.5, .02, 500, 9000)), a); return A.y
def s086(A, j): [nut_bang(A, t, a, (A.g.uniform(500, 1100), A.g.uniform(120, 300))) for t, a in ((.2, 1.), (.75, .5), (.9, .35), (1.9 + .2 * j, .7))]; A.dat(A.y, .22, A.thinh(70, 30, 1.6, .4), .6); return A.loc(A.y, 30, 3800, 1)
B[86] = (4., False, 3, 'nui', .8, 'ice cracking on a frozen lake in the distance')
def s087(A, j): A.dat(A.y, .08, nen(A.bup(.4, .04, 200, 12000, len_=.0003) + .8 * A.thinh(130, 45, .4, .08), 3)); [nut_bang(A, t, .5) for t in (.14, .3, .52)]; A.dat(A.y, .12, A.vun(2.4, 160, 'da', f=(700, 7500), tat=(.002, .014)), .8); A.dat(A.y, .15, A.vun(2.4, 40, 'kinh', f=(1800, 6000), tat=(.002, .008)), .3); return A.y
B[87] = (3.2, False, 3, 'ngoai', .14, 'ice breaking and shattering close by')
def s088(A, j): return gio(A, 300, 1100, toc=.5) + .9 * chuan(A.loc(A.on(0), 1800, 12000, 1) * A.cham(1.6, .25, 1)) + .5 * chuan(A.loc(A.on(1.8), 28, 150, 1))
B[88] = (20., True, 2, 'ngoai', .06, 'a sandstorm, roaring wind with sand')
s089 = lambda A, j: nghien(A, 900, (2500, 12000), (.0006, .003), 1.) + .25 * chuan(sum(A.cong(nghien(A, 300, (800, 5000), (.001, .003)), f, 30) for f in (420, 760, 1310, 2150))) + .2 * chuan(A.loc(A.on(0), 3000, 12000, 1) * A.cham(1, 0, 1)); B[89] = (20., True, 2, 'phong', .06, 'sand pouring on a metal surface')
def mua(A, md, f=(1500, 9000), nen_=.5): return nghien(A, md, f, (.0006, .004)) + nen_ * chuan(A.loc(A.on(.1), 900, 12000, 1))
def s090(A, j): y = mua(A, 700, nen_=.35); g = np.zeros(A.n); [A.dat(g, t, A.thep(A.g.uniform(380, 900), .03, .75, 12, dai=.2), A.g.uniform(.05, 1) ** 2) for t in A.ngau(48)]; return y + .8 * chuan(g)
B[90] = (20., True, 2, 'xuong', .1, 'heavy rain falling on a tin roof')
def s091(A, j): y = .6 * mua(A, 320, (1200, 6500), .35); [A.dat(y, t, A.bup(.03, .004, 300, 4200) + .6 * A.thinh(420, 260, .04, .008), A.g.uniform(.1, .8) ** 1.5) for t in A.ngau(26)]; return y + .22 * chuan(A.loc(A.on(1.6), 40, 300, 1))
B[91] = (20., True, 2, 'phong', .08, 'rain hitting a car windshield, from inside the car')
def sam(A, t0, dai, gan):
    C = Am(dai, False, int(A.g.integers(1e6))); e = np.zeros(C.n); [np.add(e, a * np.where(C.t > t, np.exp(-(C.t - t) / d) * np.minimum(1, (C.t - t) / .015), 0), out=e) for t, a, d in [(0, 1, .35)] + [(C.g.uniform(.1, dai * .6), C.g.uniform(.25, .9), C.g.uniform(.2, .8)) for _ in range(9)]]; e *= np.minimum(1, (dai - C.t) / (dai * .35)); x = C.loc(C.on(1.7), 24, 420 if not gan else 900, 1) * e; y = chuan(x)
    if gan: y = chuan(y + 1.1 * np.pad(C.bup(.9, .10, 80, 9000, len_=.0006), (0, C.n - int(.9 * FS)))[:C.n]); r = np.zeros(C.n); [C.dat(r, .02 + C.g.exponential(.12), C.bup(.05, .006, 500, 12000, len_=.0003), C.g.uniform(.2, 1)) for _ in range(40)]; y = nen(y + .7 * chuan(r), 1.8)
    return A.dat(A.y, t0, y)
s092 = lambda A, j: sam(A, .1, 3.8, False); B[92] = (4., False, 3, 'nui', .6, 'distant thunder rumbling')
s093 = lambda A, j: sam(A, .05, 3.9, True); B[93] = (4., False, 3, 'nui', .4, 'a loud close thunder clap')
def giao_thong(A, md, a=1., v=(9, 16)):
    y = np.zeros(A.n)
    for k, t in enumerate(A.ngau(md)): C = Am(7., False, int(t * 1000) + k); x = .8 * lop_duong(C, 1, 2200) + .4 * C.dong_co(C.g.uniform(1200, 2400), 4, .4, ong=(1.2, .7), go=.1); A.dat(y, t, luot(C, x, C.g.uniform(*v), C.g.uniform(8, 26)) * np.hanning(C.n) ** .4, C.g.uniform(.4, 1))
    return chuan(y) * a
def tieng_nguoi(A, n, cao=1., nhanh=1., hoang=0., seed=0):
    """Đám đông: nhiều giọng tổng hợp chồng nhau, âm tiết vô nghĩa."""
    y = np.zeros(A.n); V = [(730, 1090, 2440), (270, 2290, 3010), (300, 870, 2240), (530, 1840, 2480), (570, 840, 2410), (440, 1020, 2240)]
    for k in range(n):
        g = np.random.default_rng(seed * 100 + k); nam = g.random() < .55; f0 = g.uniform(95, 140) if nam else g.uniform(180, 250); f0 *= cao; t = g.uniform(0, 2); kd = .88 if nam else 1.05; vt = g.uniform(.2, 1)
        while t < A.T:
            d = g.uniform(.10, .24) / nhanh; C = Am(d + .05, False, int(g.integers(1e6))); u = C.t / C.T; f = f0 * (1 + g.normal(0, .10 + .1 * hoang) + (.12 + .3 * hoang) * np.sin(math.pi * u + g.uniform(-1, 1))); s_ = C.thanh_quan(f, .012, .06); F = V[g.integers(6)]; F2 = V[g.integers(6)]; x = sum(C.cong(s_, (a * .5 + b * .5) * kd, q, w) for (a, b), q, w in zip(zip(F, F2), (6, 9, 11), (1., .7, .35))); x = chuan(x) * np.sin(math.pi * np.clip(u, 0, 1)) ** .6
            if g.random() < .45: m = int(.05 * FS); x[:m] += .35 * C.bup(.05, .02, 2500 if g.random() < .6 else 900, 8000)[:m]
            A.dat(y, t, x, vt * g.uniform(.6, 1)); t += d * g.uniform(.8, 1.1) + (g.uniform(.25, 1.6) / nhanh if g.random() < .22 else 0)
    return chuan(y)
def s094(A, j): y = giao_thong(A, 1.1) + .5 * chuan(A.loc(A.on(1.5), 45, 700, 1)) + .10 * tieng_nguoi(A, 5, seed=j); [A.dat(y, t, coi(A, (415 + 30 * k, 522 + 30 * k), .35), .16) for k, t in enumerate((3.1, 8.7, 9.2, 15.5))]; return y
B[94] = (20., True, 2, 'pho', .3, 'busy city street traffic during the day')
def de_men(A, f, nhip, a=1., seed=0): C = np.random.default_rng(seed); y = np.zeros(A.n); q = np.arange(int(.018 * FS)) / FS; e = np.sin(TAU * f * q) * np.hanning(len(q)); T = 20 / round(20 * nhip); [[A.dat(y, k * T + .027 * i, e, a) for i in range(3)] for k in range(round(20 * nhip)) if C.random() > .08]; return y
s095 = lambda A, j: .6 * giao_thong(A, .28, v=(8, 13)) + .5 * chuan(A.loc(A.on(1.6), 40, 420, 1)) + .10 * chuan(np.tanh(2 * np.sin(TAU * 100 * A.t)) + 0) + .13 * de_men(A, 4300, 1.7, seed=j); B[95] = (20., True, 2, 'pho', .45, 'a quiet city at night, distant traffic')
s096 = lambda A, j: .8 * gio(A, 180, 420, toc=.15) + .30 * tieng_nguoi(A, 4, seed=5 + j) * A.cham(.2, 0, 1) + (lambda y: ([A.dat(y, t, x, .12) for t, x in ((4., cho_sua(A)), (4.5, cho_sua(A)), (12.2, cho_sua(A)))], y)[1])(np.zeros(A.n)); B[96] = (20., True, 2, 'pho', .55, 'a dark quiet city during a power outage, distant voices and a dog barking')
def cho_sua(A, f=420): C = Am(.22, False, int(A.g.integers(1e6))); u = C.t / C.T; s_ = C.thanh_quan(f * (.8 + .5 * np.sin(math.pi * u ** .7)), .05, .5); return chuan(C.formant(s_, [(750, 4, 1), (1400, 5, .8), (2600, 6, .4)]) * np.sin(math.pi * u ** .6) ** .7)
def s097(A, j): y = tieng_nguoi(A, 14, seed=11 + j) + .35 * lach_cach(A, 7, (300, 2200)); [A.dat(y, t, A.thep(A.g.uniform(200, 700), .12, .9, 30, dai=.8), .22) for t in A.ngau(.9)]; return y + .2 * chuan(A.loc(A.on(1.4), 60, 900, 1))
B[97] = (20., True, 2, 'xuong', .3, 'a crowded market with people talking and metal clanking')
def chim(A, y, t, f, kieu, a):
    C = Am(.35, False, int(A.g.integers(1e6))); u = C.t / C.T; fr = f * (1 + (.25 * np.sin(TAU * (2 + kieu) * u)) if kieu % 2 else f * 0 + 1 + .35 * u - .5 * u * u); A.dat(y, t, np.sin(TAU * np.cumsum(np.broadcast_to(fr if kieu % 2 else f * (1 + .35 * u - .5 * u * u), (C.n,))) / FS) * np.sin(math.pi * u) ** .7, a)
def chim_choc(A, md, a=1., f=(2200, 5200)):
    y = np.zeros(A.n)
    for t in A.ngau(md): f0 = A.g.uniform(*f); k = int(A.g.integers(0, 4)); am = A.g.uniform(.15, 1); [chim(A, y, t + .17 * i, f0 * (1 + .05 * A.g.normal()), k, am) for i in range(int(A.g.integers(2, 7)))]
    return chuan(y) * a
def ga_gay(A): C = Am(1.5, False, 31); f = np.interp(C.t, [0, .16, .22, .42, .5, .75, 1.35, 1.5], [520, 700, 560, 820, 760, 980, 820, 560]); s_ = C.thanh_quan(f, .02, .15, .5); e = np.interp(C.t, [0, .03, .17, .21, .26, .42, .47, .55, 1.2, 1.5], [0, 1, .8, .1, 1, .9, .3, 1, .9, 0]); return chuan(C.formant(s_, [(1100, 4, 1), (2100, 5, .9), (3300, 6, .5)]) * e)
def s098(A, j): y = chim_choc(A, 1.3) + .25 * gio(A, 220, 520, toc=.15); [A.dat(y, t, ga_gay(A), .55) for t in (2.5 + j, 13.)]; [A.dat(y, t, cho_sua(A, 380), .14) for t in (8., 8.4)]; return y
B[98] = (20., True, 2, 'ngoai', .2, 'a farm village in the morning, birds chirping and a rooster crowing')
s099 = lambda A, j: chim_choc(A, 1.9) + .35 * gio(A, 500, 1500, toc=.2) + .10 * chuan(sum(np.sin(TAU * round(f * 20) / 20 * A.t) * A.cham(.4, 0, 1) for f in (5100, 5230, 6050)) * (.6 + .4 * np.sign(np.sin(TAU * 34 * A.t)))); B[99] = (20., True, 2, 'ngoai', .25, 'forest birds singing in the daytime')
def ech(A, f=520): C = Am(.32, False, int(A.g.integers(1e6))); return chuan(C.formant(C.thanh_quan(f * .22 * (1 + .2 * C.t / C.T), .02, .1), [(f, 8, 1), (f * 2.3, 8, .5)]) * (.5 + .5 * np.sin(TAU * 38 * C.t)) * np.hanning(C.n) ** .5)
def s100(A, j): y = .5 * sum(de_men(A, f, n, .5, k) for k, (f, n) in enumerate(((4200, 2.2), (4650, 1.6), (3900, 2.7), (5200, 1.9)))) + .18 * gio(A, 260, 600, toc=.12); [A.dat(y, t, ech(A, A.g.uniform(420, 760)), A.g.uniform(.1, .45)) for t in A.ngau(.8)]; return y
B[100] = (20., True, 2, 'ngoai', .25, 'crickets chirping in a forest at night with frogs')
def giot(A, md, f=(700, 2200)): y = np.zeros(A.n); [A.dat(y, t, chuan(np.sin(TAU * f0 * q * (1 + 6 * q)) * np.exp(-q / .018)), A.g.uniform(.2, 1)) for t in A.ngau(md) for f0, q in ((A.g.uniform(*f), np.arange(int(.12 * FS)) / FS),)]; return y
s101 = lambda A, j: .6 * chuan(A.loc(A.on(1.8), 35, 300, 1)) + .5 * giot(A, .7) + .12 * chuan(A.formant(A.on(.8), [(180, 14, 1), (330, 16, .6), (520, 18, .4)])); B[101] = (20., True, 2, 'ham', 1.2, 'ambience of an empty underground tunnel with echo and dripping water')
def s102(A, j): y = .5 * chuan(A.loc(A.on(1.7), 40, 500, 1)) + .3 * chuan(A.loc(A.mo_to(49, 8, .2, .2), 40, 900, 1)); [A.dat(y, t, A.thep(A.g.uniform(90, 500), .3, .8, 36, dai=1.4), A.g.uniform(.1, .5)) for t in A.ngau(.35)]; return y
B[102] = (20., True, 2, 'ham', 1.1, 'ambience of a large empty factory hall, reverberant metal clanks')
s103 = lambda A, j: gio(A, 160, 380, toc=.1) + .06 * de_men(A, 3600, .8, seed=j); B[103] = (20., True, 2, 'ngoai', .2, 'quiet desert at night with light wind')
def song(A, T, cao, a=1., dich=0.):
    """Sóng vỗ: dâng, đổ, rút, lặp chu kỳ T."""
    y = np.zeros(A.n); k = round(A.T / T)
    for i in range(k): d = A.T / k * 1.35; C = Am(d, False, int(A.g.integers(1e6))); u = C.t / d; e = np.interp(u, [0, .22, .34, .55, 1], [0, .30, 1, .45, 0]) ** 1.3; f = np.interp(u, [0, .3, .4, 1], [260, 700, cao, cao * .6]); A.dat(y, i * A.T / k + dich, (C.quet(C.on(.3), f, 1.6) + .35 * C.loc(C.on(0), 2500, 9000, 1) * np.interp(u, [0, .35, .6, 1], [0, .5, 1, 0])) * e, a * C.g.uniform(.75, 1))
    return chuan(y)
s104 = lambda A, j: song(A, 5.2, 1600) + .5 * song(A, 4.1, 1200, dich=2.) + .12 * chuan(A.bot(60, (700, 3500), .005)); B[104] = (20., True, 2, 'ngoai', .05, 'small waves lapping on a beach')
s105 = lambda A, j: .7 * gio(A, 180, 420, toc=.1) + .55 * chim_choc(A, .35, f=(2400, 4200)); B[105] = (20., True, 2, 'ngoai', .25, 'calm quiet dawn, soft breeze and a few birds')
# ---- cửa, hầm, sinh hoạt
def s106(A, j, len_=True):
    n = 34; T = 2.9 / n; [A.dat(A.y, .15 + k * T + A.g.uniform(-.008, .008), A.thep(230 * A.g.uniform(.85, 1.2), .07, .8, 34, dai=.5), .5 * A.g.uniform(.5, 1)) for k in range(n)]; y = A.y + .35 * chuan(A.loc(A.mo_to(np.interp(A.t, [0, .3, 3.2, 4], [60, 96, 96, 50]), 8, .3, .7), 60, 3500, 1)) * A.bao((0, 0), (.1, 1), (3., 1), (3.2, 0), (4, 0)); A.dat(y, 3.1, A.thep(120, .2, .75, 46, dai=.9), 1. if not len_ else .7); return y
B[106] = (4., False, 3, 'xuong', .2, 'a metal garage roller shutter door opening, rattling')
s107 = lambda A, j: s106(A, j, False); B[107] = (4., False, 3, 'xuong', .22, 'a metal garage door closing with a bang')
def s108(A, j): C = Am(1.2, False, 3 + j); f = np.linspace(170, 240, C.n) * (1 + .06 * C.cham(9, -1, 1)); A.dat(A.y, .05, chuan(sum(np.sin(TAU * k * np.cumsum(f) / FS) / k for k in range(1, 12)) * C.cham(16, 0, 1) ** 2 * np.hanning(C.n)), .35); A.dat(A.y, 1.3, nen(A.thep(48 + 5 * j, .55, .6, 70, dai=2.6) + .9 * A.thinh(95, 38, .7, .16) + .3 * A.bup(.25, .03, 200, 5000), 2.4)); A.dat(A.y, 1.62, A.thep(310, .12, .85, 30, dai=.8), .5); return A.y
B[108] = (4., False, 3, 'ham', .5, 'a heavy steel bunker door closing with a deep boom')
def s109(A, j): [A.dat(A.y, t, nen(A.thep(150 + 14 * j, .16, .45, 40, dai=1.) + .7 * A.thinh(170, 95, .14, .03), 2.), a) for t, a in zip([.1, .42, .74] if j < 2 else [.1, .32, .54, .9, 1.1], (1, .9, 1, .9, 1))]; return A.y
B[109] = (2.4, False, 3, 'ham', .4, 'knocking on a heavy metal door')
def s110(A, j): [chan(A, .1 + (.56 + .04 * j) * k + A.g.uniform(-.02, .02), 'be_tong', A.g.uniform(.8, 1)) for k in range(5)]; return A.y
B[110] = (3.2, False, 3, 'xuong', .14, 'footsteps walking on concrete')
def s111(A, j): [chan(A, .1 + (.58 + .04 * j) * k + A.g.uniform(-.02, .02), 'thep', A.g.uniform(.8, 1)) for k in range(5)]; return A.y
B[111] = (3.3, False, 3, 'xuong', .18, 'footsteps walking on a metal grate')
def s112(A, j): [chan(A, .1 + (.62 + .04 * j) * k + A.g.uniform(-.02, .02), 'cat', A.g.uniform(.8, 1)) for k in range(5)]; return A.y
B[112] = (3.4, False, 3, 'ngoai', .02, 'footsteps walking on sand')
def s113(A, j): n = 58 + 4 * j; [chan(A, k * 20 / n + A.g.uniform(-.012, .012), 'be_tong', A.g.uniform(.7, 1)) for k in range(n)]; return A.y
B[113] = (20., True, 2, 'pho', .18, 'a person running, fast footsteps on pavement')
def s114(A, j): y = np.zeros(A.n); [A.dat(y, t, chuan(C.quet(C.on(.2), np.linspace(1400, 2600, C.n), 1.6) * np.hanning(C.n) * C.cham(70, .2, 1)), A.g.uniform(.4, 1)) for k, t in enumerate((.1, .55, .95, 1.5, 1.95)) for C in (Am(A.g.uniform(.25, .5), False, k + 7 * j),)]; return y
B[114] = (2.6, False, 3, 'phong', .04, 'cloth rustling, clothes fabric movement')
def s115(A, j): d = (.75, .5, 1.1)[j]; n = int(d * 130); [A.dat(A.y, .12 + d * (k / n) ** .9, A.thanh(3600 + 1800 * k / n, .0025, .95, .02) + .8 * A.bup(.008, .0015, 2500, 12000), .5 + .4 * A.g.random()) for k in range(n)]; A.dat(A.y, .14 + d, A.thep(2200, .02, .9, 10, dai=.12), .5); return A.y
B[115] = (1.7, False, 3, 'phong', .05, 'a zipper being pulled')
def s116(A, j): A.dat(A.y, .1, A.thep(1900, .02, .95, 16, dai=.2), .8); A.dat(A.y, .13, phut_khi(A, 0, .22, .4)[1]); C = Am(1.1, False, 5 + j); A.dat(A.y, .45, keo(C, [(1500, 1), (2700, .9), (4300, .7), (6400, .4)], C.bao((0, 0), (.1, .7), (.9, 1), (1.05, .6), (1.1, 0))), .8); A.dat(A.y, 1.56, A.thanh(2600, .07, .9, .4), .5); return A.y
B[116] = (2.1, False, 3, 'phong', .06, 'opening a tin can')
def s117(A, j): e = A.bao((0, 0), (.15, 0), (.3, 1), (2.6, .9), (2.8, 0), (4, 0)); u = np.interp(A.t, [0, 2.8], [0, 1]); y = chuan(A.bot(300, (500, 3200), .008, bao=e)) + .35 * chuan(A.quet(A.on(0), 700 + 1500 * u + 100 * j, .5)) * e + .2 * chuan(A.loc(A.on(0), 2500, 9000, 1) * A.cham(30, .2, 1)) * e; return y
B[117] = (3.2, False, 3, 'phong', .06, 'pouring water into a glass')
def s118(A, j): [A.dat(A.y, .1 + .24 * k, A.bup(.05, .004, 1800, 12000) + .5 * A.thep(1500, .015, .9, 10, dai=.1), .8) for k in range(3 + j % 2)]; t0 = .1 + .24 * (3 + j % 2) - .1; e = A.bao((0, 0), (t0, 0), (t0 + .05, 1), (t0 + .3, .45), (3.5, .4), (4, 0)); return A.y + 1.1 * chuan(A.loc(A.on(1), 80, 1800, 1) * A.cham(11, .4, 1)) * e + .25 * chuan(A.loc(A.on(0), 2000, 8000, 1)) * e
B[118] = (2.8, False, 3, 'phong', .06, 'lighting a gas stove, clicking igniter and flame whoosh')
def s119(A, j): y = np.zeros(A.n); [A.dat(y, t, chuan(C.quet(C.on(-.2), np.interp(C.t / C.T, [0, .5, 1], [2200, 5200, 3000]), 1.6) * np.hanning(C.n) ** .6 * C.cham(120, 0, 1) ** 1.5), a) for k, (t, d, a) in enumerate(((.05, .32, .8), (.45, .5, 1.), (1.15, .28, .7))) for C in (Am(d + .05 * j, False, k + 5 * j),)]; [A.dat(y, t, A.bup(.012, .002, 1500, 11000), .7 * A.g.random()) for t in A.ngau(60, .05, 1.45)]; return y
B[119] = (1.8, False, 3, 'phong', .04, 'unfolding a paper map, paper rustling')
def s120(A, j):
    y = np.zeros(A.n); t = .1
    while t < 2.7: d = A.g.uniform(.06, .17); C = Am(d, False, int(A.g.integers(1e6))); A.dat(y, t, chuan(C.loc(C.on(0), 1800, 8500, 1) * np.hanning(C.n) ** .6 * C.cham(150, .3, 1)), A.g.uniform(.4, 1)); t += d + A.g.uniform(.01, .06) + (A.g.random() < .18) * .18
    return y
B[120] = (3., False, 3, 'phong', .04, 'writing with a pencil on paper')
def s121(A, j):
    y = np.zeros(A.n); t = .1
    while t < 3.: d = A.g.uniform(.08, .26); C = Am(d, False, int(A.g.integers(1e6))); A.dat(y, t, A.bup(.03, .004, 500, 6000) + .5 * A.thinh(420, 260, .03, .006), .9); A.dat(y, t + .01, chuan(C.quet(C.on(0), np.linspace(1500, 2300, C.n), 1.2) * np.hanning(C.n) ** .4 * C.cham(200, .3, 1)), .45); t += d + A.g.uniform(.05, .16)
    return y
B[121] = (3.3, False, 3, 'phong', .14, 'writing with chalk on a blackboard')
s122 = lambda A, j: tieng_nguoi(A, 18, .95, .95, seed=21 + j) + .1 * chuan(A.loc(A.on(1.2), 100, 900, 1)); B[122] = (20., True, 2, 'xuong', .35, 'a crowd of people murmuring')
def s123(A, j): y = tieng_nguoi(A, 16, 1.5, 1.35, .8, seed=31 + j); [A.dat(y, t, het(A, A.g.uniform(420, 820)), A.g.uniform(.15, .5)) for t in A.ngau(1.4)]; [A.dat(y, t, A.bup(.07, .01, 140, 3000), .16 * A.g.random()) for t in A.ngau(18)]; return y
def het(A, f): d = A.g.uniform(.5, 1.1); C = Am(d, False, int(A.g.integers(1e6))); u = C.t / d; s_ = C.thanh_quan(f * (.8 + .35 * np.sin(math.pi * u ** .6)), .03, .25, .5); return chuan(C.formant(s_, [(950, 4, 1), (1500, 5, .8), (2900, 6, .6)]) * np.sin(math.pi * u ** .5) ** .6)
B[123] = (20., True, 2, 'pho', .35, 'a panicked crowd screaming and running')
def tho_ngu(A, T, f, a, ngay=0., seed=0):
    y = np.zeros(A.n); k = round(A.T / T); d = A.T / k
    for i in range(k): C = Am(d * .42, False, seed + i); w = np.hanning(C.n); A.dat(y, i * d + seed % 7 * .5, chuan(C.formant(C.on(.3), [(f, 3, 1), (f * 2.4, 4, .6), (f * 4.6, 4, .3)]) * w + ngay * C.formant(C.thanh_quan(42 + seed % 9, .10, .4, .35), [(260, 4, 1), (700, 5, .6), (1500, 5, .3)]) * w), a); C = Am(d * .45, False, seed + 50 + i); A.dat(y, i * d + d * .48 + seed % 7 * .5, chuan(C.formant(C.on(.5), [(f * .8, 3, 1), (f * 2, 4, .5)]) * np.hanning(C.n)), a * .7)
    return y
s124 = lambda A, j: tho_ngu(A, 4.2, 520, .5, .0, 3) + tho_ngu(A, 5., 420, .8, 1.6, 11 + j) + tho_ngu(A, 3.9, 610, .4, 0, 20) + .08 * chuan(A.loc(A.on(1.6), 40, 400, 1)); B[124] = (20., True, 2, 'ham', .35, 'people sleeping, snoring and breathing')
def s125(A, j): y = chuan(A.bot(55, (160, 900), .018)) + .35 * chuan(A.loc(A.on(.8), 200, 2500, 1) * A.cham(6, .4, 1)); [A.dat(y, t, A.thanh(A.g.uniform(900, 2400), .10, .8, .6), .22 * A.g.random()) for t in A.ngau(1.1)]; return y + .12 * tieng_nguoi(A, 4, seed=41 + j)
B[125] = (20., True, 2, 'xuong', .16, 'a big pot of soup boiling in a kitchen, bubbling, clinking dishes')
# ---- va chạm, phá hủy
def dam(A, t, a=1., f=80, vun_=.5, kinh=0.):
    A.dat(A.y, t, nen(A.thep(f, .16, .7, 60, dai=1.4) + .9 * A.thinh(120, 42, .5, .09) + .8 * A.bup(.35, .035, 150, 9000, len_=.0005), 3.2), a); A.dat(A.y, t + .03, A.thep(f * 3.1, .10, .85, 40, dai=.8), a * .5)
    if vun_: A.dat(A.y, t + .06, A.vun(1.5, 60, 'thep', f=(350, 3200), tat=(.003, .02)), a * vun_ * .7)
    if kinh: A.dat(A.y, t + .02, A.vun(1.4, 170, 'kinh', f=(2600, 8500), tat=(.002, .012)), a * kinh)
    return A.y
s126 = lambda A, j: dam(A, .15, 1., 120 + 14 * j, .2); B[126] = (2., False, 3, 'pho', .16, 'a minor car bump, light collision thud')
def s127(A, j): y = rit_lop(A, 800) * A.bao((0, .6), (.45, .8), (.5, 0), (4, 0)) * .5; A.y = y; dam(A, .5, 1., 66 + 7 * j, .8, .7); dam(A, .72, .5, 95, .3); return A.y
B[127] = (3.6, False, 3, 'pho', .22, 'a violent car crash with breaking glass')
def s128(A, j): A.y = rit_lop(A, 700) * A.bao((0, .7), (.4, .7), (.5, 0), (4, 0)) * .4; [dam(A, t, a, f, .5, k) for t, a, f, k in ((.5, .8, 90, .3), (1.15, 1., 62, .7), (1.8, .8, 75, .3), (2.35, .55, 85, 0))]; C = Am(1.2, False, j); A.dat(A.y, 2.5, keo(C, [(300, 1), (620, .8), (1400, .6)], C.bao((0, 1), (1.1, 0), (1.2, 0))), .4); return A.y
B[128] = (4., False, 3, 'pho', .2, 'a car rolling over, multiple metal crashes')
def s129(A, j): A.dat(A.y, .1, A.bup(.12, .010, 900, 15000, len_=.0003) + .4 * A.thinh(300, 150, .08, .02), 1.); A.dat(A.y, .105, A.vun(1.5, (420, 300, 520)[j], 'kinh', 1.5, (2300, 9500), tat=(.002, .014)), 1.); A.dat(A.y, .12, A.vun(.5, 500, 'cat', f=(4000, 11000), tat=(.0008, .003)), .5); return A.y
B[129] = (2.2, False, 3, 'phong', .14, 'glass shattering')
def s130(A, j): A.dat(A.y, .05, A.vun(2.4, 75, 'kinh', .8, (2600, 9000), tat=(.003, .018)), 1.); return A.y
B[130] = (2.8, False, 3, 'phong', .14, 'shards of broken glass falling on the floor, tinkling')
def s131(A, j): [(A.dat(A.y, t, nen(A.bup(.10, .009, 250, 9000, len_=.0003) + .5 * A.thinh(210, 90, .12, .025), 3), a), A.dat(A.y, t + .01, A.vun(.6, 90, 'da', f=(600, 5000), tat=(.0015, .010)), .5 * a)) for t, a in ((.1, 1.), (.38, .5), (.5, .7), (1.1 + .1 * j, .8), (1.22, .4))]; return A.y
B[131] = (2.6, False, 3, 'pho', .16, 'concrete cracking')
def s132(A, j): [A.dat(A.y, t, nen(A.thinh(90, 30, 1.2, .2) + A.bup(.7, .12, 50, 2500), 2.5), a) for t, a in ((.3, .6), (.9, .8), (1.4, 1.), (2.3, .8), (3.3 + .3 * j, .7))]; [A.dat(A.y, t, A.vun(4.5, 170, 'da', f=(90, 3200), tat=(.004, .05)), .8) for t in (.3, 1.2)]; return A.y + .55 * chuan(A.loc(A.on(1.3), 40, 1500, 1)) * A.bao((0, 0), (.3, .2), (1.6, 1), (4, .6), (7.5, 0))
B[132] = (8., False, 3, 'pho', .3, 'a building collapsing, concrete rubble crashing down')
def s133(A, j): A.dat(A.y, .1, nen(A.bup(.15, .008, 700, 15000, len_=.0002) + .8 * A.thep(420, .10, .95, 40, dai=.8), 3)); C = Am(1.6, False, j + 2); q = C.t; f = 300 + 3800 * np.exp(-q / .10); A.dat(A.y, .11, chuan(np.sin(TAU * np.cumsum(f) / FS) * np.exp(-q / .22) + .6 * np.sin(TAU * np.cumsum(f * 1.37) / FS) * np.exp(-q / .16)), .7); A.dat(A.y, .55, chuan(A.quet(np.pad(C.on(0), (0, 0)), 500 + 2500 * np.exp(-((q - .25) / .1) ** 2), .8) * np.exp(-((q - .25) / .14) ** 2)), .5); A.dat(A.y, 1.0 + .1 * j, A.thep(260, .16, .9, 40, dai=1.), .7); return A.y
B[133] = (2.6, False, 3, 'pho', .24, 'a steel cable snapping under tension, whip crack')
def s134(A, j): C = am_1.s052(Am(3., False, 40 + j), j); e = A.bao((0, .2), (.4, 1), (1.6, .8), (2.4 + .2 * j, 1), (2.6 + .2 * j, 0), (4, 0)); gi = nghien(A, 240, (500, 6000), (.002, .012)); y = chuan(sum(A.cong(gi + .2 * A.on(0), f * (1 + .1 * j), 14, a) for f, a in ((240, 1), (520, 1), (930, .9), (1650, .8), (2900, .6)))) * e + .5 * lien(A, C, A.T); A.y = y; [A.dat(A.y, t, A.thep(170, .2, .9, 46, dai=1.), .6) for t in (.5, 1.4, 2.5)]; return A.y
B[134] = (3.6, False, 3, 'xuong', .2, 'metal tearing and ripping apart, screeching steel')
def no(A, t, gan=1., dai=3.4):
    """Tiếng nổ điện ảnh: cú đập, quả cầu nhiễu trầm dần, đuôi rền, mảnh vụn."""
    C = Am(dai, False, int(A.g.integers(1e6))); q = C.t; e = np.exp(-q / (.22 + .25 * gan)) * np.minimum(1, q / .003); fc = 120 + 5200 * np.exp(-q / .13) * gan; x = C.on(.9); y = 0
    for lo, hi in ((25, 90), (90, 300), (300, 900), (900, 2600), (2600, 9000)): y = y + C.loc(x, lo, hi, 1) * np.clip(fc / lo, 0, 1) ** 1.2 * (1.5 if lo < 90 else 1.)
    y = chuan(y * e) + 1.1 * np.pad(C.thinh(110, 26, min(dai, 2.), .35), (0, max(0, C.n - int(min(dai, 2.) * FS))))[:C.n] + .55 * chuan(C.loc(C.on(1.8), 22, 160, 1) * np.exp(-q / .9) * np.minimum(1, q / .05)); return A.dat(A.y, t, nen(y * np.minimum(1, (dai - q) / .3), 3.2))
def s135(A, j): no(A, .08, 1., 3.6); A.dat(A.y, .3, A.vun(3., 70, 'da', f=(200, 3600), tat=(.003, .03)), .4); return A.y
B[135] = (4., False, 3, 'pho', .25, 'a loud close explosion')
s136 = lambda A, j: A.loc(no(A, .1, .3, 3.8), 25, 380 + 60 * j, 1); B[136] = (4., False, 3, 'nui', .7, 'a distant explosion, low boom')
def s137(A, j): q = A.t - .15; e = np.where(q > 0, np.exp(-q / .7) * np.minimum(1, np.maximum(q, 0) / .02), 0); f = 62 * np.exp(-np.maximum(q, 0) / .5) + 24; return nen(np.sin(TAU * np.cumsum(f) / FS) * e + .5 * chuan(A.loc(A.on(1.8), 20, 120, 1)) * e, 2.) + .16 * chuan(A.quet(A.on(0), 300 + 2500 * np.exp(-np.maximum(q, 0) / .15), 1.)) * e
B[137] = (3.2, False, 3, 'ngoai', .2, 'a deep bass shockwave boom')
def s138(A, j): A.dat(A.y, .05, A.vun(3.4, 60, 'da', .7, (160, 3800), tat=(.003, .03)), 1.); A.dat(A.y, .1, A.vun(3., 10, 'thep', .7, (500, 2600)), .5); return A.y
B[138] = (3.8, False, 3, 'pho', .2, 'debris and small rocks falling on the ground')
def s139(A, j): C = am_1.s052(Am(3., False, 60 + j), j); A.dat(A.y, 0, C[:int(1.5 * FS)] * np.linspace(.4, 1, int(1.5 * FS)), .5); dam(A, 1.5, 1., 110, .3, .5); [A.dat(A.y, 1.8 + .22 * k * .8 ** k, A.thep(210, .22, .8, 40, dai=1.), .5 * .6 ** k) for k in range(4)]; return A.y
B[139] = (3.4, False, 3, 'pho', .2, 'a street lamp post falling over and hitting the ground with a metal crash')
def s140(A, j): A.dat(A.y, .1, nen(A.thep(34 + 4 * j, .6, .6, 90, dai=2.8) + 1.1 * A.thinh(85, 28, .9, .2) + .7 * A.bup(.4, .05, 100, 6000), 3)); A.dat(A.y, .42, A.thep(48, .4, .6, 70, dai=1.8), .55); A.dat(A.y, .15, A.vun(2., 40, 'thep', f=(300, 2400)), .3); return A.y
B[140] = (3.4, False, 3, 'pho', .3, 'a shipping container dropped on the ground, huge metal boom')
def s141(A, j): A.dat(A.y, .1, nen(A.thep(56 + 7 * j, .5, .7, 80, dai=2.4) + .5 * A.bup(.2, .02, 200, 7000), 2.4)); A.dat(A.y, .27, A.thep(85, .3, .7, 60, dai=1.6), .5); C = Am(.9, False, j); A.dat(A.y, .3, keo(C, [(260, 1), (540, .9), (1100, .7)], np.hanning(C.n)), .35); return A.y
B[141] = (2.8, False, 3, 'pho', .3, 'two shipping containers banging into each other, metal clang')
def s142(A, j): [A.dat(A.y, t, nen(A.thinh(80, 26, 1.4, .25) + A.bup(.8, .14, 50, 2600), 2.5), a) for t, a in ((.4, .7), (1.5, 1.), (2.4, .8))]; A.dat(A.y, .5, A.vun(4., 90, 'da', f=(80, 2600), tat=(.004, .05)), .7); e = A.bao((0, 0), (1.4, 0), (4, 1), (10, .9), (13.5, .5), (15, 0)); return A.y + (1.1 * chuan(A.loc(A.on(1.1), 40, 3200, 1) * A.cham(2, .6, 1)) + .4 * chuan(A.loc(A.on(.2), 1500, 8000, 1) * A.cham(4, .4, 1)) + .3 * chuan(A.bot(160, (200, 1500), .014))) * e
B[142] = (15., False, 2, 'ngoai', .2, 'a dam breaking, rumble and a massive flood of rushing water')
def s143(A, j): [A.dat(A.y, t, nen(A.thep(64 + 6 * j, .4, .6, 70, dai=2.) + .9 * A.thinh(110, 40, .5, .1) + .4 * A.bup(.2, .02, 200, 5000), 2.6), a) for t, a in ((.1, .9), (1.1, 1.))]; A.dat(A.y, 1.2, A.vun(1.4, 30, 'thep', f=(400, 2600)), .35); return A.y
B[143] = (3., False, 3, 'ham', .35, 'a steel door being rammed, loud metal bang')
def s144(A, j): A.dat(A.y, .08, nen(A.bup(.25, .018, 200, 9000, len_=.0004) + .9 * A.thinh(220, 80, .2, .04), 3)); C = Am(2.2, False, j); q = C.t; A.dat(A.y, .1, chuan(C.quet(C.on(0), 900 + 2200 * np.exp(-q / .5), .9) * np.exp(-q / .7) * np.minimum(1, q / .02) + .35 * np.sin(TAU * np.cumsum(1500 - 420 * q) / FS) * np.exp(-q / .8)), .7); A.dat(A.y, 2.35, nen(A.bup(.3, .04, 150, 5000) + .5 * A.thinh(140, 60, .3, .06)), .4); return A.y
B[144] = (3.2, False, 3, 'nui', .4, 'a flare gun firing, pop and whistling launch')
s145 = lambda A, j: chuan(A.loc(A.on(-.1), 1400, 11000, 1) * A.cham(18, .55, 1)) + .4 * chuan(A.loc(A.on(1), 150, 900, 1) * A.cham(8, .5, 1)) + .5 * nghien(A, 45, (1500, 8000), (.001, .005)); B[145] = (20., True, 2, 'ngoai', .08, 'a flare burning, hissing and sizzling')
