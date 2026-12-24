"""Sinh vật có cánh màng: SV-004 khủng long bay, SV-008 bầy quái vật có cánh.
Màng cánh treo trên lưới xương điều khiển (13 trạm dọc × 5 trạm ngang mỗi bên), mỗi khung đặt lại theo tay và ngón nên xếp, xoè, phồng gió đều liền mặt."""
from nen_sv import *
from do_sv import *
from do_sv import _tt, _vor, _meo, _keo
from loai_2chan import xoay_ham, bung_
from mathutils import Quaternion
TR = [.5 * j for j in range(13)]; TV = [0, .25, .5, .75, 1.]
def trunc(A, B, k): return A.to_quaternion().slerp(B.to_quaternion(), k).to_matrix() if 0 < k < 1 else (B if k >= 1 else A)
def vt_xuong(c, vt, D):
    """Vị trí gốc mọi xương (trừ lưới màng) sau khi xoay."""
    H = {}
    for b, (h, t, p) in c.B.items():
        if b[:3] == 'mg_' or b[:3] == 'dk_': continue
        if b not in D: D[b] = D[p].copy() if p else Matrix.Identity(3)
        H[b] = (H[p] + D[p] @ (h - c.B[p][0])) if p else Vector(vt)
    return H
def _duong(J, s): j = min(int(s), len(J) - 2); return J[j].lerp(J[j + 1], s - j)
def luoi_mang(J, Q0, phong, len_, vong=.30, rong=1.):
    """J: vai, khuỷu, cổ tay, 4 mút ngón. Trả vị trí lưới điều khiển [trạm dọc][trạm ngang]."""
    F = J[-1]; m = (Q0 + F) / 2; C = m + (_duong(J, 3.) - m) * vong; ra = []
    for s in TR:
        w = s / 6; w = w ** 1.15; L = _duong(J, s); T = Q0 * (1 - w) ** 2 + C * 2 * w * (1 - w) + F * w * w; ch = (T - L).length; ra.append([L + (T - L) * v + len_ * (phong * ch * math.sin(math.pi * v ** .8)) for v in TV])
    return ra
def vl_mang(D, ten, day, toi, xuyen, ga, ty=.48, soi=52, dom=.6):
    """Màng da mỏng: sợi căng dọc theo dây cung, gân máu nhánh, loang màu, ánh sáng xuyên qua."""
    n = Nut(D, ten); q = n.N.new('ShaderNodeAttribute'); q.attribute_name = 'mang_uv'; s_ = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(q.outputs['Vector'], s_.inputs[0]); u, v, w = s_.outputs; p = _tt(n, 'nghi', True); n.pos = p
    lo = n.nhieu(p, 1.2 * ga, 4, .6); vu = n.nhieu(p, 5. * ga, 4, .65); mi = n.nhieu(p, 40 * ga, 3, .6); so = n.m_('SINE', n.mul(n.add(u, n.mul(n.sub(lo, .5), .05)), soi * math.tau)); so = n.buoc(so, .55, 1.); g1 = _vor(n, _meo(n, p, 2.2 * ga, .35 / ga), 2.1 * ga); gan = n.buoc(g1, .0, .035, 1, 0); g2 = _vor(n, _meo(n, p, 5 * ga, .12 / ga), 6.5 * ga); gan2 = n.buoc(g2, .0, .05, 1, 0)
    col = n.tron(n.buoc(n.add(lo, n.mul(n.sub(vu, .5), .5)), .38, .66), day, toi); col = n.tron(n.mul(n.buoc(n.sub(n.nhieu(p, 2.4 * ga, 2, .4), n.mul(v, .12)), .52, .60), dom), col, tuple(a * .32 for a in toi)); vien = n.buoc(n.add(v, n.mul(n.sub(vu, .5), .25)), .82, 1.02); goc = n.buoc(n.add(v, n.mul(n.sub(vu, .5), .2)), .02, .30, 1, 0); col = n.tron(n.mul(n.add(vien, goc), .6), col, tuple(a * .4 for a in toi)); col = n.tron(n.mul(gan, .55), col, tuple(a * .30 for a in toi)); col = n.tron(n.mul(gan2, .25), col, tuple(a * .4 for a in toi))
    m = n.xong(D, col, .58, noi=n.add(n.add(n.mul(so, .5), n.mul(gan, .8)), n.mul(mi, .3)), cao=.004 / ga); N, K = n.N, n.K; o = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); tr = N.new('ShaderNodeBsdfTranslucent'); c2 = n.tron(n.mul(n.add(n.add(n.mul(gan, .75), n.mul(gan2, .40)), n.add(n.mul(so, .22), n.mul(goc, .5))), 1.), xuyen, tuple(a * .16 for a in xuyen)); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .55; K.new(c2, mx.inputs[6]); K.new(n.tron(n.buoc(lo, .35, .65), (1, 1, 1), (.45, .42, .40)), mx.inputs[7]); K.new(mx.outputs[2], tr.inputs[0]); mix = N.new('ShaderNodeMixShader'); mix.inputs[0].default_value = ty; sf = o.inputs['Surface'].links[0].from_socket; K.new(sf, mix.inputs[1]); K.new(tr.outputs[0], mix.inputs[2]); K.new(mix.outputs[0], o.inputs['Surface']); return m
def dung_mang(c, JL, Q0, QT, vl, nu=108, nv=30, rach=.045, seed=5, truoc=True):
    """Dựng màng hai bên + màng trước cánh tay. JL: 7 điểm tay trái lúc nghỉ; Q0: điểm bám hông; QT: điểm bám trước ngực."""
    rd = np.random.default_rng(seed); c.mang = {}; up = Vector((0, 0, 1)); ph = rd.uniform(0, 6.28, 9)
    for i, e in (('L', 1), ('R', -1)):
        J = [Vector((p[0] * e, p[1], p[2])) for p in JL]; q0 = Vector((Q0[0] * e, Q0[1], Q0[2])); G = luoi_mang(J, q0, 0., up); ten = lambda j, k: f'mg_{i}_{j}_{k}'
        cha = lambda s: f'canh{i}_tay' if s < 1 else f'canh{i}_cang' if s < 2 else f'canh{i}_ngon_{min(4, int(s) - 1)}'
        for j, s in enumerate(TR):
            for k in range(5): c.xuong(ten(j, k), G[j][k], G[j][k] + Vector((0, .05 * c.scale, 0)), cha(s))
        vs, uv, W = [], [], []
        for a in range(nu + 1):
            s = 6 * a / nu; j = min(int(s * 2), 11); fu = s * 2 - j; ra = 1 - rach * (.5 + .5 * math.sin(a * .61 + ph[0]) * math.sin(a * .23 + ph[1])) - rach * .8 * max(0, math.sin(a * 1.9 + ph[2])) ** 6
            for b in range(nv + 1):
                v = b / nv * ra; k = min(int(v * 4), 3); fv = v * 4 - k; w = [((1 - fu) * (1 - fv), j, k), (fu * (1 - fv), j + 1, k), ((1 - fu) * fv, j, k + 1), (fu * fv, j + 1, k + 1)]; vs.append(sum((G[x][y] * z for z, x, y in w), Vector())); uv.append((s / 6, v, e)); W.append([(z, ten(x, y)) for z, x, y in w if z > 1e-4])
        fs = [[a * (nv + 1) + b, (a + 1) * (nv + 1) + b, (a + 1) * (nv + 1) + b + 1, a * (nv + 1) + b + 1][::e] for a in range(nu) for b in range(nv)]
        if truoc:
            qt = Vector((QT[0] * e, QT[1], QT[2])); T = [qt.lerp(J[2], j / 4) + Vector((0, .10 * c.scale * math.sin(math.pi * j / 4), 0)) for j in range(5)]
            for j in range(4): c.xuong(f'mg_{i}_t{j}', T[j], T[j] + Vector((0, .05 * c.scale, 0)), 'chest' if j < 2 else f'canh{i}_tay')
            tt_ = lambda j: f'mg_{i}_t{j}' if j < 4 else ten(4, 0); n0 = len(vs); mu, mv = 32, 8
            for a in range(mu + 1):
                s = a / mu * 4; j = min(int(s), 3); f = s - j
                for b in range(mv + 1): v = b / mv; w = [((1 - f) * v, tt_(j)), (f * v, tt_(j + 1)), ((1 - f) * (1 - v), ten(j, 0)), (f * (1 - v), ten(j + 1, 0))]; vs.append((T[j] * (1 - f) + T[j + 1] * f) * v + (G[j][0] * (1 - f) + G[j + 1][0] * f) * (1 - v)); uv.append((s / 12, .30 + v * .5, e)); W.append([x for x in w if x[0] > 1e-4])
            fs += [[n0 + a * (mv + 1) + b, n0 + (a + 1) * (mv + 1) + b, n0 + (a + 1) * (mv + 1) + b + 1, n0 + a * (mv + 1) + b + 1][::-e] for a in range(mu) for b in range(mv)]
        me = tao_me(f'{c.ten}_mang_{i}', np.array(vs, F32), np.array(fs)); me.materials.append(vl); o = c.D.lk(bpy.data.objects.new(me.name, me)); tt(me, 'nghi', np.array(vs, F32)); tt(me, 'mang_uv', np.array(uv, F32)); gs = {}
        for x, w in enumerate(W):
            for z, b in w: gs.setdefault((b, round(z, 3)), []).append(x)
        for (b, z), I in gs.items(): (o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add(I, z, 'ADD')
        o.shape_key_add(name='Basis'); U = np.array(uv, F32); P = np.array(vs, F32); s, v = U[:, 0] * 6, U[:, 1]; r = c.scale; cu = np.clip((s - .2) / 1., 0, 1) * np.clip((6 - s) / 1.5, 0, 1)
        for n_, dX in (('nep_xep', np.stack([e * .055 * r * np.sin(v * math.tau * 3.2 + .6 * np.sin(s * 3)) * np.sin(math.pi * np.clip(v, 0, 1)) ** .5 * cu] + [np.zeros(len(P))] * 2, 1)), ('gio_a', np.stack([np.zeros(len(P))] * 2 + [.045 * r * v ** 2 * np.cos(s * 4.6) * cu], 1)), ('gio_b', np.stack([np.zeros(len(P))] * 2 + [.045 * r * v ** 2 * np.sin(s * 4.6) * cu], 1))): k = o.shape_key_add(name=n_, from_mix=False); k.data.foreach_set('co', (P + dX.astype(F32)).ravel()); k.slider_min = -1; k.slider_max = 1.5
        c.phu.append(o); c.mang[i] = (o, J, q0, up)
    [c.xuong(f'dk_{n}', (.0, .3 + .1 * j, .2), (.0, .3 + .1 * j, .3)) for j, n in enumerate(('nep_xep', 'gio_a', 'gio_b'))]
def noi_khoa(c):
    """Khoá hình của màng đọc vị trí xương điều khiển (không cần script)."""
    for i in 'LR':
        o = c.mang[i][0]
        for n in ('nep_xep', 'gio_a', 'gio_b'):
            d = o.data.shape_keys.key_blocks[n].driver_add('value').driver; d.type = 'AVERAGE'; v = d.variables.new(); v.type = 'TRANSFORMS'; t = v.targets[0]; t.id = c.rig; t.bone_target = f'dk_{n}'; t.transform_type = 'LOC_X'; t.transform_space = 'LOCAL_SPACE'
def dat_mang(c, vt, D, phong, xep, gio, len_):
    """Sau khi có D của tay và ngón: đặt lưới màng. Trả (vt nhiều gốc, dời xương)."""
    H = vt_xuong(c, vt, D); them = {}; I3 = Matrix.Identity(3)
    for i, e in (('L', 1), ('R', -1)):
        T = ['tay', 'cang'] + [f'ngon_{j}' for j in range(1, 5)]; J = [H[f'canh{i}_{t}'] for t in T]; b = f'canh{i}_ngon_4'; J.append(H[b] + D[b] @ (c.B[b][1] - c.B[b][0])); o, J0, q0, up = c.mang[i]; Q = H['hip'] + D['hip'] @ (q0 - c.B['hip'][0]); G = luoi_mang(J, Q, phong * (1 - xep), len_(e)); tr = {f'mg_{i}_{j}_{k}': G[j][k] for j in range(13) for k in range(5)}
        if f'mg_{i}_t0' in c.B:
            q = H['chest'] + D['chest'] @ (c.B[f'mg_{i}_t0'][0] - c.B['chest'][0])
            for j in range(4): tr[f'mg_{i}_t{j}'] = q.lerp(J[2], j / 4) + (_duong(J, j / 2) - q.lerp(J[2], j / 4)) * .12
        for b, P in tr.items(): h, _, p = c.B[b]; them[b] = P - (H[p] + D[p] @ (h - c.B[p][0])); D[b] = I3
    V_ = {'hip': Vector(vt)}
    for n, k in zip(('nep_xep', 'gio_a', 'gio_b'), (xep, gio * math.cos(c._pg), gio * math.sin(c._pg))): b = f'dk_{n}'; V_[b] = c.B[b][0] + c.R0[b] @ Vector((k, 0, 0)); D[b] = I3
    return V_, D, them
def giai_tay(S0, E0, W0, S1, W1, cuc, ben):
    """Tay hai đoạn: vai S1, cổ tay W1 cố định, khuỷu lệch về phía cuc."""
    a, b = (E0 - S0).length, (W0 - E0).length; u = W1 - S1; d = min(u.length, (a + b) * .999); u.normalize(); x = (a * a - b * b + d * d) / (2 * d); y = math.sqrt(max(0, a * a - x * x)); pl = (cuc - u * cuc.dot(u)).normalized(); K = S1 + u * x + pl * y; up = Vector((0, 0, 1)); return xoay_theo(E0 - S0, up, K - S1, ben), xoay_theo(W0 - E0, up, S1 + u * d - K, ben)
def ngon_canh(c, JL, r, vl, vuot=None, chi=((.35, -.9, -.1), (0, -1, -.2), (-.35, -.9, -.15)), dc=.13):
    """Ngón dài đỡ màng + ba vuốt nhỏ ở cổ tay."""
    L = Luoi(); xg = []; Lv = Luoi(); xv = []; m = 10
    for i, e in (('L', 1), ('R', -1)):
        J = [Vector((p[0] * e, p[1], p[2])) for p in JL[2:]]; n0 = len(L.v); vs, B = [], []; Q = []
        for j in range(4): Q += [(J[j].lerp(J[j + 1], t / 7), j + 1, (r[j] + (r[j + 1] - r[j]) * t / 7) * (1 + .38 * max(0, 1 - min(t, 7 - t) / 1.2) * (j + t / 7 > .2))) for t in range(8 if j == 3 else 7)]
        for a, (p, j, rr) in enumerate(Q): d = (Q[min(a + 1, len(Q) - 1)][0] - Q[max(a - 1, 0)][0]).normalized(); x = d.cross(Vector((0, 0, 1))).normalized(); z = x.cross(d); vs += [p + (x * math.cos(math.tau * k / m) + z * math.sin(math.tau * k / m) * .85) * rr for k in range(m)]; xg += [f'canh{i}_ngon_{j}'] * m
        L.raw(vs, [[a * m + k, a * m + (k + 1) % m, (a + 1) * m + (k + 1) % m, (a + 1) * m + k] for a in range(len(Q) - 1) for k in range(m)] + [[(len(Q) - 1) * m + k for k in range(m)]], 0)
        for d in chi:
            d = Vector((d[0] * e, d[1], d[2])).normalized(); n0 = len(L.v); L.tube([J[0], J[0] + d * dc * .55, J[0] + d * dc + Vector((0, 0, -dc * .22))], r[0] * .48, 8, 0); xg += [f'canh{i}_cang'] * (len(L.v) - n0); n0 = len(Lv.v); nhon(Lv, J[0] + d * dc * .92 + Vector((0, 0, -dc * .2)), d + Vector((0, 0, -.5)), r[0] * .42, dc * .55, (0, 0, -.7), 0, .7, 6, 8); xv += [f'canh{i}_cang'] * (len(Lv.v) - n0)
    o = c.gan('ngon_canh', L, xg, vl, goc=0); cung_tt(o, hoc=.9, lung=.55); vuot and c.gan('vuot_tay', Lv, xv, vuot); return o
def bay_luon(c, f, a, x):
    """Bay: x(t) → dict(vt, p, y, r, dap (−1..1), gap (0..1 thu tay), quay, gat, ham, chop, duoi, xep_chan)."""
    t = f / FPS; X = dict(vt=(0, 0, 0), p=0., y=0., r=0., dap=0., tre=0., gap=0., quay=0., gat=0., ham=0., chop=0., duoi=0., chan=1., gio=.5, phong=.13); X.update(x(t)); s_ = math.sin; tau = math.tau; D = {}; c._pg = tau * 1.9 * t; vt = c.B['hip'][0] + Vector(X['vt'])
    D['hip'] = E(X['p'], X['y'], X['r']); D['spine'] = D['hip'] @ E(1.2 * X['tre']); D['chest'] = D['spine'] @ E(1.6 * X['tre']); n = sum(b.startswith('neck_') for b in c.B); cha = 'chest'
    for j in range(n): b = f'neck_{j + 1}'; D[b] = D[cha] @ E(X['gat'] / n - 1.5 * X['tre'], X['quay'] * .6 / n, -X['r'] * .5 / n); cha = b
    D['head'] = D[cha] @ E(X['gat'] * .25 - X['p'] * .5, X['quay'] * .4, -X['r'] * .15); D['jaw'] = D['head'] @ E(X['ham'] + 1. - a['ham_mo'])
    for i, e in (('L', 1), ('R', -1)):
        ph = X['dap'] * a['dap']; tr = X['tre'] * a['dap']; g = X['gap']; q = lambda r, y=0., p=0.: E(p, y * e, -r * e); D[f'canh{i}_tay'] = D['chest'] @ q(a['vm'] + ph * .75 + 8 * g, -18 * g, -4 * X['tre']); D[f'canh{i}_cang'] = D[f'canh{i}_tay'] @ q(ph * .30 - 12 * g, 30 * g, -5 * X['tre']); D[f'canh{i}_ngon_1'] = D[f'canh{i}_cang'] @ q(tr * .30 + 2, -34 * g); cha = f'canh{i}_ngon_1'
        for j, k in ((2, .30), (3, .32), (4, .34)): D[f'canh{i}_ngon_{j}'] = D[cha] @ q(tr * k + 2.2 + .6 * s_(tau * 1.9 * t + j), -7 * g); cha = f'canh{i}_ngon_{j}'
        ck = X['chan']; lx = 3 * s_(tau * .5 * t + (0 if e > 0 else 1.4)); D[f'sau{i}_thigh'] = D['hip'] @ E(ck * 66 - (1 - ck) * 24 + lx, 0, -5 * e); D[f'sau{i}_shin'] = D['hip'] @ E(ck * 84 + (1 - ck) * 8 + lx * 1.5, 0, -4 * e); D[f'sau{i}_foot'] = D['hip'] @ E(ck * 104 - (1 - ck) * 34 + lx * 2); D[f'sau{i}_toe'] = D[f'sau{i}_foot'] @ E(ck * 24 + (1 - ck) * 10)
    m = 'hip'
    for j in range(4): b = f'tail_{j + 1}'; D[b] = D[m] @ E(-X['p'] * .12 + 2.2 * s_(tau * .8 * t - j * .7) - 2 * X['tre'], X['duoi'] * (.2 + .2 * j) + 2.4 * s_(tau * .45 * t - j * .6)); m = b
    chop(c, D, 'L', X['chop']); chop(c, D, 'R', X['chop']); return vt, D, X
def m004(S_):
    c = Con(S_, 'SV-004', k=.055, kc=.020); K = c.K; q = K.them; c.scale = 1.; g_ham = 15.; pv = (0, -1.40, 1.655); mo = lambda p: xoay_ham(p, pv, g_ham)
    c.xuong('hip', (0, .36, 1.28), (0, -.02, 1.35)); c.xuong('spine', (0, -.02, 1.35), (0, -.26, 1.39), 'hip'); c.xuong('chest', (0, -.26, 1.39), (0, -.56, 1.43), 'spine'); NP = [(0, -.56, 1.43), (0, -.80, 1.52), (0, -1.02, 1.63), (0, -1.24, 1.72)]; c.chuoi('neck', NP, 'chest'); c.xuong('head', NP[-1], (0, -2.40, 1.62), 'neck_3'); c.xuong('jaw', pv, mo((0, -2.34, 1.57)), 'head'); TP = [(0, .36, 1.28), (0, .72, 1.24), (0, 1.10, 1.19), (0, 1.50, 1.14), (0, 1.88, 1.10)]; c.chuoi('tail', TP, 'hip')
    JL = [(.20, -.40, 1.45), (.95, -.08, 1.48), (1.78, -.62, 1.52), (2.78, -.46, 1.54), (3.52, -.10, 1.55), (4.12, .38, 1.55), (4.50, .92, 1.54)]; CH = [(.13, .30, 1.20), (.25, -.08, .80), (.23, .20, .33), (.23, .06, .045), (.23, -.16, .030)]
    for i, e in (('L', 1), ('R', -1)): f = lambda p: (p[0] * e, p[1], p[2]); c.chuoi([f'canh{i}_{n}' for n in ('tay', 'cang', 'ngon_1', 'ngon_2', 'ngon_3', 'ngon_4')], [f(p) for p in JL], 'chest'); c.chuoi([f'sau{i}_{n}' for n in ('thigh', 'shin', 'foot', 'toe')], [f(p) for p in CH], 'hip')
    q('hip', (0, .40, 1.27), (0, -.02, 1.33), .125, .155, .86); q('spine', (0, -.02, 1.33), (0, -.26, 1.36), .165, .190, .95); q('chest', (0, -.26, 1.36), (0, -.54, 1.40), .205, .165, 1.05); q('chest', (0, -.24, 1.24), (0, -.56, 1.30), .115, .095, 1.1); q('chest', (.10, -.36, 1.47), (.20, -.42, 1.46), .095, .085, doi=True)
    for j, (r0, r1) in enumerate(((.125, .088), (.088, .074), (.074, .078))): q(f'neck_{j + 1}', NP[j], NP[j + 1], r0, r1, .90)
    for j, (r0, r1) in enumerate(((.095, .058), (.058, .040), (.040, .028), (.028, .015))): q(f'tail_{j + 1}', TP[j], TP[j + 1], r0, r1, cung=j > 0)
    q('canh?_tay', JL[0], JL[1], .092, .052, .9, doi=True); q('canh?_tay', (.42, -.24, 1.485), (.72, -.13, 1.495), .060, .046, doi=True); q('canh?_cang', JL[1], JL[2], .056, .037, doi=True, cung=True); q('canh?_cang', (1.05, -.13, 1.49), (1.38, -.33, 1.51), .044, .030, doi=True); q('canh?_cang', (1.74, -.60, 1.52), (1.81, -.635, 1.52), .050, .050, doi=True, cung=True)
    q('sau?_thigh', CH[0], CH[1], .082, .044, .8, doi=True); q('sau?_shin', CH[1], CH[2], .046, .021, doi=True); q('sau?_shin', (.24, .0, .76), (.235, .09, .55), .034, .020, doi=True); q('sau?_foot', CH[2], CH[3], .021, .024, doi=True, cung=True)
    for dx, ly in ((-.075, -.13), (-.025, -.20), (.030, -.20), (.080, -.13)): q('sau?_toe', (.23 + dx * .25, .05, .032), (.23 + dx, ly + .02, .018), .0165, .0105, doi=True, cung=True)
    H = dict(xg='head', cung=True); q('head', (0, -1.24, 1.72), (0, -1.46, 1.725), .088, .092, .82); q(a=(0, -1.46, 1.715), b=(0, -2.42, 1.622), ra=.078, rb=.017, w=.62, **H); q(a=(0, -1.52, 1.690), b=(0, -2.38, 1.612), ra=.040, rb=.016, w=1.05, **H); q(a=(.040, -1.36, 1.768), b=(.032, -1.50, 1.755), ra=.024, rb=.014, doi=True, **H)
    q(a=(0, -1.62, 1.775), b=(0, -1.30, 1.90), ra=.030, rb=.085, w=.17, **H); q(a=(0, -1.30, 1.90), b=(0, -.86, 2.12), ra=.085, rb=.030, w=.17, **H); q(a=(0, -1.26, 1.80), b=(0, -1.02, 1.96), ra=.075, rb=.040, w=.20, **H); q(a=(0, -2.02, 1.68), b=(0, -2.22, 1.665), ra=.018, rb=.034, w=.30, **H)
    J_ = dict(xg='jaw', cung=True); q(a=mo((.050, -1.43, 1.640)), b=mo((.010, -2.34, 1.575)), ra=.030, rb=.012, doi=True, **J_); q(a=mo((0, -1.46, 1.622)), b=mo((0, -2.34, 1.568)), ra=.024, rb=.014, w=1.3, **J_); q(a=mo((0, -2.05, 1.565)), b=mo((0, -2.24, 1.552)), ra=.014, rb=.026, w=.35, **J_); K.tru((.070, -1.445, 1.738), (.095, -1.450, 1.741), .0255, doi=True); K.tru((.022, -1.90, 1.672), (.040, -1.92, 1.676), .0085, doi=True)
    M = vl_da(S_, 'da', (.050, .068, .048), (.135, .135, .085), (.34, .29, .20), (.24, .075, .030), vay=.016, to=.050, u=1.4, cao_bun=.10, bun=(.13, .11, .08), nham=.70, nhan=.9, nut=.45); mg = vl_mang(S_, 'mang', (.26, .115, .060), (.105, .060, .040), (.80, .26, .085), .8); rg = S_.don('nga_rang', (.62, .54, .40), .35); vu = S_.don('sung_vuot', (.035, .030, .026), .35); vm = vl_mat(S_, 'mat', (.78, .42, .05))
    for i, e in (('L', 1), ('R', -1)): mat(c, i, (.0655 * e, -1.445, 1.738), (.93 * e, -.34, .10), .0215, 'head', vm, M, mo=(28, -32))
    UT = [(.006, -2.40, 1.612), (.018, -2.20, 1.618), (.030, -1.95, 1.638), (.040, -1.74, 1.652)]; LT = [mo(p) for p in ((.006, -2.33, 1.590), (.014, -2.14, 1.604), (.022, -1.92, 1.622), (.032, -1.72, 1.640))]; dn = Matrix.Rotation(R(g_ham), 3, 'X') @ Vector((0, 0, 1)); rang(c, 'rang_tren', UT, 15, lambda u: .058 * (1 - .62 * u), (0, -.25, -1), 'head', rg, cong=(0, .25, 0), ra=.22, seed=3, r=.15); rang(c, 'rang_duoi', LT, 14, lambda u: .052 * (1 - .62 * u), tuple(dn + Vector((0, -.25, 0))), 'jaw', rg, cong=(0, .25, 0), ra=.22, seed=5, r=.15); luoi_thit(c, 'luoi', [mo((0, -1.50, 1.655)), mo((0, -1.72, 1.645)), mo((0, -1.95, 1.628))], .022, .008, 'jaw', S_.don('luoi', (.30, .11, .10), .35))
    L = Luoi(); xg = []
    for e, i in ((1, 'L'), (-1, 'R')):
        for dx, ly in ((-.075, -.13), (-.025, -.20), (.030, -.20), (.080, -.13)): n0 = len(L.v); nhon(L, Vector(((.23 + dx) * e, ly + .03, .019)), (dx * e * .5, -1, -.05), .0105, .055, (0, 0, -.55), 0, .7, 7, 8); xg += [f'sau{i}_toe'] * (len(L.v) - n0)
    c.gan('vuot_chan', L, xg, vu); ngon_canh(c, JL, (.036, .028, .021, .014, .004), M, vu); L = Luoi()   # mái chèo ở chót đuôi
    vs = []; [vs.extend([(0, 1.52 + .46 * a / 14, 1.135 - .05 * a / 14 + s * .105 * math.sin(math.pi * (a / 14) ** .75) ** .8 * b / 3) for s, b in ((1, 3), (1, 2), (1, 1), (0, 0), (-1, 1), (-1, 2), (-1, 3))]) for a in range(15)]; L.raw(vs, [[a * 7 + k, (a + 1) * 7 + k, (a + 1) * 7 + k + 1, a * 7 + k + 1] for a in range(14) for k in range(6)], 0); o = c.gan('cheo_duoi', L, 'tail_4', mg, goc=0); P = diem_(o.data); tt(o.data, 'nghi', P); tt(o.data, 'mang_uv', np.stack([(P[:, 1] - 1.5) * .6, np.abs(P[:, 2] - 1.11) * 7, np.ones(len(P))], 1))
    def nep(P, N): x, y, z = P.T; return .0035 * np.sin(y * 85 + 2 * np.sin(z * 18)) * bung_(-y, .55, .72) * bung_(y, -1.32, -1.18) + .0022 * np.sin(np.abs(x) * 95) * bung_(np.abs(x), .3, .5)
    o = c.da(h=.0155, tam=72000, nep=nep, kw=.022); o.data.materials.append(M); pv_ = np.array(pv, F32)
    def mieng(P, N): t = (P[:, 1] < -1.55) * bung_(-N[:, 2], .35, .75) * (P[:, 2] > 1.55) * (np.abs(P[:, 0]) < .055) * (P[:, 2] > 1.60 - .0 * P[:, 1]); Q = P - pv_; a = R(-g_ham); y = Q[:, 1] * math.cos(a) - Q[:, 2] * math.sin(a); z = Q[:, 1] * math.sin(a) + Q[:, 2] * math.cos(a); nz = N[:, 1] * math.sin(a) + N[:, 2] * math.cos(a); return np.maximum(t, (y < -.05) * (z > -.10) * (z < .02) * bung_(nz, .3, .7) * (np.abs(P[:, 0]) < .055))
    to_da(c, mieng=mieng, vay_to=lambda P, N: np.clip(bung_(np.abs(P[:, 0]), 1.0, 1.4) * .7 + (P[:, 2] < .4) * .9, 0, 1), seo=None, nhan=lambda P, N: np.full(len(P), .8)); dung_mang(c, JL, (.15, .46, 1.25), (.10, -.62, 1.44), mg); c.dat = {i: (f'sau{i}_toe', Vector(CH[3])) if False else (f'sau{i}_foot', c.B[f'sau{i}_toe'][0]) for i in 'LR'}; c.truot = {}; c.dung_xuong(); noi_khoa(c)
    a = dict(ham_mo=g_ham, dap=34., vm=7.); N = 120; sm = math.sin; tau = math.tau; X0 = {i: tuple(Vector((p[0] * e, p[1], p[2])) for p in CH[:4]) for i, e in (('L', 1), ('R', -1))}
    # 1) lượn: ba nhịp vỗ rồi dang cánh, nghiêng, quay đầu, kêu
    def d1(f):
        def x(t): k = 1 - em((t - 1.55) / .5); w = tau * 1.35 * t; r = 24 * xung(t, 1.9, 3.0, 3.9, 5.2); return dict(vt=(1.6 * em((t - 2) / 2.6), -8.5 * t, 14 + .16 * k * sm(w + 2.6) - .5 * em((t - 2) / 3)), p=-5 * k + 2 * em((t - 2) / 1.), r=r, y=5 * em((t - 2.2) / 2.4), dap=k * sm(w), tre=k * sm(w - 1.05), gap=.32 * k * max(0, math.cos(w)), quay=26 * xung(t, 2.7, 3.1, 4.3, 4.8), gat=-10 * xung(t, 3.2, 3.5, 4.3, 4.6), ham=27 * xung(t, 3.3, 3.5, 4.2, 4.5), chop=xung(t, .9, .94, .98, 1.06) + xung(t, 2.5, 2.54, 2.6, 2.7), gio=.35 + .5 * k, duoi=-r * .4)
        vt, D, X = bay_luon(c, f, a, x); return dat_mang(c, vt, D, X['phong'] - .08 * X['dap'], 0., X['gio'], lambda e: D['chest'] @ Vector((0, 0, 1)))
    A1 = c.dien('clip', N, d1)
    # 2) đáp xuống trụ, xếp cánh, ngó quanh, kêu
    ZT = 3.0; c.cao = ZT; tc = 1.30
    def d2(f):
        t = f / FPS; k = em((t - .30) / 1.0); ks = em((t - 1.35) / 1.05); kn = em((t - 1.60) / 1.05); w = tau * 1.9 * t; ho = 1 - em((t - 1.15) / .35); tho = sm(tau * .55 * t)
        def x(t): return dict(vt=(0, 4.6 * (1 - em(t / tc)) ** 1.3, ZT + 1.5 * (1 - em(t / tc)) ** 1.6 - .10 * em((t - 1.15) / .3) + .05 * xung(t, 1.28, 1.42, 1.45, 1.8) * -1 + .006 * tho), p=-46 * xung(t, .15, .85, 1.0, 1.7) - 22 * em((t - 1.05) / .6) + .4 * tho, dap=ho * sm(w), tre=ho * sm(w - 1.), gap=.25 * ho * max(0, math.cos(w)), quay=38 * xung(t, 2.6, 2.9, 3.3, 3.6) - 34 * xung(t, 4.45, 4.7, 5.5, 6), gat=20 * em((t - 1.2) / .7) - 34 * xung(t, 3.45, 3.7, 4.25, 4.5), ham=27 * xung(t, 3.5, 3.68, 4.2, 4.4), chop=xung(t, 2.4, 2.44, 2.5, 2.6) + xung(t, 4.4, 4.45, 4.5, 4.62), chan=1 - em(t / .8), gio=.9 * (1 - kn) + .02, phong=.13, duoi=8 * sm(tau * .5 * t) * ks)
        vt, D, X = bay_luon(c, f, a, x); kc = em((t - .85) / .43); H = vt_xuong(c, vt, D)
        for i, e in (('L', 1), ('R', -1)):
            h, g, co, T0 = X0[i]; hg = H['hip'] + D['hip'] @ (h - c.B['hip'][0]); d1_, d2_, d3_, _ = giai_chan(E(-12), hg, Vector((T0.x * 1.12, T0.y - .02, ZT + T0.z)), X0[i], 0.)
            for b, m in (('thigh', d1_), ('shin', d2_), ('foot', d3_), ('toe', E(0))): D[f'sau{i}_{b}'] = trunc(D[f'sau{i}_{b}'], m, kc)
            c.truot.setdefault(i, []).append((f, t >= tc + .02, 0)); J = [Vector((p[0] * e, p[1], p[2])) for p in JL]; S1 = H['chest'] + D['chest'] @ (J[0] - c.B['chest'][0]); lac = .5 * sm(tau * .55 * t + 1) + 2.5 * xung(t, 3.4, 3.6, 4.2, 4.5) * sm(tau * 7 * t); ben = Vector((e, .10, .22)).normalized(); T_, C_ = giai_tay(J[0], J[1], J[2], S1, Vector((.50 * e, -.86, ZT + .075)), Vector((.55 * e, .9, .25)), ben); D[f'canh{i}_tay'] = trunc(D[f'canh{i}_tay'], T_, ks); D[f'canh{i}_cang'] = trunc(D[f'canh{i}_cang'], C_, ks)
            for j, (dx, dy, dz) in enumerate(((.20, .80, .56), (.10, .88, .46), (.0, .94, .32), (-.10, .98, .14))): b = f'canh{i}_ngon_{j + 1}'; D[b] = trunc(D[b], xoay_theo(J[j + 3] - J[j + 2], Vector((0, 0, 1)), E(lac * .5, lac * e) @ Vector((dx * e, dy, dz)), ben), kn)
        nl = lambda e: (D['chest'] @ Vector((0, 0, 1))) * (1 - kn) + Vector((e, 0, .2)).normalized() * kn; return dat_mang(c, vt, D, X['phong'] - .08 * X['dap'], kn, X['gio'], nl)
    A2 = c.dien('dau', N, d2); do_truot(c, 'dau_tren_tru')
    san_quay(S_, (.16, .15, .10), (.085, .105, .055), (.52, .58, .58), (.17, .27, .38), (44, 215, 4.6, (1, .87, .70)), .85, 160., 60, 1.6); nguoi_moc(S_, (2.2, -1.6, 0), 150); bt = S_.don('be_tong_vo', (.25, .24, .215), .92); gi = S_.don('cot_thep', (.16, .062, .030), .85, .4); L = Luoi(); L.box((0, -.32, 1.42), (1.62, 1.86, 2.84), .06, 2, None, 0); L.box((0, -.32, 2.90), (1.86, 2.10, .20), .03, 2, None, 0); rd = random.Random(4)
    for x in range(9): L.tube([(-.7 + rd.random() * 1.4, .62 + rd.random() * .1, 2.9), (-.7 + x * .17, .9 + rd.random() * .3, 2.75 + rd.random() * .3), (-.75 + x * .19, 1.15 + rd.random() * .3, 2.3 + rd.random() * .6)], .014, 7, 1)
    me = bpy.data.meshes.new('SV-004_xem_tru'); me.from_pydata([tuple(v) for v in L.v], [], L.f); [me.materials.append(m) for m in (bt, gi)]; [setattr(p, 'material_index', k or 0) for p, k in zip(me.polygons, L.k)]; S_.san.objects.link(bpy.data.objects.new(me.name, me))
    vt1 = lambda f: Vector((1.6 * em((f / 24 - 2) / 2.6), -8.5 * f / 24, 14.6 - .5 * em((f / 24 - 2) / 3)))
    def cam1(f): p = vt1(f); k = em((f / 119 - .30) / .5); return p + Vector((5.2, -8.2, -3.6)).lerp(Vector((3.0, -7.4, -1.9)), k), p + Vector((.2, -.3, .1)), 27 + 3 * k
    def cam2(f): k = em((f / 119 - .22) / .4); return Vector((6.6, -7.6, 3.3)).lerp(Vector((4.3, -6.0, 3.9)), k), Vector((0, .2, 4.9)).lerp(Vector((0, -.1, 4.25)), k), 28 + 6 * k
    p1 = vt1(72)
    def nang(t, f): S_.den[0].rotation_euler.z = R(38 if t in ('goc-03.png', 'can-canh.png', 'dau.mp4') or t[:3] == 'c1-' else 215)
    return dict(anh=[('preview.png', {c: A1}, 73, tuple(p1 + Vector((3.6, -8.6, -4.2))), tuple(p1 + Vector((-.2, -.2, 0))), 28), ('goc-02.png', {c: A1}, 9, tuple(vt1(8) + Vector((9.5, -2.0, 1.6))), tuple(vt1(8) + Vector((0, -.4, .1))), 30), ('goc-03.png', {c: A2}, 76, (6.2, -6.6, 2.2), (.3, .25, 2.9), 31), ('goc-04.png', {c: A2}, 22, (-6.4, -8.2, 2.6), (0, 1.0, 4.9), 30), ('can-canh.png', {c: A2}, 96, (2.35, -4.0, 4.75), (0, -1.55, 5.0), 50)], clip=[('dong-tac.mp4', {c: A1}, N, cam1), ('dau.mp4', {c: A2}, N, cam2)], note=['Màng cánh đặt bằng lưới xương điều khiển đã khoá sẵn từng khung; muốn tạo dáng mới thì chạy dat_mang trong script.', 'Da và màng dùng gồ bề mặt thủ tục, chưa nướng ra ảnh.'], them=nang)
