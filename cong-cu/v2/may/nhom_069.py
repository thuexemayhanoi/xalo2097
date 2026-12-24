"""MAY-069: Robot Núi 120 m (phim 40): khung thép cổ đại phủ đá, lưng cõng một ngọn núi có rừng; ngồi xuống là thành núi, khớp thép chỉ lộ khi đứng dậy."""
from nhom_061 import *
from nhom_057 import _dem_mat
from mathutils import noise as _N
from mathutils.bvhtree import BVHTree

def vl_nui(D, ten, da=((.105, .100, .092), (.235, .220, .195), (.060, .058, .055)), co=((.045, .070, .018), (.090, .105, .032)), dat=(.085, .056, .034), nguong=.62, rong=.16, seed=0.):
    """Đá phân tầng, mặt nào ngửa thì đọng đất và mọc cỏ rêu, vệt nước chảy dọc xuống. Pháp tuyến lấy theo vật nên không đổi khi khớp quay."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    def nz(tl, sc, ct=6, lech=0): mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = tl; mp.inputs['Location'].default_value = (seed + lech, seed * .7, lech); K.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = ct; n.inputs['Roughness'].default_value = .62; K.new(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    def ramp(v, *P):
        r = N.new('ShaderNodeValToRGB'); E = r.color_ramp.elements
        while len(E) < len(P): E.new(.5)
        for e, (p, c) in zip(E, P): e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        K.new(v, r.inputs[0]); return r.outputs[0]
    def mt(op, a, c, kep=False):
        q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = kep
        for i, x in enumerate((a, c)):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: K.new(x, q.inputs[i])
        return q.outputs[0]
    def tron(f, a, c):
        q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; K.new(f, q.inputs[0])
        for i, x in ((6, a), (7, c)):
            if isinstance(x, tuple): q.inputs[i].default_value = (*x, 1)
            else: K.new(x, q.inputs[i])
        return q.outputs[2]
    tang, lon, nho, vet = nz((.35, .35, 2.6), .16), nz((1, 1, 1), .07, 5, 9), nz((1, 1, 1), .75, 8, 3), nz((1.6, 1.6, .10), .42, 5, 17)
    c = ramp(tang, (.30, da[2]), (.44, da[0]), (.56, da[1]), (.70, da[0])); c = tron(mt('MULTIPLY', mt('SUBTRACT', lon, .42, True), 2.4, True), c, da[0]); c = tron(mt('MULTIPLY', mt('SUBTRACT', vet, .54, True), 4.2, True), c, da[2])
    sx = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Normal'], sx.inputs[0]); up = mt('ADD', sx.outputs[2], mt('MULTIPLY', mt('SUBTRACT', nho, .5), .55)); up = mt('ADD', up, mt('MULTIPLY', mt('SUBTRACT', lon, .5), .50))
    fd = mt('DIVIDE', mt('SUBTRACT', up, nguong - rong, True), rong, True); fc = mt('DIVIDE', mt('SUBTRACT', up, nguong, True), rong, True); c = tron(fd, c, dat); c = tron(fc, c, ramp(nho, (.35, co[0]), (.62, co[1]))); K.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .25
    h = mt('ADD', mt('MULTIPLY', tang, .9), mt('MULTIPLY', nho, .8)); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .75; bp.inputs['Distance'].default_value = .9; K.new(h, bp.inputs['Height']); K.new(bp.outputs[0], b.inputs['Normal']); return m
def vl_la(D, ten, c0, c1, tl=1.5):
    """Tán lá: mỗi cây một sắc, đốm sáng tối theo cụm lá và gồ nhỏ để không phẳng lì."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); tc = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = tl; n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = .72; K.new(tc.outputs['Object'], n.inputs['Vector'])
    q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = .38; K.new(g.outputs['Random Per Island'], q.inputs[0]); z = N.new('ShaderNodeMath'); z.operation = 'MULTIPLY_ADD'; z.inputs[1].default_value = 1.9; z.inputs[2].default_value = -.70; K.new(n.outputs['Fac'], z.inputs[0]); K.new(z.outputs[0], q.inputs[2])
    r = N.new('ShaderNodeValToRGB'); E = r.color_ramp.elements; E[0].color = (*(x * .35 for x in c0), 1); E[1].color = (*c1, 1); e = E.new(.45); e.color = (*c0, 1); K.new(q.outputs[0], r.inputs[0]); K.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .15
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .35; K.new(n.outputs['Fac'], bp.inputs['Height']); K.new(bp.outputs[0], b.inputs['Normal']); return m
def tang_da(L, c, d, seed, k=0, rot=None, n=6, tron=.45, cat=7, sau=(.72, .94), tang=.05, go=.045):
    """Tảng đá: hộp bo, chặt bằng mặt phẳng ngẫu nhiên, gờ phân tầng ngang, sần nhỏ."""
    r = random.Random(seed); c, d = Vector(c), Vector(d); M = Matrix.Identity(3) if rot is None else (rot if isinstance(rot, Matrix) else Matrix.Rotation(R(rot[2]), 3, 'Z') @ Matrix.Rotation(R(rot[1]), 3, 'Y') @ Matrix.Rotation(R(rot[0]), 3, 'X'))
    PL = []
    for _ in range(cat): q = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.7, .9))).normalized(); PL.append((q, r.uniform(*sau) * (abs(q.x) + abs(q.y) + abs(q.z)) * .5 * 1.02))
    Bd = [r.uniform(-1, 1) for _ in range(9)]; idx, V, F = {}, [], []; o = Vector((seed * 3.17 % 91, seed * 1.31 % 57, seed * 7.7 % 83)); dm = min(d)
    def pt(a, i, j):
        u, v = -1 + 2 * i / n, -1 + 2 * j / n; s = 1 if a % 2 else -1; x = a // 2; q = [0, 0, 0]; q[x] = s; q[(x + 1) % 3] = u; q[(x + 2) % 3] = v; key = tuple(round(t * n) for t in q)
        if key in idx: return idx[key]
        q = Vector(q); q = q.lerp(q.normalized() * 1.12, tron) * .5
        for pn, h in PL:
            e = q.dot(pn) - h * .5
            if e > 0: q -= pn * e
        t = (q.z + .5) * 8; b0 = Bd[max(0, min(8, int(t)))]; q.x *= 1 + tang * b0; q.y *= 1 + tang * b0; p = Vector((q.x * d.x, q.y * d.y, q.z * d.z)); w = p + o; p += q.normalized() * dm * go * (_N.noise(w * (3.1 / dm)) * 1.6 + _N.noise(w * (8 / dm)) * .7); idx[key] = len(V); V.append(c + M @ p); return idx[key]
    for a in range(6):
        for i in range(n):
            for j in range(n): f = (pt(a, i, j), pt(a, i + 1, j), pt(a, i + 1, j + 1), pt(a, i, j + 1)); F.append(f if a % 2 else f[::-1])
    L.raw(V, F, k)

def m069(D):
    _dem_mat(D); rnd = random.Random(69); B = bo_xuong(D, ((.110, .100, .088), (.20, .18, .16)), 69.0, gi=.62, ban=.70); pc = lambda c, s, t, **k: D.paint(c, tuple(min(1, q * 1.5 + .03) for q in c), **{**dict(lot=(.17, .075, .040), rough=.66, ban=.70, xuoc=.45, gi=.66, tl=.055, seed=69 + s, ten=t, coat=0, chip=-.03), **k})
    TH = pc((.085, .088, .090), .1, 'thep_co'); DO = pc((.105, .066, .036), .2, 'dong_khop', gi=.50); DA, NUI = vl_nui(D, 'da_nui', nguong=.80, seed=3.), vl_nui(D, 'suon_nui', nguong=.40, rong=.24, seed=11., dat=(.098, .060, .034)); HP = D.tron('mat_ho_phach', (1, .50, .12), .4, 0, 9.0); LO = D.tron('khop_am', (1, .36, .07), .5, 0, 2.0); THAN = D.tron('than_cay', (.070, .045, .028), .9, 0); TOI = D.tron('khe_toi', (.012, .011, .010), .95, 0); REN = D.tron('re_cay', (.085, .058, .036), .9, 0); THONG = vl_la(D, 'la_thong', (.012, .034, .014), (.045, .075, .020)); RONG = vl_la(D, 'la_rong', (.036, .060, .016), (.105, .108, .030), .9)
    sd = [100]; X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    def da(L, c, d, rot=None, k=0, n=6, **kw): sd[0] += 1; tang_da(L, c, d, sd[0], k, rot, n, **kw)
    # ===== thân: khung xương sống và lồng ngực thép, đá ốp từng phiến
    def loi(L, a, b, r, m=14, k=1, vong=3): a, b = Vector(a), Vector(b); L.tube([a, b], r, m, k); [L.tube([a.lerp(b, t - .025), a.lerp(b, t + .025)], r * 1.16, m, k) for t in [(i + 1) / (vong + 1) for i in range(vong)]]
    L = Luoi(); da(L, (0, 1, 84), (35, 22, 26), n=11, cat=9, sau=(.78, .96))
    for s in (-1, 1): da(L, (s * 9.4, -8.6, 89.5), (17.5, 9.5, 14), (8, s * 5, s * -9), n=8); da(L, (s * 9.0, -8.0, 77.0), (15, 8.5, 12), (-7, s * -4, s * -12), n=7); da(L, (s * 6.4, -6.6, 68.4), (10.5, 7.5, 7.5), (-12, 0, s * -10)); da(L, (s * 16.6, 0, 74), (8, 15, 16), (0, s * 12, 0), n=7); da(L, (s * 11, -1.0, 97.0), (15, 15, 6), (6, s * 9, 0))
    da(L, (0, 3, 98.6), (17, 13, 5.5), (10, 0, 0)); loi(L, (0, 4, 58), (0, 3, 74), 4.6, 18, 1, 5)
    for s in (-1, 1): loi(L, (s * 7.4, 1.5, 60), (s * 9.0, 1.0, 74), 1.5, 12, 1, 2)
    D.thay('nguc_da', L, DA, TH, TOI, LO, goc=34)
    L = Luoi(); da(L, (0, 0, 58.6), (19, 17, 9), n=8); da(L, (0, -7.6, 56), (11, 5, 11), (-6, 0, 0), n=7); [da(L, (s * 9.2, -1.0, 60.5), (9.5, 15, 8), (0, s * 16, 0), n=7) for s in (-1, 1)]; L.cyl((0, 0, 52.4), 3.7, 27, 'X', 30, .3, 1); [L.cyl((s * 4.0, 0, 52.4), 4.5, 2.0, 'X', 30, .3, 2) for s in (-1, 1)]; D.thay('chau', L, DA, TH, DO, goc=34)
    # ===== núi trên lưng: lưới cực quanh đỉnh, vách phân bậc, đáy thu về thân như tảng núi bị nhổ lên
    DINH = [((1.5, 10.5), 122.0, 25, .80), ((-13.5, 12), 104, 17.5, .85), ((14.5, 14.5), 97, 17, .88), ((3, 23), 86, 14, .85), ((-17, 21), 78, 12, .9), ((21, 8), 84, 12, .85), ((13, 24), 76, 11, .9)]; ct = (0, 14.0)
    bien = lambda a: (1 + .10 * _N.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 4.2))) + .05 * _N.noise(Vector((math.cos(a) * 6, math.sin(a) * 6, 1.2)))) / ((abs(math.cos(a)) / 26.6) ** 2.5 + (abs(math.sin(a)) / 15.6) ** 2.5) ** (1 / 2.5)
    def cao(x, y, r):
        h = 0
        for (px, py), z, b, e in DINH: q = math.hypot(x - px, (y - py) * 1.25) / b; h = max(h, 58 + (z - 58) * max(0, 1 - q ** e))
        w = Vector((x, y, 0)); h += 5.5 * (1 - abs(_N.noise(w * .13)) * 2.6) * min(1, max(0, h - 58) / 22) + 1.6 * _N.noise(w * .34 + Vector((3, 1, 0))); b = 6.2 + 1.2 * _N.noise(w * .05); t = h / b; i = math.floor(t); f = t - i; f = max(0, min(1, (f - .30) / .36)); f = f * f * (3 - 2 * f); h = h * .22 + (i + f) * b * .78 + .9 * _N.noise(w * .7); return max(58.5, h - 2.0 * max(0, r - .86) / .14) if h < 119.4 else 119.4 + (h - 119.4) * .25
    na, nr, V, F, mt_ = 112, 40, [], [], []
    V.append(Vector((ct[0], ct[1], cao(*ct, 0))))
    for j in range(1, nr + 1):
        r = (j / nr) ** .92
        for i in range(na): a = math.tau * i / na; q = bien(a) * r; x, y = ct[0] + q * math.cos(a), ct[1] + q * math.sin(a); w = Vector((x, y, 0)); V.append(Vector((x + .9 * _N.noise(w * .4 + Vector((7, 0, 0))), y + .9 * _N.noise(w * .4 + Vector((0, 9, 0))), cao(x, y, r))))
    DAY = ((1.01, -1.6), (.98, -3.0), (.92, -4.2), (.84, -5.2), (.72, -6.4), (.58, -7.4), (.44, -8.0)); rim = [V[1 + (nr - 1) * na + i].z for i in range(na)]
    for jj, (kr, dz) in enumerate(DAY):
        for i in range(na): a = math.tau * i / na; q = bien(a) * kr; x, y = ct[0] + q * math.cos(a), ct[1] - (1 - kr) * 5 + q * math.sin(a); w = Vector((x, y, dz)); V.append(Vector((x + 1.3 * _N.noise(w * .3), y + 1.3 * _N.noise(w * .3 + Vector((5, 5, 0))), max(50.5, rim[i] * (1 - jj / 6) + 63 * (jj / 6) + dz + 1.6 * _N.noise(w * .22)))))
    V.append(Vector((0, 8, 54))); F += [(0, 1 + i, 1 + (i + 1) % na) for i in range(na)]; F += [(1 + (j - 1) * na + i, 1 + j * na + i, 1 + j * na + (i + 1) % na, 1 + (j - 1) * na + (i + 1) % na) for j in range(1, nr + len(DAY)) for i in range(na)]; e_ = 1 + (nr + len(DAY) - 1) * na; F += [(e_ + i, len(V) - 1, e_ + (i + 1) % na) for i in range(na)]
    L = Luoi(); L.raw(V, F, 0); mat = BVHTree.FromPolygons(V, F)
    for _ in range(26): a = rnd.uniform(0, math.tau); q = bien(a) * rnd.uniform(.35, .96); x, y = ct[0] + q * math.cos(a), ct[1] + q * math.sin(a); h = mat.ray_cast(Vector((x, y, 150)), Vector((0, 0, -1)))[0]; g = rnd.uniform(2.2, 5.0); da(L, h + Vector((0, 0, g * .1)), (g * rnd.uniform(.8, 1.4), g * rnd.uniform(.8, 1.3), g * rnd.uniform(.8, 1.5)), (rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(0, 360)), 0, 4)
    for i in range(30):   # rễ và đất rủ dưới đáy
        a = rnd.uniform(-.25, math.pi + .25); q = bien(a) * rnd.uniform(.74, .97); x, y = ct[0] + q * math.cos(a), ct[1] - .6 + q * math.sin(a); h = mat.ray_cast(Vector((x, y, 40)), Vector((0, 0, 1)))[0]
        if h is None: continue
        l = rnd.uniform(3, 9); P = [h + Vector((0, 0, .8))]; [P.append(P[-1] + Vector((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), -l / 5))) for _ in range(5)]; L.tube(smooth(P, 2), rnd.uniform(.10, .24), 5, 2)
    for x, y in ((-10, 6), (10, 6), (0, 9)): L.box((x, y - 3, 78), (3.2, 9, 18), .4, 1, None, 1)   # gông thép giữ núi vào lưng
    D.thay('nui_dat_lung', L, NUI, TH, REN, goc=34)
    # rừng: thông trên sườn dốc, cây tán rộng ở bậc thấp
    L = Luoi(); kq, thu = [], 0
    while len(kq) < 700 and thu < 14000:
        thu += 1; a = rnd.uniform(0, math.tau); q = bien(a) * math.sqrt(rnd.random()) * .97; x, y = ct[0] + q * math.cos(a), ct[1] + q * math.sin(a); h, nn, _, _ = mat.ray_cast(Vector((x, y, 150)), Vector((0, 0, -1)))
        if h is None or nn.z < .36 or _N.noise(Vector((x, y, 0)) * .11) < -.24: continue
        g_ = 2 if h.z < 100 and _N.noise(Vector((x + 40, y, h.z)) * .16) > .10 and rnd.random() < .5 else 3 if rnd.random() < .22 else 1
        if any((h - p).length_squared < (1.1 if g_ != 2 or gg != 2 else 7.0) for p, gg in kq): continue
        kq.append((h, g_))
    def tan(c, g, k, nu, nv):   # cụm lá: cầu bẹp méo, đáy phẳng hơn
        o = Vector((rnd.uniform(0, 90), rnd.uniform(0, 90), 0)); V = [c + Vector((0, 0, g * .62))]
        for j in range(1, nv):
            f = math.pi * .80 * j / (nv - 1); V += [c + Vector((math.sin(f) * math.cos(b_), math.sin(f) * math.sin(b_), math.cos(f) * .78)) * g * (.66 + .62 * _N.noise(Vector((math.cos(b_) * 1.5, math.sin(b_) * 1.5, f * 1.4)) + o)) * 1.05 for b_ in [math.tau * (i + .5 * (j % 2)) / nu for i in range(nu)]]
        L.raw(V, [(0, 1 + i, 1 + (i + 1) % nu) for i in range(nu)] + [(1 + (j - 1) * nu + i, 1 + j * nu + i, 1 + j * nu + (i + 1) % nu, 1 + (j - 1) * nu + (i + 1) % nu) for j in range(1, nv - 1) for i in range(nu)] + [tuple(range(1 + (nv - 2) * nu + nu - 1, (nv - 2) * nu, -1))], k)
    for h, g_ in kq:
        lean = Vector((rnd.uniform(-.06, .06), rnd.uniform(-.06, .06), 1)); fi = rnd.uniform(0, 6.28)
        if g_ == 1:
            H = 2.6 + 6.4 * rnd.random() ** 1.5; H *= 1 if h.z < 106 else .66; L.tube([h - Z_ * .6, h + lean * H * .5], .035 * H ** .7 + .05, 4, 1, cap=False); nt = 5 if H > 5.5 else 4; m = 12 if H > 4 else 10
            for t in range(nt):   # tầng cành răng cưa: đầu cành rủ, kẽ cành thụt vào
                z0 = .15 + .66 * t / nt; r0 = H * .215 * (1 - .17 * t) * rnd.uniform(.86, 1.12); V = [h + lean * H * min(1, z0 + .40 - .03 * t)]
                for i in range(m): ra = rnd.uniform(.86, 1.16) if i % 2 else rnd.uniform(.42, .60); b_ = fi + t * .7 + math.tau * (i + rnd.uniform(-.25, .25)) / m; V.append(h + lean * H * (z0 + (rnd.uniform(-.05, .0) if i % 2 else rnd.uniform(.05, .09))) + Vector((math.cos(b_), math.sin(b_), 0)) * r0 * ra)
                L.raw(V, [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)], 0)
        elif g_ == 2:
            H = rnd.uniform(3.6, 7.4); ng_ = h + lean * H * .46; L.tube([h - Z_ * .6, ng_], .16, 5, 1, cap=False); nc = 3 if H < 5 else 4
            for t in range(nc): b_ = fi + math.tau * t / (nc - 1); c_ = ng_ + (Vector((math.cos(b_), math.sin(b_), rnd.uniform(-.05, .35))) * H * .21 if t < nc - 1 else lean * H * .27); tan(c_, H * rnd.uniform(.23, .31), 2, 7, 5)
        else: tan(h + Z_ * .1, rnd.uniform(.8, 1.7), rnd.choice((0, 2, 2)), 6, 4)
    D.thay('tham_rung_lung', L, THONG, THAN, RONG, goc=66)
    # vạt đá sau hông: thả xuống che khớp khi ngồi
    L = Luoi(); [da(L, (x, 17 + abs(x) * -.12, z), (w, 7, h), (4, 0, x * -.9), n=6) for x, z, w, h in ((-14, 52, 13, 18), (0, 50, 15, 22), (14, 53, 13, 17), (-7, 47, 9, 13), (8, 46, 9, 12))]; [da(L, (s * 21, 9, 54), (9, 13, 13), (0, 0, s * -20)) for s in (-1, 1)]; L.box((0, 11, 60), (24, 6, 3), .4, 1, None, 1); vat = D.them('vat_da_sau', L, NUI, TH, goc=34)
    # ===== đầu: mỏm đá, gờ mày, khe mắt
    L = Luoi(); da(L, (0, -10.6, 107.4), (13.6, 12.4, 13.4), n=9, cat=8, sau=(.80, .97)); da(L, (0, -15.6, 111.4), (12.8, 7.6, 4.6), (12, 0, 0), n=8, cat=5); da(L, (0, -15.8, 102.4), (9.2, 6.6, 4.8), (-10, 0, 0), n=7); [da(L, (s * 6.1, -13.2, 106.0), (4.0, 9.0, 8.6), (0, 0, s * 9), n=6) for s in (-1, 1)]; L.box((0, -16.6, 107.9), (10.4, 3.2, 2.9), .2, 1, None, 2); L.tube([(0, -6, 95), (0, -9, 103)], 3.0, 16, 1); [L.tube([(0, -6 - 3 * t, 95 + 8 * t), (0, -6.35 - 3 * t, 95.9 + 8 * t)], 3.5, 16, 1) for t in (.1, .35, .6)]; da(L, (.6, -9.0, 113.4), (11.0, 9.0, 3.6), (6, 4, 8), n=7, cat=5); D.thay('dau', L, DA, TH, TOI, goc=34)
    L = Luoi(); [L.ell((s * 2.55, -18.35, 107.9), (3.3, .9, 1.25), (0, s * 7, s * -10), 0, 20, 10) for s in (-1, 1)]; [L.box((0, -18.2, 107.9), (.5, .6, 2.6), .1, 1, None, 1)]; D.thay('khe_mat', L, HP, TH, goc=50)
    L = Luoi(); da(L, (0, -17.9, 111.6), (12.0, 4.8, 4.2), n=7, cat=3, sau=(.92, 1.0)); mi = D.them('mi_da', L, DA, goc=34)
    # ===== tay chân: lõi thép, khớp cầu và khớp trục, đá ốp
    GIAP = {}
    for s, h in ((-1, ''), (1, '.001')):
        X = lambda x: s * x; L = Luoi(); da(L, (X(28.2), 0, 97.0), (17, 19, 11), (0, s * 14, 0), n=9, cat=8); da(L, (X(33.0), -1.2, 90.6), (7.5, 15, 10), (0, s * 10, 0), n=7); da(L, (X(25.5), -7.2, 92.2), (11, 5.6, 9), (0, 0, s * 12)); L.ell((X(27), 0, 92.2), (12.6, 12.6, 12.6), None, 1, 28, 18); L.cyl((X(20.5), 0, 92.2), 4.2, 10, 'X', 26, .3, 1); L.cyl((X(17.6), 0, 92.2), 5.4, 1.8, 'X', 26, .3, 2); D.thay('vai' + h, L, DA, TH, DO, goc=34)
        L = Luoi(); loi(L, (X(30.4), 0, 88), (X(31.8), -.7, 66), 2.5, 16, 1, 4); da(L, (X(31.8), -.3, 79.0), (9.6, 10.4, 13.5), (0, s * -4, 0), n=8); da(L, (X(34.2), .8, 73.2), (5.2, 9.0, 9.0), (0, s * -8, 0), n=6); [(L.tube([(X(29.6 + e * 1.6), 2.6, 90.0), (X(30.8 + e * 2.3), 4.7, 84.5), (X(31.6 + e * 2.4), 4.6, 77)], .6, 8, 1), L.tube([(X(31.5 + e * 2.4), 4.75, 79), (X(32 + e * 2.4), 3.6, 68.4)], .95, 10, 1), L.box((X(32 + e * 2.2), 1.4, 67.6), (1.1, 5.2, 2.2), .2, 1, None, 1)) for e in (-1, 1)]; D.thay('tay_tren' + h, L, DA, TH, DO, goc=34)
        L = Luoi(); L.cyl((X(32), -1, 65), 3.5, 8.0, 'X', 28, .3, 1); [L.cyl((X(32 + e * 3.9), -1, 65), 4.2, 1.3, 'X', 28, .3, 2) for e in (-1, 1)]; [(L.cyl((X(32 + e * 4.6), -1, 65), 2.6, .5, 'X', 22, .15, 1), L.ring((X(32 + e * 4.80), -1, 65), 1.75, .16, 'X', 24, 6, 3)) for e in (-1, 1)]; da(L, (X(32.2), 4.6, 65.4), (9.2, 5.4, 9.4), (8, 0, 0), n=6); D.thay('khuyu' + h, L, DA, TH, DO, LO, goc=34)
        L = Luoi(); loi(L, (X(32), -1.2, 62), (X(33), -3.8, 39), 2.4, 16, 1, 5); da(L, (X(32.8), -3.0, 51.5), (12, 12.4, 18), (6, 0, 0), n=9, cat=8); da(L, (X(36.4), -2.4, 47.5), (5.2, 10, 16), (6, s * -4, 0), n=7); da(L, (X(32.6), -8.4, 54.5), (8.6, 4.2, 12.5), (4, 0, 0), n=6); D.thay('cang_tay' + h, L, DA, TH, DO, goc=34)
        L = Luoi(); L.ell((X(33), -4, 38.0), (5.6, 5.6, 5.6), None, 1, 22, 14); da(L, (X(33), -4.4, 33.4), (7.4, 8.6, 6.4), n=7, cat=5)
        for i in range(4): y = -7.6 + 2.15 * i; L.tube([(X(34.2), y, 31.4), (X(35.0), y - .2, 29.0), (X(33.8), y - .2, 26.9)], .72, 8, 1); da(L, (X(34.9), y - .1, 30.2), (2.5, 2.0, 3.0), (0, s * -10, 0), n=4, cat=4); da(L, (X(34.0), y - .1, 27.5), (2.3, 1.9, 2.6), (0, s * 18, 0), n=4, cat=4)
        L.tube([(X(32.4), -5.6, 34), (X(30.4), -7.4, 32), (X(30.0), -7.9, 29.4)], .8, 8, 1); da(L, (X(30.1), -7.8, 30.4), (2.6, 2.6, 4.0), (0, s * 16, 0), n=4, cat=4); D.thay('ban_tay' + h, L, DA, TH, goc=34)
        L = Luoi(); loi(L, (X(10), 0, 50.5), (X(10.8), -1.6, 35), 3.0, 16, 1, 3); L.ell((X(10), 0, 52), (9.4, 9.4, 9.4), None, 1, 24, 14); da(L, (X(10.4), -.8, 43.8), (12.6, 12.8, 12.6), (4, 0, 0), n=9, cat=8); da(L, (X(10.4), -6.6, 44.6), (9.8, 4.2, 10.8), (4, 0, 0), n=6); da(L, (X(15.6), 0, 46.4), (4.4, 10, 11), (0, s * 5, 0), n=6); D.thay('dui' + h, L, DA, TH, DO, goc=34)
        L = Luoi(); L.cyl((X(11), -2, 32), 3.9, 9.8, 'X', 30, .3, 1); [L.cyl((X(11 + e * 4.8), -2, 32), 4.7, 1.5, 'X', 30, .3, 2) for e in (-1, 1)]; [(L.cyl((X(11 + e * 5.6), -2, 32), 2.9, .5, 'X', 22, .15, 1), L.ring((X(11 + e * 5.82), -2, 32), 1.95, .18, 'X', 24, 6, 3)) for e in (-1, 1)]; da(L, (X(11), -7.2, 32.4), (10.6, 4.6, 10.6), (-4, 0, 0), n=7, cat=6); D.thay('goi' + h, L, DA, TH, DO, LO, goc=34)
        L = Luoi(); loi(L, (X(11), -1.8, 29.4), (X(12), 0, 6.5), 3.0, 16, 1, 4); da(L, (X(11.8), .2, 16.6), (13.2, 14.2, 18.5), n=10, cat=9); da(L, (X(11.6), -6.6, 19.4), (9.6, 4.4, 14), (-3, 0, 0), n=7); da(L, (X(16.6), .6, 14.0), (5, 11, 13), n=6); [(L.tube([(X(11 + e * 2.9), .4, 31.6), (X(11 + e * 2.9), 4.4, 27.6), (X(11.4 + e * 2.9), 6.2, 22)], .65, 8, 1), L.tube([(X(11.4 + e * 2.9), 6.6, 23), (X(12 + e * 2.7), 5.6, 9.6), (X(12 + e * 1.5), 1.8, 7.4)], 1.0, 10, 1)) for e in (-1, 1)]; D.thay('ong_chan' + h, L, DA, TH, DO, goc=34)
        L = Luoi(); L.ell((X(12), 0, 6), (7.6, 7.6, 7.6), None, 1, 22, 14); da(L, (X(12), -3.6, 2.9), (16.4, 25.6, 5.9), n=10, cat=6, sau=(.92, 1.02)); da(L, (X(12), -8.8, 5.0), (12, 9.4, 4.4), (9, 0, 0), n=7); da(L, (X(12), 6.2, 4.6), (12, 6.6, 6.4), n=6); [da(L, (X(12 + 5.4 * e), .2, 6.6), (3.4, 9.6, 6.6), (0, e * -8, 0), n=5) for e in (-1, 1)]; [da(L, (X(12 + 4.3 * e), -14.4, 2.5), (5.0, 6.4, 4.9), n=5, cat=5) for e in (-1, 0, 1)]; D.thay('ban_chan' + h, L, DA, TH, goc=34)
        L = Luoi(); da(L, (X(38.6), -.8, 76.4), (4.0, 13.5, 16.0), (0, s * -5, 0), n=6); da(L, (X(25.4), -.8, 76.0), (3.4, 12.5, 14.5), (0, s * 4, 0), n=5); da(L, (X(32), -8.2, 76.0), (13.6, 4.0, 15.0), (-3, 0, 0), n=6); GIAP[f'khuyu_{s}'] = D.them(f'giap_khuyu_{s}', L, NUI, goc=34)
        L = Luoi(); da(L, (X(19.4), -1.6, 43.0), (3.8, 14.5, 15.5), (0, s * 3, 0), n=6); da(L, (X(3.2), -1.6, 43.0), (3.4, 14.0, 15.0), n=5); da(L, (X(11.2), -9.8, 43.6), (13.6, 3.8, 15.5), (3, 0, 0), n=6); GIAP[f'goi_{s}'] = D.them(f'giap_goi_{s}', L, NUI, goc=34)
        L = Luoi(); da(L, (X(32.4), -3.6, 50.5), (9.5, 7.0, 19.5), (5, 0, 0), n=5, cat=5); GIAP[f'cang_{s}'] = D.them(f'giap_cang_{s}', L, NUI, goc=34)
        L = Luoi(); da(L, (X(10.6), -3.0, 91.0), (8.2, 5.0, 14.0), (0, s * 6, 0), n=5); GIAP[f'vai_truoc_{s}'] = D.them(f'giap_vai_truoc_{s}', L, NUI, goc=34); L = Luoi(); da(L, (X(27.4), 3.0, 98.4), (15, 6.0, 10.5), (0, s * 8, 0), n=6); GIAP[f'vai_sau_{s}'] = D.them(f'giap_vai_sau_{s}', L, NUI, goc=34)
    # ===== chuyển động: đứng, ngồi xuống ôm núi, nhắm mắt, thức dậy
    lin = lambda t, a, b: max(0, min(1, (t - a) / (b - a))); mm = lambda x: x * x * x * (x * (6 * x - 15) + 10); ng = lambda t: mm(lin(t, .04, .46)) * (1 - mm(lin(t, .58, .97))); HIP = Vector((0, 0, 52)); T = Matrix.Translation; Rx = lambda a: Matrix.Rotation(R(a), 4, 'X')
    theo = lambda cha, con: (lambda t: cha(t).inverted() @ con(t))   # fn của khớp con tính so với khớp cha
    def than(t): q = ng(t); return T(HIP + Vector((0, 15.5 * q + 5 * math.sin(math.pi * q), -42.6 * q))) @ Rx(10 * q + 17 * math.sin(math.pi * q)) @ T(-HIP)
    co = Vector((0, -5.5, 98)); cui = lambda t: mm(lin(t, .22, .48)) * (1 - mm(lin(t, .60, .86))); dau = lambda t: than(t) @ T(co + Vector((0, 1.5, -5.0)) * cui(t)) @ Rx(30 * cui(t)) @ T(-co)
    e_than = khop_trong(D, 'than', HIP); D.tu_do(e_than, than); [D.gan(D.o(n), e_than) for n in ('nguc_da', 'chau', 'nui_dat_lung', 'tham_rung_lung')]; D.gan(vat, e_than)
    e_dau = khop_trong(D, 'co', co); D.tu_do(e_dau, theo(than, dau), e_than); [D.gan(q, e_dau) for q in (D.o('dau'), D.o('khe_mat'))]; D.xoay('mi_mat', (0, -17.6, 111.0), ('Z', 'T'), [mi], lambda t: -3.9 * mm(lin(t, .40, .48)) * (1 - mm(lin(t, .56, .63))), e_dau)
    doi = lambda p0, q0, p1, q1: T(p1) @ (q0 - p0).rotation_difference(q1 - p1).to_matrix().to_4x4() @ T(-p0)
    def ik(a, b, l1, l2, huong):   # khớp giữa của chuỗi hai đoạn
        d = b - a; n = min(d.length, (l1 + l2) * .9995); u = d.normalized(); x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); h = math.sqrt(max(0, l1 * l1 - x * x)); w = huong - u * huong.dot(u); return a + u * x + w.normalized() * h
    for s, h in ((-1, ''), (1, '.001')):
        V0, K0, C0 = Vector((s * 27, 0, 92.2)), Vector((s * 32, -1, 65)), Vector((s * 33, -4, 38)); H0, G0, M0 = Vector((s * 10, 0, 52)), Vector((s * 11, -2, 32)), Vector((s * 12, 0, 6)); la, lb, lc, ld = (K0 - V0).length, (C0 - K0).length, (G0 - H0).length, (M0 - G0).length; dat = Vector((s * 18.5, -20.6, 3.8)); pa = (K0 - V0) - (C0 - V0) * ((K0 - V0).dot(C0 - V0) / (C0 - V0).length_squared); pc_ = (G0 - H0) - (M0 - H0) * ((G0 - H0).dot(M0 - H0) / (M0 - H0).length_squared)
        def tay(t, s=s, V0=V0, K0=K0, C0=C0, la=la, lb=lb, dat=dat, pa=pa):
            q = ng(t); v = than(t) @ V0; tu = than(t) @ C0; b = tu.lerp(dat, mm(lin(q, .25, 1))) + Vector((s * 6 * math.sin(math.pi * q), -9 * math.sin(math.pi * q), 0)); ga = R(86 * mm(lin(q, .3, 1))); b.z = max(b.z, 13.2 * math.cos(ga) + 3.8 * math.sin(ga)); d = b - v
            if d.length > (la + lb) * .999: b = v + d.normalized() * (la + lb) * .999
            k = ik(v, b, la, lb, pa.normalized().lerp(Vector((s * .55, 1, .1)).normalized(), min(1, q * 4))); return v, k, b
        def chan(t, s=s, H0=H0, G0=G0, M0=M0, lc=lc, ld=ld, pc_=pc_): v = than(t) @ H0; return v, ik(v, M0, lc, ld, pc_.normalized().lerp(Vector((s * .22, -1, .5)).normalized(), min(1, ng(t) * 4))), M0
        F1 = lambda t, f=tay, V0=V0, K0=K0: doi(V0, K0, *f(t)[:2]); F2 = lambda t, f=tay, K0=K0, C0=C0: doi(K0, C0, *f(t)[1:]); F3 = lambda t, f=tay, C0=C0: T(f(t)[2]) @ Rx(-86 * mm(lin(ng(t), .3, 1))) @ T(-C0); F4 = lambda t, f=chan, H0=H0, G0=G0: doi(H0, G0, *f(t)[:2]); F5 = lambda t, f=chan, G0=G0, M0=M0: doi(G0, M0, *f(t)[1:])
        e1 = khop_trong(D, f'vai_{s}', V0); D.tu_do(e1, theo(than, F1), e_than); D.gan(D.o('vai' + h), e_than); D.gan(D.o('tay_tren' + h), e1); e2 = khop_trong(D, f'khuyu_{s}', K0); D.tu_do(e2, theo(F1, F2), e1); [D.gan(D.o(n + h), e2) for n in ('khuyu', 'cang_tay')]
        e3 = khop_trong(D, f'co_tay_{s}', C0); D.tu_do(e3, theo(F2, F3), e2); D.gan(D.o('ban_tay' + h), e3)
        e4 = khop_trong(D, f'hong_{s}', H0); D.tu_do(e4, theo(than, F4), e_than); D.gan(D.o('dui' + h), e4); e5 = khop_trong(D, f'goi_{s}', G0); D.tu_do(e5, theo(F4, F5), e4); [D.gan(D.o(n + h), e5) for n in ('goi', 'ong_chan')]
        for ten, cha, dx in ((f'khuyu_{s}', e1, (0, 0, -11.2)), (f'goi_{s}', e4, (0, 0, -10.6)), (f'cang_{s}', e2, (-s * 12.0, -1.5, -1.0)), (f'vai_truoc_{s}', e_than, (s * 8.6, -5.2, 0)), (f'vai_sau_{s}', e_than, (0, 4.4, -8.2))): c_ = D.bb(GIAP[ten])[0]; g_ = khop_trong(D, 'giap_' + ten, c_); D.tu_do(g_, lambda t, dx=Vector(dx): T(dx * mm(lin(ng(t), .45, 1))), cha); D.gan(GIAP[ten], g_)
    dv = LO.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].driver_add('default_value').driver; dv.type = 'SCRIPTED'; v_ = dv.variables.new(); v_.name = 'z'; v_.type = 'TRANSFORMS'; v_.targets[0].id = e_than; v_.targets[0].transform_type = 'LOC_Z'; v_.targets[0].transform_space = 'WORLD_SPACE'; dv.expression = 'max(0, (z - 14) / 38 * 2)'   # ngủ thì tắt vòng sáng ở khớp
    return dict(truoc=lambda n, q: bpy.context.scene.frame_set(50 if n == 'goc-04.png' else 1), goc=((-32, 5), (40, 7), (152, 10), (-22, 6)), may={'goc-04.png': ((-66, -157, 44), (0, 4, 33), 40)}, can=((0, -12, 100), .30, -28, 3), lens=42, khung=96, moc=(('ngoi_xuong', .04), ('ngu', .46), ('thuc_day', .58)), note='goc-04 chụp lúc ngủ. Đứng dậy thì lộ khớp thép; ngồi xuống thì hông hạ sát đất, tay ôm vòng ra trước, 10 bộ giáp đá trượt che khuỷu, gối, vai và vòng sáng ở khớp tắt. Bàn chân đứng yên suốt chuyển động. Cây cao 2,6 đến 9 m để thấy cỡ 120 m. Khớp: thân, cổ, mí mắt, 2 vai, 2 khuỷu, 2 cổ tay, 2 háng, 2 gối, 10 giáp trượt; chỉ mí mắt có giới hạn góc, các khớp còn lại đi theo khoá sẵn.')
def khop_trong(D, ten, p):
    e = bpy.data.objects.new(f'{D.ma}_khop_{ten}', None); D.col.objects.link(e); e.empty_display_size = 3; e.location = p; bpy.context.view_layer.update(); return e
