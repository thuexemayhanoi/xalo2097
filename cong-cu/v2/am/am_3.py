"""Tiếng 146–216 phần tổng hợp nguyên bản: máy tính Điều Phối, Bảng Lõi, radio, drone Ốc, tàu, vũ trụ, laser, quái thú, thảm họa."""
from nen_am import *
from am_1 import bip, em_, phut_khi, lach_cach, nghien, tia, buoc, ser, tl
from am_2 import no, song, gio, het, dam
import am_1
B = {}
def am_sac(A, F, t0, vao, giu, ra, a=1., rung=.0):
    """Hợp âm sin êm nhiều hài, dùng cho giao diện máy."""
    n = int((vao + giu + ra) * FS); q = np.arange(n) / FS; e = np.interp(q, [0, vao, vao + giu, vao + giu + ra], [0, 1, .85, 0]) ** 1.5; y = sum(np.sin(TAU * f * q * (1 + 0) + rung * np.sin(TAU * 5.2 * q)) + .32 * np.sin(2 * TAU * f * q + .4) + .10 * np.sin(3.01 * TAU * f * q) for f in F); return A.dat(A.y, t0, chuan(y) * e, a)
def ting(A, t, f, a=.6, tat=.35, chi=2.76, muc=2.2):
    """Chuông điện tử FM."""
    q = np.arange(int(tat * 5 * FS)) / FS; e = np.exp(-q / tat); return A.dat(A.y, t, np.sin(TAU * f * q + muc * e ** 2 * np.sin(TAU * f * chi * q)) * e * np.minimum(1, q / .003), a)
def s146(A, j): f = np.interp(A.t, [0, 2.2, 4], [38, 74 + 6 * j, 76]); ph = np.cumsum(f) / FS; y = sum(np.sin(TAU * k * ph + k) / k for k in (1, 2, 3, 5, 8)) * em_(A.t / 2.2) * np.interp(A.t, [0, 3.2, 3.95, 4], [1, 1, 0, 0]); A.y += .7 * chuan(y) + .16 * chuan(A.quet(A.on(0), np.interp(A.t, [0, 2.3, 4], [300, 5200, 2400]), .7)) * em_(A.t / 2.3) * np.interp(A.t, [2.2, 3.6], [1, 0]); [ting(A, .5 + .21 * i * (1 - .03 * i), 1180 * 2 ** ((i * 5 % 12) / 12), .13, .05, 1.41, 1.2) for i in range(9)]; am_sac(A, [294, 440, 587, 880], 2.25, .03, .5, 1.1, .42); return A.y
B[146] = (4., False, 3, 'phong', .3, 'a futuristic computer system booting up')
def s147(A, j): f = (622, 740, 554)[j]; T = (.42, .3, .55)[j]; [bip(A, .05 + k * T, f * (1 if k % 2 else .749), T * .72, .8, .75, .008) for k in range(int(3.2 / T))]; return A.y + .25 * chuan(A.loc(np.tanh(3 * A.y), 1200, 6000, 1))
B[147] = (3.4, False, 3, 'phong', .28, 'a cold electronic warning alarm')
def s148(A, j): A.dat(A.y, .06, A.thep(1900 + 200 * j, .012, .95, 18, dai=.1) + .5 * A.thinh(420, 210, .05, .012), .9); A.dat(A.y, .085, A.thep(2600, .010, .95, 14, dai=.08), .5); q = A.t - .10; y = np.where(q > 0, np.sin(TAU * 100 * q) + .5 * np.sin(TAU * 200 * q) + .3 * np.sin(TAU * 300 * q), 0) * np.exp(-np.maximum(q, 0) / .25); return A.y + .16 * y
B[148] = (.9, False, 3, 'pho', .16, 'a relay click, electric switch')
def s149(A, j): [(A.dat(A.y, .15 + .52 * k, nen(A.thep(92 - 5 * k, .20, .55, 44, dai=1.3) + .8 * A.thinh(120, 48, .4, .08) + .4 * A.bup(.12, .012, 300, 7000), 2.4), 1 - .12 * k), A.dat(A.y, .17 + .52 * k, A.thep(1400, .03, .9, 14, dai=.2), .3 - .04 * k)) for k in range(6)]; h = sum(np.sin(TAU * 50 * m * A.t + m) / m for m in (1, 2, 3, 4, 6)); return A.y + .22 * chuan(h) * np.interp(A.t, [0, .15, .67, 1.19, 1.71, 2.23, 2.75, 2.8, 4], [1, .85, .7, .5, .35, .2, .06, 0, 0])
B[149] = (4., False, 3, 'pho', .5, 'big electrical switches turning off one after another')
s150 = lambda A, j: chuan(A.loc(A.on(.9), 120, 5200, 1)) * .8 + .35 * A.mo_to(118 + 9 * j, 7, .5, .1, .002) + .22 * A.mo_to(183, 9, .4, .1, .002) + .1 * chuan(np.sin(TAU * 50 * A.t) + .6 * np.sin(TAU * 150 * A.t)); B[150] = (20., True, 2, 'phong', .2, 'server room, computer fans humming')
def s151(A, j): r = (1, 1.122, .891)[j]; am_sac(A, [440 * r, 660 * r], .04, .012, .06, .5, .4); ting(A, .04, 880 * r, .4, .12); ting(A, .15, 1320 * r, .5, .22); return A.y + .10 * chuan(A.quet(A.on(0), 800 + 5000 * em_(A.t / .35), .8)) * np.interp(A.t, [0, .1, .3, .6], [0, 1, .4, 0])
B[151] = (1.3, False, 3, 'phong', .2, 'a computer panel turning on with beeps')
def s152(A, j): r = (1, 1.122, .944)[j]; [ting(A, .05 + .115 * i, f * r, .5, .45, 2., 1.3) for i, f in enumerate((523.3, 659.3, 784, 1046.5))]; am_sac(A, [261.6 * r, 392 * r, 523.3 * r], .40, .03, .3, 1.1, .45); return A.y
B[152] = (2.2, False, 3, 'phong', .25, 'a positive confirmation chime')
def s153(A, j): r = (1, .891, 1.06)[j]; [bip(A, t, f * r, d, .8, 1.) for t, f, d in ((.05, 233, .16), (.27, 233, .16), (.49, 175, .42))]; return A.loc(np.tanh(2.2 * A.y), 90, 4200, 1)
B[153] = (1.1, False, 3, 'phong', .16, 'an error buzzer sound, negative beep')
def s154(A, j): p = ([1, 0, 1, 1, 0, 0, 1], [1, 1, 0, 1, 0, 1, 0], [1, 0, 0, 1, 0, 1, 1])[j]; [bip(A, .08 + .27 * i, 1046, .20 if b else .07, .6, .1) for i, b in enumerate(p)]; [bip(A, 2.2 + .09 * i, 2093, .035, .28, 0) for i in range(6)]; return A.y + .035 * chuan(A.loc(A.on(0), 900, 5000, 1))
B[154] = (3., False, 3, 'phong', .2, 'an electronic beacon signal beeping')
def s155(A, j):
    y = np.zeros(A.n); q = np.arange(int(.09 * FS)) / FS; b = np.sin(TAU * (988 if j == 0 else 784) * q) * np.minimum(1, q / .004) * np.minimum(1, (.09 - q) / .01)
    for k in range(20): A.dat(y, k + .02, b, .55); A.dat(y, k + .02, A.thep(2100, .012, .95, 14, dai=.08), .5); A.dat(y, k + .52, A.thep(1650, .012, .95, 14, dai=.08), .32)
    return y + .05 * chuan(A.mo_to(100, 6, .1, .1))
B[155] = (20., True, 2, 'phong', .16, 'a countdown timer ticking and beeping')
def song_ngan(A, muc=1.): return chuan(A.loc(A.on(.4) * (1 + .5 * A.cham(1.4, -1, 1)), 250, 3600, 2)) + .5 * chuan(nghien(A, 26, (900, 3400), (.001, .006)))
def s156(A, j):
    y = song_ngan(A) * .55
    for c, h, b in ((900, 700, .23), (1600, 900, .11), (600, 420, .37)): f = c + h * np.sin(TAU * round(b * 20) / 20 * A.t + c + j); y = y + .35 * np.sin(TAU * np.cumsum(np.abs(f)) / FS) * A.cham(.5, 0, 1) ** 3
    v = A.formant(A.thanh_quan(150 + 30 * A.cham(2.5, -1, 1), .02, .1), [(620, 6, 1), (1500, 8, .7), (2500, 9, .4)]) * (A.cham(4.5, 0, 1) > .45) * np.clip(A.cham(.3, -1, 1) * 2, 0, 1); return A.loc(y + .7 * chuan(v), 300, 3400, 2)
B[156] = (20., True, 2, 'phong', .06, 'tuning an old shortwave radio, static and whistles')
s157 = lambda A, j: song_ngan(A) * (.6 + .4 * A.cham(3, 0, 1)) + .10 * np.sin(TAU * (1000 + 150 * j) * A.t) * A.cham(.6, 0, 1) ** 4; B[157] = (20., True, 2, 'phong', .05, 'radio static noise')
def s158(A, j):
    g = np.clip((A.t - .7) / .35, 0, 1) * np.clip((3.6 - A.t) / .25, 0, 1); y = song_ngan(A) * (1 - .75 * g) * .8; V = [(730, 1090, 2440), (300, 870, 2240), (530, 1840, 2480), (570, 840, 2410), (270, 2290, 3010)]; t = .85; v = np.zeros(A.n)
    while t < 3.3: d = A.g.uniform(.11, .22); C = Am(d + .03, False, int(A.g.integers(1e6))); F = V[int(A.g.integers(5))]; A.dat(v, t, chuan(C.formant(C.thanh_quan((128, 205, 110)[j] * (1.08 - .16 * C.t / C.T), .02, .08), [(f, q, w) for f, q, w in zip(F, (6, 9, 11), (1, .8, .5))])) * np.hanning(C.n) ** .4, A.g.uniform(.6, 1)); t += d + (A.g.random() < .25) * .12
    k = bip(A, 3.62, 1200, .07, .3, 0); return A.loc(y + 1.1 * np.tanh(3 * v) * g, 320, 3000, 2) + k
B[158] = (4., False, 3, 'phong', .05, 'a garbled voice breaking through radio static')
def s159(A, j): f = (1150, 980, 1320)[j]; q = A.t - .06; e = np.where(q > 0, np.exp(-np.maximum(q, 0) / .55) * np.minimum(1, np.maximum(q, 0) / .004), 0); y = np.sin(TAU * f * q) * e; m = int(.62 * FS); y[m:] += .28 * y[:-m]; return y + .05 * chuan(A.quet(A.on(0), 500 + 900 * (A.t % 1.6) / 1.6, .3)) * np.interp(A.t, [0, .4, 2.6], [0, 1, 0])
B[159] = (2.8, False, 3, 'ham', .5, 'a radar sonar ping')
def s160(A, j): f = (1568, 1397, 1760)[j]; [bip(A, .04 + .11 * i, f * (1 + .06 * i), .06, .6, .2) for i in range(3)]; ting(A, .42, f * 1.5, .5, .16, 1.41, 1.); return A.y
B[160] = (1.2, False, 3, 'phong', .16, 'a motion sensor detection beep')
def cong(A, len_, j): e = A.bao((0, 0), (.25, 1), (2.2, 1), (2.5, 0), (4, 0)); f = np.interp(A.t, [0, .5, 2., 2.5], [120, 190, 190, 90]) * (1 + .05 * j); y = chuan(A.loc(A.mo_to(f, 9, .35, .9), 90, 5200, 1)) * e * .5; A.y = y; bip(A, .02, 880 if len_ else 660, .12, .3, .5); bip(A, .2, 1175 if len_ else 494, .16, .3, .5); A.dat(A.y, 2.45, A.thep(150 if len_ else 95, .16, .7, 40, dai=1.), .6 if len_ else 1.); return A.y
s161 = lambda A, j: cong(A, False, j); B[161] = (3.3, False, 3, 'pho', .2, 'an automatic barrier gate closing with a motor')
s162 = lambda A, j: cong(A, True, j); B[162] = (3.1, False, 3, 'pho', .2, 'an automatic barrier gate opening with a motor')
def s163(A, j): [tia(A, t, d, a) for t, d, a in ((.05, .22, 1.), (.36, .10, .6), (.62 + .1 * j, .34, .9), (1.3, .08, .4))]; A.dat(A.y, .05, A.bup(.18, .02, 200, 12000, len_=.0003), .9); return A.y + .3 * np.tanh(4 * np.sin(TAU * 50 * A.t)) * (np.convolve(np.abs(A.y), np.ones(960) / 960, 'same') * 4)
B[163] = (1.8, False, 3, 'xuong', .14, 'electric spark short circuit zap')
def s165(A, j): A.dat(A.y, .30, nen(A.thep(84, .2, .6, 40, dai=1.2) + .7 * A.thinh(130, 46, .4, .08) + .5 * A.bup(.1, .01, 400, 9000), 2.4)); f = np.interp(A.t, [0, .32, 3.2], [1, 1, .16]); h = sum(np.sin(TAU * m * np.cumsum(50 * f) / FS + m) / m for m in (1, 2, 3, 4, 6, 8)); y = .35 * chuan(h) * np.interp(A.t, [0, .32, 1.6, 3.2], [1, .9, .35, 0]) + .4 * chuan(A.loc(A.mo_to(190 * f, 8, .5, .2), 60, 6000, 1)) * np.interp(A.t, [0, .32, 3.2], [1, .9, 0]); return A.y + y
B[165] = (3.4, False, 3, 'phong', .25, 'sudden power outage, machines shutting down')
def canh_quat(A, f, canh=2, gio=.4): ph = np.cumsum(np.broadcast_to(f, (A.n,)) * (1 + .012 * A.cham(9, -1, 1))) / FS; ph *= (round(ph[-1]) / ph[-1]) if A.vong else 1; y = sum(np.sin(TAU * k * canh * ph + 1.7 * k) / k ** .85 for k in range(1, 16)) + .4 * np.sin(TAU * ph); return chuan(y) + gio * chuan(A.loc(A.on(.3), 500, 6500, 1) * (.7 + .3 * np.sin(TAU * canh * ph)))
def bay4(A, f, a=1.): return sum(canh_quat(Am(A.T, A.vong, 900 + i + int(A.g.integers(99))), np.asarray(f) * r, 2, .35) for i, r in enumerate((1., 1.018, .985, 1.031))) * a / 4
s166 = lambda A, j: A.loc(chuan(bay4(A, 92 + 8 * j + 3 * A.cham(.7, -1, 1))), 90, 6500, 1) * .8 + .12 * np.sin(TAU * 440 * A.t) * A.cham(.4, 0, 1) ** 3; B[166] = (20., True, 2, 'phong', .1, 'a small drone hovering quietly')
def oc(A, P, dai_, sac=.35):
    """Giọng Ốc: huýt điện tử tròn, có luyến và rung như chim máy. P = [(giây, dài, [(mốc 0–1, Hz)…], rung)]"""
    for t, d, C_, r in P:
        n = int(d * FS); q = np.arange(n) / FS; u = q / d; f = np.interp(u, [c[0] for c in C_], [c[1] for c in C_]); f = f * (1 + r * .035 * np.sin(TAU * (9 + 16 * (r > 1)) * q)); ph = np.cumsum(f) / FS; e = np.minimum(1, q / .012) * np.minimum(1, (d - q) / .03); x = np.sin(TAU * ph + sac * 1.6 * np.sin(TAU * ph)) + .28 * np.sin(2 * TAU * ph) + .12 * np.sin(3 * TAU * ph); x = x * (1 - .3 * (r > 1) * (.5 + .5 * np.sin(TAU * 25 * q))); A.dat(A.y, t, chuan(x) * e, .8)
    return A.y + .035 * bay4(A, 96)
def s167(A, j): k = (1, 1.12, .92)[j]; return oc(A, [(.05, .13, [(0, 780 * k), (1, 1180 * k)], 0), (.21, .13, [(0, 990 * k), (1, 1480 * k)], 0), (.38, .34, [(0, 1180 * k), (.4, 1980 * k), (1, 1760 * k)], 1.)] + ([(.80, .12, [(0, 1500 * k), (1, 2100 * k)], 0), (.95, .16, [(0, 1700 * k), (1, 2350 * k)], 0)] if j != 1 else []), 1.4)
B[167] = (1.4, False, 3, 'phong', .14, 'a cute small robot happy chirping beeps')
def s168(A, j): k = (1, .9, 1.1)[j]; return oc(A, [(.05, .55, [(0, 880 * k), (.3, 930 * k), (1, 520 * k)], .8), (.72, .85, [(0, 700 * k), (.25, 730 * k), (1, 330 * k)], .9)], 1.8, .2)
B[168] = (1.9, False, 3, 'phong', .2, 'a cute small robot sad beeps')
def s169(A, j): k = (1, 1.1, .95)[j]; return oc(A, [(.04, .18, [(0, 1500 * k), (1, 2300 * k)], 1.8), (.27, .5, [(0, 1900 * k), (.5, 2050 * k), (1, 1700 * k)], 2.2), (.85, .16, [(0, 1800 * k), (1, 1250 * k)], 1.8), (1.06, .16, [(0, 1700 * k), (1, 1100 * k)], 1.8)], 1.4, .5)
B[169] = (1.5, False, 3, 'phong', .14, 'a small robot scared trembling beeps')
def s170(A, j): k = (1, 1.08, .9)[j]; return oc(A, [(.05, .16, [(0, 900 * k), (1, 860 * k)], 0), (.30, .42, [(0, 820 * k), (.45, 900 * k), (1, 1720 * k)], .3)], .9)
B[170] = (.95, False, 3, 'phong', .14, 'a small robot curious questioning beep')
def s171(A, j): oc(A, [(.02, .5, [(0, 1900), (1, 620)], 1.8)], .6, .4); [A.dat(A.y, t, A.thep(f, .06, .85, 24, dai=.5) + .5 * A.thinh(260, 140, .08, .02), a) for t, f, a in ((.56, 480 + 40 * j, 1.), (.83, 620, .55), (1.0, 540, .35), (1.1, 700, .2))]; [A.dat(A.y, 1.0 + .03 * i, A.thanh(3100, .02, .9, .12), .12 * .85 ** i) for i in range(9)]; oc(A, [(1.5, .22, [(0, 620), (1, 380)], .8)], .3); return A.y
B[171] = (2., False, 3, 'pho', .16, 'a small gadget falling and clattering on the floor')
def s172(A, j): C = Am(5., False, 60 + j); x = chuan(bay4(C, (118, 104, 131)[j])) + .4 * chuan(C.mo_to(1450, 8, .1, .2)) * .4; D = Am(5., False, 4); y = am_1.luot(D, x, (26, 21, 32)[j], 4.5, 2.4); return y[int(.6 * FS):int(.6 * FS) + A.n]
B[172] = (3.6, False, 3, 'pho', .2, 'a drone flying past')
def bay(A, n, f0, tan, seed): y = np.zeros(A.n); G = np.random.default_rng(seed); return chuan(sum(canh_quat(Am(A.T, True, seed * 50 + i), f0 * math.exp(G.normal(0, tan)), 2, .12) * Am(A.T, True, seed * 77 + i).cham(G.uniform(.15, .8), .05, 1) for i in range(n)))
s173 = lambda A, j: A.loc(bay(A, 22, 104, .16, 3 + j), 110, 1500, 1) + .25 * chuan(A.loc(A.on(1.2), 100, 900, 1) * A.cham(.3, .4, 1)); B[173] = (20., True, 2, 'nui', .5, 'a distant swarm of drones buzzing')
s174 = lambda A, j: A.loc(bay(A, 30, 128, .20, 13 + j), 70, 9000, 1) + .35 * chuan(A.loc(A.on(.5), 500, 7000, 1) * A.cham(1.5, .2, 1)); B[174] = (20., True, 2, 'pho', .2, 'a huge close swarm of buzzing drones')
def s175(A, j):
    t = .04; T = .30
    while t < 1.55: bip(A, t, (1319, 1480, 1175)[j], .05, .55, .5); t += T; T = max(.055, T * .82)
    bip(A, 1.62, (1760, 1976, 1568)[j], .7, .8, .6); return A.y
B[175] = (2.4, False, 3, 'pho', .16, 'a fast accelerating target lock beep')
# ---- vũ trụ
def s196(A, j): t = A.t; e = np.interp(t, [0, 1.2, 2.4, 5, 14, 22, 26], [0, .25, 1, .95, .7, .25, 0]); hi = np.interp(t, [0, 2.4, 10, 26], [3000, 7500, 2600, 500]); a = A.loc(A.on(1.3), 24, 180, 1); b = A.quet(A.on(.6), np.interp(t, [0, 2.4, 12, 26], [350, 700, 420, 150]), 1.6); q = nghien(A, 55, (300, 3800), (.002, .012)); y = chuan(a) + .8 * chuan(b) + .75 * chuan(q * A.cham(7, .1, 1)) * np.clip(hi / 7500, 0, 1); return np.tanh(1.5 * y * e) + .4 * chuan(A.quet(A.on(0), hi, .8)) * e * .4
B[196] = (26., False, 1, 'nui', .3, 'a rocket launch, roaring engines')
s197 = lambda A, j: chuan(A.loc(A.on(1.8), 25, 240, 1) * (.6 + .4 * np.abs(np.sin(TAU * 7 * A.t)))) + .4 * chuan(A.loc(A.on(.8), 200, 2400, 1)) + .7 * lach_cach(A, 38, (400, 2600), .7) + .3 * chuan(A.loc(A.mo_to(58, 9, .3, .4), 40, 900, 1)); B[197] = (20., True, 2, 'phong', .2, 'inside a violently shaking rocket cabin')
def s198(A, j):
    k = 5 + j; d = A.T / k; y = np.zeros(A.n)
    for i in range(k): C = Am(d * .40, False, 5 + i + 20 * j); A.dat(y, i * d, chuan(C.formant(C.on(.2), [(900, 2.5, 1), (1750, 3, .9), (3300, 3, .5)])) * np.sin(math.pi * C.t / C.T) ** .8, .75); C = Am(d * .46, False, 60 + i + 20 * j); A.dat(y, i * d + d * .46, chuan(C.formant(C.on(.5), [(520, 2.5, 1), (1200, 3, .7), (2300, 3, .3)])) * (np.interp(C.t / C.T, [0, .12, .5, 1], [0, 1, .5, 0])), .85); A.dat(y, i * d + d * .43, A.bup(.03, .004, 900, 5000), .10)
    return A.cong(y, 340, 2.5, .5) + y + .06 * chuan(A.loc(A.mo_to(140, 7, .4, .1), 80, 2500, 1))
B[198] = (20., True, 2, 'phong', .5, 'breathing inside a space helmet')
s199 = lambda A, j: chuan(A.loc(A.on(1.4), 30, 700, 1) * A.cham(4, .5, 1)) + .8 * chuan(A.quet(A.on(.2), 900 + 1200 * A.cham(1.2, 0, 1), 1.3) * A.cham(3, .4, 1)) + .35 * nghien(A, 40, (300, 3000), (.002, .02)) + .25 * lach_cach(A, 9, (120, 900)); B[199] = (20., True, 2, 'phong', .15, 'roaring fiery wind, atmospheric re-entry')
s200 = lambda A, j: chuan(A.loc(A.on(2), 26, 110, 2) * A.cham(.2, .5, 1)) + .22 * chuan(sum(np.sin(TAU * f * A.t + f) * A.cham(.12, 0, 1) for f in (55, 82.5, 110.05))) + .03 * chuan(A.loc(A.on(0), 2000, 9000, 1)); B[200] = (20., True, 2, 'ham', .5, 'near silence with very faint low hum')
def s201(A, j): t = np.maximum(A.t - .012, 0); f = (4200, 3600, 4900)[j] * np.exp(-t / .055) + 520; ph = np.cumsum(f) / FS; y = (np.sin(TAU * ph + 1.8 * np.sin(TAU * ph * 1.503)) + .5 * np.sin(TAU * 2.51 * ph)) * np.exp(-t / .10) + .5 * chuan(A.loc(A.on(0), 3500, 14000, 1)) * np.exp(-t / .018); y = y * (A.t > .012); m = int(.045 * FS); y[m:] += .4 * y[:-m]; return y
B[201] = (.55, False, 3, 'pho', .3, 'a cold sharp sci-fi laser gun shot')
def s202(A, j): t = np.maximum(A.t - .012, 0); on_ = A.t > .012; f = (1250, 1050, 1450)[j] * np.exp(-t / .09) + 74; ph = np.cumsum(f) / FS; y = np.tanh(2.2 * (np.sin(TAU * ph) + .5 * np.sin(TAU * .5 * ph))) * np.exp(-t / .22) + 1.1 * np.sin(TAU * np.cumsum(46 + 110 * np.exp(-t / .05)) / FS) * np.exp(-t / .24) + .55 * chuan(A.loc(A.on(.4), 200, 5000, 1)) * np.exp(-t / .07); return nen(y * on_, 1.8)
B[202] = (.95, False, 3, 'pho', .3, 'a heavy sci-fi plasma cannon shot')
def gam(A, t0, dai, f0, co, rit=.5, len_=.12, duoi=.35):
    """Tiếng gầm: dây thanh lớn rung loạn chu kỳ + hơi rít + cộng hưởng họng dài. co = cỡ họng (1 = người)."""
    C = Am(dai, False, int(A.g.integers(1e6))); u = C.t / dai; f = f0 * np.interp(u, [0, len_, .45, 1], [.72, 1.22, 1., .55]) * (1 + .06 * C.cham(9, -1, 1)); loan = 1 + .5 * C.cham(f0 * .55, -1, 1); g = C.thanh_quan(f, .06, .35, .55) * loan + .7 * C.thanh_quan(f * 1.493, .08, .3, .5) * C.cham(5, 0, 1) + .55 * C.thanh_quan(f * .5, .05, .2, .6); h = C.loc(C.on(.6), 90, 7000, 1) * (.5 + .5 * np.abs(np.sin(np.cumsum(f) / FS * math.pi))); x = chuan(g) + rit * chuan(h); mo = np.interp(u, [0, .2, .6, 1], [.8, 1.25, 1.1, .7]); F = [(560 / co, 3.2, 1.), (1050 / co, 3.5, .8), (2300 / co, 4, .5), (3700 / co, 4, .28)]; y1 = C.formant(x, F); y2 = C.formant(x, [(a * 1.3, q, w) for a, q, w in F]); m = np.clip((mo - .7) / .55, 0, 1); y = y1 * (1 - m) + y2 * m; e = np.interp(u, [0, len_ * .8, .55, 1 - duoi * .5, 1], [0, 1, .85, .45, 0]) ** 1.2 * (1 - .35 * C.cham(14, 0, 1)); return A.dat(A.y, t0, nen(y * e, 2.6))
def s203(A, j): T = (3.6, 2.6, 4.6)[j]; f = (64, 78, 52)[j]; gam(A, .1, T, f, 2.7, .7); gam(A, .16, T * .92, f * 2.03, 1.9, .5) if j != 2 else gam(A, .5, T * .6, f * 1.5, 2.2, .6); return A.y + .5 * chuan(A.loc(A.y, 28, 110, 2))
B[203] = (5.2, False, 3, 'nui', .3, 'a huge dinosaur roaring')
def s204(A, j): n = (3, 5, 2, 7)[j]; [gam(A, .04 + A.g.uniform(0, .12) + i * A.g.uniform(.13, .24), A.g.uniform(.22, .5), A.g.uniform(330, 620), A.g.uniform(.62, .85), A.g.uniform(.3, .8), .2) for i in range(n)]; return A.loc(A.y, 260, 11000, 1)
B[204] = (1.9, False, 4, 'ngoai', .25, 'small dinosaurs screeching in a pack')
def s205(A, j): e = A.bao((0, 0), (1.4, .6), (2.3, 1), (4.2, .7), (6, 0)); y = chuan(A.loc(A.on(2), 22, 110, 2)) * e; A.y = y * 1.1; A.dat(A.y, 2.0, nen(A.thinh(75, 24, 2., .4) + A.bup(1.2, .25, 60, 1800), 2.4), .9); gam(A, 2.3, 2.9, 44 - 5 * j, 3.4, .5); s_ = chuan(nghien(A, 700, (900, 9000), (.0006, .003))) + .6 * chuan(A.loc(A.on(.2), 700, 7000, 1)); return A.y + .55 * s_ * A.bao((0, .05), (1.2, .3), (2.4, 1), (4, .8), (6, 0))
B[205] = (6., False, 2, 'ngoai', .2, 'a giant monster rising from sand, deep rumble and pouring sand')
def s206(A, j):
    gam(A, .15, 4.6, (38, 46, 38)[j], 3.8, .3, .25, .5); gam(A, .5, 3.8, (76, 92, 77)[j], 2.6, .25, .3, .5); u = A.t; f = np.interp(u, [.3, 1.6, 4.4], [150, 235, 120]); A.y += .35 * chuan(sum(np.sin(TAU * k * np.cumsum(f * (1 + .01 * A.cham(5, -1, 1))) / FS) / k ** 1.3 for k in (1, 2, 3, 4))) * A.bao((0, 0), (.3, 0), (1.4, 1), (3.6, .5), (4.8, 0), (6, 0))
    if j == 2: A.y = A.loc(A.y, 30, 520, 2) + .10 * chuan(A.bot(50, (200, 1200), .02)) * A.bao((0, 0), (.5, 1), (5, .4), (5.6, 0))
    else: A.y += .22 * chuan(A.loc(A.on(.3), 500, 7000, 1) * A.cham(4, .3, 1)) * A.bao((0, .2), (1, 1), (4, .6), (5.6, 0))
    return A.y
B[206] = (5.6, False, 3, 'nui', .5, 'a giant sea monster bellowing deep roar')
def s207(A, j): y = .6 * bay(A, 18, 62, .3, 31 + j); w = np.zeros(A.n); [A.dat(w, t, chuan(C.loc(C.on(.6), 120, 3500, 1) * np.hanning(C.n)), A.g.uniform(.2, 1)) for t in A.ngau(8) for C in (Am(A.g.uniform(.07, .16), False, int(t * 999)),)]; k = np.zeros(A.n); [[A.dat(k, t + .021 * i, A.bup(.01, .0015, 1800, 9000), a) for i in range(int(A.g.integers(5, 16)))] for t in A.ngau(3.2) for a in (A.g.uniform(.1, .8),)]; s_ = Am(20., True, 9); return A.loc(y, 90, 6500, 1) + .7 * chuan(w) + .55 * chuan(k)
B[207] = (20., True, 2, 'ngoai', .25, 'a swarm of giant insects with flapping wings')
def s208(A, j): u = .5 - .5 * np.cos(TAU * A.t / 20); e = .35 + .65 * u ** 1.3; y = chuan(A.loc(A.on(2), 20, 95, 2) * (1 + .5 * A.cham(6, -1, 1))) * e + .45 * chuan(A.loc(A.on(1.4), 80, 700, 1) * A.cham(5, .2, 1)) * e; r = np.zeros(A.n); [A.dat(r, t, A.vun(.7, 60, 'da', f=(90, 2400), tat=(.003, .03)), A.g.uniform(.2, .8) * (.2 + .8 * u[int(t * FS) % A.n])) for t in A.ngau(1.6)]; return y + .5 * chuan(r) + .30 * lach_cach(A, 14, (250, 2200)) * u
B[208] = (20., True, 2, 'pho', .3, 'an earthquake rumbling, shaking ground')
def s209(A, j): e = A.bao((0, .02), (2, .2), (4.2, 1), (7.4, .85), (10.5, 0), (12, 0)); y = 1.0 * chuan(A.loc(A.on(1.8), 24, 260, 1) * A.cham(4, .5, 1)) * e + .7 * chuan(A.quet(A.on(.4), np.interp(A.t, [0, 4.2, 8, 11], [350, 1500, 1100, 400]), 1.5) * A.cham(3, .5, 1)) * e; A.dat(A.y, .1, A.bup(.4, .05, 80, 3000) + A.thinh(90, 32, .8, .16), .6); [A.dat(A.y, t, A.thinh(70, 26, 1.2, .25), .5) for t in (3.6, 4.5, 5.6, 6.5)]; return A.y + y
B[209] = (11., False, 2, 'nui', .35, 'a massive snow avalanche roaring down')
def s210(A, j): y = chuan(A.loc(A.on(1.8), 22, 260, 1) * A.cham(2, .5, 1)) + .45 * chuan(A.quet(A.on(.5), 500 + 500 * A.cham(.6, 0, 1), 1.4) * A.cham(2.5, .3, 1)); Z = Am(20., True, 3); [A.dat(y, t, no(Am(2.8, False, int(t * 10) + j), 0, .6, 2.7)[:int(2.7 * FS)], A.g.uniform(.5, 1.1)) for t in (1.2 + j, 5.4, 8.8, 13.1, 16.9)]; [A.dat(y, t, A.vun(1.6, 40, 'da', f=(80, 2200), tat=(.004, .05)), .4) for t in A.ngau(.7)]; return y
B[210] = (20., True, 2, 'nui', .4, 'a volcano erupting, rumbling explosions')
def s211(A, j): e = A.bao((0, .06), (3.4, .35), (5.2, 1), (8, .8), (10.6, 0), (12, 0)); y = chuan(A.loc(A.on(1.5), 26, 420, 1)) * e + 1. * chuan(A.quet(A.on(.2), np.interp(A.t, [0, 4.8, 5.6, 10], [280, 900, 2600, 900]), 1.8) * A.cham(4, .6, 1)) * e + .35 * chuan(A.bot(170, (200, 1600), .014)) * np.interp(A.t, [0, 5, 6, 11], [0, .1, 1, 0]); A.y = y; [A.dat(A.y, t, nen(A.thinh(70, 24, 1.6, .3) + A.bup(1., .2, 60, 2400), 2.4), a) for t, a in ((5.1, 1.), (5.9, .6))]; dam(A, 5.4, .3, 90, .5, .3); return A.y
B[211] = (11.4, False, 2, 'pho', .3, 'a tsunami wave crashing, massive roaring water')
def s212(A, j): f = (29, 26)[j]; ph = lambda h: round(h * 20) / 20; nh = .5 + .5 * np.sin(TAU * ph(1.1) * A.t) ** 2; y = sum(np.sin(TAU * ph(f * k) * A.t + 2 * A.cham(.2, -1, 1) + k) / k ** .8 for k in (1, 2, 3, 4, 6, 9)) * nh; return chuan(y) + .35 * chuan(A.loc(A.on(1.6), 24, 140, 1)) + .30 * chuan(A.quet(A.on(.4), 260 + 160 * A.cham(.2, -1, 1), .5) * nh) + .12 * chuan(sum(np.sin(TAU * ph(q) * A.t) * A.cham(.25, 0, 1) for q in (311, 329.6, 466.2)))
B[212] = (20., True, 2, 'nui', .5, 'a giant alien mothership hovering, deep low throbbing drone')
def s213(A, j): C = Am(4., False, 9 + j); x = chuan(sum(np.sin(TAU * k * np.cumsum((210, 260, 180)[j] * (1 + .10 * np.sin(TAU * 13 * C.t))) / FS) / k for k in range(1, 9))) + .8 * chuan(C.quet(C.on(0), 1500 + 700 * np.sin(TAU * 13 * C.t), .7)); y = am_1.luot(Am(4., False, 2), x, (58, 74, 47)[j], 5., 1.9); return y[int(.6 * FS):int(.6 * FS) + A.n]
B[213] = (2.7, False, 3, 'pho', .3, 'a flying saucer whooshing past')
def s214(A, j):
    n = 34 + 2 * j; T = 20 / n; y = np.zeros(A.n)
    for k in range(n): m = Am(1.2, False, k % 6 + 9 * j); x = np.zeros(m.n); [m.dat(x, abs(m.g.normal(.03, .018)), m.thep(m.g.uniform(120, 420), .08, .75, 14, dai=.5), m.g.uniform(.2, .7)) for _ in range(16)]; m.dat(x, .03, nen(m.thinh(85, 38, .4, .09) + .6 * m.bup(.2, .03, 60, 1200)), 2.2); A.dat(y, k * T, chuan(x), 1. if k % 2 == 0 else .85); A.dat(y, k * T + T * .45, chuan(m.loc(m.mo_to(260, 7, .4, .5), 150, 3000, 1)[:int(.18 * FS)] * np.hanning(int(.18 * FS))), .10)
    return y + .15 * chuan(A.loc(A.on(1.6), 40, 400, 1))
B[214] = (20., True, 2, 'pho', .5, 'hundreds of robots marching in unison, metallic stomps')
def s215(A, j): y = .28 * chuan(A.quet(A.on(.5), np.interp(A.t, [0, 2.6, 2.7], [200, 1800, 200]), .8)) * A.bao((0, 0), (2.55, 1), (2.62, 0), (20, 0)); A.y = y; t0 = 4.2 + .4 * j; no(A, t0, 1.5, 7.5); A.dat(A.y, t0, nen(A.thinh(70, 17, 5., 1.1)), 1.1); A.dat(A.y, t0 + .5, A.vun(5., 60, 'da', f=(70, 2600), tat=(.004, .05)), .35); return A.y * np.interp(A.t, [0, t0 + 7, t0 + 8.8, 20], [1, 1, 0, 0])
B[215] = (13.5, False, 2, 'nui', .45, 'a gigantic explosion after a silence')
def s216(A, j): [A.dat(A.y, t, A.thanh(A.g.uniform(1400, 5200), .03, .9, .2) + .5 * A.thep(A.g.uniform(400, 1600), .03, .9, 12, dai=.2), .10 + .5 * (t / 5.) ** 2 * A.g.random()) for t in 5.2 * np.sort(A.g.random(260)) ** .6]; [A.dat(A.y, t, A.thep(f, .16, .85, 40, dai=1.), a) for t, f, a in ((3.4, 240, .5), (4.2, 180, .7), (4.9, 130, .85), (5.4, 84, 1.))]; A.y += .3 * chuan(A.quet(A.on(0), 500 + 3500 * em_(A.t / 5.2), .6)) * A.bao((0, 0), (5.1, 1), (5.4, 0), (12, 0)); _, x = am_1.de(A, 0, .8, j); A.dat(A.y, 5.9, x, .5); r = np.interp(A.t, [6.6, 7.2, 8.2, 9.6], [260, 1350, 760, 640]); return A.y + .95 * am_1.may(A, r, np.interp(A.t, [6.6, 7.4, 9.6], [.9, .5, .3]), go=.6) * np.interp(A.t, [6.6, 6.85, 9.6], [0, 1, .9])
B[216] = (9.6, False, 2, 'pho', .2, 'metal pieces flying together and assembling, then a truck engine starting')
