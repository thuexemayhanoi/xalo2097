"""Khủng long hai chân: SV-003 bạo chúa 13 m, SV-001 săn mồi nhỏ có lông."""
from nen_sv import *
from do_sv import *
import nen_sv as G
def xoay_ham(p, tam, goc): return tuple(Vector(tam) + Matrix.Rotation(R(goc), 3, 'X') @ (Vector(p) - Vector(tam)))
def gan_doan(P, D, w):
    """0..1 theo khoảng cách tới đường gấp khúc."""
    d = np.full(len(P), 1e9, F32)
    for a, b in zip(D, D[1:]): a, b = np.array(a, F32), np.array(b, F32); t = np.clip((P - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * (b - a), axis=1))
    return np.clip(1 - d / w, 0, 1)
def bung_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def m003(S_):
    c = Con(S_, 'SV-003', k=.115, kc=.032); K = c.K; g_ham = 24.; pv = (0, -4.24, 4.74); mo = lambda p: xoay_ham(p, pv, g_ham); q = K.them
    # xương
    c.xuong('hip', (0, .05, 3.72), (0, -.62, 3.80)); c.xuong('spine', (0, -.62, 3.80), (0, -1.45, 3.82), 'hip'); c.xuong('chest', (0, -1.45, 3.82), (0, -2.35, 3.88), 'spine'); c.chuoi('neck', [(0, -2.35, 3.88), (0, -2.95, 4.28), (0, -3.52, 4.70), (0, -4.05, 5.0)], 'chest'); c.xuong('head', (0, -4.05, 5.0), (0, -5.5, 4.88), 'neck_3'); c.xuong('jaw', pv, mo((0, -5.4, 4.62)), 'head')
    TP = [(0, .75, 3.62), (0, 2.0, 3.54), (0, 3.25, 3.42), (0, 4.45, 3.33), (0, 5.55, 3.32), (0, 6.45, 3.40), (0, 7.15, 3.52)]; c.chuoi('tail', TP, 'hip'); CH = [(.50, .02, 3.55), (.68, -.95, 2.28), (.61, .28, 1.12), (.63, -.42, .21), (.63, -1.02, .13)]; TY = [(.50, -2.32, 3.18), (.62, -2.10, 2.72), (.55, -2.50, 2.52), (.51, -2.78, 2.40)]
    for i, e in (('L', 1), ('R', -1)):
        f = lambda p: (p[0] * e, p[1], p[2]); c.chuoi([f'sau{i}_{n}' for n in ('thigh', 'shin', 'foot', 'toe')], [f(p) for p in CH], 'hip'); c.chuoi([f'truoc{i}_{n}' for n in ('thigh', 'shin', 'foot')], [f(p) for p in TY], 'chest')
    # thân, cổ, đuôi
    q('hip', (0, .45, 3.70), (0, -.55, 3.80), .90, .95, .78); q('hip', (.30, .40, 4.32), (.27, -.62, 4.42), .25, .27, doi=True); q('spine', (0, -.55, 3.80), (0, -1.45, 3.80), .95, .95, .82); q('spine', (0, -.35, 3.30), (0, -1.65, 3.16), .72, .76, .92); q('chest', (0, -1.45, 3.78), (0, -2.35, 3.74), .95, .78, .82); q('chest', (0, -1.85, 3.18), (0, -2.62, 3.38), .52, .40, .95); q('chest', (.50, -1.85, 3.98), (.50, -2.36, 3.28), .24, .21, doi=True)
    q('neck_1', (0, -2.30, 3.92), (0, -2.95, 4.28), .74, .60, .80); q('neck_2', (0, -2.95, 4.28), (0, -3.52, 4.70), .60, .49, .82); q('neck_3', (0, -3.52, 4.70), (0, -4.08, 4.98), .49, .40, .88); q('neck_2', (.16, -2.6, 4.46), (.15, -3.55, 5.02), .24, .20, doi=True); q('neck_3', (.15, -3.55, 5.02), (.15, -4.12, 5.20), .20, .15, doi=True); q('neck_2', (0, -2.55, 3.55), (0, -3.45, 4.22), .36, .25); q('neck_3', (0, -3.45, 4.22), (0, -4.02, 4.52), .25, .17, 1.1)
    for i, r in enumerate((.80, .60, .445, .315, .205, .125)): q(f'tail_{i + 1}', TP[i], TP[i + 1], r, (.60, .445, .315, .205, .125, .045)[i], .82)
    q('tail_1', (.27, .35, 3.28), (.13, 2.1, 3.34), .42, .20, doi=True)
    # chân: đùi, bắp, gân gót, ngón có đệm
    q('sau?_thigh', (.48, .02, 3.50), (.67, -.86, 2.46), .72, .40, .62, doi=True); q('sau?_thigh', (.57, -.50, 3.28), (.69, -1.0, 2.42), .35, .24, .8, doi=True); q('sau?_thigh', (.48, .48, 3.05), (.63, -.42, 2.12), .35, .20, .7, doi=True); q('sau?_shin', (.68, -.93, 2.30), (.61, .22, 1.18), .29, .145, doi=True); q('sau?_shin', (.67, -.58, 2.22), (.63, -.02, 1.56), .275, .15, .85, doi=True); q('sau?_shin', (.69, -1.04, 2.32), (.69, -1.0, 2.2), .19, .17, doi=True)
    q('sau?_foot', (.61, .27, 1.13), (.63, -.38, .30), .15, .19, .95, doi=True); q('sau?_foot', (.61, .36, 1.14), (.61, .20, .88), .115, .09, doi=True)
    for a, b, d, r0, r1 in (((.63, -.40, .20), (.63, -.78, .17), (.63, -1.16, .125), .175, .115), ((.68, -.38, .19), (.84, -.68, .16), (.98, -.93, .12), .155, .105), ((.58, -.38, .19), (.43, -.68, .16), (.31, -.95, .12), .155, .105)):
        q('sau?_toe', a, b, r0, r1 * 1.22, doi=True, cung=True); q('sau?_toe', b, d, r1 * 1.12, r1, doi=True, cung=True)
    q('sau?_foot', (.50, -.08, .40), (.42, .12, .27), .085, .06, doi=True, cung=True)
    q('truoc?_thigh', TY[0], TY[1], .19, .125, doi=True); q('truoc?_shin', TY[1], TY[2], .12, .078, doi=True); q('truoc?_foot', TY[2], TY[3], .078, .062, doi=True, cung=True)
    for dx, dz in ((.055, -.02), (-.055, -.02), (0., .05)): q('truoc?_foot', TY[3], (TY[3][0] + dx, TY[3][1] - .16, TY[3][2] - .06 + dz), .045, .032, doi=True, cung=True)
    # đầu
    H = dict(xg='head', cung=True); q('head', (0, -4.10, 5.02), (0, -4.62, 5.02), .36, .33, 1.02); q('head', (.25, -4.20, 4.90), (.23, -4.55, 4.90), .19, .16, doi=True); q(a=(0, -4.62, 4.99), b=(0, -5.44, 4.90), ra=.285, rb=.205, w=.80, **H); q(a=(.165, -4.62, 4.80), b=(.105, -5.46, 4.77), ra=.115, rb=.088, doi=True, **H); q(a=(0, -4.95, 5.20), b=(0, -5.40, 5.08), ra=.070, rb=.045, w=1.5, **H)
    q(a=(.215, -4.52, 5.25), b=(.165, -4.92, 5.20), ra=.085, rb=.050, doi=True, **H); q(a=(.235, -4.50, 5.33), b=(.245, -4.44, 5.42), ra=.060, rb=.030, doi=True, **H); q(a=(.27, -4.60, 4.96), b=(.25, -4.88, 4.90), ra=.060, rb=.045, doi=True, **H)
    [q(a=(.05 * (-1) ** i, -5.0 - .11 * i, 5.255 - .030 * i), b=(.05 * (-1) ** i, -5.04 - .11 * i, 5.245 - .030 * i), ra=.040, rb=.032, **H) for i in range(4)]
    J = dict(xg='jaw', cung=True); q(a=mo((.195, -4.24, 4.60)), b=mo((.115, -5.30, 4.60)), ra=.125, rb=.092, doi=True, **J); q(a=mo((0, -5.36, 4.58)), b=mo((0, -5.40, 4.57)), ra=.125, rb=.11, w=1.1, **J); q(a=mo((0, -4.30, 4.52)), b=mo((0, -5.25, 4.55)), ra=.070, rb=.060, w=2.1, **J); q('jaw', mo((0, -4.12, 4.50)), mo((0, -4.52, 4.50)), .15, .10, 1.4); q('head', (.215, -4.28, 4.72), (.205, -4.42, 4.62), .12, .10, doi=True)
    K.tru((.255, -4.735, 5.105), (.32, -4.76, 5.115), .080, doi=True); K.tru((.105, -5.52, 5.0), (.16, -5.55, 5.0), .028, doi=True); K.tru((.29, -4.99, 5.0), (.26, -5.13, 4.97), .050, .035, doi=True); K.tru((0, -4.65, 4.70), (0, -5.36, 4.72), .055, .045, 1.8)
    # gai lưng ba hàng, dò đúng mặt da
    pts = []
    for i in range(34):
        y = -3.95 + i * .315
        for dx in ((0,) if i % 2 else (.15, -.15)):
            h = K.cham((dx * (1 - .5 * max(0, y / 7)), y, 6.4), (0, 0, -1), 5.) if y < 6.8 else None
            if h: pts.append((h, y))
    bs = lambda y: 'neck_3' if y < -3.5 else 'neck_2' if y < -2.95 else 'neck_1' if y < -2.35 else 'chest' if y < -1.45 else 'spine' if y < -.6 else 'hip' if y < .75 else f'tail_{min(6, 1 + int((y - .75) / 1.2))}'
    for h, y in pts: r = .062 * (1 - .55 * max(0, y) / 7); q(bs(y), tuple(h + Vector((0, -.05, -r * .3))), tuple(h + Vector((0, .07, r * .5))), r, r * .45, .62, cung=True)
    def nep(P, N):
        x, y, z = P.T; co = bung_(y, -4.1, -3.4) * (1 - bung_(y, -2.5, -1.9)) * bung_(N[:, 2], .35, -.35); a = .016 * np.sin(y * 42 + 3 * np.sin(z * 5)) * co; su = bung_(-N[:, 2], -.1, .7) * bung_(y, -2.6, -2.) * (1 - bung_(y, -.3, .3)); a += .013 * np.sin(y * 26 + 2.2 * np.sin(z * 4 + x * 3)) * su
        k = np.exp(-((y + .95) ** 2 + (z - 2.28) ** 2) / .10) * (np.abs(x) > .35); a += .014 * np.sin(z * 48 + y * 14) * k; go = np.exp(-((y - .28) ** 2 + (z - 1.12) ** 2) / .05) * (np.abs(x) > .3); a += .010 * np.sin(z * 60) * go; return a - .020 * gan_doan(P, SEO[0], .05) - .018 * gan_doan(P, SEO[1], .045) - .018 * gan_doan(P, SEO[2], .045) - .012 * gan_doan(P, SEO[3], .03)
    SEO = [[(.80, -1.0, 4.25), (.86, -1.35, 3.8), (.80, -1.55, 3.45)], [(.82, -1.25, 4.2), (.87, -1.6, 3.8), (.78, -1.8, 3.5)], [(-.55, -2.7, 4.5), (-.62, -2.95, 4.15), (-.5, -3.1, 3.9)], [(.26, -4.95, 5.12), (.27, -5.08, 4.95), (.22, -5.2, 4.78)]]
    M = vl_da(S_, 'da', (.075, .070, .040), (.190, .135, .070), (.46, .35, .22), (.024, .021, .016), vay=.060, to=.19, u=3.2, soc=1., cao_bun=.42, bun=(.070, .056, .036), nham=.62)
    rg = S_.don('nga_rang', (.62, .52, .36), .32); mg = S_.don('sung_vuot', (.045, .038, .030), .38); lt = S_.don('luoi', (.30, .10, .095), .30); vm = vl_mat(S_, 'mat', (.72, .34, .045))
    for i, e in (('L', 1), ('R', -1)): mat(c, i, (.205 * e, -4.735, 5.100), (.86 * e, -.50, .04), .062, 'head', vm, M, mo=(24, -26))
    c.scale = 1.; UT = [(.045, -5.52, 4.66), (.135, -5.36, 4.62), (.205, -4.98, 4.62), (.235, -4.62, 4.62)]; LT = [mo(p) for p in ((.045, -5.42, 4.80), (.120, -5.30, 4.80), (.170, -4.95, 4.80), (.200, -4.60, 4.80))]; dn = (Matrix.Rotation(R(g_ham), 3, 'X') @ Vector((0, 0, 1)))
    rang(c, 'rang_tren', UT, 14, lambda u: .150 * (1 - .45 * u) * (.75 + .5 * math.sin(math.pi * min(1, u * 1.7))), (0, 0, -1), 'head', rg, cong=(0, .30, 0), seed=3, r=.20); rang(c, 'rang_duoi', LT, 13, lambda u: .125 * (1 - .45 * u), tuple(dn), 'jaw', rg, cong=(0, .30, 0), seed=5, r=.20)
    luoi_thit(c, 'luoi', [mo((0, -4.35, 4.70)), mo((0, -4.8, 4.71)), mo((0, -5.18, 4.72))], .105, .035, 'jaw', lt); L = Luoi(); xg = []
    for e, i in ((1, 'L'), (-1, 'R')):
        for a, b, r, l, x in [((.63, -1.14, .15), (0, -1, -.18), .068, .30, 'sau?_toe'), ((.975, -.92, .14), (.5, -.85, -.18), .060, .25, 'sau?_toe'), ((.315, -.94, .14), (-.42, -.9, -.18), .060, .25, 'sau?_toe'), ((.42, .11, .27), (-.45, .6, -.55), .036, .15, 'sau?_foot')] + [((TY[3][0] + dx, TY[3][1] - .15, TY[3][2] - .06 + dz), (dx * 2, -.8, -.45), .026, .125, 'truoc?_foot') for dx, dz in ((.055, -.02), (-.055, -.02), (0., .05))]:
            n0 = len(L.v); d = Vector((b[0] * e, b[1], b[2])); nhon(L, Vector((a[0] * e, a[1], a[2])) - d.normalized() * l * .22, d, r, l, (0, 0, -.42), 0, .8, 8, 10); xg += [x.replace('?', i)] * (len(L.v) - n0)
    c.gan('vuot', L, xg, mg); o = c.da(h=.027, tam=104000, nep=nep, kw=.050); o.data.materials.append(M); c.dat = {i: (f'sau{i}_foot', c.B[f'sau{i}_toe'][0]) for i in 'LR'}; c.truot = {}
    def mieng(P, N): t = np.clip(-(P[:, 1] + 4.30) / .15, 0, 1) * (P[:, 1] > -5.62); zt = 4.735 - .02 * (P[:, 1] + 4.2) * 0; tr = t * bung_(-N[:, 2], .35, .75) * (np.abs(P[:, 0]) < .19) * (P[:, 2] > 4.60) * (P[:, 2] < 4.80); Q = (P - np.array(pv, F32)); a = R(-g_ham); y = Q[:, 1] * math.cos(a) - Q[:, 2] * math.sin(a); z = Q[:, 1] * math.sin(a) + Q[:, 2] * math.cos(a); nz = N[:, 1] * math.sin(a) + N[:, 2] * math.cos(a); du = (y < -.10) * (z > -.24) * (z < .10) * bung_(nz, .3, .7) * (np.abs(P[:, 0]) < .17); return np.maximum(tr, du)
    to_da(c, lung=lambda P, N: np.clip(.50 + .42 * N[:, 2] + .16 * (P[:, 2] - 3.4), 0, 1), mieng=mieng, vay_to=lambda P, N: np.clip(bung_(N[:, 2], .2, .8) * bung_(P[:, 2], 2.6, 3.4) + bung_(-P[:, 1], 4.4, 4.7) * .5 + (P[:, 2] < .9) * .7, 0, 1), seo=lambda P, N: np.max([gan_doan(P, s, .05) for s in SEO], 0), nhan=lambda P, N: np.clip(.55 + .45 * bung_(-N[:, 2], -.3, .5), 0, 1))
    c.dung_xuong(); a = dict(u=1., sx=.10, sz=.055, p0=1.5, yaw=6., roll=3.5, got=34., got2=16., duoi=4.2, ham_mo=g_ham, tay=6., khuyu=.10, gat_co=3.4, hep=.34); w0 = 1.56 / 2.55; N = 120
    b1 = Buoc(N, lambda t: w0 * (1 - em((t - 2.1) / .9)), lambda t: 4.3, .62, .46, dict(L=0., R=.5))
    A1 = c.dien('clip', N, lambda f: dang_2chan(c, b1, f, a, lambda t: dict(quay=34 * xung(t, 1.0, 1.7, 2.3, 3.0) - 6 * xung(t, 3.1, 3.5, 4.6, 5.), hit=xung(t, 2.65, 3.05, 3.1, 3.4), gam=xung(t, 3.15, 3.5, 4.45, 4.95), ham=30 * xung(t, 3.12, 3.42, 4.45, 4.9), rung=xung(t, 3.5, 3.7, 4.3, 4.6), chop=xung(t, .5, .56, .6, .7) + xung(t, 2.05, 2.11, 2.15, 2.25), cui=.25 * xung(t, 2.6, 3.0, 3.05, 3.3)))); do_truot(c, 'di_quay_gam')
    b2 = Buoc(72, lambda t: 1.12, lambda t: 5.7, .50, .62, dict(L=0., R=.5)); a2 = dict(a, p0=6., sz=-.075, sx=.06, yaw=8., roll=3., got=42., got2=34., khuyu=.16, gat_co=4.5, hep=.5, ngon=55); A2 = c.dien('chay', 72, lambda f: dang_2chan(c, b2, f, a2, lambda t: dict(ham=9 + 4 * math.sin(math.tau * 1.12 * t), chop=0))); do_truot(c, 'chay')
    b3 = Buoc(72, lambda t: .75 * xung(t, 0., .3, 1.0, 1.35) + 1e-4, lambda t: 3.4, .62, .40, dict(L=.08, R=.58)); A3 = c.dien('huc_quay_duoi', 72, lambda f: dang_2chan(c, b3, f, a, lambda t: dict(cui=1.1 * xung(t, .25, .75, .95, 1.25), gat=16 * xung(t, .4, .8, .9, 1.05) - 26 * xung(t, .95, 1.15, 1.3, 1.7), lac=14 * xung(t, .95, 1.15, 1.3, 1.6), duoi=24 * xung(t, 1.5, 1.95, 2.0, 2.4) - 20 * xung(t, 2.1, 2.5, 2.7, 3.0), quay=-14 * xung(t, 1.5, 2.0, 2.5, 3.0), ham=6))); do_truot(c, 'huc_quay_duoi')
    san_quay(S_, (.105, .092, .055), (.040, .052, .026), (.40, .44, .40), (.13, .19, .23), (33, 40, 5.4, (1, .82, .60)), .80, 95., 70, 1.); nguoi_moc(S_, (-4.6, -10.2, 0), 120)
    y = lambda f: -float(b1.quang[min(f, N - 1)]); y2 = lambda f: -float(b2.quang[min(f, 71)])
    def cam1(f): t = f / 119; k = em((t - .42) / .40); p = Vector((9.6, y(f) - 10.2, 1.9)).lerp(Vector((5.0, y(f) - 10.6, 2.3)), k); return p, Vector((0, y(f) - .3, 2.95)).lerp(Vector((0, y(f) - 3.4, 4.45)), k), 30 + 5 * k
    def cam2(f): return Vector((12.8, y2(f) - 4.2, 1.7)), Vector((0, y2(f) + .3, 2.8)), 32
    def cam3(f): return Vector((-12.8, -8.6, 3.0)), Vector((0, -2.5, 2.9)), 31
    def nang(t, f): S_.den[0].rotation_euler.z = R(-42 if t in ('goc-02.png', 'goc-04.png', 'huc-quay-duoi.mp4') or t.startswith('c2') else 40)
    A = lambda x: {c: x}; dg = y(62); k_ = y(94)
    return dict(anh=[('preview.png', A(A1), 34, (8.8, y(33) - 10.4, 1.75), (.2, y(33) - .1, 2.95), 33), ('goc-02.png', A(A1), 60, (-11.2, dg - 7.0, 2.4), (0, dg + .2, 3.0), 33), ('goc-03.png', A(A2), 20, (12.8, y2(19) + 5.0, 3.4), (0, y2(19) + .6, 2.8), 33), ('goc-04.png', A(A3), 47, (-12.6, 5.2, 4.2), (0, -.9, 2.7), 33), ('can-canh.png', A(A1), 97, (3.3, k_ - 8.3, 4.3), (.05, k_ - 4.75, 5.05), 44)],
                clip=[('dong-tac.mp4', A(A1), N, cam1), ('chay.mp4', A(A2), 48, cam2), ('huc-quay-duoi.mp4', A(A3), 72, cam3)], note=['Da dùng gồ bề mặt thủ tục, chưa nướng ra ảnh; chưa mô phỏng cơ rung khi chạm đất.'], them=nang)

def m001(S_):
    c = Con(S_, 'SV-001', k=.026, kc=.0085); K = c.K; g_ham = 22.; pv = (0, -.905, 1.655); mo = lambda p: xoay_ham(p, pv, g_ham); q = K.them; c.scale = .3
    c.xuong('hip', (0, .02, 1.02), (0, -.15, 1.045)); c.xuong('spine', (0, -.15, 1.045), (0, -.34, 1.075), 'hip'); c.xuong('chest', (0, -.34, 1.075), (0, -.54, 1.13), 'spine'); NP = [(0, -.54, 1.13), (0, -.66, 1.27), (0, -.72, 1.43), (0, -.755, 1.58), (0, -.83, 1.70)]; c.chuoi('neck', NP, 'chest'); c.xuong('head', NP[-1], (0, -1.13, 1.66), 'neck_4'); c.xuong('jaw', pv, mo((0, -1.10, 1.625)), 'head')
    TP = [(0, .20, 1.03), (0, .50, 1.05), (0, .82, 1.07), (0, 1.14, 1.09), (0, 1.46, 1.115), (0, 1.78, 1.15), (0, 2.08, 1.19)]; c.chuoi('tail', TP, 'hip'); CH = [(.115, .01, .98), (.165, -.27, .70), (.145, .125, .345), (.150, -.075, .052), (.150, -.225, .030)]; TY = [(.115, -.53, 1.00), (.165, -.42, .83), (.150, -.62, .74), (.135, -.76, .70)]
    for i, e in (('L', 1), ('R', -1)): f = lambda p: (p[0] * e, p[1], p[2]); c.chuoi([f'sau{i}_{n}' for n in ('thigh', 'shin', 'foot', 'toe')], [f(p) for p in CH], 'hip'); c.chuoi([f'truoc{i}_{n}' for n in ('thigh', 'shin', 'foot')], [f(p) for p in TY], 'chest')
    q('hip', (0, .14, 1.01), (0, -.15, 1.045), .150, .165, .78); q('spine', (0, -.15, 1.045), (0, -.34, 1.07), .165, .168, .80); q('spine', (0, -.10, .955), (0, -.38, .955), .120, .130, .88); q('chest', (0, -.34, 1.07), (0, -.54, 1.09), .168, .125, .80); q('chest', (0, -.42, .96), (0, -.58, 1.02), .095, .065, .9)
    for i, (r0, r1) in enumerate(((.115, .080), (.080, .062), (.062, .052), (.052, .058))): q(f'neck_{i + 1}', NP[i], NP[i + 1], r0, r1, .86)
    for i, r in enumerate((.125, .088, .062, .045, .033, .024)): q(f'tail_{i + 1}', TP[i], TP[i + 1], r, (.088, .062, .045, .033, .024, .012)[i], .86)
    q('sau?_thigh', (.105, .01, .98), (.162, -.25, .74), .135, .070, .60, doi=True); q('sau?_thigh', (.125, -.14, .92), (.168, -.28, .72), .062, .044, .8, doi=True); q('sau?_shin', (.165, -.265, .705), (.146, .110, .365), .056, .024, doi=True); q('sau?_shin', (.160, -.17, .66), (.152, .0, .50), .050, .026, .85, doi=True); q('sau?_foot', (.145, .122, .345), (.150, -.065, .075), .025, .029, .9, doi=True); q('sau?_foot', (.145, .140, .350), (.146, .105, .29), .019, .015, doi=True)
    for a, b, d, r0, r1 in (((.150, -.07, .042), (.150, -.16, .030), (.150, -.245, .023), .027, .018), ((.160, -.065, .040), (.198, -.14, .028), (.232, -.205, .022), .024, .016), ((.140, -.065, .044), (.120, -.12, .055), (.105, -.155, .075), .023, .016)): q('sau?_toe', a, b, r0, r1 * 1.15, doi=True, cung=True); q('sau?_toe', b, d, r1 * 1.1, r1, doi=True, cung=True)
    q('truoc?_thigh', TY[0], TY[1], .038, .025, doi=True); q('truoc?_shin', TY[1], TY[2], .025, .016, doi=True); q('truoc?_foot', TY[2], TY[3], .016, .013, doi=True, cung=True)
    for dx, dz in ((.018, -.004), (-.016, -.006), (0., .014)): q('truoc?_foot', TY[3], (TY[3][0] + dx, TY[3][1] - .062, TY[3][2] - .024 + dz), .0105, .0075, doi=True, cung=True)
    H = dict(xg='head', cung=True); q('head', (0, -.835, 1.700), (0, -.93, 1.710), .062, .056, .96); q(a=(0, -.93, 1.700), b=(0, -1.105, 1.668), ra=.047, rb=.027, w=.80, **H); q(a=(.028, -.93, 1.668), b=(.014, -1.11, 1.652), ra=.021, rb=.015, doi=True, **H); q(a=(.040, -.905, 1.742), b=(.030, -.985, 1.730), ra=.016, rb=.009, doi=True, **H); q(a=(0, -.98, 1.735), b=(0, -1.06, 1.712), ra=.010, rb=.016, w=.6, **H); q('head', (.040, -.875, 1.675), (.038, -.90, 1.655), .026, .022, doi=True)
    J = dict(xg='jaw', cung=True); q(a=mo((.034, -.90, 1.632)), b=mo((.014, -1.085, 1.630)), ra=.019, rb=.0125, doi=True, **J); q(a=mo((0, -.90, 1.622)), b=mo((0, -1.08, 1.625)), ra=.012, rb=.012, w=1.8, **J)
    K.tru((.046, -.945, 1.713), (.064, -.950, 1.716), .0175, doi=True); K.tru((.016, -1.105, 1.684), (.026, -1.112, 1.684), .0060, doi=True)
    M = vl_da(S_, 'da', (.215, .215, .21), (.33, .32, .30), (.40, .37, .32), (.060, .058, .058), vay=.0125, to=.040, u=.95, soc=1., cao_bun=.12, bun=(.20, .19, .17), nham=.6); rg = S_.don('nga_rang', (.66, .58, .44), .3); mg = S_.don('sung_vuot', (.030, .026, .024), .3); lt = S_.don('luoi', (.28, .10, .10), .3); vm = vl_mat(S_, 'mat', (.80, .52, .06))
    for i, e in (('L', 1), ('R', -1)): mat(c, i, (.0395 * e, -.945, 1.7125), (.88 * e, -.46, .05), .0150, 'head', vm, M, mo=(28, -30))
    UT = [(.006, -1.115, 1.642), (.019, -1.085, 1.640), (.028, -1.02, 1.638), (.038, -.95, 1.640)]; LT = [mo(p) for p in ((.006, -1.095, 1.660), (.016, -1.07, 1.660), (.026, -1.00, 1.660), (.036, -.94, 1.660))]; dn = Matrix.Rotation(R(g_ham), 3, 'X') @ Vector((0, 0, 1)); rang(c, 'rang_tren', UT, 13, lambda u: .0185 * (1 - .35 * u), (0, 0, -1), 'head', rg, cong=(0, .4, 0), seed=3, r=.19); rang(c, 'rang_duoi', LT, 12, lambda u: .0155 * (1 - .35 * u), tuple(dn), 'jaw', rg, cong=(0, .4, 0), seed=5, r=.19); luoi_thit(c, 'luoi', [mo((0, -.92, 1.648)), mo((0, -1.0, 1.650)), mo((0, -1.065, 1.652))], .015, .005, 'jaw', lt)
    L = Luoi(); xg = []
    for e, i in ((1, 'L'), (-1, 'R')):
        for a, b, r, l, x, cg in [((.150, -.240, .026), (0, -1, -.12), .0125, .055, 'sau?_toe', -.42), ((.229, -.200, .025), (.45, -.88, -.12), .0115, .048, 'sau?_toe', -.42), ((.104, -.152, .078), (-.15, -.75, .55), .0150, .095, 'sau?_toe', -1.15)] + [((TY[3][0] + dx, TY[3][1] - .060, TY[3][2] - .024 + dz), (dx * 4, -.85, -.35), .0085, .050, 'truoc?_foot', -.55) for dx, dz in ((.018, -.004), (-.016, -.006), (0., .014))]:
            n0 = len(L.v); d = Vector((b[0] * e, b[1], b[2])); nhon(L, Vector((a[0] * e, a[1], a[2])) - d.normalized() * l * .2, d, r, l, (0, 0, cg), 0, .7, 8, 10); xg += [x.replace('?', i)] * (len(L.v) - n0)
    c.gan('vuot', L, xg, mg)
    def nep(P, N): x, y, z = P.T; go = np.exp(-((y - .12) ** 2 + (z - .35) ** 2) / .006); return .0022 * np.sin(z * 210) * go + .0016 * np.sin(z * 260) * (z < .30) * (z > .06) * bung_(-N[:, 1], -.2, .5)
    o = c.da(h=.0078, tam=78000, nep=nep, kw=.012); o.data.materials.append(M); c.dat = {i: (f'sau{i}_foot', c.B[f'sau{i}_toe'][0]) for i in 'LR'}; c.truot = {}
    def mieng(P, N): t = (P[:, 1] < -.925) * 1.; tr = t * bung_(-N[:, 2], .35, .75) * (np.abs(P[:, 0]) < .030) * (P[:, 2] > 1.625) * (P[:, 2] < 1.665); Q = P - np.array(pv, F32); a = R(-g_ham); y = Q[:, 1] * math.cos(a) - Q[:, 2] * math.sin(a); z = Q[:, 1] * math.sin(a) + Q[:, 2] * math.cos(a); nz = N[:, 1] * math.sin(a) + N[:, 2] * math.cos(a); return np.maximum(tr, (y < -.02) * (z > -.045) * (z < .02) * bung_(nz, .3, .7) * (np.abs(P[:, 0]) < .028))
    to_da(c, mieng=mieng, vay_to=lambda P, N: np.clip((P[:, 2] < .33) * .9 + bung_(-P[:, 1], .98, 1.02) * .4, 0, 1), nhan=lambda P, N: np.full(len(P), .5))
    c.dung_xuong()
    # lông mao: sợi hạt mọc theo mặt da, chải về sau; mào gáy, lông tay và quạt đuôi dài hơn
    P = c.P; x, y, z = P.T; tay = gan_doan(np.abs(P * np.array((1, 0, 0), F32)) + P * np.array((0, 1, 1), F32), [TY[0], TY[1], TY[2]], .06); dau = bung_(-y, .955, .915); chan_ = np.where(np.abs(x) > .06, bung_(z, .36, .60), 1.); day = np.clip(dau * chan_ * np.clip(1 - tay * 0, 0, 1), 0, 1); dai = np.clip(.42 + .50 * bung_(y, -.80, -.45) * (1 - bung_(y, .9, 1.6)) - .22 * bung_(-N_(c), .3, .9), .12, 1.) * np.where(np.abs(x) > .10, .75, 1)
    long_(S_, c, 'long_mao', day, dai, .060, 5200, 11, (0, .80, -.38), (.86, .87, .88), (.34, .345, .36), .00055)
    gay = bung_(-y, .62, .70) * bung_(z, 1.45, 1.55) * bung_(N_(c), -.1, .5) * bung_(-y, .95, .90) + tay * bung_(N_(c, 1), -.4, .3) + bung_(y, 1.25, 1.75) * bung_(np.abs(c.N[:, 0]), .1, .5); long_(S_, c, 'long_vu', np.clip(gay, 0, 1), np.clip(.45 + .55 * bung_(y, 1.2, 1.8) + .15 * tay, 0, 1), .185, 620, 7, (0, .95, .06), (.46, .465, .48), (.050, .052, .062), .0013)
    a = dict(u=.30, sx=.06, sz=.05, p0=2., yaw=6., roll=3., got=38., got2=22., duoi=3.4, ham_mo=g_ham, tay=6., khuyu=.10, gat_co=4.2, hep=.30, tho=.55); N = 120; w0 = 2.56 / 2.35
    b1 = Buoc(N, lambda t: w0 * (1 - em((t - 2.0) / .7)), lambda t: 1.30, .60, .115 / .3, dict(L=0., R=.5)); A1 = c.dien('clip', N, lambda f: dang_2chan(c, b1, f, a, lambda t: dict(quay=52 * xung(t, 1.7, 1.95, 2.6, 2.85) - 30 * xung(t, 2.75, 3.0, 3.2, 3.45), lac=-16 * xung(t, 1.9, 2.1, 2.5, 2.7), hit=.9 * xung(t, 3.2, 3.45, 3.5, 3.7), gam=.9 * xung(t, 3.5, 3.72, 4.45, 4.8), ham=27 * xung(t, 3.5, 3.68, 4.45, 4.75), rung=1.3 * xung(t, 3.7, 3.85, 4.3, 4.5), chop=xung(t, .8, .84, .87, .95) + xung(t, 2.62, 2.66, 2.7, 2.78)))); do_truot(c, 'di_quay_gam')
    a2 = dict(a, p0=9., sz=-.10, sx=.03, yaw=9., roll=3., got=44., got2=36., khuyu=.085, gat_co=5., hep=.5, ngon=62, tay=9.); b2 = Buoc(48, lambda t: 2.5, lambda t: 2.75, .40, .13 / .3, dict(L=0., R=.5)); A2 = c.dien('chay', 48, lambda f: dang_2chan(c, b2, f, a2, lambda t: dict(ham=7 + 3 * math.sin(math.tau * 2.5 * t)))); do_truot(c, 'chay')
    # bầy: bản sao dùng chung lưới, mỗi con một rig và lệch pha
    bay = []
    for i, (dx, dy, lech, tl) in enumerate(((1.35, 1.7, 7, .95), (-1.5, 2.6, 13, 1.03), (.35, 4.3, 3, .98))):
        r = c.rig.copy(); r.name = f'SV-001_bay_{i + 1}_rig'; S_.lk(r); r.location = (dx, dy, 0); r.scale = (tl,) * 3; O = []
        for o in [c.o] + c.phu: k = o.copy(); k.name = o.name.replace('SV-001_', f'SV-001_bay_{i + 1}_'); S_.lk(k); k.parent = r; k.modifiers['xuong'].object = r; O.append(k); [setattr(p.settings, 'child_percent', p.settings.child_percent) for p in ()]
        r.animation_data_clear(); r.animation_data_create(); bay.append((r, O, lech, dy))
    def xep(t, f):
        chay = t in ('goc-03.png', 'chay.mp4') or t.startswith('c1'); S_.den[0].rotation_euler.z = R(-42 if t in ('goc-02.png', 'goc-04.png') else 40)
        for r, O, le, dy in bay: r.animation_data.action = None; [setattr(o, 'hide_render', not (chay or t in ('goc-04.png',))) for o in O]
        if chay or t == 'goc-04.png':
            A = A2 if chay else A1; T = 48 / 2.5
            for r, O, le, dy in bay:
                r.animation_data.action = A; kk = f + le; S_.sc.frame_set(kk if kk <= 48 else kk) if False else None
            lech_bay(bay, A, f, b2 if chay else b1)
    san_quay(S_, (.26, .25, .24), (.42, .43, .44), (.50, .54, .58), (.20, .27, .36), (30, 40, 4.2, (1, .84, .66)), .75, 40., 60, .42, moc=None); nguoi_moc(S_, (-2.7, -3.6, 0), 130)
    y = lambda f: -float(b1.quang[min(f, N - 1)]); y2 = lambda f: -float(b2.quang[min(f, 47)])
    def cam1(f): t = f / 119; k = em((t - .40) / .32); return Vector((3.6, y(f) - 3.1, 1.05)).lerp(Vector((1.75, y(f) - 3.0, 1.45)), k), Vector((0, y(f) + .05, .98)).lerp(Vector((0, y(f) - .72, 1.42)), k), 33
    def cam2(f): return Vector((5.6, y2(f) - 1.6, .85)), Vector((0, y2(f) + 1.25, .85)), 33
    A = lambda x: {c: x}; y0 = y(33); yk = y(96)
    return dict(anh=[('preview.png', A(A1), 34, (3.35, y0 - 3.0, .95), (0, y0 + .22, .98), 36), ('goc-02.png', A(A1), 57, (-3.9, y(56) - 1.9, 1.2), (0, y(56) + .32, 1.0), 35), ('goc-03.png', A(A2), 21, (4.6, y2(20) - 4.6, 1.0), (.1, y2(20) + 1.4, .85), 34), ('goc-04.png', A(A1), 47, (-5.4, y(46) + 5.6, 1.9), (0, y(46) + 1.2, .85), 36), ('can-canh.png', A(A1), 97, (1.05, yk - 2.05, 1.62), (.0, yk - .84, 1.66), 58)], clip=[('dong-tac.mp4', A(A1), N, cam1), ('chay.mp4', A(A2), 48, cam2)], note=['Lông là hệ sợi hạt của Blender, không tính vào số tam giác; cảnh bầy đông nên giảm số sợi con.', 'Da dùng gồ bề mặt thủ tục, chưa nướng ra ảnh.'], them=xep)
def N_(c, i=2): return c.N[:, i]
def lech_bay(bay, A, f, bu):
    """Mỗi con trong bầy lấy cùng action nhưng lệch khung, bù quãng đường để giữ đội hình."""
    for r, O, le, dy in bay:
        n = int(A.frame_range[1]); k = (f - 1 + le) % n; r.animation_data.action = A; y0 = float(bu.quang[min(f - 1, n - 1)]); y1 = float(bu.quang[k]); [fc.mute for fc in ()]
        a = r.animation_data; tr = a.nla_tracks.get('lech') or a.nla_tracks.new(); tr.name = 'lech'; st = tr.strips[0] if tr.strips else tr.strips.new('s', 1, A); a.action = None; st.action = A; st.action_frame_start, st.action_frame_end = 1, n; st.frame_start = f - k; st.frame_end = f - k + n - 1; st.extrapolation = 'HOLD'; r.location.y = dy + (y1 - y0)
def long_(S_, c, ten, day, dai, L_, so, con, huong, mau, toi, r):
    """Lông: hệ hạt mọc từ da, nhóm đỉnh điều khiển mật độ và độ dài, màu loang theo sợi."""
    o = c.o
    for n, w in ((ten + '_day', day), (ten + '_dai', dai)):
        g = o.vertex_groups.new(name=n); q = np.round(w, 2)
        for v in np.unique(q):
            if v > 0: g.add(np.nonzero(q == v)[0].tolist(), float(v), 'REPLACE')
    m = bpy.data.materials.new(f'{S_.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; h = N.new('ShaderNodeHairInfo'); rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].color = (*toi, 1); e[1].color = (*mau, 1); e[0].position = .05; e[1].position = .75; mt = N.new('ShaderNodeMath'); mt.operation = 'ADD'; ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .55; K.new(h.outputs['Random'], ml.inputs[0]); K.new(ml.outputs[0], mt.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = .55; K.new(h.outputs['Intercept'], mu.inputs[0]); K.new(mu.outputs[0], mt.inputs[1]); K.new(mt.outputs[0], rp.inputs[0]); K.new(rp.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .25
    o.data.materials.append(m); md = o.modifiers.new(ten, 'PARTICLE_SYSTEM'); ps = md.particle_system; ps.name = ten; ps.seed = 3; p = ps.settings; p.name = f'{S_.ma}_{ten}'; p.type = 'HAIR'; p.count = so; p.hair_step = 4; p.hair_length = L_; p.material = len(o.data.materials); p.use_advanced_hair = True; p.normal_factor = .012; h_ = Vector(huong); p.object_align_factor = tuple(h_ * .03); p.factor_random = .006; p.child_type = 'INTERPOLATED'; p.rendered_child_count = con; p.child_percent = max(1, con // 4); p.child_length = 1.; p.clump_factor = .35; p.roughness_1 = .006; p.roughness_1_size = .4; p.roughness_endpoint = .004; p.root_radius = r / .01 * .01 * 2; p.tip_radius = r * .3; p.radius_scale = 1.; p.display_step = 2; p.render_step = 3; ps.vertex_group_density = ten + '_day'; ps.vertex_group_length = ten + '_dai'
