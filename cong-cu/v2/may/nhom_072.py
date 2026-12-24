"""MAY-072 khoang đổ bộ (phim 46) và MAY-073 xe tự hành Mặt Trăng (phim 48, 49)."""
from nhom_069 import *
from nhom_057 import _dem_mat
from mathutils import noise as _N

def phu_bui(D, m, mau=(.150, .145, .138), nguong=.45, k=.85, min_=.10, tl=1., seed=0.):
    """Rắc bụi lên vật liệu có sẵn: dày ở mặt ngửa, mỏng ở vách, loang theo vân; pháp tuyến theo vật nên bụi đi theo vật."""
    N, K = m.node_tree.nodes, m.node_tree.links; ra = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); g = ra.inputs['Surface'].links[0].from_socket; tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Normal'], sx.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 4.0 * tl; n.inputs['Detail'].default_value = 8; mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed, seed * .7, 0); K.new(tc.outputs['Object'], mp.inputs[0]); K.new(mp.outputs[0], n.inputs['Vector'])
    def mt(op, a, c, kep=False):
        q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = kep
        for i, x in enumerate((a, c)):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: K.new(x, q.inputs[i])
        return q.outputs[0]
    f = mt('ADD', mt('MULTIPLY', mt('SUBTRACT', sx.outputs[2], nguong), 1.6), mt('MULTIPLY', mt('SUBTRACT', n.outputs['Fac'], .5), 1.7), True); f = mt('ADD', mt('MULTIPLY', f, k), mt('MULTIPLY', mt('SUBTRACT', n.outputs['Fac'], .42, True), min_ * 5), True); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (*mau, 1); d.inputs['Roughness'].default_value = 1; x = N.new('ShaderNodeMixShader'); K.new(f, x.inputs[0]); K.new(g, x.inputs[1]); K.new(d.outputs[0], x.inputs[2]); K.new(x.outputs[0], ra.inputs['Surface']); return m
def vl_xem(D, ten, nen=(.40, .385, .345), thap=1.05, cao=1.25, seed=0.):
    """Gạch chịu nhiệt cháy xém: đen kịt ở đáy, vệt khói liếm ngược lên, trên cùng còn màu kem."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3.4, 3.4, .42); mp.inputs['Location'].default_value = (seed, 0, 0); K.new(g.outputs['Position'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 9; n.inputs['Scale'].default_value = 1.0; n.inputs['Roughness'].default_value = .62; K.new(mp.outputs[0], n.inputs['Vector']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; n2.inputs['Detail'].default_value = 8; K.new(g.outputs['Position'], n2.inputs['Vector']); sz = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], sz.inputs[0])
    def mt(op, a, c, kep=False):
        q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = kep
        for i, x in enumerate((a, c)):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: K.new(x, q.inputs[i])
        return q.outputs[0]
    t = mt('DIVIDE', mt('SUBTRACT', sz.outputs[2], thap - .55), cao + .9); t = mt('ADD', t, mt('MULTIPLY', mt('SUBTRACT', n.outputs['Fac'], .5), 2.1)); t = mt('ADD', t, mt('MULTIPLY', mt('SUBTRACT', n2.outputs['Fac'], .5), .35), True); r = N.new('ShaderNodeValToRGB'); E = r.color_ramp.elements; E[0].position = .10; E[0].color = (.010, .009, .009, 1); E[1].position = .92; E[1].color = (*nen, 1); e = E.new(.34); e.color = (.045, .028, .018, 1); e = E.new(.56); e.color = (.175, .105, .058, 1); K.new(t, r.inputs[0]); K.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .82; b.inputs['Specular IOR Level'].default_value = .3; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .012; K.new(n2.outputs['Fac'], bp.inputs['Height']); K.new(bp.outputs[0], b.inputs['Normal']); return m

def m072(D):  # khoang đổ bộ hình chuông rơi trên đất, gạch chịu nhiệt cháy xém, cửa tròn mở được, dù rách phủ sau lưng
    _dem_mat(D); rnd = random.Random(72); B = bo_xuong(D, ((.110, .105, .098), (.21, .20, .185)), 72.0, gi=.22, ban=.60); GC = vl_xem(D, 'gach_chay_xem', seed=2.); CX = vl_xem(D, 'cua_chay_xem', (.30, .215, .150), 1.3, 1.0, 7.); KH = D.paint((.10, .098, .094), (.17, .165, .155), lot=(.27, .25, .23), rough=.42, ban=.62, xuoc=.70, gi=.18, tl=1.3, seed=72.1, ten='khung_titan', coat=0, chip=.0); VA = D.paint((.500, .260, .030), (.55, .33, .08), lot=(.14, .12, .10), rough=.55, ban=.66, xuoc=.50, gi=.18, tl=1.4, seed=72.2, ten='vach_canh_bao', coat=0, chip=.0); NT = D.tron('noi_that', (.33, .31, .27), .7); GH = D.tron('nem_ghe', (.060, .082, .078), .85); am = D.tron('den_am', (1, .66, .34), .4, 0, 7.0); mh = D.tron('man_hinh', (.10, .55, .42), .3, 0, 1.6); do_ = D.tron('den_do', (1, .06, .02), .35, 0, 6.0)
    PR = muot([(.23, .02), (.26, .62), (.36, 1.18), (.55, 1.54), (.80, 1.70), (1.15, 1.75), (1.50, 1.735), (1.85, 1.66), (2.20, 1.50), (2.50, 1.27), (2.75, 1.01), (2.92, .82)]); zz = [.23, .235, .25, .28, .33, .40, .48, .58, .70, .82, .93] + [.985 + .0655 * i for i in range(30)] + [2.92]
    CZ, RC = 1.50, .66; na = 132; pt = lambda a, z, o=0.: Vector(((PR(z) + o) * math.sin(a), -(PR(z) + o) * math.cos(a), z))
    def vo(L, o, k, z0=0., lo=RC + .03, dao=False):
        Z_ = [z for z in zz if z >= z0]; V = [pt(math.tau * i / na, z, o) for z in Z_ for i in range(na)]; F = []
        for j in range(len(Z_) - 1):
            for i in range(na):
                f = (j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i); c = sum((V[q] for q in f), Vector((0, 0, 0))) / 4
                if c.y < 0 and math.hypot(c.x, c.z - CZ) < lo: continue
                F.append(f[::-1] if dao else f)
        L.raw(V, F, k)
    L = Luoi(); vo(L, 0, 0); L.lathe([(1.768, .955), (1.782, .97), (1.782, 1.01), (1.768, 1.025), (1.73, 1.02), (1.73, .96)], (0, 0, 0), 'Z', 96, 1)
    # đai mép tấm nhiệt tách ở cửa: chỉ vòng dưới ô cửa nên không cắt cửa; đường ghép tấm
    MR = [math.tau * (i + .5) / 14 for i in range(14)]; goc_c = lambda a, z: math.hypot(pt(a, z).x, z - CZ) < RC + .20 and pt(a, z).y < 0
    for a in MR:
        d = []
        for z in [1.06 + .062 * i for i in range(30)]:
            if goc_c(a, z):
                if len(d) > 1: L.tube(d, .006, 4, 2, cap=False)
                d = []
            else: d.append(pt(a, z, .001))
        if len(d) > 1: L.tube(d, .006, 4, 2, cap=False)
    for z in (1.42, 1.86, 2.28, 2.62):
        d = []
        for i in range(na + 1):
            a = math.tau * i / na + math.pi
            if goc_c(a, z):
                if len(d) > 1: L.tube(d, .006, 4, 2, cap=False)
                d = []
            else: d.append(pt(a, z, .001))
        if len(d) > 1: L.tube(d, .006, 4, 2, cap=False)
    for z0, z1 in ((1.06, 1.42), (1.42, 1.86), (1.86, 2.28)):   # gạch bong, lộ lớp lót sẫm và khung
        for a in MR:
            if rnd.random() < .16 and not goc_c(a + .2, (z0 + z1) / 2) and not goc_c(a + .05, z0): b0, b1 = a + .03, a + math.tau / 14 - .03; Q = [(b0 + (b1 - b0) * u + rnd.uniform(-.012, .012), z0 + .03 + (z1 - z0 - .06) * v + rnd.uniform(-.02, .02)) for u, v in ((0, 0), (.35, .05), (.7, 0), (1, .1), (.95, .5), (1, 1), (.6, .93), (.3, 1), (.05, .85), (0, .45))]; c = pt(sum(q[0] for q in Q) / 10, sum(q[1] for q in Q) / 10, .006); L.raw([c] + [pt(*q, .006) for q in Q], [(0, 1 + i, 1 + (i + 1) % 10) for i in range(10)], 2)
    for a in [math.tau * i / 28 for i in range(28)]: L.hexb(pt(a, .99, .036), .016, .014, tuple(pt(a, .99, 1) - pt(a, .99)), 1, False)
    # cổ khoang: hộp dù đã bung, nắp vỡ
    L.lathe([(.84, 2.90), (.86, 2.93), (.86, 2.985), (.80, 3.0), (.76, 3.0), (.76, 3.095), (.70, 3.11), (.64, 3.11), (.64, 2.72), (0, 2.72)], (0, 0, 0), 'Z', 64, 1); [L.box((.80 * math.cos(a), .80 * math.sin(a), 3.03), (.07, .10, .09), .012, 1, (0, 0, math.degrees(a)), 3) for a in [math.tau * i / 8 for i in range(8)]]; L.ell((0, .05, 2.80), (1.1, 1.0, .30), None, 4, 24, 10)
    for s in (-1, 1):   # cụm lỗ phụt chỉnh hướng, cửa sổ hông, tay bám
        for a in (math.radians(62), math.radians(142)):
            p = pt(s * a, 2.02, -.01); n = (pt(s * a, 2.02, 1) - pt(s * a, 2.02)).normalized(); L.box(p, (.30, .14, .26), .03, 2, (0, 0, math.degrees(s * a)), 1); [L.lathe([(.012, -.02), (.030, .03), (.044, .07), (.038, .07), (.024, .03), (0, -.01)], p + n * .06 + Vector((0, 0, dz)), tuple(n), 16, 2) for dz in (-.065, .065)]
        a = s * math.radians(100); p = pt(a, 1.62); n = (pt(a, 1.62, 1) - p).normalized(); L.lathe([(.18, .0), (.24, .0), (.25, .025), (.24, .05), (.19, .045), (.18, .02)], p, tuple(n), 36, 1); [L.hexb(p + n * .045 + Matrix.Rotation(q, 3, n) @ Vector((0, 0, .215)), .011, .012, tuple(n), 2, False) for q in [math.tau * i / 12 for i in range(12)]]; L.lathe([(0, .030), (.12, .026), (.185, .012)], p, tuple(n), 30, 5)
        a = s * math.radians(40); L.tube([pt(a, 1.15, .0), pt(a, 1.15, .07), pt(a, 1.80, .07), pt(a, 1.80, .0)], .014, 8, 1); L.box(pt(a, 2.0, .004), (.16, .02, .10), .01, 1, (0, 0, math.degrees(a)), 3)
    cuon(L, 'KHOANG 02', .155, lambda u, v, o: pt(-1.02 + u / 1.72, 1.90 + v, .006 + o), 2, .003, 6); cuon(L, 'LỐI RA', .115, lambda u, v, o: pt(.80 + u / 1.72, 2.03 + v, .006 + o), 3, .003, 6)
    D.thay('Mesh_0', L, GC, KH, B['toi'], VA, D.tron('bao_du', (.30, .155, .060), .9), B['kinh'], goc=36)
    # cổ cửa tròn, trong khoang có ghế, bảng đồng hồ, đèn
    c0 = (0, -1.70, CZ); L = Luoi(); L.lathe([(.655, -.42), (.80, -.36), (.815, .14), (.80, .20), (.74, .235), (.68, .235), (.655, .20), (.645, .06), (.655, -.42)], c0, '-Y', 72, 0); [L.hexb((.748 * math.cos(a), -1.937, CZ + .748 * math.sin(a)), .020, .018, '-Y', 1, False) for a in [math.tau * (i + .5) / 20 for i in range(20)]]; L.ring((0, -1.925, CZ), .665, .016, 'Y', 64, 6, 2); [L.box((s * .84, -1.80, .95), (.14, .30, .10), .02, 1, (0, s * 38, 0), 0) for s in (-1, 1)]; D.thay('vien_cua_tron', L, KH, B['crom'], B['cao'], goc=38)
    L = Luoi(); vo(L, -.09, 0, .70, RC + .02, True); L.cyl((0, 0, .74), 1.55, .05, 'Z', 48, .01, 0); L.box((0, .10, .90), (.62, .90, .16), .06, 3, (8, 0, 0), 1); L.box((0, .66, 1.32), (.62, .16, .95), .06, 3, (-22, 0, 0), 1); L.box((0, .86, 1.86), (.36, .13, .26), .05, 3, (-22, 0, 0), 1); [L.tube([(s * .20, .60, 1.70), (s * .17, .42, 1.30), (s * .10, .12, 1.03)], .020, 6, 2) for s in (-1, 1)]; [L.box((s * .40, .30, 1.10), (.08, .52, .05), .02, 2, None, 2) for s in (-1, 1)]
    L.box((.95, .35, 1.55), (.12, .9, .75), .03, 2, (0, 0, 18), 2); [L.box((.875, .10 + .24 * j, 1.72 - .22 * i), (.03, .18, .14), .01, 1, (0, 0, 18), 4 if (i + j) % 3 else 5) for i in range(3) for j in range(3)]; L.box((-1.0, .45, 1.45), (.30, .8, .9), .05, 2, (0, 0, -20), 2); L.box((0, .30, 2.44), (.9, .20, .05), .02, 1, None, 3); L.box((-.55, -.85, 1.95), (.10, .30, .06), .02, 1, None, 3); trong = D.them('trong_khoang', L, NT, GH, B['gam'], am, mh, do_, goc=36)
    # cánh cửa tròn: vỏ cháy, gân, tay quay, bản lề trái
    L = Luoi(); c1 = (0, -1.96, CZ); L.lathe([(0, .120), (.30, .112), (.52, .088), (.66, .045), (.705, .0), (.70, -.04), (.64, -.07), (0, -.07)], c1, '-Y', 72, 0); L.lathe([(.60, .070), (.62, .085), (.655, .072), (.68, .035)], c1, '-Y', 72, 1); [L.box((.44 * math.cos(a), -2.052, CZ + .44 * math.sin(a)), (.30, .022, .035), .006, 1, (0, -math.degrees(a), 0), 1) for a in [math.tau * i / 6 + .52 for i in range(6)]]; [L.box((.655 * math.cos(a), -1.99, CZ + .655 * math.sin(a)), (.10, .05, .07), .012, 1, (0, -math.degrees(a), 0), 2) for a in [math.tau * i / 8 + .39 for i in range(8)]]
    [L.box((-.76, -1.965, CZ + e * .22), (.18, .07, .09), .015, 2, None, 1) for e in (-1, 1)]; [L.cyl((-.835, -1.965, CZ + e * .22), .038, .15, 'Z', 16, .005, 2) for e in (-1, 1)]; L.tube([(.30, -2.05, CZ - .20), (.30, -2.105, CZ - .20), (.30, -2.105, CZ + .20), (.30, -2.05, CZ + .20)], .016, 8, 2); L.lathe([(.0, .0), (.62, .0), (.62, -.05), (0, -.05)], (0, -1.88, CZ), '-Y', 48, 1); [L.box((0, -1.865, CZ + .30 * e), (.9, .03, .07), .01, 1, None, 2) for e in (-1, 0, 1)]; cua = D.thay('cua_chay_xem', L, CX, KH, B['crom'], goc=38)
    L = Luoi(); L.lathe([(.150, .0), (.195, .0), (.20, .022), (.185, .040), (.155, .036), (.15, .015)], (0, -2.075, CZ + .12), '-Y', 36, 1); L.lathe([(0, .030), (.10, .026), (.155, .012)], (0, -2.075, CZ + .12), '-Y', 30, 0); [L.hexb((.176 * math.cos(a), -2.112, CZ + .12 + .176 * math.sin(a)), .009, .010, '-Y', 2, False) for a in [math.tau * i / 8 for i in range(8)]]; kc = D.thay('kinh_cua', L, B['kinh'], KH, B['toi'], goc=40)
    for q in D.nhom('soc_son_am'):   # đèn dọc hai bên cửa
        c, lo, hi = D.bb(q); L = Luoi(); L.box((c.x, c.y + .03, c.z), (.075, .06, 1.16), .02, 2, None, 0); L.box((c.x, c.y - .008, c.z), (.040, .03, 1.02), .012, 2, None, 1); [L.box((c.x, c.y - .012, c.z - .45 + .15 * i), (.062, .035, .014), 0, 1, None, 0) for i in range(7)]; [L.tube([(c.x, c.y + .04, c.z + e * .5), (c.x * .93, -1.50, c.z + e * .5)], .016, 6, 0) for e in (-1, 1)]; D.thay(q.name, L, KH, am, goc=40)
    for q in D.nhom('be_cham_dat'):   # càng trượt giảm chấn: ván cong hai đầu, thanh chống ống lồng móp
        c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1; L = Luoi(); n = 22; V = []
        for i in range(n + 1): t = i / n; y = -1.62 + 3.24 * t; zc = .055 + .115 * max(0, (abs(2 * t - 1) - .72) / .28) ** 1.6; w = .29 * (1 - .35 * max(0, (abs(2 * t - 1) - .78) / .22) ** 2); V += [(c.x - w, y, zc - .05), (c.x + w, y, zc - .05), (c.x + w, y, zc - .01), (c.x + w * .8, y, zc + .02), (c.x - w * .8, y, zc + .02), (c.x - w, y, zc - .01)]
        L.raw(V, [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(n) for j in range(6)] + [tuple(range(5, -1, -1)), tuple(n * 6 + j for j in range(6))], 0); [L.box((c.x + a * .13, 0, .085), (.05, 2.5, .05), .01, 1, None, 1) for a in (-1, 1)]
        for y in (-1.0, 1.0): L.tube([(c.x, y, .10), (c.x * .92, y * .86, .50)], .055, 12, 2); L.tube([(c.x * .96, y * .93, .30), (c.x * .88, y * .74, .74)], .075, 12, 1); L.tube([(c.x, y * .45, .10), (c.x * .90, y * .80, .56)], .030, 8, 1); L.ell((c.x, y, .11), (.17, .17, .13), None, 1, 14, 8)
        D.thay(q.name, L, KH, B['gam'], B['crom'], goc=38)
    # dù rách: tỏa từ cổ khoang, trùm sau lưng rồi đổ xuống đất, múi cam trắng, thủng và tướp mép
    CAM = D.tron('vai_du_cam', (.480, .130, .028), .9, 0); TR = D.tron('vai_du_trang', (.500, .480, .435), .9, 0); [phu_bui(D, m, (.13, .095, .065), .75, .55, .13, 1.4, 3. + i) for i, m in enumerate((CAM, TR))]; nu, nv = 70, 60; ga = lambda u: -.62 + 2.02 * u   # góc quanh trục, 0 là phía sau
    V = {}; tuong = lambda *p: _N.noise(Vector(p))
    def vai(u, v):
        a = ga(u); s = 4.35 * v; nep = (.5 + .5 * math.sin(u * 46 + 2.2 * tuong(u * 3, v * 3, 1))) * (.03 + .13 * min(1, s / 2.6)); d = Vector((math.sin(a), math.cos(a), 0)); w = Vector((math.cos(a), -math.sin(a), 0))
        if s < .28: r, z = .70 + .28 * (s / .28) * .8, 3.09 - .06 * (s / .28) ** 2
        else:
            q = min(1, (s - .28) / 2.86); z = 3.03 * (1 - q) + .06 * q; r = PR(max(.30, min(2.9, z))) + .05 + .10 * math.sin(math.pi * q) if z > 1.0 else 1.80 + (1.0 - z) * .55
            if s > 3.14: r += (s - 3.14) * 1.02; z = .05
        p = d * (r + nep) + w * (.10 * tuong(u * 5, v * 6, 8) + .22 * max(0, s - 2.6) * tuong(u * 2.4, 3, v * 2)); p.z = z + (nep * .9 + .10 * abs(tuong(u * 7, v * 9, 4)) if s > 2.9 else nep * .25); return p
    G = [[vai(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]; L = Luoi(); VV = [p for h in G for p in h]; F0, F1 = [], []
    for j in range(nv):
        for i in range(nu):
            u, v = (i + .5) / nu, (j + .5) / nv; mep = min(u, 1 - u) * 1.9; rach = tuong(u * 9, v * 5, 21) + .7 * tuong(u * 21, v * 11, 5)
            if mep < .05 + .10 * abs(tuong(v * 14, 2, 9)) or v > .93 + .07 * tuong(u * 24, 0, 3) or (v > .22 and rach > .47) or (.36 < v < .95 and abs(u - .43 - .03 * tuong(v * 9, 1, 1)) < .012 + .022 * max(0, v - .5)): continue
            f = (j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i); (F0 if int(u * 9) % 2 else F1).append(f)
    L.raw(VV, F0, 0); L.raw(VV, F1, 1); [L.tube([G[j][i] + Vector((0, 0, .004)) for j in range(0, int(nv * .9))], .007, 4, 2, cap=False) for i in [int(nu * k / 9) for k in (1, 2, 3, 5, 6, 7, 8)]]; D.thay('du_san_khau', L, CAM, TR, D.tron('day_du', (.32, .30, .26), .9), goc=70)
    for i, q in enumerate(D.nhom('day_vai_buong')):   # dây dù từ cổ khoang, chùng và vướng
        L = Luoi()
        for k in range(3): a = -.5 + .42 * i + .10 * k; d = Vector((math.sin(a), math.cos(a), 0)); e = Vector((math.cos(a), -math.sin(a), 0)); P = [d * .74 + Vector((0, 0, 3.05)), d * .95 + Vector((0, 0, 3.17 + .05 * k)), d * 1.25 + e * rnd.uniform(-.2, .2) + Vector((0, 0, 2.86)), d * 1.62 + e * rnd.uniform(-.3, .3) + Vector((0, 0, 2.30)), d * 1.98 + e * rnd.uniform(-.35, .35) + Vector((0, 0, 1.45)), d * 2.05 + e * rnd.uniform(-.4, .4) + Vector((0, 0, .7)), d * (2.45 + .3 * rnd.random()) + e * rnd.uniform(-.5, .5) + Vector((0, 0, .20))]; L.tube(smooth(P, 4), .0075, 5, 0)
        D.thay(q.name, L, D.tron('day_du', (.32, .30, .26), .9), goc=70)
    # ăng ten cứu hộ dựng lên, đèn nháy
    ba = Vector((-.74, .30, 3.02)); L = Luoi(); L.box(ba, (.12, .12, .10), .02, 2, None, 0); D.them('de_ang_ten', L, KH, goc=38); L = Luoi(); L.tube([ba + Vector((0, 0, .04)), ba + Vector((0, 0, .60))], .013, 8, 0); L.tube([ba + Vector((0, 0, .60)), ba + Vector((0, 0, 1.15))], .007, 6, 0); L.cyl(ba + Vector((0, 0, .62)), .030, .07, 'Z', 14, .006, 1); L.ell(ba + Vector((0, 0, 1.16)), (.03, .03, .03), None, 1, 10, 6); at = D.them('ang_ten_cuu_ho', L, B['crom'], do_, goc=40)
    for m in {id(m): m for m in (KH, VA, B['gam'])}.values(): phu_bui(D, m, (.12, .085, .058), .55, .55, .10, 1.2, 1.)
    nhe_ = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, (t - a) / (b - a)))); D.xoay('cua_tron', (-.835, -1.965, CZ), 'Z', [cua, kc], lambda t: -112 * nhe_(t, .08, .42) * (1 - nhe_(t, .74, .97))); D.xoay('ang_ten', tuple(ba + Vector((0, 0, .04))), 'X', [at], lambda t: 84 * nhe_(t, .20, .45) * (1 - nhe_(t, .72, .95)))
    return dict(goc=((-30, 9), (34, 12), (146, 15), (90, 5)), can=((-.1, -1.75, 1.75), .40, -26, 6), khung=48, moc=(('mo_cua', .08), ('dung_ang_ten', .20)), note='Cửa tròn mở 112 độ thấy ghế và bảng điều khiển sáng đèn, ăng ten cứu hộ dựng rồi gập. Dù rách trùm sau lưng, nằm cả trên đất. Khớp: cửa, ăng ten.')
