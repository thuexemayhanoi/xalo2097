"""Quái thú lớn đi bốn chân hoặc trườn: SV-005 thú băng, SV-006 quái thú cát."""
from nen_sv import *
from do_sv import *
from do_sv import _tt, _vor, _meo, _keo
from loai_2chan import xoay_ham, bung_
import bmesh
def khoi_da(rd, r, det=.0, n=13, gon=.10):
    """Tảng đá/băng cạnh sắc: bao lồi của điểm ngẫu nhiên, vát cạnh nhẹ. Trả (đỉnh, mặt)."""
    bm = bmesh.new()
    for _ in range(n): v = Vector((rd.gauss(0, 1), rd.gauss(0, 1), rd.gauss(0, 1))).normalized() * rd.uniform(.82, 1.05); bm.verts.new((v.x * r[0], v.y * r[1], v.z * r[2]))
    h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in h['geom_interior'] if isinstance(g, bmesh.types.BMVert)], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=R(16), verts=bm.verts, edges=bm.edges)
    if gon: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r) * gon, segments=1, affect='EDGES', profile=.6, clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.verts.index_update(); vs = [v.co.copy() for v in bm.verts]; fs = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); return vs, fs
def vl_bang(D, ten, day=(.30, .50, .60), sang=(.70, .84, .90), u=1., tuyet=.8):
    """Băng đục: lõi xanh, vân nứt trắng, tuyết đọng mặt trên."""
    n = Nut(D, ten); p = _tt(n, 'nghi', True); n.pos = p; g = n.N.new('ShaderNodeNewGeometry'); sp = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], sp.inputs[0]); nz = sp.outputs[2]; lo = n.nhieu(p, 1.1 / u, 4, .6); vu = n.nhieu(p, 6 / u, 4, .65); mi = n.nhieu(p, 45 / u, 3, .6); nut = n.buoc(_vor(n, _meo(n, p, 1.6 / u, .5 * u), 1.1 / u), .0, .05, 1, 0)
    col = n.tron(n.buoc(n.add(lo, n.mul(n.sub(vu, .5), .5)), .32, .68), day, sang); col = n.tron(n.mul(nut, .8), col, (.90, .95, .97)); ty = n.mul(n.buoc(n.add(nz, n.mul(n.sub(vu, .5), .9)), .42, .72), tuyet); col = n.tron(ty, col, (.80, .85, .88)); n.p.inputs['Subsurface Weight'].default_value = .35; n.p.inputs['Subsurface Radius'].default_value = (.25 * u, .55 * u, .75 * u); n.p.inputs['Subsurface Scale'].default_value = .30
    return n.xong(D, col, n.add(n.mul(ty, .55), n.add(.20, n.mul(vu, .22))), noi=n.add(n.mul(vu, .7), n.mul(mi, .3)), cao=.05 * u)
def gan_da(c, ds, vl, seed=5, lun=.35, ten='tang_da', gon=.10):
    """Găm tảng đá lên da: ds = [(x, y, hướng dò, cỡ (rx, ry, rz), xương)]."""
    rd = random.Random(seed); L = Luoi(); xg = []
    for P, d, r, x, nghieng in ds:
        h = c.K.cham(P, d, 40)
        if not h: continue
        up = -Vector(d).normalized(); M_ = xoay_theo(Vector((0, 0, 1)), Vector((1, 0, 0)), (up + Vector(nghieng)).normalized(), Vector((1, .01, .01))) @ Matrix.Rotation(rd.uniform(0, 6.3), 3, 'Z'); vs, fs = khoi_da(rd, r, gon=gon); n0 = len(L.v); L.raw([h + M_ @ v + up * r[2] * (1 - lun * 2) * .5 for v in vs], fs, 0); xg += [x] * (len(L.v) - n0)
    o = c.gan(ten, L, xg, vl, goc=24); cung_tt(o, hoc=.9, lung=.8); return o
def manh_vang(S_, C, vl, goc, so, r, toc, t0, seed=3, ten='manh', g=9.8, N=60):
    """Mảnh băng, cát văng theo đường đạn đạo; khoá vị trí từng khung, nằm yên khi chạm đất."""
    rd = random.Random(seed); mau = []; ra = []
    for j in range(5): vs, fs = khoi_da(rd, (1, .8, .6), gon=0); me = bpy.data.meshes.new(f'{S_.ma}_{ten}_mau_{j}'); me.from_pydata(vs, [], fs); me.materials.append(vl); mau.append(me); tt(me, 'nghi', np.array(vs, F32))
    for i in range(so):
        o = bpy.data.objects.new(f'{S_.ma}_{ten}_{i:03d}', mau[i % 5]); C.objects.link(o); p0, v = goc(rd), toc(rd); s = r * rd.random() ** 2.2 + r * .12; o.scale = (s,) * 3; q = Vector((rd.uniform(-5, 5), rd.uniform(-5, 5), rd.uniform(-3, 3))); tb = t0(rd); roi = None; a = bpy.data.actions.new(o.name); o.animation_data_create().action = a; Q = np.zeros((N, 6), F32)
        for f in range(N):
            t = f / FPS - tb
            if t < 0: Q[f] = (p0[0], p0[1], -s * 3, 0, 0, 0); continue
            if roi is None:
                p = Vector((p0[0] + v[0] * t, p0[1] + v[1] * t, p0[2] + v[2] * t - .5 * g * t * t)); Q[f] = (*p, *(q * t))
                if p.z < s * .3 and v[2] - g * t < 0: roi = f; Q[f, 2] = s * .3
            else: Q[f] = Q[roi]
        for k in range(6): fc = a.fcurves.new('location' if k < 3 else 'rotation_euler', index=k % 3); fc.keyframe_points.add(N); co = np.empty(N * 2, F32); co[0::2] = np.arange(1, N + 1); co[1::2] = Q[:, k]; fc.keyframe_points.foreach_set('co', co); fc.update()
        ra.append(o)
    return ra
def m005(S_):
    c = Con(S_, 'SV-005', k=.30, kc=.075); K = c.K; q = K.them; c.scale = 2.6; g_ham = 13.; pv = (0, -6.25, 1.72); mo = lambda p: xoay_ham(p, pv, g_ham)
    c.xuong('hip', (0, 3.6, 2.3), (0, 1.2, 2.55)); c.xuong('spine', (0, 1.2, 2.55), (0, -1.2, 2.6), 'hip'); c.xuong('chest', (0, -1.2, 2.6), (0, -3.4, 2.45), 'spine'); NP = [(0, -3.4, 2.45), (0, -4.6, 2.36), (0, -5.7, 2.25)]; c.chuoi('neck', NP, 'chest'); c.xuong('head', NP[-1], (0, -9.0, 1.55), 'neck_2'); c.xuong('jaw', pv, mo((0, -8.8, 1.25)), 'head'); TP = [(0, 3.6, 2.3), (0, 5.6, 2.02), (0, 7.7, 1.64), (0, 9.8, 1.28), (0, 11.9, .96), (0, 14.0, .74), (0, 16.2, .62)]; c.chuoi('tail', TP, 'hip')
    CT = [(1.25, -2.9, 2.05), (2.45, -2.35, 1.95), (2.65, -3.25, .60), (2.80, -3.75, 0.)]; CS = [(1.10, 3.3, 2.0), (2.10, 2.35, 1.90), (2.25, 3.40, .62), (2.35, 3.0, 0.)]; f_ = lambda p, e: Vector((p[0] * e, p[1], p[2])); PH = dict(sauL=0., truocL=.75, sauR=.5, truocR=.25); c.chan = {}
    for b, P, mg in (('truoc', CT, 'chest'), ('sau', CS, 'hip')):
        for i, e in (('L', 1), ('R', -1)): c.chuoi([f'{b}{i}_{n}' for n in ('thigh', 'shin', 'foot')], [f_(p, e) for p in P], mg); c.chan[f'{b}{i}'] = (*[f_(p, e) for p in P], mg, PH[f'{b}{i}'])
    q('hip', (0, 3.7, 2.15), (0, 1.2, 2.35), 1.12, 1.45, 1.1); q('spine', (0, 1.2, 2.35), (0, -1.2, 2.40), 1.48, 1.58, 1.16); q('chest', (0, -1.2, 2.40), (0, -3.3, 2.25), 1.58, 1.30, 1.2); q('chest', (.75, -2.1, 3.1), (.75, -3.2, 2.95), .75, .60, doi=True); q('hip', (.6, 3.3, 2.75), (.55, 1.8, 3.0), .62, .60, doi=True); q('spine', (0, 1.6, 1.65), (0, -2.4, 1.60), 1.10, 1.08, 1.2)
    q('neck_1', NP[0], NP[1], 1.18, 1.06, 1.12); q('neck_2', NP[1], NP[2], 1.06, .96, 1.15)
    for j, (r0, r1) in enumerate(((1.05, .80), (.80, .60), (.60, .44), (.44, .31), (.31, .20), (.20, .06))): q(f'tail_{j + 1}', TP[j], TP[j + 1], r0, r1, 1.12, cung=j > 2)
    q('truoc?_thigh', CT[0], CT[1], .82, .56, .9, doi=True); q('truoc?_shin', CT[1], (2.62, -3.10, .80), .56, .42, 1.1, doi=True); q('truoc?_foot', (2.64, -3.2, .62), (2.78, -3.60, .30), .42, .40, 1.35, doi=True); q('sau?_thigh', CS[0], CS[1], .80, .50, .85, doi=True); q('sau?_shin', CS[1], (2.24, 3.28, .78), .47, .32, doi=True); q('sau?_foot', (2.24, 3.34, .62), (2.33, 3.02, .26), .31, .34, 1.25, doi=True)
    for dx, dy, r in ((-.42, -.36, .17), (-.14, -.62, .19), (.18, -.62, .19), (.46, -.34, .17)): q('truoc?_foot', (2.78 + dx * .5, -3.70, .22), (2.80 + dx, -3.75 + dy, .17), r * 1.15, r, doi=True, cung=True); q('sau?_foot', (2.33 + dx * .4, 2.95, .20), (2.35 + dx * .8, 2.95 + dy * .8, .14), r * .95, r * .8, doi=True, cung=True)
    H = dict(xg='head', cung=True); q('head', (0, -5.8, 2.22), (0, -6.9, 2.08), 1.0, .84, 1.2); q(a=(0, -6.9, 1.98), b=(0, -8.85, 1.62), ra=.66, rb=.34, w=1.5, **H); q(a=(0, -7.0, 2.50), b=(0, -9.05, 1.98), ra=.26, rb=.10, w=.75, **H); q(a=(.62, -6.55, 2.58), b=(.52, -7.55, 2.34), ra=.24, rb=.12, doi=True, **H); q(a=(.80, -6.2, 2.05), b=(1.35, -5.5, 2.15), ra=.34, rb=.07, doi=True, **H); q(a=(.85, -6.3, 1.72), b=(1.25, -5.7, 1.45), ra=.28, rb=.06, doi=True, **H)
    J_ = dict(xg='jaw', cung=True); q(a=mo((.62, -6.4, 1.56)), b=mo((.34, -8.55, 1.28)), ra=.32, rb=.19, doi=True, **J_); q(a=mo((0, -6.5, 1.42)), b=mo((0, -8.5, 1.22)), ra=.34, rb=.22, w=1.9, **J_); q(a=mo((0, -8.3, 1.16)), b=mo((0, -8.75, .98)), ra=.20, rb=.10, w=1.5, **J_)
    m1 = K.cham((2.4, -7.05, 2.22), (-1, 0, 0)); r1 = .115; K.tru(tuple(m1 + Vector((r1 * .5, 0, 0))), tuple(m1 + Vector((r1 * 1.2, -.04, 0))), r1 * 1.2, doi=True); K.tru((.20, -8.75, 1.92), (.32, -8.85, 1.95), .075, doi=True)
    M = vl_da(S_, 'da', (.070, .095, .118), (.185, .230, .262), (.44, .48, .48), (.038, .052, .066), vay=.115, to=.36, u=5., cao_bun=.55, bun=(.40, .46, .50), nham=.62, nhan=.95, nut=.36); vb = vl_bang(S_, 'bang_lung', u=1.); rg = S_.don('nga_rang', (.60, .60, .54), .30); vu = S_.don('sung_vuot', (.075, .088, .098), .34); vm = vl_mat(S_, 'mat', (.45, .72, .80), sang=.35); lt = S_.don('luoi', (.20, .10, .13), .35)
    for i, e in (('L', 1), ('R', -1)): mat(c, i, ((m1.x - r1 * .3) * e, m1.y, m1.z), (.90 * e, -.42, .08), r1, 'head', vm, M, mo=(24, -28))
    UT = [(.05, -8.92, 1.40), (.30, -8.62, 1.42), (.62, -7.80, 1.50), (.80, -6.90, 1.62)]; LT = [mo(p) for p in ((.05, -8.62, 1.42), (.26, -8.40, 1.44), (.50, -7.70, 1.50), (.66, -6.85, 1.58))]; dn = Matrix.Rotation(R(g_ham), 3, 'X') @ Vector((0, 0, 1)); rang(c, 'rang_tren', UT, 13, lambda t: .40 * (1 - .5 * t) * (.7 + .5 * math.sin(t * 9) ** 2), (0, 0, -1), 'head', rg, cong=(0, .3, 0), seed=3, r=.19); rang(c, 'rang_duoi', LT, 12, lambda t: .34 * (1 - .5 * t), tuple(dn), 'jaw', rg, cong=(0, .3, 0), seed=5, r=.19); luoi_thit(c, 'luoi', [mo((0, -6.6, 1.66)), mo((0, -7.4, 1.58)), mo((0, -8.1, 1.50))], .30, .09, 'jaw', lt)
    L = Luoi(); xg = []
    for e, i in ((1, 'L'), (-1, 'R')):
        for dx, dy, l in ((-.42, -.36, .60), (-.14, -.62, .75), (.18, -.62, .75), (.46, -.34, .60)): n0 = len(L.v); nhon(L, Vector(((2.80 + dx) * e, -3.65 + dy, .19)), (dx * e * .5, -1, -.02), .145, l, (0, 0, -.28), 0, 1.25, 8, 10); xg += [f'truoc{i}_foot'] * (len(L.v) - n0); n0 = len(L.v); nhon(L, Vector(((2.35 + dx * .8) * e, 3.0 + dy * .8, .15)), (dx * e * .5, -1, -.05), .10, .34, (0, 0, -.4), 0, 1, 7, 8); xg += [f'sau{i}_foot'] * (len(L.v) - n0)
    c.gan('vuot', L, xg, vu); rd = random.Random(11); ds = []
    xuong_y = lambda y: 'neck_2' if y < -4.6 else 'neck_1' if y < -3.4 else 'chest' if y < -1.2 else 'spine' if y < 1.2 else 'hip' if y < 3.6 else f'tail_{min(6, 1 + int((y - 3.6) / 2.1))}'
    for k in range(120): y = -5.3 + 17.8 * (k / 119) ** 1.05 + rd.uniform(-.25, .25); w = 1.28 if y < 3 else max(.10, 1.2 * (1 - (y - 3) / 11.5)); x = rd.uniform(-1, 1) * w; g = (1 - (x / max(w, .1)) ** 2 * .72) * (.55 + .60 * math.exp(-((y + 1.2) / 5.2) ** 2)) * (1 if y < 5 else max(.22, 1 - (y - 5) / 10)); ds.append(((x, y, 9.), (-x * .10, 0, -1), (.50 * g * rd.uniform(.7, 1.3), .62 * g * rd.uniform(.7, 1.3), .85 * g * rd.uniform(.6, 1.5)), xuong_y(y), (x * .45, .30, 0)))
    for k in range(16): y = -6.1 - 1.9 * k / 15; x = rd.uniform(-.55, .55) * (1 - k / 26); ds.append(((x, y, 9.), (0, 0, -1), (.20, .26, .26 * rd.uniform(.6, 1.3)), 'head', (x * .6, .4, 0)))
    gan_da(c, ds, vb, seed=9)
    def nep(P, N): x, y, z = P.T; cy = bung_(-y, 3.1, 3.9) * bung_(y, -6.0, -5.4); a = .035 * np.sin(y * 9 + 2.4 * np.sin(z * 2.2 + x * 1.5)) * cy * bung_(N[:, 2], .6, -.3); a += .030 * np.sin(y * 5.5 + 2.2 * np.sin(x * 1.7)) * bung_(-N[:, 2], .0, .8) * bung_(-y, -3., -1.) * bung_(y, -3.2, -2.6); return a + .022 * np.sin(z * 13 + y * 3) * (np.abs(x) > 1.7) * (z < 2.3) * (z > .5)
    o = c.da(h=.072, tam=84000, nep=nep, kw=.13, san=0.); o.data.materials.append(M); pv_ = np.array(pv, F32)
    def mieng(P, N): tr = (P[:, 1] < -6.6) * bung_(-N[:, 2], .35, .75) * (np.abs(P[:, 0]) < .74) * (P[:, 2] > 1.25) * (P[:, 2] < 1.80); Q = P - pv_; a = R(-g_ham); y = Q[:, 1] * math.cos(a) - Q[:, 2] * math.sin(a); z = Q[:, 1] * math.sin(a) + Q[:, 2] * math.cos(a); nz = N[:, 1] * math.sin(a) + N[:, 2] * math.cos(a); return np.maximum(tr, (y < -.25) * (z > -.62) * (z < .10) * bung_(nz, .3, .7) * (np.abs(P[:, 0]) < .66))
    to_da(c, lung=lambda P, N: np.clip(.50 + .45 * N[:, 2] + .08 * (P[:, 2] - 2.2), 0, 1), mieng=mieng, vay_to=lambda P, N: np.clip(bung_(N[:, 2], .0, .7) + (P[:, 2] < .7) * .8, 0, 1), nhan=lambda P, N: np.full(len(P), .85)); c.mui = 1.; c.dat = {k: (f'{k}_foot', v[3]) for k, v in c.chan.items()}; c.truot = {}; c.dung_xuong()
    a = dict(u=2., b=.74, sx=.04, sz=.02, yaw=5., roll=3., got=3., got2=16., duoi=4.5, ham_mo=g_ham, gat_co=1.8, hep=.05, khuyu=.07, gam_dau=8, hz=5., tho=.25, ngua=2.); N = 108; em_ = em; sm = math.sin; tau = math.tau; w0 = 1.27 / 2.45
    b1 = Buoc(N, lambda t: w0 * (1 - em((t - 2.0) / .9)), lambda t: 3.0, .74, .30, PH); A1 = c.dien('clip', N, lambda f: dang_4chan(c, b1, f, a, lambda t: dict(quay=30 * xung(t, .6, 1.2, 1.8, 2.4) - 10 * xung(t, 2.5, 2.8, 3.0, 3.2), gam=.55 * xung(t, 2.75, 3.2, 3.95, 4.4), ham=27 * xung(t, 2.85, 3.15, 3.9, 4.2), rung=1.2 * xung(t, 3.0, 3.2, 3.8, 4.1), gat=-6 * xung(t, 2.8, 3.2, 3.9, 4.3), duoi=16 * xung(t, 2.6, 3.1, 3.4, 4.4), chop=xung(t, .8, .86, .92, 1.04)))); do_truot(c, 'di_quay_gam')
    a2 = dict(a, yaw=8., sz=.05, khuyu=.12, got=5., got2=24., duoi=7.); b2 = Buoc(48, lambda t: 1.15, lambda t: 4.4, .52, .42, dict(sauL=0., truocL=.55, sauR=.5, truocR=.05)); A2 = c.dien('chay', 48, lambda f: dang_4chan(c, b2, f, a2, lambda t: dict(ham=6))); do_truot(c, 'chay'); X0 = {k: v[:4] for k, v in c.chan.items()}
    def boi(vt, p, y0, t, bien=1., gap=1.):   # bơi: uốn cả thân, chân ép sát
        D = {}; w = tau * .55 * t; D['hip'] = E(p, y0 + 7 * bien * sm(w)); D['spine'] = E(p, y0 + 6 * bien * sm(w + .7)); D['chest'] = E(p, y0 + 6 * bien * sm(w + 1.3)); D['neck_1'] = E(p, y0 + 7 * bien * sm(w + 1.8)); D['neck_2'] = E(p, y0 + 8 * bien * sm(w + 2.2)); D['head'] = E(p, y0 + 8 * bien * sm(w + 2.5)); D['jaw'] = D['head'] @ E(2 - g_ham); cha = 'hip'
        for j in range(6): b = f'tail_{j + 1}'; D[b] = E(p * (1 - .15 * j), y0 + (10 + 5 * j) * bien * sm(w - .55 * (j + 1)))
        for k, (h, g, co, T0) in X0.items():
            e = 1 if k[-1] == 'L' else -1; s_ = 14 * sm(w + (1.6 if k[0] == 't' else 0) + (0 if e > 0 else math.pi)) * bien; G_ = D['chest'] if k[0] == 't' else D['hip']; D[f'{k}_thigh'] = G_ @ E(20 * gap + s_, -34 * e * gap, 0); D[f'{k}_shin'] = G_ @ E(66 * gap + s_, -20 * e * gap, 0); D[f'{k}_foot'] = G_ @ E(88 * gap + s_)
        return Vector(vt), D
    A3 = c.dien('boi_duoi_bang', 48, lambda f: boi((0, 15 - 7.5 * f / FPS, 2.3 - 5.6), 0, 0, f / FPS))
    def troi(f):   # trồi lên phá băng, chống hai tay, gầm
        t = f / FPS; k = em((t - .15) / .75); ks = em((t - .85) / .35); p = -52 * xung(t, .1, .6, .7, 1.5) - 24 * em((t - .8) / .6) + .6 * sm(tau * .4 * t); vt = Vector((0, 6.4 - 2.2 * k, -6.6 + 6.9 * em((t - .1) / .85) - 1.15 * em((t - .85) / .4))); _, D = boi(vt, p, 0, t, .35, 1.)
        gm = xung(t, 1.15, 1.4, 1.85, 2.2); D['neck_1'] = D['chest'] @ E(12 * ks - 10 * gm); D['neck_2'] = D['neck_1'] @ E(10 * ks - 8 * gm, 5 * sm(tau * 5 * t) * gm * .3); D['head'] = D['neck_2'] @ E(6 * ks - 4 * gm, 1.2 * sm(tau * 6 * t) * gm); D['jaw'] = D['head'] @ E(30 * gm + 8 * xung(t, .2, .5, .7, 1.0) - g_ham + 1)
        for j in range(6): D[f'tail_{j + 1}'] = D['hip'] @ E(-9 * (j + 1), 6 * sm(tau * .5 * t - j * .5))
        for i, e in (('L', 1), ('R', -1)):
            k_ = f'truoc{i}'; h, g, co, T0 = X0[k_]; H = vt; pre = 'hip'
            for b in ('spine', 'chest'): H = H + D[pre] @ (c.B[b][0] - c.B[pre][0]); pre = b
            d1, d2, d3, _ = giai_chan(E(0, 6 * e), H + D['chest'] @ (h - c.B['chest'][0]), Vector((T0.x * 1.03, T0.y + .75, 0)), X0[k_], 0.)
            for b, m in (('thigh', d1), ('shin', d2), ('foot', d3)): A0 = D[f'{k_}_{b}'].to_quaternion(); D[f'{k_}_{b}'] = A0.slerp(m.to_quaternion(), ks).to_matrix() if ks < 1 else m
            c.truot.setdefault(k_, []).append((f, t > 1.22, 0))
        return vt, D
    A4 = c.dien('troi_len', 60, troi); do_truot(c, 'troi_len_chong_tay', False)
    # bối cảnh thử: tuyết, mặt băng trong, gồ tuyết chạy
    san_quay(S_, (.60, .65, .69), (.40, .47, .53), (.63, .70, .76), (.22, .36, .52), (24, 38, 3.9, (1, .84, .66)), .85, 150., 50, 1.5); ng = nguoi_moc(S_, (6.2, -9.5, 0), 70); C = S_.san; dat = C.objects['SV-005_dat']
    n = Nut(S_, 'mat_bang'); p = n.N.new('ShaderNodeNewGeometry').outputs['Position']; n.pos = p; e1 = n.buoc(_vor(n, _meo(n, p, .16, 2.2), .085), .0, .008, 1, 0); e2 = n.buoc(_vor(n, _meo(n, p, .5, .6), .34), .0, .010, 1, 0); lo = n.nhieu(p, .07, 4, .6); vu = n.nhieu(p, 1.1, 4, .65); ty = n.buoc(n.add(lo, n.mul(n.sub(vu, .5), .30)), .56, .66); col = n.tron(n.add(n.mul(e1, .9), n.mul(e2, .45)), (.045, .115, .150), (.78, .87, .92)); col = n.tron(ty, col, (.74, .80, .84)); mb = n.xong(S_, col, n.add(.42, n.mul(ty, .5)), noi=n.add(vu, n.mul(e1, .6)), cao=.02); n.p.inputs['Specular IOR Level'].default_value = .10; N_, K_ = n.N, n.K; ou = next(x for x in N_ if x.type == 'OUTPUT_MATERIAL'); tr = N_.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.50, .74, .82, 1); mx = N_.new('ShaderNodeMixShader'); K_.new(n.mul(n.sub(1., n.add(n.mul(e1, .8), n.mul(e2, .4))), n.mul(n.sub(1., ty), .80)), mx.inputs[0]); K_.new(ou.inputs['Surface'].links[0].from_socket, mx.inputs[1]); K_.new(tr.outputs[0], mx.inputs[2]); K_.new(mx.outputs[0], ou.inputs['Surface'])
    def mp(ten, z, vl, r=400.): me = bpy.data.meshes.new(f'SV-005_{ten}'); me.from_pydata([(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)], [], [(0, 1, 2, 3)]); me.materials.append(vl); o = bpy.data.objects.new(me.name, me); C.objects.link(o); return o
    nuoc = S_.don('nuoc_sau', (.030, .125, .165), .9); nuoc.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.030, .135, .175, 1); nuoc.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .9; bt = [mp('mat_bang_trong', 0, mb), mp('nuoc_sau', -13, nuoc)]
    ho = []; vb2 = vl_bang(S_, 'bang_vo', (.22, .42, .52), (.66, .82, .88), 1., .6); L = Luoi(); rd = random.Random(21)
    for k in range(44):   # tảng băng vỡ quanh miệng hố
        an = k / 44 * math.tau + rd.uniform(-.08, .08); rr = rd.uniform(3.4, 5.6); vs, fs = khoi_da(rd, (rd.uniform(.7, 1.7), rd.uniform(.6, 1.3), .34), gon=.12); mt = E(0, math.degrees(an)) @ E(0, 0, -rd.uniform(8, 48) * (1.3 - (rr - 3.4) / 2.2)); L.raw([mt @ v + Vector((math.cos(an) * rr, 1.6 + math.sin(an) * rr * 1.25, .30 * (5.8 - rr) / 2.2 + .1)) for v in vs], fs, 0)
    me = bpy.data.meshes.new('SV-005_mieng_ho'); me.from_pydata([tuple(v) for v in L.v], [], L.f); me.materials.append(vb2); tt(me, 'nghi', np.array([tuple(v) for v in L.v], F32)); hb = bpy.data.objects.new(me.name, me); C.objects.link(hb); L = Luoi(); L.cyl((0, 1.6, .012), 3.9, .02, 48, None, 0) if False else None; me = bpy.data.meshes.new('SV-005_nuoc_ho'); me.from_pydata([(3.9 * math.cos(a * math.tau / 48), 1.6 + 4.9 * math.sin(a * math.tau / 48), .015) for a in range(48)], [], [list(range(48))]); me.materials.append(S_.don('nuoc_ho', (.010, .035, .048), .06)); hn = bpy.data.objects.new(me.name, me); C.objects.link(hn)
    mv = manh_vang(S_, C, vb2, lambda r: (r.uniform(-3, 3), 1.6 + r.uniform(-4, 3), .2), 90, .55, lambda r: (r.gauss(0, 3.2), r.gauss(-1.5, 3.2), r.uniform(4, 12)), lambda r: .22 + r.random() * .25); ho = [hb, hn] + mv
    # gồ tuyết: vệt sống núi trượt theo mặt đất, hoạ tiết bám thế giới nên trông như tuyết trồi rồi xẹp
    n = Nut(S_, 'tuyet_go'); p = n.N.new('ShaderNodeNewGeometry').outputs['Position']; n.pos = p; g = n.N.new('ShaderNodeAttribute'); g.attribute_name = 'nut_go'; nt = g.outputs['Fac']; vu = n.nhieu(p, .85, 5, .65); mi = n.nhieu(p, 9, 3, .7); er = n.mul(n.buoc(_vor(n, _meo(n, p, .7, .7), .62), .0, .07, 1, 0), nt); col = n.tron(n.buoc(n.nhieu(p, .067, 5, .6), .40, .62), (.40, .47, .53), (.60, .65, .69)); col = n.tron(n.mul(nt, .8), col, (.64, .70, .74)); col = n.tron(n.mul(er, .75), col, (.12, .20, .26)); mg_ = n.xong(S_, col, .9, noi=n.add(n.add(vu, n.mul(mi, .22)), n.mul(er, -1.6)), cao=.16)
    nx, ny = 70, 190; vs, w = [], []
    for a in range(ny + 1):
        y = -11 + 30 * a / ny; d = np.clip((y + 10.6) / 3.2, 0, 1) ** .7 * np.clip((18.6 - y) / 17, 0, 1) ** 1.2
        for b in range(nx + 1): x = -5.4 + 10.8 * b / nx; rg_ = 2.0 + 1.5 * d; h = 2.5 * d * math.exp(-(x / rg_) ** 2 * 1.6) * (1 + .22 * math.sin(y * 1.7 + 1.3 * math.sin(x * 1.9)) + .16 * math.sin(x * 3.1 + y * 2.3)); bi = min(1, min(b, nx - b) / 10, min(a, ny - a) / 8); vs.append((x, y, h * bi - .03 + .02 * bi)); w.append(min(1, h / 1.1) * bi)
    me = bpy.data.meshes.new('SV-005_go_tuyet'); me.from_pydata(vs, [], [[a * (nx + 1) + b, a * (nx + 1) + b + 1, (a + 1) * (nx + 1) + b + 1, (a + 1) * (nx + 1) + b] for a in range(ny) for b in range(nx)]); me.materials.append(mg_); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); tt(me, 'nut_go', np.array(w, F32)); go = bpy.data.objects.new(me.name, me); S_.col.objects.link(go); go['ghi_chu'] = 'Gồ tuyết chạy: dời vật theo -Y, hoạ tiết bám thế giới.'; vg = 13.; ts = S_.don('tuyet_van', (.72, .78, .82), .95); my = manh_vang(S_, C, ts, lambda r: (r.gauss(0, 1.6), 0, .8), 110, .30, lambda r: (r.gauss(0, 2.2), -r.uniform(6, 15), r.uniform(2, 7)), lambda r: r.random() * 1.75, seed=8, ten='tuyet_van', N=48)
    for o in my:
        fc = o.animation_data.action.fcurves.find('location', index=1); tb = next((k.co[0] for k in fc.keyframe_points if o.animation_data.action.fcurves.find('location', index=2).evaluate(k.co[0]) > -.05), 1)
        for k in fc.keyframe_points: k.co[1] += 24 - 9.8 - vg * (tb - 1) / FPS
    y = lambda f: -float(b1.quang[min(f, N - 1)]); y0 = y(11); yk = y(84)
    def cam1(f): t = f / 107; k = em((t - .45) / .35); return Vector((14.0, y(f) - 15.5, 2.6)).lerp(Vector((9.5, y(f) - 16.5, 2.4)), k), Vector((0, y(f) - .2, 2.3)).lerp(Vector((0, y(f) - 4.4, 2.6)), k), 29
    def cam2(f): k = f / 59; return Vector((12.5 - 2 * k, -15.5, 2.8)), Vector((0, -1.6 - 1.2 * k, 2.6 + .8 * k)), 29
    def cam3(f): return Vector((15., -17., 13.5)), Vector((.5, -1.5 - f * .02, -1.)), 26
    def cam4(f): return Vector((9.5, -21., 2.3)), Vector((0, 6 - f * .22, .8)), 30
    def cheo(t, f):
        ch = 'bang' if t in ('goc-03.png', 'duoi-bang.mp4') or t[:3] == 'c2-' else 'ho' if t in ('goc-02.png', 'troi-len.mp4') or t[:3] == 'c1-' else 'go' if t in ('goc-04.png', 'go-tuyet.mp4') or t[:3] == 'c3-' else 'di'
        for o in bt: o.hide_render = ch != 'bang'
        for o in ho: o.hide_render = ch != 'ho'
        for o in [go] + my: o.hide_render = ch != 'go'
        for o in C.objects:
            if '_soi_' in o.name: o.hide_render = ch != 'di'
        dat.hide_render = ch == 'bang'; [setattr(o, 'hide_render', ch == 'go') for o in [c.o] + c.phu]; go.location.y = 24 - vg * (f - 1) / FPS; ng.location = (3.4, -4.2, 0) if ch == 'bang' else (6.6, -7.5, 0) if ch == 'ho' else (4.8, -10., 0) if ch == 'go' else (6.2, -11., 0)
    A = {c: A1}
    return dict(anh=[('preview.png', A, 12, (13.4, y0 - 15.2, 2.5), (.2, y0 - .6, 2.1), 29), ('goc-02.png', {c: A4}, 40, (11.5, -15.5, 2.8), (0, -2.4, 3.3), 30), ('goc-03.png', {c: A3}, 32, (14., -17., 14.), (.5, -1.5, -1.), 26), ('goc-04.png', A, 45, (9.5, -21., 2.6), (0, -3.4, .9), 30), ('can-canh.png', A, 84, (7.4, yk - 15.4, 2.7), (.1, yk - 7.0, 3.5), 40)], clip=[('dong-tac.mp4', A, N, cam1), ('troi-len.mp4', {c: A4}, 56, cam2), ('duoi-bang.mp4', {c: A3}, 48, cam3), ('go-tuyet.mp4', A, 48, cam4)], note=['Da và băng dùng gồ bề mặt thủ tục, chưa nướng ra ảnh.', 'Gồ tuyết là vật riêng SV-005_go_tuyet, đi kèm mảnh tuyết văng khoá sẵn 48 khung.'], them=cheo)
def vl_tang(D, ten, day, sang, cat, u=1., tyc=.85, van=(.05, .035, .025)):
    """Đá tầng: lớp trầm tích, nứt, cát đọng mặt trên."""
    n = Nut(D, ten); p = _tt(n, 'nghi', True); n.pos = p; g = n.N.new('ShaderNodeNewGeometry'); sp = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], sp.inputs[0]); nz = sp.outputs[2]; lo = n.nhieu(p, .7 / u, 4, .6); vu = n.nhieu(p, 4 / u, 5, .65); mi = n.nhieu(p, 26 / u, 3, .7); lp = n.nhieu(_keo(n, _meo(n, p, .5 / u, .5 * u), (.35, .5, 5.)), 1.1 / u, 3, .55); nut = n.buoc(_vor(n, _meo(n, p, 1.2 / u, .6 * u), .8 / u), .0, .035, 1, 0)
    col = n.tron(n.buoc(n.add(lp, n.mul(n.sub(vu, .5), .4)), .34, .66), day, sang); col = n.tron(n.mul(n.buoc(lo, .55, .70), .5), col, van); col = n.tron(n.mul(nut, .85), col, tuple(a * .5 for a in van)); ty = n.mul(n.buoc(n.add(nz, n.mul(n.sub(vu, .5), 1.0)), .55, .88), tyc); col = n.tron(ty, col, cat)
    return n.xong(D, col, n.add(.78, n.mul(n.sub(vu, .5), .2)), noi=n.add(n.add(n.mul(vu, .9), n.mul(lp, .5)), n.add(n.mul(mi, .25), n.mul(nut, -.8))), cao=.14 * u)
def m006(S_):
    c = Con(S_, 'SV-006', k=.42, kc=.12); K = c.K; q = K.them; c.scale = 4.; gm_ = 15.; YS = [6. - 1.9 * j for j in range(9)]; Z = lambda y: 2.75 if y < 4 else 2.75 - .085 * (y - 4); BK = lambda y: 2.75 * (1 - .10 * max(0, (-y - 2) / 7)) if y < 5 else 2.75 * max(.10, 1 - ((y - 5) / 21.) ** 1.25)
    c.xuong('hip', (0, 7.9, Z(7.9)), (0, 6., Z(6.))); c.chuoi('than', [(0, y, Z(y)) for y in YS], 'hip'); YT = [7.9 + 2.6 * j for j in range(8)]; c.chuoi('tail', [(0, y, max(.45, Z(y))) for y in YT], 'hip'); pv = lambda e: Vector((1.55 * e, -9.0, 2.75))
    def mo(p, e=1): v = pv(e); return tuple(v + Matrix.Rotation(R(gm_ * e), 3, 'Z') @ (Vector((p[0] * e, p[1], p[2])) - v))   # mô hình ở thế hàm hé
    for i, e in (('L', 1), ('R', -1)): c.xuong(f'ham_{i}', pv(e), mo((.7, -13.9, 2.6), e), 'than_8'); c.chuoi([f'tay{i}_{n}' for n in ('thigh', 'shin', 'foot')], [(2.0 * e, -4.2, 2.0), (3.9 * e, -3.6, 2.5), (4.5 * e, -5.0, .95), (4.9 * e, -6.1, 0.)], 'than_6')
    for j in range(8): q(f'than_{j + 1}', (0, YS[j], Z(YS[j])), (0, YS[j + 1], Z(YS[j + 1])), BK(YS[j]) * .92, BK(YS[j + 1]) * .92, 1.16)
    q('hip', (0, 7.9, Z(7.9)), (0, 6, Z(6)), BK(7.9) * .92, BK(6) * .92, 1.16)
    for j in range(7): q(f'tail_{j + 1}', (0, YT[j], max(.45, Z(YT[j]))), (0, YT[j + 1], max(.45, Z(YT[j + 1]))), BK(YT[j]) * .92, BK(YT[j + 1]) * .92, 1.14)
    for i, e in (('L', 1), ('R', -1)):
        H = dict(xg=f'ham_{i}', cung=True); q(a=mo((1.05, -9.3, 2.85), e), b=mo((.95, -11.4, 2.80), e), ra=1.95, rb=1.55, w=.62, **H); q(a=mo((.95, -11.4, 2.80), e), b=mo((.50, -13.6, 2.60), e), ra=1.55, rb=.62, w=.60, **H); q(a=mo((.85, -10.8, 4.35), e), b=mo((.42, -13.9, 3.30), e), ra=.42, rb=.16, **H); q(a=mo((.42, -13.9, 3.30), e), b=mo((.20, -14.5, 2.7), e), ra=.17, rb=.05, **H); q(a=mo((.90, -10.6, 1.35), e), b=mo((.45, -13.6, 1.95), e), ra=.38, rb=.15, **H); q(a=mo((1.75, -10.0, 3.9), e), b=mo((2.75, -9.3, 5.0), e), ra=.42, rb=.06, **H)
        f = lambda p: (p[0] * e, p[1], p[2]); q(f'tay{i}_thigh', f((1.9, -4.2, 2.0)), f((3.8, -3.65, 2.45)), 1.05, .72); q(f'tay{i}_shin', f((3.9, -3.7, 2.4)), f((4.45, -4.9, 1.15)), .72, .56, 1.1); q(f'tay{i}_foot', f((4.5, -5.0, .95)), f((4.85, -5.9, .50)), .60, .52, 1.5)
    for y, rr in ((-9.2, 1.0), (-11, .75)): K.tru((0, y, 2.75), (0, y - 1.6, 2.75), rr * 1.5, rr * 1.2, .34)
    K.tru((0, -6.8, 2.75), (0, -9.6, 2.75), .55, 1.35, .75)
    M = vl_da(S_, 'da', (.175, .095, .050), (.33, .19, .100), (.50, .34, .20), (.075, .042, .026), vay=.17, to=.55, u=7., cao_bun=.9, bun=(.36, .22, .12), nham=.78, nhan=1.3, nut=.5, mieng=(.150, .066, .046)); vt_ = vl_tang(S_, 'giap_da', (.135, .082, .055), (.36, .235, .145), (.52, .33, .175), 1.5); rg = S_.don('nga_rang', (.50, .40, .27), .42); vu = S_.don('sung_vuot', (.065, .045, .034), .5); mt = S_.don('mat', (.95, .45, .06), .12); mt.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .42, .05, 1); mt.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.4
    L = Luoi(); xg = []; rd = random.Random(6)
    for i, e in (('L', 1), ('R', -1)):   # răng dọc theo mép xẻ
        ma = Matrix.Rotation(R(gm_ * e), 3, 'Z')
        for k in range(17):
            t = k / 16; an = math.pi * (.10 + .80 * t); y = -9.6 - 4.1 * math.sin(an) ** .55 * (.55 + .45 * math.sin(an)); z = 2.70 + 1.75 * math.cos(an) * (1 - .25 * (t < .5) * 0); p0 = Vector(mo((.05, y * .97 - .1, z), e)); h = K.cham(p0, ma @ Vector((e, .10, 0)), 4)
            if h: l = rd.uniform(.62, 1.1) * (.8 + .5 * math.sin(an)); d = (ma @ Vector((-e, -.35, 0))).normalized(); n0 = len(L.v); nhon(L, h - d * l * .28, d, l * .16, l * 1.28, tuple(ma @ Vector((0, .8, 0))), 0, .8, 8, 9); xg += [f'ham_{i}'] * (len(L.v) - n0)
    c.gan('rang', L, xg, rg, goc=50); L = Luoi(); xg = []
    for i, e in (('L', 1), ('R', -1)):
        for dx, dy, l in ((-.55, .10, 1.2), (-.18, -.10, 1.7), (.25, -.08, 1.7), (.65, .15, 1.2)): n0 = len(L.v); nhon(L, Vector(((4.85 + dx) * e, -5.75 + dy, .42)), (dx * e * .4, -1, -.12), .27, l, (0, 0, -.35), 0, 1.4, 8, 10); xg += [f'tay{i}_foot'] * (len(L.v) - n0)
    c.gan('vuot', L, xg, vu); L = Luoi(); xg = []
    for i, e in (('L', 1), ('R', -1)):
        for y, z, r in ((-9.7, 3.75, .115), (-10.25, 3.45, .095), (-10.7, 3.15, .080)): P = Vector(mo((4.2, y, z), e)); h = K.cham(P, Matrix.Rotation(R(gm_ * e), 3, 'Z') @ Vector((-e, 0, 0)), 8); n0 = len(L.v); h and L.ell(tuple(h), (r * 2,) * 3, None, 0, 18, 12); xg += [f'ham_{i}'] * (len(L.v) - n0)
    c.gan('mat', L, xg, mt, goc=0); ds = []; xy = lambda y: f'than_{min(8, max(1, 1 + int((6 - y) / 1.9)))}' if y < 6 else 'hip' if y < 7.9 else f'tail_{min(7, 1 + int((y - 7.9) / 2.6))}'
    for k in range(27):
        y = -8.3 + 1.18 * k; b = BK(y); so = 9 if b > 1.8 else 7 if b > 1. else 5
        for j in range(so): an = R(-104 + 208 * (j + .5 * (k % 2) * .9 + .05) / (so - .1)); dr = Vector((math.sin(an) * 1.1, 0, math.cos(an))).normalized(); r = b / 2.7 * rd.uniform(.85, 1.15); ds.append((Vector((0, y + rd.uniform(-.15, .15), max(.45, Z(y)))) + dr * 12, tuple(-dr), (1.02 * r, .98 * r, .40 * r * (1 + .35 * math.cos(an))), xy(y), (0, .42, 0)))
    for i, e in (('L', 1), ('R', -1)):
        for k in range(15): a_, b_ = divmod(k, 5); an = R(24 + 33 * b_ + 12 * (a_ % 2)); P = Vector((.9 + 6 * math.sin(an), -9.5 - 1.15 * a_, 2.8 + 6 * math.cos(an))); d = Vector((-math.sin(an), 0, -math.cos(an))); ma = Matrix.Rotation(R(gm_ * e), 3, 'Z'); ds.append((Vector(mo(P, e)), tuple(ma @ Vector((d.x * e, 0, d.z))), (.66 - .08 * a_, .80 - .09 * a_, .27), f'ham_{i}', (0, .35, 0)))
        ds += [((4.0 * e, -3.6, 9.), (0, 0, -1), (.62, .7, .30), f'tay{i}_shin', (e * .5, 0, 0)), ((3.0 * e, -3.9, 9.), (0, 0, -1), (.8, .8, .34), f'tay{i}_thigh', (e * .2, .2, 0)), ((4.75 * e, -5.4, 9.), (0, 0, -1), (.55, .6, .22), f'tay{i}_foot', (e * .2, -.2, 0))]
    gan_da(c, ds, vt_, seed=12, lun=.42, ten='giap_da', gon=.07)
    def nep(P, N): x, y, z = P.T; return .07 * np.sin(y * 5.3 + .8 * np.sin(np.arctan2(x, z - 2.7) * 3)) * bung_(y, -8.6, -7.8) * np.clip(BK_(y) / 2.7, .2, 1) + .03 * np.sin(np.arctan2(x, z - 2.7) * 22) * bung_(-N[:, 2], .0, .6) * bung_(y, -8.6, -7.8)
    BK_ = np.vectorize(BK); o = c.da(h=.105, tam=76000, nep=nep, kw=.22, san=0.); o.data.materials.append(M)
    def mieng(P, N):
        r = np.zeros(len(P))
        for e in (1, -1): v = np.array(pv(e)); a = R(-gm_ * e); Q = P - v; x = (Q[:, 0] * math.cos(a) - Q[:, 1] * math.sin(a) + v[0]) * e; nx = (N[:, 0] * math.cos(a) - N[:, 1] * math.sin(a)) * e; r = np.maximum(r, (P[:, 0] * e > -.02) * (P[:, 1] < -8.9) * (x < 1.0) * bung_(-nx, .25, .65))
        return np.maximum(r, (P[:, 1] < -6.6) * (P[:, 1] > -10.2) * (np.abs(P[:, 0]) < 1.25) * (np.abs(P[:, 2] - 2.75) < 1.6) * bung_(-N[:, 1], -.2, .4) * (np.hypot(P[:, 0], P[:, 2] - 2.75) < 1.7))
    to_da(c, lung=lambda P, N: np.clip(.5 + .45 * N[:, 2], 0, 1), mieng=mieng, vay_to=lambda P, N: np.full(len(P), .8), nhan=lambda P, N: np.full(len(P), .8)); X0 = {f'tay{i}': tuple(Vector((p[0] * e, p[1], p[2])) for p in ((2.0, -4.2, 2.0), (3.9, -3.6, 2.5), (4.5, -5.0, .95), (4.9, -6.1, 0.))) for i, e in (('L', 1), ('R', -1))}; c.dat = {k: (f'{k}_foot', v[3]) for k, v in X0.items()}; c.truot = {}; c.dung_xuong(); sm = math.sin; tau = math.tau; N = 108; tc = 3.05
    def ham(D, cha, mo_, t, rung=0.):
        for i, e in (('L', 1), ('R', -1)): D[f'ham_{i}'] = D[cha] @ E(0, e * (mo_ - gm_ + rung * sm(tau * 9 * t + e)), e * mo_ * .10)
    def the_(vt, D):
        H = {}
        for b, (h, _, p) in c.B.items(): D.setdefault(b, D[p].copy() if p else Matrix.Identity(3)); H[b] = H[p] + D[p] @ (h - c.B[p][0]) if p else Vector(vt)
        return H
    def tho_(t):   # trồi lên, gầm, quay, đổ xuống
        len_ = em((t - .20) / 1.05); do_ = em((t - 2.35) / (tc - 2.35)) ** 1.5; lac = 26 * xung(t, 1.1, 1.6, 2.0, 2.6) - 12 * xung(t, 3.3, 3.7, 4.0, 4.6); vt = Vector((0, 9. - 1.2 * do_, -17.5 + 17. * len_ - 1.0 * sm(tau * .5 * t) * .25 * len_ + 1.3 * do_)); D = {}; g = 82 - 50 * do_ - 2 * len_; D['hip'] = E(-g, 0)
        for j in range(8): s = (j + 1) / 8; th = (1 - do_) * (80 - 88 * s ** 1.7 * len_ + 7 * sm(tau * .8 * t - s * 2)) + do_ * (30 * (1 - s) ** 1.5 - 5 * xung(t, tc - .02, tc + .12, tc + .16, tc + .8) * s + 5 * s * xung(t, 3.4, 3.8, 4.3, 4.8)); D[f'than_{j + 1}'] = E(-th, lac * s ** 1.3, 4 * sm(tau * .6 * t - s * 2) * (1 - do_))
        for j in range(7): D[f'tail_{j + 1}'] = E(-g - (0 if do_ < 1e-3 else 5 * j * do_), 8 * sm(tau * .5 * t - j * .5))
        ham(D, 'than_8', 2 + 40 * xung(t, .95, 1.35, 2.1, 2.5) + 30 * xung(t, tc + .25, tc + .55, tc + .95, tc + 1.3) + 1.5 * sm(tau * .7 * t), t, 2.2 * xung(t, 1.2, 1.4, 2.0, 2.4)); return vt, D
    vc, Dc = tho_(tc); Hc = the_(vc, Dc); ta = {k: Vector((Hc[f'{k}_thigh'].x * 1.95, Hc[f'{k}_thigh'].y - 1.5, 0.)) for k in X0}
    def d1(f):
        t = f / FPS; vt, D = tho_(t); H = the_(vt, dict(D)); kv = em((t - tc + .45) / .43)
        for k, (h, g_, co, T0) in X0.items():
            e = 1 if k[-1] == 'L' else -1; W = D['than_6']; D[f'{k}_thigh'] = W @ E(14 * sm(tau * .7 * t + e), 18 * e, -16 * e); D[f'{k}_shin'] = W @ E(-20 + 12 * sm(tau * .7 * t + e - .6), 26 * e, 0); D[f'{k}_foot'] = W @ E(-34 + 14 * sm(tau * .7 * t + e - 1.1), 12 * e); m = giai_chan(E(0, 4 * e), H[f'{k}_thigh'], ta[k], X0[k], 0.)
            for b, x in zip(('thigh', 'shin', 'foot'), m): D[f'{k}_{b}'] = D[f'{k}_{b}'].to_quaternion().slerp(x.to_quaternion(), kv).to_matrix() if kv < 1 else x
            c.truot.setdefault(k, []).append((f, t >= tc, 0))
        return vt, D
    A1 = c.dien('clip', N, d1); do_truot(c, 'do_xuong_chong_tay', False); vt2 = 11.
    def d2(f):   # trườn nửa chìm trong cát
        t = f / FPS; w = tau * .75 * t; D = {'hip': E(1.5 * sm(w), 6 * sm(w))}
        for j in range(8): D[f'than_{j + 1}'] = E(3.5 * sm(w + .55 * j) - 4 * (j > 5), 11 * sm(w + .55 * (j + 1)) * (1 - .05 * j))
        for j in range(7): D[f'tail_{j + 1}'] = E(3 * sm(w - .5 * j), 13 * sm(w - .55 * (j + 1)))
        ham(D, 'than_8', 1 + 20 * xung(t, 1., 1.4, 1.9, 2.3), t)
        for k in X0: e = 1 if k[-1] == 'L' else -1; s_ = sm(tau * 1.1 * t + (0 if e > 0 else math.pi)); W = D['than_6']; D[f'{k}_thigh'] = W @ E(8 * s_, 26 * e * s_, -10 * e); D[f'{k}_shin'] = W @ E(10 * s_, 34 * e * s_); D[f'{k}_foot'] = W @ E(14 * s_ - 10, 30 * e * s_)
        return Vector((0, 7.9 - vt2 * t, Z(7.9) - 1.75 + .25 * sm(w))), D
    A2 = c.dien('truon', 72, d2)
    san_quay(S_, (.50, .305, .155), (.36, .205, .100), (.66, .52, .38), (.24, .32, .42), (26, 40, 4.6, (1, .82, .58)), .80, 260., 60, 2.6); ng = nguoi_moc(S_, (9., -15., 0), 120); C = S_.san; n = Nut(S_, 'cat_go'); p = n.N.new('ShaderNodeNewGeometry').outputs['Position']; n.pos = p; vu_ = n.nhieu(p, .5, 5, .65); mi = n.nhieu(p, 5.4, 3, .7); a_ = n.nhieu(p, .10 / 2.6, 5, .6); gon = n.m_('SINE', n.mul(n.add(n.nhieu(p, .16, 3, .5), 0.), 95)); col = n.tron(n.buoc(n.add(a_, n.mul(n.sub(vu_, .5), .6)), .40, .62), (.36, .205, .100), (.50, .305, .155)); mc = n.xong(S_, col, .95, noi=n.add(n.add(vu_, n.mul(mi, .25)), n.mul(gon, .10)), cao=.30)
    def go(ten, hf, X, Y, nx, ny):
        vs = [(X[0] + (X[1] - X[0]) * b / nx, Y[0] + (Y[1] - Y[0]) * a / ny) for a in range(ny + 1) for b in range(nx + 1)]; me = bpy.data.meshes.new(f'SV-006_{ten}'); me.from_pydata([(x, y, hf(x, y) - .04) for x, y in vs], [], [[a * (nx + 1) + b, a * (nx + 1) + b + 1, (a + 1) * (nx + 1) + b + 1, (a + 1) * (nx + 1) + b] for a in range(ny) for b in range(nx)]); me.materials.append(mc); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); o = bpy.data.objects.new(me.name, me); C.objects.link(o); return o
    from mathutils import noise as NS
    def h1(x, y): r = math.hypot(x, (y - 8.6) / 1.25); return max(0., 2.5 * math.exp(-((r - 4.3) / 1.9) ** 2) * (1 + .55 * NS.noise(Vector((x * .55, y * .55, 3)))) + .5 * math.exp(-((r - 7.5) / 2.2) ** 2) - .08)
    def h2(x, y): d = min(1, max(0, (y + 16) / 5)) * min(1, max(0, (30 - y) / 26)); return max(0., 1.75 * d * math.exp(-((abs(x) - 3.6 * (.35 + .65 * d)) / 1.35) ** 2) * (1 + .6 * NS.noise(Vector((x * .5, y * .5, 7)))) - .06)
    g1 = go('mieng_cat', h1, (-13, 13), (-7, 24), 110, 130); g2 = go('luong_cat', h2, (-9, 9), (-17, 31), 80, 200); g1.scale.z = .001; g1.keyframe_insert('scale', frame=2); g1.scale.z = 1; g1.keyframe_insert('scale', frame=15); mv = manh_vang(S_, C, vt_, lambda r: (r.gauss(0, 2.2), 8.4 + r.gauss(0, 2.4), .5), 90, .75, lambda r: (r.gauss(0, 4.5), r.gauss(-1, 4.5), r.uniform(6, 18)), lambda r: .25 + r.random() * .55, seed=4, N=N); ct = S_.don('cat_van', (.50, .31, .16), .95); mv += manh_vang(S_, C, ct, lambda r: (r.gauss(0, 2.6), 8.4 + r.gauss(0, 2.8), .5), 170, .32, lambda r: (r.gauss(0, 5), r.gauss(0, 5), r.uniform(5, 16)), lambda r: .2 + r.random() * .9, seed=5, ten='cat_van', N=N); mv += manh_vang(S_, C, ct, lambda r: (r.choice((-1, 1)) * r.uniform(1.5, 5), r.uniform(-12, 2), .3), 120, .34, lambda r: (r.gauss(0, 6), r.gauss(-2, 4), r.uniform(2, 8)), lambda r: tc + r.random() * .12, seed=6, ten='cat_dap', N=N)
    def cam1(f): t = f / FPS; k = em((t - 2.3) / .9); return Vector((23., -27., 2.6)).lerp(Vector((17., -25., 2.8)), k), Vector((0, 1.5, 3 + 6.5 * em((t - .3) / 1.0))).lerp(Vector((0, -5.5, 3.2)), k), 24 + 3 * k
    def cam2(f): y_ = -vt2 * f / FPS; return Vector((17., y_ - 17., 5.2)), Vector((0, y_ - 1.5, 1.6)), 26
    def ben(t, f):
        tr = t in ('goc-03.png', 'truon.mp4') or t[:3] == 'c1-'; g1.hide_render = tr; [setattr(o, 'hide_render', tr) for o in mv]; g2.hide_render = not tr; g2.location.y = -vt2 * (f - 1) / FPS; ng.location = (8.5, -24., 0) if tr else (10.5, -13.5, 0)
    A = {c: A1}
    return dict(anh=[('preview.png', A, 47, (19., -25., 1.9), (.3, 1.2, 8.4), 23), ('goc-02.png', A, 34, (-25., -14., 3.2), (0, 3.5, 7.4), 25), ('goc-03.png', {c: A2}, 36, (15., -vt2 * 35 / 24 - 18., 5.4), (0, -vt2 * 35 / 24 - 2., 1.6), 26), ('goc-04.png', A, 92, (16.5, -25.5, 2.4), (0, -5.0, 3.0), 27), ('can-canh.png', A, 94, (5.2, -26.5, 3.6), (0, -9.8, 3.6), 44)], clip=[('dong-tac.mp4', A, N, cam1), ('truon.mp4', {c: A2}, 60, cam2)], note=['Da và đá dùng gồ bề mặt thủ tục, chưa nướng ra ảnh.', 'Cát chảy và bụi mù để phần kỹ xảo (nhóm KX) làm; ở đây chỉ có đá và cát văng.', 'Không có chân đi: di chuyển bằng trườn và hai tay xúc.'], them=ben)
