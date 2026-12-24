"""Đồ dùng chung cho sinh vật: vật liệu da, mắt có mí, răng, vuốt, lưỡi, người mốc so cỡ."""
from nen_sv import *
from khung import Nut
def _tt(n, ten, ve=False): q = n.N.new('ShaderNodeAttribute'); q.attribute_name = ten; return q.outputs['Vector' if ve else 'Fac']
def _vor(n, v, sc, f='DISTANCE_TO_EDGE', ra='Distance', rd=1.): q = n.N.new('ShaderNodeTexVoronoi'); q.feature = f; n._v(q, q.inputs.find('Scale'), sc); q.inputs['Randomness'].default_value = rd; n.K.new(v, q.inputs['Vector']); return q.outputs[ra]
def _keo(n, v, k): q = n.N.new('ShaderNodeVectorMath'); q.operation = 'MULTIPLY'; n.K.new(v, q.inputs[0]); q.inputs[1].default_value = k; return q.outputs[0]
def _meo(n, v, sc, am):
    a = n.N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = sc; a.inputs['Detail'].default_value = 3; n.K.new(v, a.inputs['Vector']); b = n.N.new('ShaderNodeVectorMath'); b.operation = 'MULTIPLY_ADD'; n.K.new(a.outputs['Color'], b.inputs[0]); b.inputs[1].default_value = (am,) * 3; b.inputs[2].default_value = (-am / 2,) * 3; c = n.N.new('ShaderNodeVectorMath'); n.K.new(b.outputs[0], c.inputs[0]); n.K.new(v, c.inputs[1]); return c.outputs[0]
def vl_da(D, ten, lung, suon, bung, van, vay=.06, to=.17, u=1., bun=(.10, .075, .05), cao_bun=.35, soc=0., nham=.66, mieng=(.30, .085, .075), nhan=1., hat=0., nut=1.):
    """Da vảy: lưng–sườn–bụng, vệt sẫm, vảy hai cỡ, nếp nhăn, bụi đọng khe, bùn dưới chân. u = cỡ con vật (m) để đổi tần số."""
    n = Nut(D, ten); p = _tt(n, 'nghi', True); n.pos = p; sp = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(p, sp.inputs[0]); x, y, z = sp.outputs; hoc = _tt(n, 'hoc'); lg = _tt(n, 'lung'); mi = _tt(n, 'mieng'); vt = _tt(n, 'vay_to'); se = _tt(n, 'seo'); nh = _tt(n, 'nhan')
    pm = _meo(n, p, 1.2 / vay / 6, vay * 1.1); e1 = _vor(n, pm, 1 / vay); c1 = _vor(n, pm, 1 / vay, 'F1', 'Color'); q1 = n.N.new('ShaderNodeSeparateColor'); n.K.new(c1, q1.inputs[0]); e2 = _vor(n, _meo(n, p, 1 / to, to * .5), 1 / to); c2 = _vor(n, _meo(n, p, 1 / to, to * .5), 1 / to, 'F1', 'Color'); q2 = n.N.new('ShaderNodeSeparateColor'); n.K.new(c2, q2.inputs[0])
    v1 = n.buoc(e1, .0, .20); v2 = n.buoc(e2, .0, .16); lo = n.nhieu(p, 1.1 / u, 4, .6); vu = n.nhieu(p, 5.5 / u, 4, .6); mi_ = n.nhieu(p, 60 / u, 3, .6)
    nep = n.nhieu(_keo(n, _meo(n, p, 2.2 / u, .30 * u), (3., 9., 9.)), 1.6 / u, 3, .5); nep = n.buoc(n.ab(n.sub(nep, .5)), .0, .07)   # rãnh nhăn: 0 ở đáy nếp
    t = n.add(lg, n.mul(n.sub(vu, .5), .55)); col = n.tron(n.buoc(t, .18, .48), bung, suon); col = n.tron(n.buoc(t, .52, .92), col, lung)
    dom = n.mul(n.buoc(n.add(n.nhieu(_keo(n, _meo(n, p, 1.4 / u, .5 * u), (.35, 1.6, .5) if soc else (1, 1, 1)), 1.7 / u, 3, .55), n.mul(lo, .25)), .60, .70), n.buoc(lg, .30, .70)); col = n.tron(n.mul(dom, .80), col, van)
    lech = n.add(n.mul(q1.outputs[0], .20), n.mul(n.mul(q2.outputs[0], vt), .30)); hsv = n.N.new('ShaderNodeHueSaturation'); n.K.new(col, hsv.inputs['Color']); n.K.new(n.add(n.add(.76, lech), n.mul(n.sub(lo, .5), .5)), hsv.inputs['Value']); col = hsv.outputs[0]
    kh = n.mul(n.sub(1., n.mul(n.sub(1., v1), .50 * nut)), n.sub(1., n.mul(n.mul(n.sub(1., v2), vt), .60 * nut))); kh = n.mul(kh, n.sub(1., n.mul(n.mul(n.sub(1., nep), nh), .45 * min(1., nut * 1.2)))); toi = n.mul(kh, n.buoc(hoc, .0, .75, .34, 1.)); m = n.N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1; n.K.new(col, m.inputs[6]); r = n.N.new('ShaderNodeCombineColor'); [n.K.new(toi, r.inputs[i]) for i in range(3)]; n.K.new(r.outputs[0], m.inputs[7]); col = m.outputs[2]
    bui = n.mul(n.buoc(vu, .45, .70), n.mul(n.buoc(lg, .55, .95), .30)); col = n.tron(bui, col, tuple(min(1, a * 2.2 + .05) for a in bun)); b_ = n.buoc(n.add(z, n.mul(n.sub(vu, .5), cao_bun * .9)), cao_bun * .15, cao_bun, 1, 0); col = n.tron(n.mul(b_, .78), col, bun)
    col = n.tron(n.mul(se, .75), col, tuple(min(1, a * 1.5 + .06) for a in suon)); col = n.tron(mi, col, n.tron(n.buoc(vu, .3, .7), mieng, tuple(a * .55 for a in mieng)))
    nong = n.sub(1., n.mul(mi, .85)); cao = n.mul(n.add(n.add(n.mul(v1, n.sub(1., n.mul(vt, .6))), n.mul(n.mul(v2, vt), 1.9)), n.add(n.mul(n.mul(nep, nh), 1.5 * nhan), n.mul(mi_, .35))), n.mul(nong, n.sub(1., n.mul(se, .7)))); rg = n.add(n.mul(n.sub(1., mi), n.add(nham, n.mul(n.sub(vu, .5), .25))), n.mul(mi, .30))
    n.p.inputs['Specular IOR Level'].default_value = .38; return n.xong(D, col, rg, noi=cao, cao=vay * .30)
def to_da(c, lung=None, mieng=None, vay_to=None, seo=None, nhan=None, o=None):
    """Thuộc tính tô da: hàm (P, N) → 0..1; thiếu thì dùng mặc định theo pháp tuyến."""
    o = o or c.o; me = o.data; P, N = c.P, c.N; n = len(P); E_ = c.E_; d = dict(lung=lung or (lambda P, N: .5 + .5 * N[:, 2]), mieng=mieng, vay_to=vay_to, seo=seo, nhan=nhan)
    for k, f in d.items(): X = f(P, N) if f else np.zeros(n); X = np.clip(X, 0, 1).astype(F32); X = lang(n, E_, X, 6 if k == 'lung' else 1); tt(me, k, X)
def cung_tt(o, **kw):
    """Phụ kiện dùng chung vật liệu da: gán thuộc tính hằng."""
    me = o.data; tt(me, 'nghi', diem_(me)); n = len(me.vertices)
    for k, v in dict(dict(hoc=1., lung=.6, mieng=0., vay_to=0., seo=0., nhan=.3), **kw).items(): tt(me, k, np.full(n, v, F32))
def vl_mat(D, ten, mong=(.55, .30, .05), khe=True, trang=(.10, .075, .05), sang=0.):
    n = Nut(D, ten); q = n.N.new('ShaderNodeAttribute'); q.attribute_name = 'mat_uv'; s_ = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(q.outputs['Vector'], s_.inputs[0]); u, v, w = s_.outputs; r = n.m_('SQRT', n.add(n.mul(u, u), n.mul(v, v))); g = n.m_('ARCTAN2', v, u); tia = n.nhieu(n.ghep(n.mul(g, 5.), n.mul(r, 1.5), 0.), 3.2, 3, .7)
    pu = n.m_('SQRT', n.add(n.mul(n.mul(u, 1 / .13), n.mul(u, 1 / .13)), n.mul(n.mul(v, 1 / .46), n.mul(v, 1 / .46)))) if khe else n.mul(r, 1 / .22); m = n.tron(n.buoc(tia, .3, .7), tuple(a * .35 for a in mong), mong); m = n.tron(n.buoc(r, .20, .62), m, tuple(a * .30 for a in mong)); m = n.tron(n.buoc(r, .60, .70), m, trang); den = n.buoc(pu, .92, 1.06, 1, 0); m = n.tron(den, m, (.002, .002, .002)); truoc = n.gt(w, 0.); m = n.tron(truoc, trang, m)
    n.p.inputs['Coat Weight'].default_value = 1.; n.p.inputs['Coat Roughness'].default_value = .02
    if sang: return n.xong(D, m, .12, mau_sang=mong, sang=n.mul(n.mul(n.buoc(r, .15, .70, 1, 0), n.sub(1., den)), truoc), gia=(sang,) * 3) if False else _phat(n, D, m, mong, n.mul(n.mul(n.buoc(r, .15, .75, 1, 0), n.sub(1., den)), truoc), sang)
    return n.xong(D, m, .12)
def _phat(n, D, m, mong, f, k): n.K.new(n.mul(f, k), n.p.inputs['Emission Strength']); n.p.inputs['Emission Color'].default_value = (*mong, 1); return n.xong(D, m, .12)
def mat(c, i, tam, huong, r, xg_dau, vl, vl_mi, mo=(26, -30), len_=(0, 0, 1), day=1.10):
    """Mắt cầu + hai mí vỏ mỏng quay quanh trục ngang mắt (xương mi_tren_i, mi_duoi_i)."""
    w = Vector(huong).normalized(); u = Vector(len_).cross(w).normalized(); v = w.cross(u); tam = Vector(tam); L = Luoi(); nu, nv = 28, 16
    vs = [tam + (w * math.cos(math.pi * j / nv) + (u * math.cos(math.tau * k / nu) + v * math.sin(math.tau * k / nu)) * math.sin(math.pi * j / nv)) * r for j in range(nv + 1) for k in range(nu)]; L.raw(vs, [[j * nu + k, j * nu + (k + 1) % nu, (j + 1) * nu + (k + 1) % nu, (j + 1) * nu + k] for j in range(nv) for k in range(nu)], 0)
    o = c.gan(f'mat_{i}', L, xg_dau, vl, goc=0); P = diem_(o.data) - np.array(tam); tt(o.data, 'mat_uv', np.stack([P @ np.array(a) / r for a in (u, v, w)], 1))
    for ten, t0, t1 in (('mi_tren', mo[0], 112), ('mi_duoi', mo[1], -112)):
        L = Luoi(); n, m = 18, 9; vs = []
        for lop, rr in ((0, r * day), (1, r * 1.012)):
            for j in range(m + 1):
                a = R(t0 + (t1 - t0) * j / m)
                for k in range(n + 1): b = R(-100 + 200 * k / n); vs.append(tam + ((w * math.cos(a) + v * math.sin(a)) * math.cos(b) + u * math.sin(b)) * (rr + (r * .05 if j == 0 and lop == 0 else 0)))
        N_ = (n + 1); fs = [[l * N_ * (m + 1) + j * N_ + k + d for d in ((0, 1, N_ + 1, N_) if (l == 0) == (t0 > 0) else (0, N_, N_ + 1, 1))] for l in (0, 1) for j in range(m) for k in range(n)]; B0 = N_ * (m + 1); fs += [[k, k + 1, B0 + k + 1, B0 + k] if t0 < 0 else [k, B0 + k, B0 + k + 1, k + 1] for k in range(n)]; L.raw(vs, fs, 0); xg = f'{ten}_{i}'; c.xuong(xg, tam, tam + w * r * 1.6, xg_dau); q = c.gan(f'{ten}_{i}', L, xg, vl_mi, goc=60); cung_tt(q, lung=.75, hoc=.85, nhan=.8)
    c.tq[f'mi_{i}'] = u.copy()
def chop(c, D, i, k):
    """k 0 mở – 1 nhắm."""
    u = c.tq[f'mi_{i}']; b = c.B[f'mi_tren_{i}'][2]; D[f'mi_tren_{i}'] = D[b] @ Matrix.Rotation(R(40 * k), 3, u); D[f'mi_duoi_{i}'] = D[b] @ Matrix.Rotation(R(-16 * k), 3, u)
def nhon(L, P, d, r, dai, cong, k=0, dep=1., n=7, m=8, canh=None):
    """Răng, vuốt, gai: nón cong về phía `cong` (vectơ), gốc tại P hướng d."""
    d = Vector(d).normalized(); cg = Vector(cong); cg = cg - d * cg.dot(d); Q = [Vector(P) + d * dai * t + cg * dai * t * t for t in [i / n for i in range(n + 1)]]; vs, fs = [], []
    sd = (d.cross(cg) if cg.length > 1e-4 else d.orthogonal()).normalized()
    for i, p in enumerate(Q):
        t = i / n; tg = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); a = sd; b = tg.cross(a).normalized(); rr = r * (1 - t ** 1.7) ** .85 if i < n else 0
        vs += [p + a * math.cos(math.tau * j / m) * rr * dep + b * math.sin(math.tau * j / m) * rr for j in range(m)] if i < n else [p]
    for i in range(n - 1): fs += [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for j in range(m)]
    fs += [[(n - 1) * m + j, (n - 1) * m + (j + 1) % m, n * m] for j in range(m)] + [list(range(m))[::-1]]; L.raw(vs, fs, k)
def rang(c, ten, D_, so, dai, huong, xg, vl, cong=(0, .35, 0), ra=.12, seed=1, r=.17, doi=True, chim=.28):
    """Hàng răng theo đường gấp khúc D_ (nửa trái, đối xứng), dò mặt lợi bằng tia."""
    rd = random.Random(seed); L = Luoi(); D_ = [Vector(p) for p in D_]; tg = [0]; [tg.append(tg[-1] + (b - a).length) for a, b in zip(D_, D_[1:])]; hu = Vector(huong).normalized()
    for i in range(so):
        t = tg[-1] * (i + .5) / so; j = max(q for q in range(len(D_) - 1) if tg[q] <= t); p = D_[j].lerp(D_[j + 1], (t - tg[j]) / (tg[j + 1] - tg[j])); u = i / max(1, so - 1); k = dai(u) if callable(dai) else dai
        for e in ((1, -1) if doi else (1,)):
            q = Vector((p.x * e, p.y, p.z)); h = c.K.cham(q, -hu, 1.2 * c.scale); kk = k * rd.uniform(.72, 1.12)
            if h: d = (hu + Vector((e * ra + rd.uniform(-.06, .06), rd.uniform(-.08, .08), 0))).normalized(); nhon(L, h - hu * kk * chim, d, kk * r, kk * (1 + chim), cong, 0, .72)
    return c.gan(ten, L, xg, vl, goc=50)
def luoi_thit(c, ten, P, rong, day, xg, vl):
    L = Luoi(); n, m = 14, 12; Q = [Vector(p) for p in P]; vs = []; pt = lambda t: Q[min(int(t * (len(Q) - 1)), len(Q) - 2)].lerp(Q[min(int(t * (len(Q) - 1)), len(Q) - 2) + 1], t * (len(Q) - 1) - min(int(t * (len(Q) - 1)), len(Q) - 2))
    for i in range(n + 1):
        t = i / n; p = pt(t); k = (1 - max(0, t - .55) ** 2 * 4.6) ** .5 if t < 1 else .12
        for j in range(m): a = math.tau * j / m; vs.append(p + Vector((math.cos(a) * rong * k, 0, math.sin(a) * day * k - (rong * .22 * (1 - abs(math.cos(a))) * k if math.sin(a) > 0 else 0))))
    L.raw(vs, [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(n) for j in range(m)] + [list(range(m)), [n * m + j for j in range(m)][::-1]], 0); return c.gan(ten, L, xg, vl, goc=0)
def nguoi_moc(S_, loc, rz=0., ten='nguoi_moc'):
    z = np.load(HERE / 'nguoi_moc.npz'); me = tao_me(f'{S_.ma}_xem_{ten}', z['v'].astype(F32), z['f']); [me.materials.append(m) for m in (S_.don('ng_da', (.42, .22, .14), .5), S_.don('ng_ao', (.42, .12, .03), .8), S_.don('ng_giay', (.05, .04, .035), .6), S_.don('ng_toc', (.012, .010, .009), .5), S_.don('ng_khan', (.05, .09, .11), .9), S_.don('ng_mat', (.03, .02, .015), .1))]; me.polygons.foreach_set('material_index', z['m'].astype(np.int32)); o = S_.lk(bpy.data.objects.new(me.name, me)); o.location = loc; o.rotation_euler.z = R(rz); return o
