"""Bộ đồ Mặt Trăng và khoảng không: trời đen đầy sao, đất bụi, hố va chạm, Trái Đất, vòm khoang mỏ."""
from khung import *
from bang import _N, nui

def ss(x, a, b): t = max(0., min(1., (x - a) / (b - a))); return t * t * (3 - 2 * t)
def troi_sao(D, manh=(.8, 1., 1.2), dai=(.35, -.55, .76), ngan_ha=.026):
    """Trời không khí quyển: nền đen, ba cỡ sao đổi màu nhẹ, dải ngân hà mờ."""
    w = bpy.data.worlds.new(f'{D.ma}_troi'); D.sc.world = w; w.use_nodes = True; nt = w.node_tree; N, K = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); out = None
    def M(op, a, b=None, c=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, x in enumerate((a, b, c)): x is not None and (K.new(x, q.inputs[i]) if not isinstance(x, (int, float)) else setattr(q.inputs[i], 'default_value', x))
        return q.outputs[0]
    dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; K.new(tc.outputs['Generated'], dp.inputs[0]); dp.inputs[1].default_value = Vector(dai).normalized(); gan = M('EXPONENT', M('MULTIPLY', M('MULTIPLY', dp.outputs['Value'], dp.outputs['Value']), -22.)); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.5; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .68; K.new(tc.outputs['Generated'], nz.inputs['Vector']); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .40; mr.inputs['From Max'].default_value = .78; K.new(nz.outputs['Fac'], mr.inputs['Value']); nh = M('MULTIPLY', M('MULTIPLY', gan, mr.outputs[0]), ngan_ha); c = N.new('ShaderNodeCombineXYZ'); [K.new(M('MULTIPLY', nh, k), c.inputs[i]) for i, k in enumerate((.86, .92, 1.15))]; out = c.outputs[0]
    for sc, r, g in ((62, .034, 9.0), (150, .070, 3.6), (330, .115, 1.5)):
        v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; K.new(tc.outputs['Generated'], v.inputs['Vector']); sp = N.new('ShaderNodeSeparateColor'); K.new(v.outputs['Color'], sp.inputs[0]); a = M('MULTIPLY', M('LESS_THAN', v.outputs['Distance'], M('MULTIPLY', r, M('ADD', .35, sp.outputs[0]))), M('MULTIPLY', g, M('POWER', sp.outputs[1], 3.))); mx = N.new('ShaderNodeCombineXYZ'); [K.new(M('MULTIPLY', a, M('ADD', k0, M('MULTIPLY', sp.outputs[2], k1))), mx.inputs[i]) for i, (k0, k1) in enumerate(((1.15, -.45), (.95, .0), (.62, .62)))]; ad = N.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; K.new(out, ad.inputs[0]); K.new(mx.outputs[0], ad.inputs[1]); out = ad.outputs[0]
    bg = N['Background']; K.new(out, bg.inputs[0]); bg.inputs[1].default_value = manh[0]; D.muc(nt, 'nodes["Background"].inputs[1].default_value', manh); return w
def nang_trang(D, nang, manh=(4.6, 3.6, 0), mau=(1, .97, .92), dat=None, manh_dat=(.05, .09, .32)):
    """Nắng gắt một hướng mỗi mức sáng, bóng sắc; dat = hướng tia sáng phản chiếu từ Trái Đất."""
    for i, t in enumerate(('nang_ngay', 'nang_chieu', 'nang_dem')): manh[i] and D.den(t, 'SUN', (0, 0, 90), tuple(manh[i] if j == i else 0 for j in range(3)), mau, .55, Vector(nang[i]) + Vector((0, 0, 90)))
    dat and D.den('anh_dat', 'SUN', (0, 0, 90), manh_dat, (.50, .70, 1), 6, Vector(dat) + Vector((0, 0, 90)))
def ho_(n, sc, mat=.35, v=None, r=.30):
    """Hố nhỏ rải theo ô Voronoi: lòng chảo và gờ nổi, giá trị −1..0,3."""
    q = n.N.new('ShaderNodeTexVoronoi'); q.inputs['Scale'].default_value = sc; q.inputs['Randomness'].default_value = .9; n.K.new(v or n.pos, q.inputs['Vector']); sp = n.N.new('ShaderNodeSeparateColor'); n.K.new(q.outputs['Color'], sp.inputs[0]); d = q.outputs['Distance']; R0 = n.mul(n.add(.35, n.mul(sp.outputs[1], .65)), r); t = n.m_('DIVIDE', d, R0); lo = n.mn(n.sub(n.mul(n.mul(t, t), 1.25), 1.), .25); go = n.mul(n.buoc(t, 1.0, 1.9, 1, 0), .25); return n.mul(n.tron_so(n.lt(t, 1.), go, lo) if hasattr(n, 'tron_so') else n.add(n.mul(n.lt(t, 1.), lo), n.mul(n.gt(t, .99999), go)), n.gt(sp.outputs[0], mat))
def vl_bui_trang(D, ten='bui_trang', mau=((.075, .074, .073), (.175, .170, .162)), ho=1., cao=.16, vet=None):
    """Đất bụi Mặt Trăng: xám, mịn, hố nhỏ nhiều cỡ, mảng sáng do vật liệu văng."""
    n = Nut(D, ten); lon, vua, mn = n.nhieu(None, .022, 6, .62), n.nhieu(None, .35, 6, .66), n.nhieu(None, 9., 4, .7); h1, h2, h3 = ho_(n, .16, .45), ho_(n, .55, .4), ho_(n, 2.1, .35); c = n.tron(n.buoc(n.add(n.mul(lon, .6), n.mul(vua, .4)), .34, .66), *mau); c = n.tron(n.mul(n.mx(n.mul(h1, 2.), 0.), .5), c, tuple(min(1, v * 1.5) for v in mau[1])); c = n.tron(n.mul(n.buoc(mn, .55, .75), .35), c, tuple(v * .6 for v in mau[0]))
    if vet: c = n.tron(n.mul(vet(n), .75), c, tuple(v * .72 for v in mau[0]))
    b = n.add(n.mul(n.add(n.add(n.mul(h1, 1.6), n.mul(h2, .75)), n.mul(h3, .26)), ho), n.add(n.mul(mn, .10), n.mul(vua, .35))); return n.xong(D, c, .96, noi=b, cao=cao)
def ngau_ho(seed, n, r0, r1, co, tranh=lambda x, y, r: False, tam=(0, 0)):
    r = random.Random(seed); H = []; dem = 0
    while len(H) < n and dem < n * 60:
        dem += 1; a, q = r.uniform(0, math.tau), r0 + (r1 - r0) * r.random() ** .6; x, y = tam[0] + q * math.cos(a), tam[1] + q * math.sin(a); s = co[0] * (co[1] / co[0]) ** (r.random() ** 2.2)
        if tranh(x, y, s) or any(math.hypot(x - h[0], y - h[1]) < (s + h[2]) * .8 for h in H): continue
        H.append((x, y, s, s * r.uniform(.22, .36)))
    return H
def cao_ho(H):
    """Hàm cao độ của nhiều hố va chạm: lòng chảo, gờ, vật liệu văng thoai thoải."""
    def f(x, y):
        z = 0
        for cx, cy, r, d in H:
            dx, dy = x - cx, y - cy
            if abs(dx) > 2.6 * r or abs(dy) > 2.6 * r: continue
            q = math.hypot(dx, dy) / r
            if q < 1: z += -d * (1 - q * q) + .24 * d * q ** 5
            elif q < 2.6: z += .24 * d * math.exp(-((q - 1) / .55) ** 1.4) * (1 - ss(q, 2., 2.6))
        return z
    return f
def trai_dat(D, ten, tam, r, nang, thay=None, seed=0., sang=(1.6, 1.6, 1.5), kin=128, chom=None, tl=1., day=1.022):
    """Trái Đất tự tính sáng tối theo hướng nắng: biển, đất, mây xoắn, viền khí quyển xanh; đất và mây sinh bằng nhiễu, không theo bản đồ thật."""
    n = Nut(D, ten + '_vl'); tam = Vector(tam); q = n.N.new('ShaderNodeVectorMath'); q.operation = 'SUBTRACT'; n.K.new(n.pos, q.inputs[0]); q.inputs[1].default_value = tam; s_ = n.N.new('ShaderNodeVectorMath'); s_.operation = 'SCALE'; n.K.new(q.outputs[0], s_.inputs[0]); s_.inputs['Scale'].default_value = 1 / r; P = s_.outputs[0]
    dt = n.N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; n.K.new(P, dt.inputs[0]); dt.inputs[1].default_value = -Vector(nang).normalized(); ngay = n.buoc(dt.outputs['Value'], -.10, .55); sp = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(P, sp.inputs[0]); vi = n.ab(sp.outputs[2]); lec = n.N.new('ShaderNodeVectorMath'); lec.operation = 'ADD'; n.K.new(P, lec.inputs[0]); lec.inputs[1].default_value = (seed, seed * 1.7, -seed); Q = lec.outputs[0]
    dat = n.nhieu(Q, 1.7 * tl, 9, .60); la = n.buoc(dat, .515, .535); am = n.nhieu(Q, 3.6 * tl, 6, .6); mau_dat = n.tron(n.buoc(am, .40, .60), (.045, .105, .030), (.33, .235, .125)); mau_dat = n.tron(n.buoc(vi, .74, .86), mau_dat, (.72, .77, .82)); bien = n.tron(n.buoc(dat, .40, .52), (.006, .022, .075), (.018, .095, .165)); c = n.tron(la, bien, mau_dat)
    w = n.N.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 2.1 * tl; w.inputs['Detail'].default_value = 11; w.inputs['Roughness'].default_value = .62; w.inputs['Distortion'].default_value = 1.5; mp = n.N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.1); mp.inputs['Location'].default_value = (seed + 4, 2, 1); n.K.new(P, mp.inputs[0]); n.K.new(mp.outputs[0], w.inputs['Vector']); may = n.buoc(w.outputs['Fac'], .50, .68); c = n.tron(n.mul(may, .92), c, (.86, .89, .92)); lw = n.N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; vien = lw.outputs['Facing']; c = n.tron(n.mul(n.m_('POWER', vien, 2.6), .85), c, (.24, .52, 1.)); p = n.p; p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Specular IOR Level'].default_value = 0; m = n.xong(D, None, 1., n.add(n.mul(ngay, 1.), .004), c, sang)
    def hinh(rr):   # cả quả cầu, hoặc chỉ chỏm cầu mịn quanh hướng chom=(hướng, góc) khi máy quay bay sát
        if not chom: return Luoi().ell(tuple(tam), (rr, rr, rr), None, 0, kin, kin // 2)
        a = Vector(chom[0]).normalized(); e1 = a.orthogonal().normalized(); e2 = a.cross(e1); return Luoi().grid(300, 150, lambda u, v: tam + rr * (a * math.cos(R(chom[1]) * v) + (e1 * math.cos(math.tau * u) + e2 * math.sin(math.tau * u)) * math.sin(R(chom[1]) * v)), 0, closeu=True)
    L = hinh(r); o = D.thay(thay, L, m, goc=180) if thay else D.them(ten, L, m, goc=180); o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
    ng = hinh(r * day); k = bpy.data.materials.new(f'{D.ma}_{ten}_khi_quyen'); k.use_nodes = True; N, K = k.node_tree.nodes, k.node_tree.links; N.clear(); ou = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); tp = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.name = 'phat'; e.inputs[0].default_value = (.22, .50, 1, 1); e.inputs[1].default_value = sang[0]; D.muc(k.node_tree, 'nodes["phat"].inputs[1].default_value', sang); g = N.new('ShaderNodeNewGeometry'); d2 = N.new('ShaderNodeVectorMath'); d2.operation = 'DOT_PRODUCT'; K.new(g.outputs['Normal'], d2.inputs[0]); d2.inputs[1].default_value = -Vector(nang).normalized(); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = -.25; mr.inputs['From Max'].default_value = .6; K.new(d2.outputs['Value'], mr.inputs['Value']); l2 = N.new('ShaderNodeLayerWeight'); l2.inputs[0].default_value = .5; f = N.new('ShaderNodeValToRGB'); E = f.color_ramp.elements; E[0].position = .55; E[0].color = (0, 0, 0, 1); E[1].position = 1.; E[1].color = (0, 0, 0, 1); x = E.new(.80); x.color = (.55, .55, .55, 1); K.new(l2.outputs['Facing'], f.inputs[0]); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K.new(f.outputs[0], mu.inputs[0]); K.new(mr.outputs[0], mu.inputs[1]); K.new(mu.outputs[0], mx.inputs[0]); K.new(tp.outputs[0], mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], ou.inputs['Surface']); h = D.them(ten + '_khi_quyen', ng, k, goc=180); h.visible_diffuse = h.visible_glossy = h.visible_shadow = h.visible_transmission = False; return o
def vom_khoang(L, K, c, rx, ry, z0, H, seed, n=20, m=7, va=.26, tru=None):
    """Vòm lưới tam giác ghép từ kính khoang mỏ cũ và tấm vá. L: 0 khung, 1 tấm xám, 2 tấm cam, 3 lá vàng, 4 nút tối."""
    r = random.Random(seed); c = Vector(c); f0 = R(-36); P = {}
    for j in range(m + 1):
        f = f0 + (math.pi / 2 - f0) * (j / m) ** .94; zz = z0 + H * (math.sin(f) - math.sin(f0)) / (1 - math.sin(f0))
        for i in range(n): a = math.tau * (i + .5 * (j % 2)) / n; P[i, j] = Vector((c.x + rx * math.cos(f) * math.cos(a), c.y + ry * math.cos(f) * math.sin(a), zz))
    G = Vector((c.x, c.y, z0 + H * .4)); o = Vector((seed * 3.1, seed * 1.7, 0))
    def tam(A, B, C):
        M_ = (A + B + C) / 3; q = _N.noise(M_ * .33 + o) + r.uniform(-.22, .22)
        if tru and tru(M_): return
        if q < .42 - va * .9: K.raw([A, B, C], [(0, 1, 2)]); return
        ng = (B - A).cross(C - A).normalized(); ng = ng if ng.dot(M_ - G) > 0 else -ng; k = 1 if q < .44 else 2 if r.random() < .4 else 3 if r.random() < .3 else 1; T3 = [M_ + (p - M_) * .93 for p in (A, B, C)]; L.raw([p + ng * .055 for p in T3] + [p - ng * .02 for p in T3], [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0), (5, 4, 3)], k)
    for j in range(m):
        for i in range(n):
            a, b = P[i, j], P[(i + 1) % n, j]; e = i if j % 2 == 0 else (i + 1) % n; u, v = P[e, j + 1], P[(e + 1) % n if j % 2 == 0 else (i + 1) % n, j + 1]; u2 = P[(i - 1) % n if j % 2 == 0 else i, j + 1]
            if j < m - 1: tam(a, b, u); tam(a, u, u2); L.tube([a, u], .040, 5, 0); L.tube([a, u2], .040, 5, 0)
            else: tam(a, b, u); L.tube([a, u], .040, 5, 0)
            L.tube([a, b], .052 if j else .08, 5, 0); L.cyl(a + (a - G).normalized() * .03, .10, .05, tuple((a - G).normalized()), 8, .01, 4)
    return P
def vong_de(L, c, rx, ry, z0, z1, k=0, k2=1, n=64, ho=None):
    """Bệ vòm: vành bê tông bụi, đai thép, bu lông."""
    S = ((1.0, z0), (1.02, z0 + .1), (1.0, z1 - .06), (.985, z1), (.90, z1), (.90, z0)); L.grid(n, 5, lambda u, v: (lambda s: Vector((c[0] + rx * s[0] * math.cos(math.tau * u), c[1] + ry * s[0] * math.sin(math.tau * u), s[1])))(S[min(5, int(round(v * 5)))]), k, closeu=True); L.grid(n, 3, lambda u, v: (lambda s: Vector((c[0] + (rx * 1.0 + s[0]) * math.cos(math.tau * u), c[1] + (ry * 1.0 + s[0]) * math.sin(math.tau * u), s[1])))(((0, z1 - .22), (.05, z1 - .21), (.05, z1 - .10), (0, z1 - .09))[min(3, int(round(v * 3)))]), k2, closeu=True)
    for i in range(n // 2): a = math.tau * i / (n // 2); L.cyl((c[0] + (rx + .06) * math.cos(a), c[1] + (ry + .06) * math.sin(a), z1 - .155), .028, .03, (math.cos(a), math.sin(a), 0), 6, .004, k2)
