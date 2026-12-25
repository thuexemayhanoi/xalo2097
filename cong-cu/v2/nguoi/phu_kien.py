"""Phụ kiện V2 dùng chung: áo choàng, mũ trùm, mặt nạ thở, tấm giáp, ủng, ba lô, túi, vật cầm tay, lông thú, mũ kính, len dày."""
from do_them import *
import do_them as T
from do_dung import luoi
from mathutils import Euler
class Do(dict):
    """Bảng vật liệu hay dùng, chỉ tạo khi gọi tới."""
    def __init__(s, N): super().__init__(); s.N = N
    def __missing__(s, k):
        N = s.N; V = lambda ten, mau, **kw: T.vai_moi(N, ten, mau, **kw); P = lambda ten, mau, nh, kim=0.: _giu(G.vl(N, ten, mau, nh, kim))
        s[k] = dict(da_nau=lambda: V('da_nau', (.115, .058, .030), det=500, ban=.35, bac=.10, nhau=.4, nham=.55), da_den=lambda: V('da_den', (.026, .024, .023), det=460, ban=.22, bac=.06, nhau=.5, nham=.46), den=lambda: V('vai_den', (.040, .042, .045), ban=.2, bac=.0), thep=lambda: P('thep_xuoc', (.52, .52, .50), .34, 1.), dong=lambda: kim_cu(N, 'dong_thau', (.40, .255, .105), (.10, .115, .070), .40), toi=lambda: P('thep_toi', (.075, .078, .082), .48, .8), cao_su=lambda: V('cao_su', (.030, .031, .033), ban=.35, bac=.15, nhau=.25, nham=.62, det=260), trang=lambda: P('trang_nga', (.66, .64, .58), .55), kinh=lambda: _kinh(N))[k](); return s[k]
def _giu(m): m.use_fake_user = True; return m
def kim_cu(N, ten, mau, ten_xin, nham=.42):
    """Kim loại cũ: nhám không đều, xỉn và bẩn ở chỗ lõm, sáng ở gờ hay chạm."""
    m = _giu(G.vl(N, ten, mau, nham, 1.)); n, K, b = G._nut(m); v = G._toado(n); x = G._map(n, K, G._mt(n, K, 'ADD', G._nhieu(n, K, v, 14, 7, .65), G._mt(n, K, 'MULTIPLY', G._nhieu(n, K, v, 60, 4), .35)), .52, .82); K.new(G._tron(n, K, G._mt(n, K, 'MULTIPLY', x, .85), mau, ten_xin), b.inputs['Base Color']); K.new(G._map(n, K, x, 0, 1, nham, .72), b.inputs['Roughness']); K.new(G._map(n, K, x, 0, 1, 1, .45), b.inputs['Metallic']); return m
def _kinh(N, mau=(.045, .060, .062)): m = _giu(G.vl(N, 'kinh_khoi', mau, .06)); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1; return m
def kinh_trong(N, ten='kinh_trong', nhuom=(.95, .985, .99), phan=.06):
    """Kính trong nhìn thấy mặt: trong suốt là chính, thêm phản chiếu ở mép."""
    m = _giu(bpy.data.materials.new(f'{N.ma}_{ten}')); m.use_nodes = True; n, K = m.node_tree.nodes, m.node_tree.links; n.clear(); o, t, g, x, f = (n.new('ShaderNode' + q) for q in ('OutputMaterial', 'BsdfTransparent', 'BsdfGlossy', 'MixShader', 'LayerWeight')); t.inputs[0].default_value = (*nhuom, 1); g.inputs['Roughness'].default_value = phan; f.inputs[0].default_value = .5; G._mt; a = n.new('ShaderNodeMath'); a.operation = 'POWER'; K.new(f.outputs['Facing'], a.inputs[0]); a.inputs[1].default_value = 3.2; a2 = n.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; K.new(a.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = .55; a2.inputs[2].default_value = .035; K.new(a2.outputs[0], x.inputs[0]); K.new(t.outputs[0], x.inputs[1]); K.new(g.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs[0]); m.diffuse_color = (*nhuom, .3); return m
def thun(N, ten, mau, w=.012, h=.016, sau=.0035, **kw):
    """Len đan: hàng mũi chữ V theo tọa độ vật."""
    m = T.vai_moi(N, ten, mau, **{**dict(det=300, ban=.2, bac=.12, nhau=.25, nham=.93), **kw}); n, K, b = G._nut(m); p = G._toado(n); q = n.new('ShaderNodeSeparateXYZ'); K.new(p, q.inputs[0]); M = lambda op, a, c=None: G._mt(n, K, op, a, c); goc = n.new('ShaderNodeMath'); goc.operation = 'ARCTAN2'; K.new(q.outputs[0], goc.inputs[0]); K.new(M('ADD', q.outputs[1], .02), goc.inputs[1]); u = M('MULTIPLY', goc.outputs[0], .16 / w); fu = M('ABSOLUTE', M('SUBTRACT', M('FRACT', u), .5)); v = M('FRACT', M('ADD', M('DIVIDE', q.outputs[2], h), M('MULTIPLY', fu, 1.4))); cao = M('MULTIPLY', M('SINE', M('MULTIPLY', v, math.pi)), M('SINE', M('MULTIPLY', M('SUBTRACT', 1.0, M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', fu, .25)), 4)), math.pi / 2))); G._gop(n, K, b, cao, sau, .8); return m
def bong(m, nham=.32, coat=.25): b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = nham; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .3; b.inputs['Sheen Weight'].default_value = 0; return m
def dai(s, ten, mt, z, h, off=.004, day=.0025, hang=2, **kw): return T.bao(s, ten, mt, 0, 360, z + h / 2, z - h / 2, off=off, loe=0, nep=0, hang=hang, cot=64, day=day, chan=False, **kw)
def vat_ao(s, ten, mt, z0, z1, mo=14, off=.008, loe=.10, nep=.010, day=.003, **kw): return T.bao(s, ten, mt, mo, 360 - mo, z0, z1, off=off, loe=loe, nep=nep, day=day, hang=kw.pop('hang', 30), cot=76, **kw)
def ao_choang_lung(s, ten, mt, z1, mo=62, loe=.16, nep=.026, day=.003, off=.012):
    """Áo choàng phủ vai và lưng, buông tới z1; phần vai ôm cả bắp tay trên."""
    bv = T.cay(s, True, True); B = s.rig.data.bones; c = B['neck01'].head_local; hang, cot = 40, 60; V = []; ph = 1.7; R_ = np.zeros((hang + 1, cot + 1)); zt = c.z + .012; ZZ = np.zeros_like(R_)
    for j in range(hang + 1):
        t = j / hang; z = zt + (z1 - zt) * t ** 1.25; ZZ[j] = z
        for i in range(cot + 1):
            a = R(mo + (360 - 2 * mo) * i / cot); q = Vector((math.sin(a), -math.cos(a), 0)); h = bv.ray_cast(Vector((0, c.y, z)) + q * .9, -q)[0]; r = (h - Vector((0, c.y, z))).length + off if h else .085; R_[j, i] = min(r, .115 + .60 * t ** .5 * .55)
    for _ in range(5): R_ = np.maximum(R_, (np.pad(R_, ((0, 0), (1, 0)), 'edge')[:, :-1] + np.pad(R_, ((0, 0), (0, 1)), 'edge')[:, 1:]) / 2)
    for j in range(1, hang + 1): R_[j] = np.maximum(R_[j], R_[j - 1])
    for j in range(hang + 1):
        t = j / hang
        for i in range(cot + 1): a = R(mo + (360 - 2 * mo) * i / cot); r = R_[j, i] + loe * t ** 1.3 + nep * min(1, t * 2.2) * math.sin(i / cot * math.tau * 5.5 + ph + .7 * math.sin(2.4 * t)); V.append(Vector((math.sin(a) * r, c.y - math.cos(a) * r, ZZ[j, i])))
    n = cot + 1; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(hang) for i in range(cot)]; zh = B['upperleg01.L'].head_local.z
    if z1 > zh + .05:   # áo choàng ngắn: hai bên theo cánh tay hạ xuống, giữa theo lưng
        def ngan(p, w):
            b = max(0, min(1, (abs(p.x) - .085) / .13)); sd = 'L' if p.x > 0 else 'R'; return {'spine01': (1 - b) * .8, 'spine02': (1 - b) * .2, 'clavicle.' + sd: b * .22, 'upperarm01.' + sd: b * .78}
        return T.trong_so(s, T.vat(s, ten, V, F, mt, min_=1, day=day), True, False, ngan)
    def sua(p, w): k = max(0, min(1, (p.z - zh) / .30)); u = max(0, min(1, (zh - p.z) / .6)); return {'spine01': k * .8, 'spine02': k * .2, 'spine04': (1 - k) * (1 - u) * .7, 'root': (1 - k) * (.3 + .4 * u), 'upperleg01.L': (1 - k) * u * .15, 'upperleg01.R': (1 - k) * u * .15}
    return T.trong_so(s, T.vat(s, ten, V, F, mt, min_=1, day=day), True, False, sua)
def ao_choang_sau(s, ten, mt, mo0=50, mo1=116, off=.014, loe=.10, nep=.014, day=.003, hang=40, cot=64, vung=22., cach=.090):
    """Áo choàng dài: cầu vai phủ hai vai rồi buông SAU cánh tay. Gọi sau dang(N): đo ở dáng đứng thật, tính cả tay vung và chân đá ra sau, rồi quy ngược về dáng gốc.
    Khi ngồi: phủ lại ở nhiều khung (vải rơi sau ghế, phần thừa trải ra sàn), lưu thành shape key ngoi_*."""
    import chuyen_dong as CD
    rig = s.rig; PB = rig.pose.bones; m = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); o = None
    def cay_(ghe=None):   # mọi món đang mặc, hệ bộ xương
        bpy.context.view_layer.update(); V, F = CD._luoi_the_gioi(s, (s.body,) + ((o,) if o else ()), True)
        if ghe: x, h = rig.matrix_world.translation.x, ghe + .004; b = len(V); V = np.concatenate([V, [(x + a, .47 + c, z) for z in (0, h) for a, c in ((-.275, -.22), (.275, -.22), (.275, .235), (-.275, .235))]]); F = list(F) + [(b, b + 1, b + 2, b + 3), (b + 4, b + 5, b + 6, b + 7)] + [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for i in range(4)]
        W = np.array(rig.matrix_world.inverted()); return BVHTree.FromPolygons([tuple(v) for v in V @ W[:3, :3].T + W[:3, 3]], F)
    def phu(cay, tr=0.):   # phủ vải: trả đường rủ của từng cột; tr = 1: mép áo trượt hẳn ra sau vai khi hai tay đưa tới trước
        zf = (rig.matrix_world.inverted() @ Vector((0, 0, 0))).z + .012; c = PB['neck01'].head; hg = (PB['upperleg01.L'].head + PB['upperleg01.R'].head) / 2; vai = (PB['upperarm01.L'].head + PB['upperarm01.R'].head) / 2; zt = c.z + .012; Z = np.linspace(zt, zf, 140); D_ = zt - Z; ds = zt - vai.z
        mo = mo0 + (mo1 - mo0) * m((D_ - ds - .03 + .06 * tr) / (.19 - .09 * tr)); I = np.arange(cot + 1) / cot; A = np.radians(mo[:, None] + (360 - 2 * mo[:, None]) * I); q = np.stack([np.sin(A), -np.cos(A)], 2)
        k = np.clip((zt - Z) / max(.05, zt - hg.z), 0, 1); T_ = np.stack([c.x + (hg.x - c.x) * k, c.y + (hg.y - c.y) * k], 1); E = np.full(A.shape, -9.)
        for bv in cay:
            for j in range(len(Z)):
                for i in range(cot + 1):
                    d = Vector((*q[j, i], 0)); p = Vector((*T_[j], Z[j])); h = bv.ray_cast(p + d * 1.3, -d, 1.3)[0]; E[j, i] = max(E[j, i], (h - p).length + off if h else .085)
        E += (T_[:, None, :] * q).sum(2)   # khoảng vươn ra theo từng hướng, tính từ gốc chung
        for _ in range(6): E[:, 1:-1] = np.maximum(E[:, 1:-1], (E[:, :-2] + E[:, 2:]) / 2)
        for j in range(1, len(Z)): E[j] = np.maximum(E[j], E[j - 1])
        dz = Z[0] - Z[1]; bx = abs(PB['upperarm01.L'].head.x - PB['upperarm01.R'].head.x) / 2 + .088; Tr = np.sqrt((bx * np.sin(A)) ** 2 + (.200 * np.cos(A)) ** 2) + (T_[:, None, :] * q).sum(2) + .62 * np.maximum(0, D_ - ds - .02)[:, None]; g_ = m((D_ - ds - .22) / .06)[:, None] + m((-np.cos(A) - .30) / .30); E = np.minimum(E, Tr + g_ * 9)   # cầu vai không phồng theo khuỷu tay
        for j in range(len(Z) - 2, -1, -1): E[j] = np.maximum(E[j], E[j + 1] - (4.5 - 3.35 * float(m((D_[j] - ds + .02) / .10))) * dz)   # vải căng xiên tới chỗ phình; đoạn cổ xuống vai dốc thoải theo vai
        for _ in range(4): P_ = np.pad(E, 2, 'edge'); g = np.array([1, 4, 6, 4, 1]) / 16; B_ = sum(g[a] * P_[a:a + E.shape[0], 2:-2] for a in range(5)); P_ = np.pad(B_, ((0, 0), (2, 2)), 'edge'); B_ = sum(g[a] * P_[:, a:a + E.shape[1]] for a in range(5)); E = np.maximum(E, np.where(D_[:, None] > ds + .02, B_, E))
        t = D_ / max(1., zt - zf); E += (loe * t ** 1.3)[:, None] + (nep * np.minimum(1, t * 2.2))[:, None] * (.5 + .5 * np.sin(I * math.tau * 5.5 + 1.7 + .7 * np.sin(2.4 * t)[:, None]))
        R2 = E - (T_[:, None, :] * q).sum(2); XY = T_[:, None, :] + q * R2[:, :, None]; X = np.concatenate([XY, np.broadcast_to(Z[:, None, None], (*A.shape, 1))], 2)
        kk = np.arange(1, 45) * .02; duoi = X[-1][None] + np.concatenate([q[-1][None] * kk[:, None, None], (.004 + .004 * np.sin(kk * 40))[:, None, None] * np.ones((1, cot + 1, 1))], 2); return np.concatenate([X, duoi]), len(Z)
    def lay(X, S):   # điểm trên từng cột ở độ dài vải S
        L_ = np.concatenate([np.zeros((1, X.shape[1])), np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2), 0)]); return np.stack([np.stack([np.interp(S[:, i], L_[:, i], X[:, i, a]) for a in range(3)], 1) for i in range(X.shape[1])], 1)
    giu = {b.name: (b.rotation_mode, b.rotation_quaternion.copy()) for b in PB}; CAY = [cay_()]
    for sd in 'LR': CD.xoay_vai(s, sd, vung, None); s.xoay('lowerarm01.' + sd, tuple(CD.tay_truc(s, sd)), CD.tay_nghi(s)[sd][2] - 5); s.xoay('upperleg01.' + sd, (1, 0, 0), 21); s.xoay('lowerleg01.' + sd, (1, 0, 0), 30)
    CAY.append(cay_())
    for b in PB: b.rotation_mode, b.rotation_quaternion = giu[b.name]
    bpy.context.view_layer.update(); X, nz = phu(CAY); L_ = np.concatenate([np.zeros((1, cot + 1)), np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2), 0)]); zd = X[0, 0, 2] - (X[nz - 1, 0, 2] - .012 + cach); jj = np.interp(np.linspace(0, 1, hang + 1) ** 1.15 * zd, X[0, 0, 2] - X[:nz, 0, 2], np.arange(nz)); S = np.stack([np.interp(jj, np.arange(nz), L_[:nz, i]) for i in range(cot + 1)], 1)
    V = lay(X, S).reshape(-1, 3); n = cot + 1; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(hang) for i in range(cot)]; zh = (PB['upperleg01.L'].head.z + PB['upperleg01.R'].head.z) / 2; zs = PB['upperarm01.L'].head.z
    def sua(p, w):
        k = float(m((p.z - zh) / .30)); u = max(0, min(1, (zh - p.z) / .5)); b = float(m((abs(p.x) - .10) / .12) * m((p.z - zs + .10) / .10)) * .45; sd = 'L' if p.x > 0 else 'R'; r = {'spine01': k * .8 * (1 - b), 'spine02': k * .2 * (1 - b), 'clavicle.' + sd: k * b, 'spine04': (1 - k) * (1 - u) * .7, 'root': (1 - k) * (.3 + .7 * u)}; return {a: c for a, c in r.items() if c > 1e-4}
    cho = [sua(Vector(v), None) for v in V]; o = T.trong_so(s, T.vat(s, ten, V, F, mt, min_=1, day=day), True, False, sua); o['ao_choang'] = 1
    def ve_goc(P):   # điểm ở dáng hiện tại -> dáng gốc
        D = {b: np.array(PB[b].matrix @ PB[b].bone.matrix_local.inverted()) for b in {b for w in cho for b in w}}; M = np.stack([sum(c * D[b] for b, c in w.items()) / sum(w.values()) for w in cho]); return np.linalg.solve(M, np.concatenate([P, np.ones((len(P), 1))], 1)[:, :, None])[:, :3, 0]
    o.data.vertices.foreach_set('co', ve_goc(V).astype(np.float32).ravel()); o.data.update()
    def ngoi_(f0, n_, cao):
        sc = s.sc; o.data.shape_keys or o.shape_key_add(name='goc'); K = [f0 + round(n_ * k / 10) for k in range(11)]
        for i, F_ in enumerate(K):
            sc.frame_set(F_); P = lay(phu([cay_(cao)], float(m((F_ - f0) / (.35 * n_))))[0], S).reshape(-1, 3); kb = o.shape_key_add(name=f'ngoi_{i + 1:02d}'); kb.data.foreach_set('co', ve_goc(P).astype(np.float32).ravel())
            for f_, v in (((K[i - 1] if i else f0 - 1), 0.), (F_, 1.), *(((K[i + 1], 0.),) if i < 10 else ())): kb.value = v; kb.keyframe_insert('value', frame=f_)
        for c in o.data.shape_keys.animation_data.action.fcurves:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    s.sau_ngoi = getattr(s, 'sau_ngoi', []) + [ngoi_]; return o
def mu_trum(s, mt, ten='mu_trum', w=.112, cao=.022, tru=.030, sau=.135, day=.004, xuong_=.15, gay=0.):
    """Mũ trùm: ống vải bao đầu, hở mặt, chân mũ phủ lên cổ và vai."""
    bv, c, d = T._dau(s); zt = bv.ray_cast(Vector((0, c.y, c.z + .5)), Vector((0, 0, -1)))[0].z; nv, na, nd = 18, 22, 9; V = []; zc = c.z + .01; H = zt + cao - zc; y0, y1 = c.y - .088 - tru, c.y + sau; zv = c.z - .125 - xuong_ * .55
    for j in range(nv + 1):
        t = j / nv; g_ = max(0, t - .38) / .62 * math.pi / 2; y = y0 + (y1 - y0) * (min(t, .38) if t <= .38 else .38 + .62 * math.sin(g_)); k = max(.0, math.cos(g_)) ** .85 if j < nv else 0; mep = -.016 * math.exp(-(t / .06) ** 2); zv_ = zv - gay * max(0, (t - .30) / .70)   # gay: phần gáy rủ thêm xuống lưng áo
        for i in range(nd): q = 1 - i / nd; zz = zv_ + (zc - zv_) * (1 - q); r = w * k * (1 - .20 * math.sin(q * math.pi / 2)) + .030 * k * max(0, q - .75) * 4 * (1 - .3 * t); V.append(Vector((r + .003 * math.sin(9 * t + 5 * q), y - .030 * q * (1 - t) + .012 * math.sin(q * 7), zz)))
        for i in range(na + 1): f = math.pi * i / na; V.append(Vector(((w * k + mep) * math.cos(f), y + .018 * math.sin(f) * (1 - t) * -1, zc + (H * (k ** .8) + mep) * math.sin(f) + .003 * math.sin(6 * f + 5 * t))))
        for i in range(nd): q = (i + 1) / nd; zz = zv_ + (zc - zv_) * (1 - q); r = w * k * (1 - .20 * math.sin(q * math.pi / 2)) + .030 * k * max(0, q - .75) * 4 * (1 - .3 * t); V.append(Vector((-r - .003 * math.sin(8 * t + 4 * q), y - .030 * q * (1 - t) + .012 * math.sin(q * 7), zz)))
    n = 2 * nd + na + 1; F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nv) for i in range(n - 1)]; za, zb = c.z - .045, zv
    if gay:   # chân mũ nằm ngoài cổ áo, không chìm
        ao_ = T.cay(s, True, False)
        for i_, p in enumerate(V):
            if p.z < c.z - .09 and p.y > c.y - .02:
                h, nn, _, d_ = ao_.find_nearest(p)
                if h and (p - h).dot(nn) < .016: V[i_] = h + nn * .016
    def sua(p, w_): k = max(0, min(1, (p.z - (zb + .03)) / (za - zb - .03))); return {'head': k, 'neck01': (1 - k) * .4, 'spine01': (1 - k) * .6}
    return T.trong_so(s, T.vat(s, ten, V, F, mt, min_=1, day=day), False, True, sua)
def mat_na(s, cao_su, kl, ten='mat_na_tho', loc=True):
    """Mặt nạ thở che nửa mặt dưới: vỏ cao su ôm mặt, hai bầu lọc, van giữa, quai ôm đầu."""
    bv, c, d = T._dau(s, False); A, B = G.moc_mat(s); b = T.khan_mat(s, cao_su, ten, tren=.030, duoi=.082, off=.010, nep=0., mep=.0030); L = Luoi(); z = A.z - .066; y = bv.ray_cast(Vector((0, -.6, z)), Vector((0, 1, 0)))[0].y; L.cyl((0, y - .022, z), .021, .026, 'Y', 32, .004, 1); L.cyl((0, y - .036, z), .015, .008, 'Y', 28, .002, 0); [L.box((0, y - .041, z + q), (.022, .002, .0022), .0006, 1, None, 1) for q in (-.007, 0, .007)]
    for e in (-1, 1):
        p = Vector((e * .043, y + .006, z - .012)); q = Vector((e * .72, -.66, -.20)).normalized(); M = q.to_track_quat('Z', 'Y').to_matrix(); W = Luoi(); W.cyl((0, 0, .012), .026, .030, 'Z', 32, .004, 0); W.cyl((0, 0, .029), .022, .008, 'Z', 32, .002, 1); [W.cyl((.012 * math.cos(a), .012 * math.sin(a), .0335), .0032, .002, 'Z', 10, .0004, 0) for a in np.linspace(0, math.tau, 7)[:-1]]; L.nhap(W, None, M, p)
        for zz, cao_ in ((z + .018, (0, .066, .118, .112, .104, .098)), (z - .020, (0, .000, -.004, .000, .004, .006))): h = [bv.ray_cast(Vector((0, c.y - .02, zz + cao_[k])) + Vector((e * math.sin(R(g)), -math.cos(R(g)), 0)) * .4, -Vector((e * math.sin(R(g)), -math.cos(R(g)), 0)))[0] for k, g in enumerate((62, 80, 100, 124, 150, 178))]; h = [q_ for q_ in h if q_]; L.tube([Vector((q_.x, q_.y, q_.z)) + Vector((q_.x, q_.y - c.y, 0)).normalized() * (.003 + .004 * min(1, i_ / 3)) for i_, q_ in enumerate(h)], .0042, 6, 0)
    o = luoi(s, ten + '_loc', L, cao_su, kl); G.gan_xuong(s, o, 'head'); return b, o
def cung(s, o, xuong):
    """Vật cứng (thép): bỏ trọng số da, gắn trọn vào một xương để không uốn theo người."""
    [o.modifiers.remove(m) for m in [m for m in o.modifiers if m.type == 'ARMATURE']]; o.vertex_groups.clear(); return bo_xuong(s, o, xuong)
def tam(s, ten, mt, tam_, w, h, tron=False, day=.006, off=.010, lang=.6, n=16, ben=None, truoc=True, lo=None, xuong=None, bu=None):
    """Tấm cứng (biển báo, giáp) uốn theo thân; tron=True là hình tròn."""
    bv = T.cay(s, True, True); hg = Vector((0, 1, 0)) if truoc else Vector((0, -1, 0)); hg = Vector((-1 if ben == 'L' else 1, 0, 0)) if ben else hg; V, S_ = [], []; ox = lambda a, b: Vector((tam_[0] + a, 0, tam_[1] + b)) if not ben else Vector((0, tam_[0] + a, tam_[1] + b))
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / n - 1
            if tron: u, v = u * math.sqrt(1 - v * v / 2), v * math.sqrt(1 - u * u / 2)
            p = ox(u * w / 2, v * h / 2); q = bv.ray_cast(p - hg * .7, hg)[0]; S_.append((q - p).dot(hg) if q else None); V.append(p)
    lo_ = min(x for x in S_ if x is not None); D = np.array([x if x is not None else lo_ + .05 for x in S_]).reshape(n + 1, n + 1); tb = np.minimum.accumulate(D, 0).min(); M_ = D.copy()
    for _ in range(30): q = np.pad(M_, 1, 'edge'); M_ = np.minimum(D, (q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]) / 4 * lang + M_ * (1 - lang))
    V = [p + hg * (M_.ravel()[k] - off) for k, p in enumerate(V)]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; F = [f[::-1] for f in F] if (not truoc and not ben) or ben == 'R' else F
    o = T.vat(s, ten, V, F, mt, day=day); 
    if bu:   # đầu bu lông ở bốn góc và giữa hai cạnh
        L = Luoi(); [L.ell(tuple(V[j * (n + 1) + i] - hg * day * .9), (.0135, .0075, .0135) if not ben else (.0075, .0135, .0135), u=12, v=8, k=0) for j in (2, n - 2) for i in (2, n - 2)]; bo_xuong(s, luoi(s, ten + '_bu_long', L, bu), xuong)
    return bo_xuong(s, o, xuong) if xuong else T.trong_so(s, o, True, True, k=24)
def ung(s, quan, mt, cao=.36, phong=.011, ten='ung', co=False):
    """Ủng: nhân ống quần dưới bắp chân, phồng ra; mũi ủng là đôi giày nhuộm cùng chất."""
    if co: s.phu_giay = [q for k, q in s.phu.items() if k.startswith('shoes')]; [(q.data.materials.clear(), q.data.materials.append(mt)) for q in s.phu_giay]; return _ung_tron(s, quan, mt, cao, ten)
    o = T.lop(s, ten, quan, lambda p, w: p.z < cao and p.z > .055, mt, phong, .004, 3); G_ = G.hinh_goc(s, quan); bv = BVHTree.FromPolygons([Vector(p) for p in G_], [tuple(q.vertices) for q in quan.data.polygons]); bm = bmesh.new(); bm.from_mesh(o.data); mep = [v for v in bm.verts if v.is_boundary and v.co.z > cao * .7]
    for v in mep: v.co.z = cao if v.co.z > cao - .05 else v.co.z   # miệng ủng phẳng; ống ủng dày, không in nếp ống quần
    for _ in range(26):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for v in bm.verts:
            h, nn, _, d = bv.find_nearest(v.co, .05)
            if h is not None: k = (v.co - h).dot(nn); v.co += nn * max(0., phong * .55 - k) * .6
    bm.to_mesh(o.data); bm.free(); o.data.update(); s.phu_giay = [q for k, q in s.phu.items() if k.startswith('shoes')]
    for q in s.phu_giay: q.data.materials.clear(); q.data.materials.append(mt)
    return o
def _ung_tron(s, quan, mt, cao, ten):
    """Ống ủng tròn xoay theo dáng chân: ôm bắp, thắt cổ chân có nếp, trùm lên giày, miệng phẳng có viền; ống quần thu vào trong ủng."""
    B = s.rig.data.bones; GI = np.concatenate([G.hinh_goc(s, q) for q in s.phu_giay]); m = lambda t: max(0, min(1, t)) ** 2 * (3 - 2 * max(0, min(1, t))); C = {}
    for sg, sd in ((1, 'L'), (-1, 'R')): P = GI[(GI[:, 0] * sg > 0) & (GI[:, 2] > .066) & (GI[:, 2] < .105)]; C[sg] = (Vector(((P[:, 0].min() + P[:, 0].max()) / 2, P[:, 1].max() - .060, .07)), Vector(B['lowerleg01.' + sd].head_local), (P[:, 0].max() - P[:, 0].min()) / 2, .060)
    print('UNG', {k: (round(v[2], 3), round(v[3], 3)) for k, v in C.items()}, flush=True)
    def bk(z, sg):   # tâm, bán kính ngang, bán kính dọc của ống ủng ở độ cao z
        a, g, rx, ry = C[sg]; t = (z - a.z) / (g.z - a.z); c = a.lerp(g, max(0, t)); u = m((z - .10) / .15); return c, (rx + .007) * (1 - u) + .069 * u, (ry + .007) * (1 - u) + .079 * u
    def nan(v, sg, tru, k):
        c, rx, ry = bk(v.z, sg); d = Vector((v.x - c.x, v.y - c.y)); l = d.length
        if l < 1e-5: return v
        d /= l; r = 1 / math.sqrt((d.x / (rx - tru)) ** 2 + (d.y / (ry - tru)) ** 2); r = l + (r - l) * k; return Vector((c.x + d.x * r, c.y + d.y * r, v.z))
    V, F, n = [], [], 36; Z = [.034, .040, .054, .070, .082, .094, .106, .118, .130, .142, .156, .175, .20, .23, .26, .29, .32]; Z = [z for z in Z if z < cao - .035] + [cao - .026, cao - .018, cao - .016, cao - .004, cao]; VI = [0] * (len(Z) - 5) + [0, 0, .0035, .0040, .0025]
    for sg in (1, -1):
        b = len(V)
        for z, vi in zip(Z, VI):
            c, rx, ry = bk(z, sg); nep = math.exp(-((z - .118) / .030) ** 2)
            for i in range(n):
                a = 2 * math.pi * i / n; tr = max(0., -math.sin(a)); k = 1 + nep * .035 * math.sin(z * 260 + 1.2 * math.cos(a)); V.append(Vector((c.x + math.cos(a) * (rx + vi) * k, c.y + math.sin(a) * (ry + vi) * k - .022 * tr ** 2 * m((.105 - z) / .055), z)))   # mu ủng đổ dần ra trước cho liền với mũi giày
        F += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(len(Z) - 1) for i in range(n)]
    def nang(p, w): sd = 'L' if p.x > 0 else 'R'; k = m((p.z - .062) / .085); return {'foot.' + sd: 1 - k, 'lowerleg02.' + sd: k}
    o = T.trong_so(s, T.vat(s, ten, V, F, mt, min_=1, day=.005), True, False, nang)
    Q = G.hinh_goc(s, quan); gy = quan.data.shape_keys
    for i, p in enumerate(Q):
        if p[2] > cao + .09: continue
        p = Vector(p); k = m((cao + .09 - p.z) / .085); q = nan(p, 1 if p.x > 0 else -1, .010, k); quan.data.vertices[i].co += q - p
        if gy: 
            for kb in gy.key_blocks: kb.data[i].co += q - p
    return o
def ba_lo(s, vai_, da_, kl, cao=.40, rong=.27, sau=.135):
    """Ba lô vải cũ: thân phồng, nắp, túi trước, hai quai, cuộn chăn."""
    bv = T.cay(s, True, False); z0 = T.z_(s, .52); y = max(bv.ray_cast(Vector((x, 1, z)), Vector((0, -1, 0)))[0].y for x in (-.06, 0, .06) for z in (z0 + .12, z0)) + .004; L = Luoi()
    L.box((0, y + sau / 2, z0), (rong, sau, cao), .038, 5, None, 0, taper=None); L.box((0, y + sau / 2 + .004, z0 + cao * .44), (rong * 1.04, sau * 1.10, cao * .20), .030, 5, None, 0); L.box((0, y + sau + .018, z0 - cao * .16), (rong * .72, .050, cao * .42), .020, 4, None, 0); L.box((0, y + sau + .030, z0 - cao * .02), (rong * .76, .040, cao * .13), .012, 3, None, 1)
    for x in (-.075, .075): L.tube([Vector((x, y + sau * 1.10, z0 + cao * .52)), Vector((x, y + sau + .024, z0 + cao * .30)), Vector((x, y + sau + .047, z0 + cao * .02))], .0062, 6, 1); L.box((x, y + sau + .030, z0 + cao * .20), (.026, .006, .020), .002, 2, None, 2)
    L.cyl((0, y + sau * .55, z0 - cao * .56), .052, rong * 1.12, 'X', 30, .012, 1); [L.ring((x, y + sau * .55, z0 - cao * .56), .053, .005, 'X', 30, 6, 2) for x in (-.09, .09)]
    o = luoi(s, 'ba_lo', L, vai_, da_, kl); G.gan_xuong(s, o, 'spine02'); ra = [o]
    for k in (-1, 1): d = T.vai_dinh(s, k * .088); ra.append(T.day_deo(s, f'quai_{"L" if k > 0 else "R"}', da_, [(k * .070, y + .01, z0 + cao * .42), tuple(d), (k * .100, -.13, T.z_(s, .72)), (k * .128, -.10, T.z_(s, .50)), (k * .150, .03, z0 - cao * .30), (k * .10, y + .01, z0 - cao * .36)], .017, .005, 80, neo=8))
    return ra
def tui_deo(s, vai_, da_, kl, ben=1, w=.24, h=.18, sau=.075, dau=None, ten='tui_deo', goc=17, ra=.045, cao=1.0):
    """Túi đeo chéo ép vào sau hông (tay buông không chạm), quai qua vai đối diện; goc = độ chếch từ lưng sang bên, dau = vật liệu dấu cộng (túi y tế)."""
    bv = T.cay(s, True, False); g = R(goc) * ben; Nn, U = Vector((math.sin(g), math.cos(g), 0)), Vector((math.cos(g), -math.sin(g), 0)); z = cao / s.rig.scale.x; tam_ = Vector((ben * ra, .02, z)); xa = max((h_[0] - tam_).dot(Nn) for a in (-.45, -.2, 0, .2, .45) for b in (-.45, -.15, .15, .45) for h_ in [bv.ray_cast(tam_ + U * (a * w) + Vector((0, 0, b * h)) + Nn * .6, -Nn)] if h_[0]); c = tam_ + Nn * (xa + .014 + sau / 2)
    L = Luoi(); L.box((0, 0, 0), (w, sau, h), .016, 4, None, 0); L.box((0, .004, h * .26 + .010), (w * 1.05, sau * 1.08, h * .52), .014, 4, None, 0); [L.box((q, sau * .56, h * .06), (.020, .006, .034), .002, 2, None, 2) for q in (-w * .30, w * .30)]
    if dau: [L.box((0, sau * .55 + .004 + e, h * .27), (a, .004, b), .001, 1, None, 3) for a, b, e in ((.060, .020, 0), (.020, .060, .0005))]
    L.v = [c + U * v[0] + Nn * v[1] + Vector((0, 0, v[2])) for v in L.v]; o = luoi(s, ten, L, vai_, da_, kl, dau or kl); o['tui'] = 1; G.gan_xuong(s, o, 'root'); d = T.vai_dinh(s, -ben * .108); goc_ = lambda e: c + U * (e * ben * w * .47) - Nn * (sau * .30) + Vector((0, 0, h * .44))
    zh = goc_(1).z; hong_ = bv.ray_cast(Vector((ben, -.01, zh + .02)), Vector((-ben, 0, 0)))[0]; q = T.day_deo(s, ten + '_quai', da_, [tuple(goc_(1)), (hong_.x, .02, zh + .015), (ben * .10, -.14, T.z_(s, .42)), (-ben * .074, -.13, T.z_(s, .80)), tuple(d), (-ben * .062, .12, T.z_(s, .76)), (-ben * .010, .13, T.z_(s, .42)), tuple(goc_(-1))], .014, .004, 100, neo=9); T.ngoai_ao(s, q, .003); return o, q
def cam(s, sd, L, ten, *mt, dat=None, nghieng=(0, 0, 0), goc=32):
    """Vật xách tay: gốc lưới là lòng nắm tay, giữ phương thẳng đứng; lúc ngồi đặt xuống chỗ `dat`."""
    o = luoi(s, ten, L, *mt, goc=goc); o.parent = s.rig; c = o.constraints.new('COPY_LOCATION'); c.name = 'cam_tay'; c.target = s.rig; c.subtarget = f'finger3-1.{sd}'; s.nam = {**getattr(s, 'nam', {}), sd: 1.}; M_ = Euler([R(x) for x in nghieng]).to_matrix(); dat = (dat[0], dat[1], .0005 - min((M_ @ v.co).z for v in o.data.vertices)) if dat and dat[2] is None else dat; o['dat'] = dat or (0, 0, 0)   # cao độ để trống thì tự hạ cho điểm thấp nhất chạm sàn
    for f, v in ((1, 1.), (330, 1.), (331, 0.)): c.influence = v; c.keyframe_insert('influence', frame=f)
    o.location = dat or (0, 0, 0); o.rotation_euler = (0, 0, 0); o.keyframe_insert('rotation_euler', frame=1); o.keyframe_insert('rotation_euler', frame=330); o.rotation_euler = [R(x) for x in nghieng]; o.keyframe_insert('rotation_euler', frame=331); [setattr(k, 'interpolation', 'CONSTANT') for q in o.animation_data.action.fcurves for k in q.keyframe_points]; o.rotation_euler = (0, 0, 0); return o
def kep(s, o, sd, vao=.024, lech=0.):
    """Tờ giấy, tấm ảnh kẹp giữa các ngón và ngón cái suốt clip: gắn cứng vào bàn tay. Lưới: mặt có hình về +X, mép trên ở z = 0, giữa ở y = 0. Gọi sau dang(N); vao = phần giấy nằm dưới ngón."""
    [o.constraints.remove(c) for c in list(o.constraints)]; o.animation_data_clear(); rig = s.rig; pb = rig.pose.bones; bpy.context.view_layer.update(); mw = rig.matrix_world; W = lambda i, j, d: mw @ (pb[f'finger{i}-{j}.{sd}'].tail if d else pb[f'finger{i}-{j}.{sd}'].head)
    dinh = [W(i, 3, True) for i in (2, 3, 4)]; goc_ = [W(i, 2, True) for i in (2, 3, 4)]; ds = sum(dinh, Vector()) / 3; doc = (ds - sum(goc_, Vector()) / 3).normalized(); ngang = (dinh[0] - dinh[2]); ngang = (ngang - doc * ngang.dot(doc)).normalized(); n = doc.cross(ngang).normalized(); tay = mw @ pb['wrist.' + sd].tail; cai = W(1, 3, True); n = n if (cai - ds).dot(n) > 0 else -n   # n: từ ngón sang phía ngón cái
    mk = [m for m in s.body.modifiers if m.type == 'MASK' and m.show_viewport]; [setattr(m, 'show_viewport', False) for m in mk]; e = s.body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; bw = s.body.matrix_world; X = [bw @ v.co for v in e.vertices[:13380]]; [setattr(m, 'show_viewport', True) for m in mk]
    gan = [(p - ds).dot(n) for p in X if abs((p - ds).dot(ngang)) < .035 and -vao < (p - ds).dot(doc) < .012 and -.02 < (p - ds).dot(n) < .016]; mat = max(gan); x = -n; z = -doc; y = z.cross(x); M = Matrix((x, y, z)).transposed(); tren = ds + n * (mat + .0006) - doc * vao + ngang * lech
    # ngón cái: giải góc ba đốt để đầu ngón tì vào mặt trong tờ giấy
    B = rig.data.bones; T3 = [f'finger1-{j}.{sd}' for j in (1, 2, 3)]; cha = B[T3[0]].parent; g0 = pb[cha.name].matrix @ cha.matrix_local.inverted(); q0 = [pb[t].rotation_quaternion.copy() for t in T3]; iv = mw.inverted(); dich = iv @ (ds + n * (mat + .0105) - doc * (vao * .30) + ngang * .012); r0 = [B[t].matrix_local for t in T3]
    def dau_(g):
        m = g0
        Q = [q0[0] @ Euler((g[0], g[1], g[2])).to_quaternion(), q0[1] @ Euler((g[3], 0, g[4])).to_quaternion(), q0[2] @ Euler((g[5], 0, g[6])).to_quaternion()]
        for k in range(3): m = m @ r0[k] @ Q[k].to_matrix().to_4x4() @ (r0[k].inverted() if k < 2 else Matrix())
        return m @ Vector((0, B[T3[2]].length, 0)), Q
    can = lambda g: (dau_(g)[0] - dich).length * 100 + .25 * sum(a * a for a in g); g = [0.] * 7; tot = can(g); b_ = .30
    while b_ > .004:
        tien = False
        for k in range(7):
            for d in (b_, -b_):
                h = list(g); h[k] = max(-1.0, min(1.0, h[k] + d)); c = can(h)
                if c < tot - 1e-6: g, tot, tien = h, c, True
        if not tien: b_ *= .5
    Q = dau_(g)[1]; s.ngon_kep = {**getattr(s, 'ngon_kep', {}), sd: dict(zip(T3, Q))}; [setattr(pb[t], 'rotation_quaternion', q) for t, q in zip(T3, Q)]
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'wrist.' + sd; bpy.context.view_layer.update(); o.matrix_world = Matrix.Translation(tren) @ M.to_4x4() @ Matrix.Diagonal((*mw.to_scale(), 1)); o['cam_cung'] = 1; bpy.context.view_layer.update()
    print('KEP', o.name, 'đầu ngón cái cách đích (mm)', round((dau_(g)[0] - dich).length * 1000, 1), 'góc (độ)', [round(math.degrees(a)) for a in g], flush=True); return o
def long_thu(s, o, xuong, n=5200, dai=.028, mau=(.30, .235, .165), seed=4, ten='long_thu', chi=None):
    """Lông thú từng sợi trên mặt một vật gắn xương."""
    G_ = np.random.default_rng(seed); me = o.data; P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); Tg = np.array([(q.vertices[0], q.vertices[i], q.vertices[i + 1]) for q in me.polygons for i in range(1, len(q.vertices) - 1)]); A, B, C = P[Tg[:, 0]], P[Tg[:, 1]], P[Tg[:, 2]]; nr = np.cross(B - A, C - A); ar = np.linalg.norm(nr, axis=1); nr /= ar[:, None] + 1e-12; tb = P.mean(0); nr *= np.sign(((A - tb) * nr).sum(1))[:, None] + 1e-9; k = G_.choice(len(Tg), n, p=ar / ar.sum()); u, v = np.sqrt(G_.random(n)), G_.random(n); X = (1 - u)[:, None] * A[k] + (u * (1 - v))[:, None] * B[k] + (u * v)[:, None] * C[k]; Z = nr[k]
    if chi: ok = np.array([chi(p) for p in X]); X, Z = X[ok], Z[ok]; n = len(X)
    D = Z + np.array([0, 0, -.45]) + G_.normal(0, .30, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; l = dai * G_.uniform(.55, 1.2, n); pt = 5; Q = np.zeros((n, pt, 3)); p = X.copy()
    for j in range(pt): Q[:, j] = p; D[:, 2] -= .16; D /= np.linalg.norm(D, axis=1)[:, None]; p = p + D * (l / (pt - 1))[:, None]
    return bo_xuong(s, T._soi(s, ten, Q, mau, .00034, .6), xuong)
def mu_kinh(s, kinh_, vo, kl, cs, r=.158, ten='mu_kinh'):
    """Mũ kính tròn của thợ mỏ Mặt Trăng: bầu kính hơi cao, vòng khóa, nắp sau có đèn và hai đầu nối ống khí, cổ xếp cao su nối kín xuống vai giáp."""
    c = T._dau(s)[1]; tm = Vector((0, c.y - .006, c.z + .004)); n, m, cz = 40, 22, 1.16; za = tm.z - r * .80 * cz; V, F = [], []; s.mu_kinh = True
    def P(a, e, them=0.): return tm + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e) * cz)) * (r + them)
    for j in range(m + 1):
        e = math.asin(-.80) + (math.pi / 2 - math.asin(-.80)) * j / m
        for i in range(n): V.append(P(i / n * math.tau, e))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]; b = T.vat(s, ten + '_bau', V, F, kinh_); bo_xuong(s, b, 'neck01'); L = Luoi(); rr = r * .60; L.ring((tm.x, tm.y, za), rr + .012, .012, 'Z', 48, 12, 0); L.ring((tm.x, tm.y, za - .019), rr + .017, .010, 'Z', 48, 12, 1); [L.cyl((tm.x + (rr + .026) * math.cos(a), tm.y + (rr + .026) * math.sin(a), za - .009), .007, .030, 'Z', 14, .002, 1) for a in np.linspace(0, math.tau, 9)[:-1] + .39]
    Vb = []; nb, mb = 26, 14
    for j in range(mb + 1):
        for i in range(nb + 1): Vb.append(P(R(104 + 152 * i / nb), R(-50 + 128 * j / mb), .006))
    L.raw(Vb, [(j * (nb + 1) + i, j * (nb + 1) + i + 1, (j + 1) * (nb + 1) + i + 1, (j + 1) * (nb + 1) + i) for j in range(mb) for i in range(nb)], 0); s.noi_khi = []
    for e_ in (-1, 1):
        p = tm + Vector((e_ * (r + .004), .020, .040)); L.cyl(tuple(p), .024, .030, 'X', 26, .005, 1); L.cyl((p.x + e_ * .004, p.y - .030, p.z), .015, .036, 'Y', 22, .003, 1); L.cyl((p.x + e_ * .004, p.y - .050, p.z), .012, .004, 'Y', 22, .001, 2); q = P(R(180 - 34 * e_), R(-24)); L.cyl((q.x, q.y + .006, q.z), .017, .034, 'Y', 22, .003, 1); s.noi_khi.append(q + Vector((0, .018, 0)))
    den = _giu(G.vl(s, 'den_mu', (1, .78, .45), .4)); b_ = den.node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value = (1, .72, .36, 1); b_.inputs['Emission Strength'].default_value = 5.; o = luoi(s, ten + '_khung', L, vo, kl, den); bo_xuong(s, o, 'neck01'); vai_giap(s, Vector((tm.x, tm.y, za - .026)), rr + .014, vo, kl, cs); return b, o
def vai_giap(s, v0, rv, vo, kl, cs, off=.015):
    """Vai giáp kiểu áo thợ lặn: tấm thép ôm vai, ngực trên và lưng trên quanh cổ, phủ quá cổ áo chữ V; cổ xếp cao su nối kín lên vòng mũ (v0, bán kính rv)."""
    bv = T.cay(s, True, False); c = s.rig.data.bones['neck01'].head_local; Q = Vector((0, v0.y, c.z - .105)); n, J = 64, 26; A = np.arange(n) / n * math.tau; D = np.zeros((n, J + 1)); U = np.linspace(0, 1, J + 1); H = np.zeros((n, J + 1, 3)); vong = np.array([[v0.x + rv * math.sin(a), v0.y - rv * math.cos(a), v0.z] for a in A]); t0 = np.zeros(n)
    for i, a in enumerate(A):
        d = Vector(vong[i]) - Q; t0[i] = d.length; e0 = math.atan2(d.z, math.hypot(d.x, d.y)); k = math.sin(a) ** 2; e1 = R(24) * k + (1 - k) * (R(-16) if math.cos(a) > 0 else R(-4))
        for j, u in enumerate(U):
            e = e0 + (e1 - e0) * u; h = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); H[i, j] = h; q = bv.ray_cast(Q + h * .6, -h, .6); D[i, j] = (.6 - q[3] if q[0] else 0.) + off
    m = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); w = m(U / .30)[None]; D = np.where(U[None] < .30, np.minimum(D, t0[:, None] * 1.02 + (D.max(1) - t0)[:, None] * w), D); E = D.copy()
    for _ in range(2): X = np.concatenate([E[:, :1], E, E[:, -1:]], 1); E = np.max([np.roll(X, a, 0)[:, 1 + b: 1 + b + J + 1] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0)
    for _ in range(9): X = np.concatenate([E[:, :1], E, E[:, -1:]], 1); E = (np.roll(E, 1, 0) + np.roll(E, -1, 0) + X[:, :-2] + X[:, 2:] + 2 * E) / 6
    E = np.maximum(E, D - off + .006); E = t0[:, None] * (1 - w) + E * w; co = 9
    def mat(E_, a, b): return [(np.array(Q) + H[i, j] * E_[i, j]) for j in range(a, b) for i in range(n)], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(b - a - 1) for i in range(n)]
    Vx = []; ng = 5; uu = np.linspace(0, co, ng * 6 + 1)
    for u in uu:
        j = min(int(u), J - 1); f = u - j; r_ = (E[:, j] * (1 - f) + E[:, j + 1] * f) + .0050 * math.sin(u / co * ng * math.tau) * min(1, u * 2, (co - u) * 2); h = H[:, j] * (1 - f) + H[:, j + 1] * f; h /= np.linalg.norm(h, axis=1)[:, None]; Vx += list(np.array(Q) + h * r_[:, None])
    Fx = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(uu) - 1) for i in range(n)]; o = T.vat(s, 'co_xep', Vx, Fx, cs, day=.003); nv = {i: 1 - m((i // n) / (len(uu) - 1)) for i in range(len(Vx))}; T.trong_so(s, o, True, False, k=14)
    ga = o.vertex_groups.get('neck01') or o.vertex_groups.new(name='neck01')
    for v in o.data.vertices:
        k = float(nv[v.index])
        for g in list(v.groups): o.vertex_groups[g.group].add([v.index], g.weight * (1 - k), 'REPLACE')
        ga.add([v.index], k, 'ADD')
    Vg, Fg = mat(E, co - 1, J + 1); Fg = [f[::-1] for f in Fg]; g_ = T.vat(s, 'vai_giap', Vg, Fg, vo, day=.004); T.trong_so(s, g_, True, False, k=30); L = Luoi(); pt = lambda j, them: [tuple(np.array(Q) + H[i % n, j] * (E[i % n, j] + them)) for i in range(n + 1)]; L.tube(pt(co - 1, .003), .0075, 12, 0); L.tube(pt(J, .002), .0060, 12, 0)
    for i in range(3, n, 8): p = np.array(Q) + H[i, J - 2] * (E[i, J - 2] + .003); h = H[i, J - 2]; ax = 'XYZ'[int(np.argmax(np.abs(h)))]; L.cyl(tuple(p), .0075, .010, ax, 14, .002, 0)
    v_ = luoi(s, 'vai_giap_vien', L, kl); T.trong_so(s, v_, True, False, k=30); return g_
def doi_bo(s, BO, tat_mask=()):
    """Nhiều bộ đồ trên một người: thuộc tính trang_phuc trên bộ xương bật/tắt từng món. BO = {số: [vật]}."""
    s.rig['trang_phuc'] = 1; s.rig.id_properties_ui('trang_phuc').update(min=1, max=max(BO)); dem = {}
    for i, L in BO.items(): [dem.setdefault(o.name, (o, set()))[1].add(i) for o in L]
    def lai(vat, thuoc, bieu):
        d = vat.driver_add(thuoc).driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'b'; v.targets[0].id = s.rig; v.targets[0].data_path = '["trang_phuc"]'; d.expression = bieu
    for o, S_ in dem.values():
        if S_ != set(BO): [lai(o, t, f'b not in ({",".join(map(str, sorted(S_)))},)') for t in ('hide_render', 'hide_viewport')]
    for i, ten in tat_mask: m = s.body.modifiers[ten]; [lai(m, t, f'b in ({",".join(map(str, i))},)') for t in ('show_render', 'show_viewport')]
    s.BO = BO
    def mac(i): s.rig['trang_phuc'] = i; s.rig.update_tag(); s.sc.frame_set(s.sc.frame_current); bpy.context.view_layer.update()
    mac(1); return mac
def gang_ho(s, mt, ten='gang_ho', day=.0022, rach=0):
    """Găng cụt ngón, mép rách; rach = số lỗ thủng mỗi bàn tay (mu tay, khớp ngón)."""
    G_ = random.Random(5); o = T.lop(s, ten, s.body, lambda p, w: sum(x for k, x in w.items() if k.startswith(('wrist', 'metacarpal'))) + sum(x for k, x in w.items() if k.startswith('finger') and '-1.' in k) > .5 + .25 * (G_.random() - .5) or (sum(x for k, x in w.items() if k.startswith('lowerarm02')) > .9 and False), mt, day, .0014, 0, 2)
    if rach:
        import bmesh, chuyen_dong as CD
        B = s.rig.data.bones; tam_ = []
        for sd in 'LR':
            for i, u, r in ((2, .10, .0085), (4, -.45, .0070), (3, -.95, .0110), (5, .30, .0060), (2, -1.35, .0065))[:rach]:
                b = B[f'finger{i}-1.{sd}']; d = b.tail_local - b.head_local; mu = -CD.ngon_truc(s, 3, sd).cross((B['finger3-1.' + sd].tail_local - B['finger3-1.' + sd].head_local).normalized()).normalized(); tam_.append((b.head_local + d * u + mu * .012, r))
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); xoa = set()
        for c, r in tam_:
            f0 = min(bm.faces, key=lambda f: (f.calc_center_median() - c).length); c0 = f0.calc_center_median(); xoa |= {f for f in bm.faces if (f.calc_center_median() - c0).length < r * G_.uniform(.8, 1.2)} | {f0}
        print('GANG RACH', len(xoa), len(bm.faces), flush=True); bmesh.ops.delete(bm, geom=list(xoa), context='FACES'); bm.to_mesh(o.data); bm.free()
    return o
def bang_tay(s, mt, mt_dau, sd='L', cao=.055):
    """Băng tay trên bắp tay, dấu cộng ở mặt ngoài."""
    B = s.rig.data.bones; a, b = B['upperarm01.' + sd].head_local, B['lowerarm01.' + sd].head_local; bv = T.cay(s, True, True); tr = (b - a).normalized(); c = a.lerp(b, .55); u = tr.cross(Vector((0, 1, 0))).normalized(); v = tr.cross(u); V = []; n, m = 34, 4
    def mat_(g, t, off): q = u * math.cos(g) + v * math.sin(g); p0 = c + tr * t; h = bv.ray_cast(p0 + q * .10, -q)[0]; return p0 + q * (((h - p0).length if h else .055) + off)
    for j in range(m + 1): V += [mat_(i / n * math.tau, (j / m - .5) * cao, .003) for i in range(n)]
    o = T.trong_so(s, T.vat(s, 'bang_tay', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], mt, day=.0015)); ng = max(range(72), key=lambda k: (lambda q: (q.x if sd == 'L' else -q.x) - .55 * q.y)(u * math.cos(k / 72 * math.tau) + v * math.sin(k / 72 * math.tau))) / 72 * math.tau; V, F = [], []
    for w, h in ((.030, .010), (.010, .030)):
        b0 = len(V); V += [mat_(ng + (i / 6 - .5) * w / .050, (j / 6 - .5) * h, .0058 + (.0002 if w < h else 0)) for j in range(7) for i in range(7)]; F += [(b0 + j * 7 + i, b0 + j * 7 + i + 1, b0 + (j + 1) * 7 + i + 1, b0 + (j + 1) * 7 + i) for j in range(6) for i in range(6)]
    return o, T.trong_so(s, T.vat(s, 'dau_cong', V, F, mt_dau))
def chia_khoa(s, kl, dong, ben=-1, ra=0.):
    """Chùm chìa khóa lớn treo cạp quần."""
    bv = T.cay(s, True, False); z = T.z_(s, .06); p = bv.ray_cast(Vector((ben * .115, -1, z)), Vector((0, 1, 0)))[0] + Vector((0, -.012 - ra, 0)); L = Luoi(); G_ = random.Random(3); L.ring(tuple(p + Vector((0, 0, -.030))), .030, .0026, 'Y', 40, 8, 0); L.tube([p + Vector((0, .006, .030)), p + Vector((0, -.002, .012)), p + Vector((0, 0, -.001))], .0035, 8, 0)
    for i in range(9):
        g = R(-26 + 6.5 * i); M = Euler((R(G_.uniform(-9, 9)), g, R(G_.uniform(-14, 14)))).to_matrix(); q = p + Vector((math.sin(-g) * .030, -.003 + .0022 * (i % 3), -.030 - math.cos(g) * .030)); l = G_.uniform(.055, .078); W = Luoi(); k = i % 2; W.ring((0, 0, -.012), .010, .0024, 'Y', 24, 6, k); W.cyl((0, 0, -.022 - l / 2), .0026, l, 'Z', 12, .0006, k); [W.box((.006, 0, -.022 - l + .005 + .008 * a), (.011, .0028, .0045), .0005, 1, None, k) for a in range(2 + i % 2)]; L.nhap(W, None, M, q)
    return bo_xuong(s, luoi(s, 'chum_chia_khoa', L, kl, dong), 'root')
