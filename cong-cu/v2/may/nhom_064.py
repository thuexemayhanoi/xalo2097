"""MAY-064, 068: hai đoàn tàu dài: tàu hàng Đường Dài 15 toa (phim 35), tàu cao tốc Bắc Đẩu 8 toa (phim 39)."""
from nhom_057 import *
from nhom_057 import _dem_mat
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

def tam_cong(o):
    """Tâm hộp bao các điểm điều khiển của đường cong, theo mét ngoài đời: V1 hay để gốc ở 0 rồi vẽ lệch."""
    P = [o.matrix_world @ Vector(q.co[:3]) for sp in o.data.splines for q in (sp.bezier_points if sp.type == 'BEZIER' else sp.points)]; return Vector([(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)])
def dung_chung(D, o, src):
    """Vật V1 cùng cỡ dùng chung một lưới; vị trí riêng vẫn giữ."""
    if o.type != 'MESH':   # đường cong V1: giữ làm khung gốc, lưới mới là con của nó
        o2 = bpy.data.objects.new(o.name + '_luoi_v2', src.data); D.col.objects.link(o2); o2.parent = o; o2.matrix_parent_inverse = Matrix.Identity(4); g = src.parent if src.name.endswith('_luoi_v2') and src.parent and src.parent.type != 'MESH' else src; o2.matrix_basis = o.matrix_world.inverted() @ Matrix.Translation(tam_cong(o) - tam_cong(g)) @ g.matrix_world if g.type == 'CURVE' else Matrix.Identity(4); o.data = o.data.copy(); o.data.bevel_depth = 0; o.data.extrude = 0; D.done.add(o.name); D.new.append(o2); return o2
    a, b = o.matrix_world, src.matrix_world; assert max(abs(a[i][j] - b[i][j]) for i in range(3) for j in range(3)) < 1e-4, o.name; o.data = src.data; [o.modifiers.remove(q) for q in list(o.modifiers)]; D.done.add(o.name); return o
def vl_vet_gi(D, ten='vet_gi_chay', c0=(.115, .042, .016), c1=(.050, .022, .012), day_=1.0):
    """Vệt nước gỉ chảy dọc xuống: mỏng, trong ở rìa, vân kéo dài theo chiều đứng, mỗi vật một vân."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); r = N.new('ShaderNodeObjectInfo'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (7 / day_, 7 / day_, .8 / day_); K.new(tc.outputs['Object'], mp.inputs[0]); K.new(r.outputs['Random'], mp.inputs['Location'])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.0; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .6; K.new(mp.outputs[0], n.inputs['Vector']); q = N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = .40; q.color_ramp.elements[1].position = .66; q.color_ramp.elements[0].color = (0, 0, 0, 1); q.color_ramp.elements[1].color = (.88, .88, .88, 1); K.new(n.outputs['Fac'], q.inputs[0]); K.new(q.outputs[0], b.inputs['Alpha'])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*c1, 1); x.inputs[7].default_value = (*c0, 1); K.new(n.outputs['Fac'], x.inputs[0]); K.new(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .2; return m
def vet_chay(L, p, u, n, w, h, rnd, k=0, o=.008):
    """Một mảng vệt chảy: mép trên thẳng ở p, các ngón dài ngắn khác nhau chảy xuống."""
    p, u, n = Vector(p), Vector(u).normalized(), Vector(n).normalized(); m = max(4, int(rnd.uniform(6, 11))); D_ = [h * rnd.uniform(.12, 1) ** 1.5 for _ in range(m + 1)]; D_[0] = D_[-1] = h * .06; V = [p + u * w * (j / m - .5) + n * o for j in range(m + 1)] + [p + u * w * ((j + rnd.uniform(-.25, .25) * (0 < j < m)) / m - .5) + n * o - Z * D_[j] for j in range(m + 1)]; f = 1 if u.cross(Z).dot(n) > 0 else -1; L.raw(V, [(j + m + 1, j + m + 2, j + 1, j)[::f] for j in range(m)], k)
def soc_cheo(L, fn, w, h, be, buoc, k, nghieng=.7):
    """Sọc cảnh báo chéo cắt gọn trong khung w × h; fn(u, v) trả về điểm trên mặt."""
    x = -w / 2 - h * nghieng
    while x < w / 2:
        P = [(x, -h / 2), (x + be, -h / 2), (x + be + h * nghieng, h / 2), (x + h * nghieng, h / 2)]
        for lim, sg in ((-w / 2, 1), (w / 2, -1)):
            Q = []
            for a, b in zip(P, P[1:] + P[:1]):
                ia, ib = (a[0] - lim) * sg >= 0, (b[0] - lim) * sg >= 0
                if ia: Q.append(a)
                if ia != ib: r = (lim - a[0]) / (b[0] - a[0]); Q.append((lim, a[1] + (b[1] - a[1]) * r))
            P = Q
            if len(P) < 3: break
        if len(P) >= 3: L.raw([fn(*q) for q in P], [tuple(range(len(P)))], k)
        x += buoc
def doi_mau(o, thay):
    """Đổi vật liệu riêng cho một vật trong khi vẫn dùng chung lưới: thay = {ô: vật liệu}."""
    for i, m in thay.items(): o.material_slots[i].link = 'OBJECT'; o.material_slots[i].material = m
def cum_theo_y(D, goc): return sorted(D.nhom(goc), key=lambda q: (round(D.bb(q)[0].y, 1), D.bb(q)[0].x))
def moc_toa(D, B, q0, r_day=.055):
    """Móc nối tự động hai nửa, ống hơi võng, xích an toàn."""
    c, lo, hi = D.bb(q0); L = Luoi(); [L.box((0, c.y + e * .25, c.z), (.20, .20, .17), .02, 1, None, 0) for e in (-1, 1)]
    for e in (-1, 1): L.prism([(p.x, p.y) for p in bo_goc([(-.17, .02), (.14, .02), (.17, .12), (.06, .17), (.04, .09), (-.07, .08), (-.09, .20), (-.18, .16)], .02, 2)], .22, (0, c.y - e * .11, c.z), Matrix.Rotation(R(180 if e > 0 else 0), 3, 'Z'), 0, 1, 1)
    for x in (-.42, .42): L.tube(smooth([Vector((x, c.y - .33, c.z + .02)), Vector((x, c.y - .16, c.z - .17)), Vector((x, c.y + .16, c.z - .17)), Vector((x, c.y + .33, c.z + .02))], 2), .026, 6, 2)
    [L.ring((.22, c.y - .24 + .12 * i, c.z - .10 - .07 * math.sin(math.pi * (i + .5) / 5)), .045, .012, 'X' if i % 2 else 'Z', 8, 4, 1) for i in range(5)]; return L

def bo_banh_ray(D, B, vong=2):
    """Bánh sắt có gờ, mâm khoét lỗ, moay ơ bu lông; mỗi trục một khớp quay. Trả {y: [(vật, y, z)]}."""
    LB, MM, LO = cum_theo_y(D, 'lop_banh'), cum_theo_y(D, 'mam'), cum_theo_y(D, 'loi_mam'); src = {}; TR = {}
    for ten, ds in (('l', LB), ('m', MM), ('o', LO)):
        for q in ds:
            c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1; r = (hi.z - lo.z) / 2; kh = (ten, s, round(hi.x - lo.x, 2), round(r, 2), round(abs(c.x), 2)); y = round(c.y, 1); zt = r if ten == 'l' else c.z; R0 = zt
            if kh not in src:
                L = Luoi(); p = (c.x, c.y, c.z); ax = 'X' if s > 0 else '-X'
                if ten == 'l': r_ = r; L.lathe([(r_ * .76, -.07), (r_ * .955, -.10), (r_, -.10), (r_, -.135 + .0), (r_ * .97, -.13)], p, ax, 40, 0) if False else L.lathe([(r_ * .80, .10), (r_ * .93, .115), (r_ * .94, -.06), (r_, -.085), (r_, -.118), (r_ * .80, -.11)], p, ax, 26, 0); L.tube([(0, c.y, c.z), (c.x, c.y, c.z)], .075, 8, 1, cap=False)
                elif ten == 'm': rm = .445; L.lathe([(.12, .055), (.20, .045), (.32, .000), (rm, .02)], (c.x - s * .06, c.y, c.z), ax, 26, 0); [L.lathe([(0, .0), (.045, .004)], (c.x - s * .036, c.y + .29 * math.cos(a), c.z + .29 * math.sin(a)), ax, 7, 1) for a in [math.tau * i / 6 for i in range(6)]]
                else: L.lathe([(.13, -.05), (.125, .03), (.10, .045), (0, .05)], (c.x - s * .02, c.y, c.z), ax, 16, 0); [L.box((c.x + s * .018, c.y + .085 * math.cos(a), c.z + .085 * math.sin(a)), (.018, .022, .022), 0, 1, (math.degrees(a), 0, 0), 0) for a in [math.tau * i / 5 for i in range(5)]]
                src[kh] = D.thay(q.name, L, *((B['thep'], B['gam']) if ten == 'l' else (B['gi'], B['toi']) if ten == 'm' else (B['gam'],)), goc=38)
            else: dung_chung(D, q, src[kh])
            TR.setdefault(y, []).append((q, c.y, c.z))
    [D.xoay(f'truc_{i + 1:02d}', (0, o[0][1], o[0][2]), 'X', [q for q, _, _ in o], lambda t: 360 * vong * t) for i, (y, o) in enumerate(sorted(TR.items()))]
    return TR

def m064(D):  # tàu hàng Đường Dài: đầu máy tròn già sơn xanh két, 14 toa gỗ, tôn, phủ bạt phai màu; toa 15 đỏ sẫm, kín bưng, có đèn riêng
    _dem_mat(D); rnd = random.Random(64); B = bo_xuong(D, ((.030, .085, .090), (.075, .150, .150)), 64.0, gi=.42, ban=.55); g_ = lambda *c, s, t, **k: D.paint(c, tuple(min(1, q * 1.45 + .03) for q in c), lot=(.17, .080, .045), rough=.62, ban=.55, xuoc=.55, gi=.48, tl=.35, seed=64 + s, ten=t, coat=0, chip=-.04, **k)
    MT = [g_(.250, .095, .040, s=.1, t='toa_nau_dat'), g_(.100, .125, .140, s=.2, t='toa_xam_xanh'), g_(.330, .205, .070, s=.3, t='toa_vang_dat'), g_(.095, .120, .060, s=.4, t='toa_reu')]; DO = D.paint((.300, .012, .010), (.380, .045, .032), lot=(.10, .045, .03), rough=.40, ban=.35, xuoc=.45, gi=.22, tl=.4, seed=64.9, ten='toa_15_do', coat=.10, chip=-.02); bat = [D.vl('037', .6, .3, 0, 1.6, 64.1)] if False else [D.paint((.155, .150, .105), (.24, .23, .17), rough=.95, ban=.6, xuoc=.1, gi=0, tl=.8, seed=64.5, ten='bat_phu', coat=0)]
    vg = D.paint((.60, .38, .030), (.68, .48, .12), rough=.5, ban=.5, xuoc=.6, gi=.25, tl=.5, seed=64.6, ten='vach_vang'); am = D.tron('cua_am', (1, .62, .26), .5, 0, 1.6); go = B['go2']; MC = [*MT, DO, *bat]
    # ===== đầu máy
    c0 = Vector((0, 0, 2.12)); L = Luoi(); L.lathe([(0, -8.06), (1.30, -8.06), (1.385, -7.98), (1.385, -.30), (1.30, -.23), (0, -.23)], (0, 0, 2.12), 'Y', 44, 0)
    for y in (-7.72, -6.36, -5.0, -3.64, -2.72): L.lathe([(1.385, -.045), (1.415, -.035), (1.415, .035), (1.385, .045)], (0, y, 2.12), 'Y', 44, 1); [L.hexb((1.41 * math.cos(a), y, 2.12 + 1.41 * math.sin(a)), .018, .012, (math.cos(a), 0, math.sin(a)), 2, False) for a in [R(20 + 35 * i) for i in range(5)]]
    L.lathe([(.44, -.02), (.52, 0), (.50, .10), (.42, .42), (.34, .54), (.12, .60), (0, .61)], (0, -4.30, 3.44), 'Z', 32, 0); L.lathe([(.40, -.02), (.46, 0), (.44, .12), (.36, .34), (0, .42)], (0, -3.18, 3.44), 'Z', 32, 1); [L.lathe([(.05, 0), (.05, .16), (.075, .17), (.075, .24), (.03, .30), (0, .30)], (x, -2.86, 3.46), 'Z', 14, 3) for x in (-.18, .18)]   # vòm hơi, còi
    for s in (-1, 1):
        L.tube([(s * 1.20, -7.80, 3.20), (s * 1.24, -7.4, 3.22), (s * 1.24, -2.85, 3.22), (s * 1.20, -2.70, 3.16)], .022, 8, 3); [L.tube([(s * 1.10, y, 3.02), (s * 1.24, y, 3.22)], .014, 6, 3) for y in (-7.0, -5.6, -4.2, -3.0)]   # tay vịn dọc nồi
        L.tube(smooth([Vector((s * 1.30, -7.5, 2.75)), Vector((s * 1.46, -7.0, 2.62)), Vector((s * 1.47, -4.6, 2.56)), Vector((s * 1.45, -3.2, 2.70)), Vector((s * 1.36, -2.72, 2.80))], 3), .045, 9, 2); L.tube([(s * 1.42, -7.2, 1.70), (s * 1.42, -2.7, 1.70)], .030, 7, 1); [L.box((s * 1.42, y, 1.70), (.10, .09, .10), .01, 1, None, 1) for y in (-6.6, -5.2, -3.8)]
        cuon(L, 'ĐƯỜNG DÀI', .46, lambda u, v, o, s=s: Vector((s * (1.392 + o) * math.cos(R(6) + v / 1.39), -5.0 + s * u, 2.12 + (1.392 + o) * math.sin(R(6) + v / 1.39))), 4, .006, 5)
    D.thay('than_dau_tron', L, B['son'], B['gam'], B['gi'], B['thep'], vg, goc=36)
    L = Luoi(); L.lathe([(0, -8.30), (.30, -8.29), (.95, -8.22), (1.10, -8.16), (1.16, -8.10), (1.16, -8.03), (0, -8.03)], (0, 0, 2.09), 'Y', 48, 0); [L.hexb((1.10 * math.cos(a), -8.165, 2.09 + 1.10 * math.sin(a)), .026, .022, '-Y', 1, False) for a in [math.tau * i / 20 for i in range(20)]]; [L.box((-.55 * 1, -8.27, 2.09 + dz), (1.0, .05, .07), .012, 1, None, 1) for dz in (-.45, .45)]; [L.cyl((-1.06, -8.26, 2.09 + dz), .05, .18, 'Z', 12, .004, 1) for dz in (-.45, .45)]
    L.ring((0, -8.39, 2.02), .19, .022, 'Y', 26, 7, 1); [L.tube([(0, -8.39, 2.02), (.19 * math.cos(a), -8.39, 2.02 + .19 * math.sin(a))], .014, 6, 1) for a in [R(90 + 120 * i) for i in range(3)]]; L.cyl((0, -8.34, 2.02), .05, .16, 'Y', 14, .004, 1); L.text('09', .34, (.42, -8.275, 1.52), (90, 0, 0), 2, .006, min_=6); [L.box((s * .98, -8.17, 1.10), (.16, .10, .30), .02, 1, None, 1) for s in (-1, 1)]; D.thay('tam_dau_tau', L, B['son2'], B['gam'], vg, goc=38)
    L = Luoi(); L.lathe([(.225, .02), (.262, .0), (.275, .10), (.262, .16), (.20, .30), (0, .34)], (0, -8.54, 2.57), 'Y', 36, 0); L.lathe([(0, .16), (.12, .14), (.225, .03)], (0, -8.54, 2.57), 'Y', 30, 1); L.ell((0, -8.46, 2.57), (.10, .06, .10), None, 2, 16, 10); L.lathe([(0, .0), (.10, .006), (.222, .018)], (0, -8.545, 2.57), 'Y', 30, 3); L.box((0, -8.30, 2.30), (.12, .22, .10), .02, 1, None, 0); D.thay('den_tau', L, B['gam'], B['crom'], B['am'], B['trong'], goc=46)
    L = Luoi(); L.lathe([(.43, -.06), (.36, .10), (.33, .22), (.35, .82), (.46, 1.02), (.47, 1.12), (.40, 1.12), (.32, .90), (.29, .60), (0, .55)], (0, -5.48, 3.22), 'Z', 36, 0); L.lathe([(.47, 1.0), (.485, 1.02), (.485, 1.09), (.47, 1.11)], (0, -5.48, 3.22), 'Z', 36, 1); [L.hexb((.395 * math.cos(a), -5.48 + .395 * math.sin(a), 3.24), .02, .016, 'Z', 1, False) for a in [math.tau * i / 10 for i in range(10)]]; D.thay('ong_khoi_tinh', L, B['gi'], B['gam'], goc=36)
    # khung gầm, sàn dọc hai bên, bình hơi, xi lanh, lưỡi gạt
    L = Luoi(); [L.box((s * .60, -3.17, .86), (.13, 7.2, .34), .02, 1, None, 0) for s in (-1, 1)]; [L.box((0, y, .84), (1.2, .20, .24), .02, 1, None, 0) for y in (-6.7, -5.35, -3.05, -.45)]
    for s in (-1, 1):
        L.box((s * 1.10, -4.72, 1.30), (.44, 4.25, .05), .01, 1, None, 1); [L.box((s * 1.10, -6.70 + .36 * i, 1.335), (.38, .05, .018), .004, 1, None, 3) for i in range(12)]; [L.prism([(-.02, 0), (.40, .0), (-.02, -.34)], .04, (s * .88, y, 1.27), Matrix(((s, 0, 0), (0, 0, 1), (0, 1, 0))), .004, 0, 1) for y in (-6.4, -5.0, -3.4)]
        L.lathe([(0, 0), (.20, .02), (.25, .10), (.25, 1.20), (.20, 1.28), (0, 1.30)], (s * 1.02, -5.95, .98), 'Y', 24, 2); [L.lathe([(.25, -.03), (.265, -.03), (.265, .03), (.25, .03)], (s * 1.02, y, .98), 'Y', 24, 0) for y in (-5.65, -4.98)]
        L.lathe([(0, 0), (.27, .0), (.29, .03), (.29, .86), (.27, .89), (0, .89)], (s * 1.12, -8.05, .82), 'Y', 28, 1); [L.hexb((s * 1.12 + .22 * math.cos(a), -8.06, .82 + .22 * math.sin(a)), .02, .018, '-Y', 3, False) for a in [math.tau * i / 8 for i in range(8)]]; L.cyl((s * 1.12, -7.02, .82), .045, .55, 'Y', 12, .003, 3); [L.box((s * 1.08, y, z), (.40, .30, .03), .006, 1, None, 0) for y, z in ((-7.35, .46), (-7.2, .80))]
    dg = lambda u, v: (lambda a: Vector((1.28 * math.sin(a), -8.10 - .62 * math.cos(a) - .26 * (1 - v) ** 1.4 * math.cos(a), .14 + .74 * v)))(R(-88 + 176 * u)); [L.tube([dg(i / 14, v) for i in range(15)], .042, 8, 0) for v in (0, 1)]; [L.tube([dg((i + .5) / 15, v) for v in (0, .33, .66, 1)], .026, 6, 0) for i in range(15)]; L.box((0, -8.26, .96), (2.62, .22, .30), .03, 2, None, 3); [L.box((-1.12 + .32 * i, -8.375, .96), (.15, .012, .27), 0, 1, (0, 28, 0), 4) for i in range(8)]; [L.lathe([(.05, 0), (.06, .16), (.15, .18), (.16, .22), (0, .24)], (s * .82, -8.36, .96), '-Y', 20, 3) for s in (-1, 1)]
    D.thay('dau_may_nguon', L, B['gam'], B['son2'], B['gi'], B['thep'], vg, goc=38)
    # buồng lái: hai cửa sổ mỗi bên, cửa sau, kính trước hai mắt, ghế, bảng đồng hồ
    L = Luoi(); x1, y0, y1, z0, z1 = 1.48, -2.58, 1.28, 1.21, 3.66
    for s in (-1, 1):
        CS = [(-2.05, -1.05), (-.70, .30)]; ys = [y0, -2.05, -1.05, -.70, .30, y1]; [L.box((s * x1, (a + b) / 2, (z0 + z1) / 2), (.06, b - a, z1 - z0), 0, 1, None, 0) for a, b in ((y0, -2.05), (-1.05, -.70), (.30, y1))]; [(L.box((s * x1, (a + b) / 2, (z0 + 2.42) / 2), (.06, b - a, 2.42 - z0), 0, 1, None, 0), L.box((s * x1, (a + b) / 2, (3.36 + z1) / 2), (.06, b - a, z1 - 3.36), 0, 1, None, 0), L.box((s * (x1 - .005), (a + b) / 2, 2.89), (.012, b - a, .94), 0, 1, None, 3), L.tube(bo_goc([(s * 1.515, a, 2.42), (s * 1.515, b, 2.42), (s * 1.515, b, 3.36), (s * 1.515, a, 3.36)], .06, 3), .024, 6, 1, closed=True), L.box((s * 1.53, (a + b) / 2, 2.40), (.10, b - a + .12, .04), .008, 1, None, 1)) for a, b in CS]
        L.box((s * 1.516, -.64, 1.72), (.012, 3.6, .13), 0, 1, None, 2); [L.tube([(s * 1.52, y, 1.30), (s * 1.62, y, 1.34), (s * 1.62, y, 2.9), (s * 1.52, y, 2.95)], .017, 6, 5) for y in (.52, 1.16)]; [L.box((s * 1.42, .84, z), (.26, .56, .035), .006, 1, None, 1) for z in (.42, .76, 1.10)]; [L.tube([(s * 1.42, .84 + e * .27, .40), (s * 1.42, .84 + e * .27, 1.24)], .016, 6, 1) for e in (-1, 1)]; cuon(L, 'ĐD 09', .30, lambda u, v, o, s=s: Vector((s * (1.512 + o), -.64 + s * u, 2.02 + v)), 2, .005, 5)
    for y, m in ((y0, 0), (y1, 0)): [L.box((x, y, (z0 + z1) / 2), (w, .06, z1 - z0), 0, 1, None, m) for x, w in ((-1.35, .26), (1.35, .26))]; L.box((0, y, 1.80), (2.44, .06, 1.18), 0, 1, None, m); L.box((0, y, 3.52), (2.44, .06, .28), 0, 1, None, m); L.box((0, y, 2.88), (.40, .06, 1.0), 0, 1, None, m); [(L.box((s * .71, y, 2.89), (1.02, .012, .99), 0, 1, None, 3), L.tube(bo_goc([(s * .71 - .5, y + (-.04 if y < 0 else .04), 2.41), (s * .71 + .5, y + (-.04 if y < 0 else .04), 2.41), (s * .71 + .5, y + (-.04 if y < 0 else .04), 3.37), (s * .71 - .5, y + (-.04 if y < 0 else .04), 3.37)], .06, 3), .024, 6, 1, closed=True)) for s in (-1, 1)]
    L.box((0, -.65, 1.25), (2.9, 3.8, .08), 0, 1, None, 1); L.box((0, -2.30, 1.95), (1.9, .40, 1.2), .04, 2, None, 1); [L.lathe([(0, 0), (.09, 0), (.10, .015), (.10, .03), (0, .03)], (-.6 + .3 * i, -2.09, 2.35), 'Y', 18, 6) for i in range(5)]; L.tube([(.35, -2.0, 2.1), (.35, -1.75, 2.45)], .018, 7, 5); L.box((.55, -1.1, 1.75), (.5, .5, .12), .03, 2, None, 4); L.box((.55, -.86, 2.1), (.5, .1, .62), .03, 2, None, 4); D.thay('cab_tau', L, B['son'], B['gam'], vg, B['kinh'], go, B['thep'], am, goc=36)
    L = Luoi(); f = lambda x: 3.66 + .235 * (1 - (abs(x) / 1.56) ** 2.4); XS = [-1.56 + 3.12 * i / 16 for i in range(17)]; L.raw([(x, y, f(x) + d) for d in (0, -.05) for y in (-2.63, 1.53) for x in XS], [(i, i + 1, i + 18, i + 17) for i in range(16)] + [(i + 34 + 17, i + 34 + 18, i + 34 + 1, i + 34) for i in range(16)] + [(i + 34, i + 35, i + 1, i) for i in range(16)] + [(i + 17, i + 18, i + 52, i + 51) for i in range(16)] + [(0, 17, 51, 34), (16, 50, 67, 33)], 0); [L.tube([Vector((x, y, f(x) + .008)) for x in XS], .016, 5, 0) for y in (-2.2, -.55, 1.1)]; L.box((0, -.4, 3.885), (.70, .9, .05), .015, 1, None, 1); D.thay('mai_cabin_tau', L, B['son2'], B['gam'], goc=40)
    # ===== toa: ba thân, hai kiểu nóc
    TH, MU = sorted(D.nhom('toa_hang'), key=lambda q: D.bb(q)[0].y), sorted(D.nhom('mui_toa_sach'), key=lambda q: D.bb(q)[0].y); GA = D.nhom('gan_toa_hang'); YC = [D.bb(q)[0].y for q in TH]; KI = ['ton', 'go', 'bat', 'ton', 'ton', 'go', 'ton', 'bat', 'ton', 'go', 'ton', 'ton', 'bat', 'go', 'kin']; MAU = [0, 1, 3, 2, 1, 0, 3, 1, 0, 2, 1, 2, 0, 3, 4]
    H, hy = 1.55, 5.10
    def gam_toa(L, yc, k):
        [L.box((s * .62, yc, .80), (.10, 10.1, .22), 0, 1, None, k) for s in (-1, 1)]; [L.box((0, yc + y, .80), (2.9, .12, .16), 0, 1, None, k) for y in (-4.98, -3.43, 0, 3.43, 4.98)]; [L.box((s * 1.50, yc, .74), (.09, 10.28, .20), .012, 1, None, k) for s in (-1, 1)]
        for s in (-1, 1):
            L.tube([(s * 1.20, yc - 4.6, .74), (s * 1.20, yc - 2.2, .36), (s * 1.20, yc + 2.2, .36), (s * 1.20, yc + 4.6, .74)], .024, 5, k); [L.tube([(s * 1.20, yc + y, .36), (s * 1.20, yc + y, .72)], .022, 4, k) for y in (-2.2, 2.2)]
            for y in (-3.43, 3.43): L.prism([(p.x, p.y) for p in bo_goc([(yc + y - .52, .70), (yc + y - .30, .30), (yc + y - .14, .30), (yc + y - .14, .72), (yc + y + .14, .72), (yc + y + .14, .30), (yc + y + .30, .30), (yc + y + .52, .70)], .04, 1)], .05, (s * 1.19, 0, 0), MX, 0, k, 1); L.box((s * 1.20, yc + y, .53), (.17, .25, .24), .025, 1, None, k); [L.tube([(s * 1.24, yc + y - .62 + .02 * i, .73 - .028 * i), (s * 1.24, yc + y, .69 - .040 * i), (s * 1.24, yc + y + .62 - .02 * i, .73 - .028 * i)], .019, 4, k) for i in range(3)]
            for e in (-1, 1): L.lathe([(.05, 0), (.06, .10), (.155, .14), (0, .17)], (s * .92, yc + e * 5.13, .84), 'Y' if e > 0 else '-Y', 11, k)
        L.cyl((.1, yc + .9, .56), .17, .8, 'Y', 14, 0, k)
    def dau_toa(L, yc, k):   # hai đầu toa: thang, tay nắm
        for e in (-1, 1): [L.tube([(e * .95 + a, yc + e * 5.20, .95), (e * .95 + a, yc + e * 5.20, 3.0)], .014, 4, k) for a in (-.17, .17)]; [L.tube([(e * .95 - .17, yc + e * 5.20, 1.1 + .30 * i), (e * .95 + .17, yc + e * 5.20, 1.1 + .30 * i)], .011, 4, k) for i in range(7)]
    def than_toa(kieu):
        yc = YC[KI.index(kieu)]; L = Luoi(); gam_toa(L, yc, 1); dau_toa(L, yc, 2)
        if kieu in ('ton', 'kin'):   # tôn dập sóng đứng, cửa trượt giữa thân
            P = []; n = 52
            for i in range(n + 1): y = -hy + 2 * hy * i / n; P.append((y, .0 if i % 4 in (0, 3) else .030))
            for s in (-1, 1): V = [(s * (H - .03 + d), yc + y, z) for z in (.84, 2.98) for y, d in P]; m = n + 1; L.raw(V, [(i, i + 1, i + 1 + m, i + m)[::1 if s > 0 else -1] for i in range(n)], 0)
            for e in (-1, 1): L.box((0, yc + e * 5.10, 1.91), (3.02, .06, 2.14), 0, 1, None, 0); [L.box((0, yc + e * 5.145, 1.25 + .42 * i), (2.9, .05, .08), 0, 1, None, 0) for i in range(4)]
            for s in (-1, 1): L.box((s * (H + .035), yc, 1.88), (.05, 2.36, 2.06), .012, 1, None, 0); [L.box((s * (H + .066), yc + e * .58, 1.88 + dz), (.022, 1.0, .92), .014, 1, None, 0) for e in (-1, 1) for dz in (-.50, .50)]; [L.box((s * (H + .05), yc + .75, z), (.045, 4.2, .06), .008, 1, None, 2) for z in (.90, 2.93)]; L.tube([(s * (H + .07), yc - 1.02, 1.6), (s * (H + .13), yc - 1.02, 1.64), (s * (H + .13), yc - 1.02, 2.08), (s * (H + .07), yc - 1.02, 2.12)], .016, 6, 2)
            if kieu == 'kin':   # toa 15: niêm phong hai thanh ngang, ô kính nhỏ sáng, đèn đuôi, ống khói con
                for s in (-1, 1): [L.box((s * (H + .10), yc, z), (.03, 2.7, .09), .008, 1, None, 2) for z in (1.35, 2.42)]; L.box((s * (H + .09), yc + .0, 1.88), (.05, .22, .26), .02, 2, None, 2); L.box((s * (H + .012), yc + 3.3, 2.45), (.06, .74, .36), .04, 2, None, 2); L.box((s * (H + .036), yc + 3.3, 2.45), (.02, .60, .22), .02, 1, None, 3); [L.box((s * (H + .052), yc + 3.12 + .18 * i, 2.45), (.014, .022, .24), 0, 1, None, 2) for i in range(3)]
                L.box((0, yc + 5.15, 1.95), (.92, .06, 1.9), .02, 2, None, 0); L.box((0, yc + 5.185, 2.42), (.46, .03, .42), .03, 2, None, 2); L.box((0, yc + 5.202, 2.42), (.36, .02, .32), .02, 1, None, 3); [(L.lathe([(.075, 0), (.085, .03), (.085, .10), (.07, .12)], (s * 1.22, yc + 5.14, 2.66), 'Y', 18, 2), L.lathe([(0, .13), (.05, .125), (.07, .10)], (s * 1.22, yc + 5.14, 2.66), 'Y', 18, 4)) for s in (-1, 1)]
        elif kieu == 'go':   # khung thép, ván ngang, có tấm vá và ván gãy
            g = random.Random(5); hv = .212
            for s in (-1, 1):
                for j in range(10):
                    z = .95 + j * hv; ys = [-hy, g.uniform(-2.2, -.4), g.uniform(1.0, 2.8), hy]
                    for a, b in zip(ys, ys[1:]):
                        if (s, j) == (-1, 6) and a < 0 < b: b = a + 1.1
                        L.box((s * (H - .01 + g.uniform(-.006, .006)), yc + (a + b) / 2, z + g.uniform(-.006, .006)), (.045, b - a - .012, hv - .016), 0, 1, (g.uniform(-.25, .25), 0, 0), 0)
                L.box((s * (H - .06), yc, 1.9), (.012, 10.1, 2.1), 0, 1, None, 1); L.box((s * (H + .022), yc + 2.0, 1.62), (.014, .9, .62), .01, 1, (4, 0, 0), 2); [L.hexb((s * (H + .03), yc + 2.0 + a * .38, 1.62 + b * .24), .016, .010, (s, 0, 0), 2, False) for a in (-1, 1) for b in (-1, 1)]; [L.box((s * (H + .03), yc + e * 1.25, 1.90), (.05, .11, 2.2), .012, 1, None, 2) for e in (-1, 1)]; [L.box((s * (H + .03), yc, z), (.045, 2.5, .10), .010, 1, None, 2) for z in (1.02, 2.84)]; L.box((s * (H + .032), yc, 1.93), (.04, 3.0, .08), .010, 1, (39 * s * -1, 0, 0), 2)
            for e in (-1, 1): [L.box((0, yc + e * 5.09, .95 + j * hv), (3.02, .05, hv - .016), 0, 1, None, 0) for j in range(10)]; [L.box((x, yc + e * 5.13, 1.9), (.10, .06, 2.16), 0, 1, None, 2) for x in (-.95, 0, .95)]
        else:   # toa hở chở phế liệu, thành tôn thấp hơn, phủ bạt
            for s in (-1, 1): L.box((s * (H - .02), yc, 1.80), (.05, 10.2, 1.92), .01, 1, None, 0); [L.box((s * (H + .018), yc - 4.4 + 1.1 * i, 1.80), (.05, .12, 1.86), .010, 1, None, 0) for i in range(9)]; L.box((s * (H + .01), yc, 2.76), (.12, 10.26, .10), .015, 1, None, 0)
            for e in (-1, 1): L.box((0, yc + e * 5.08, 1.80), (3.0, .06, 1.92), .01, 1, None, 0); [L.box((x, yc + e * 5.12, 1.8), (.12, .06, 1.86), 0, 1, None, 0) for x in (-.8, .8)]; L.box((0, yc + e * 5.09, 2.76), (3.1, .10, .10), .015, 1, None, 0)
        return L
    def noc_toa(kieu):
        yc = YC[KI.index(kieu)]; L = Luoi(); n = 10
        if kieu == 'bat':   # bạt căng trên đống hàng: gồ ghề, chùng giữa các dây
            g = random.Random(9); go_ = [(g.uniform(-4.2, 4.2), g.uniform(-.7, .7), g.uniform(.5, 1.1), g.uniform(.05, .17)) for _ in range(16)]
            def f(u, v): x = -1.58 + 3.16 * u; y = -5.14 + 10.28 * v; e = min(1, min(u, 1 - u) * 5) ** .7 * min(1, min(v, 1 - v) * 16) ** .6; h = .10 + sum(d * math.exp(-((y - a) / r) ** 2 - ((x - b) / (r * .7)) ** 2) for a, b, r, d in go_); day = abs(((y + 5.14) / 1.285) % 1 - .5) * 2; h -= .035 * day ** 6; return Vector((x * (1 + .012 * (1 - e)), yc + y, 2.80 + min(.40, h) * e - (.24 + .03 * math.sin(y * 5)) * (1 - e) ** 3))
            L.grid(16, 36, f, 0); [L.tube([f(i / 10, (j + .5) / 8) + Vector((0, 0, .012)) for i in range(11)], .012, 4, 1) for j in range(8)]; return L
        f = lambda x: 2.95 + .235 * (1 - (abs(x) / 1.54) ** 2.2); XS = [-1.54 + 3.08 * i / n for i in range(n + 1)]; V = [(x, yc + y, f(x) + d) for d in (0, -.04) for y in (-5.18, 5.18) for x in XS]; m = n + 1; L.raw(V, [(i, i + 1, i + 1 + m, i + m) for i in range(n)] + [(i + 2 * m, i + 2 * m + 1, i + 1, i) for i in range(n)] + [(i + m, i + m + 1, i + 3 * m + 1, i + 3 * m) for i in range(n)] + [(0, m, 3 * m, 2 * m), (n, n + 2 * m, n + 3 * m, n + m)], 0); [L.raw([(x, yc + e * 5.09, f(x) - .02) for x in XS] + [(1.5, yc + e * 5.09, 2.93), (-1.5, yc + e * 5.09, 2.93)], [tuple(range(n + 3))[::1 if e < 0 else -1]], 0) for e in (-1, 1)]
        [L.tube([Vector((x, yc - 4.8 + 1.6 * j, f(x) + .004)) for x in XS], .014, 3, 0, cap=False) for j in range(7)]; [L.box((x, yc, 3.225), (.15, 10.0, .022), 0, 1, None, 1) for x in (-.18, 0, .18)]
        if kieu == 'kin': L.lathe([(.07, 0), (.07, .26), (.10, .27), (.10, .31), (0, .35)], (.8, yc + 2.6, 3.08), 'Z', 16, 2)
        return L
    G1, G2 = {}, {}
    for i, (q, u) in enumerate(zip(TH, MU)):
        k, mc = KI[i], MC[MAU[i]]
        if k not in G1: G1[k] = D.thay(q.name, than_toa(k), *((go, B['gam'], B['gi']) if k == 'go' else (mc, B['gam'], B['gi'], am, B['do'])), goc=34); G2[k] = D.thay(u.name, noc_toa(k), *((bat[0], B['cao']) if k == 'bat' else (B['son2'] if k != 'kin' else mc, go, B['gam'])), goc=38)
        else:
            dung_chung(D, q, G1[k]); dung_chung(D, u, G2[k])
            if k != 'go': doi_mau(q, {0: mc})
    gn = {}
    for q in GA:   # gân: thép chữ U hai mép, cùng màu với toa của nó
        c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1; i = min(range(15), key=lambda j: abs(YC[j] - c.y)); L = None
        if s not in gn: L = Luoi().prism([(-.05, 0), (.05, 0), (.05, .02), (.022, .09), (-.022, .09), (-.05, .02)], 2.06, (s * 1.555, c.y, 1.80), Matrix(((0, s, 0), (1, 0, 0), (0, 0, 1))), 0, 0, 1); gn[s] = D.thay(q.name, L, MC[MAU[i]], B['gam'], goc=36)
        else: dung_chung(D, q, gn[s]); doi_mau(q, {0: MC[MAU[i]] if KI[i] != 'go' else B['gi']})
    # số toa: toa 15 để trống, đúng như không có trong bản đồ
    L = Luoi(); [cuon(L, f'{i + 1:02d}', .52, lambda u, v, o, s=s, y=YC[i], i=i: Vector((s * ((1.565 if KI[i] == 'go' else 1.60 if KI[i] == 'bat' else 1.553) + o), y - 2.965 + s * u, 2.10 + v)), 0, .004, 3) for i in range(14) for s in (-1, 1)]; D.them('so_toa', L, B['chu'], goc=60)
    # móc nối
    MN = sorted(D.nhom('khop_tau_tinh'), key=lambda q: D.bb(q)[0].y); a = D.thay(MN[0].name, moc_toa(D, B, MN[0]), B['gam'], B['thep'], B['cao'], goc=42); [dung_chung(D, q, a) for q in MN[1:]]
    # bánh sắt có gờ, trục, quay theo từng trục
    TR = bo_banh_ray(D, B)
    # thanh truyền nối ba trục sau của đầu máy, chạy tròn theo bánh
    yt = [o[0][1] for y, o in sorted(TR.items())][:4]; zt = sorted(TR.items())[0][1][0][2]; rk = .20
    for s in (-1, 1):
        L = Luoi(); a0 = 0 if s < 0 else 90; dy, dz = rk * math.cos(R(a0)), rk * math.sin(R(a0)); [L.box((s * 1.19, (a + b) / 2 + dy, zt + dz), (.035, b - a - .12, .085), .012, 2, None, 0) for a, b in zip(yt, yt[1:])]; [(L.cyl((s * 1.19, y + dy, zt + dz), .095, .06, 'X', 20, .006, 0), L.cyl((s * 1.17, y + dy, zt + dz), .040, .16, 'X', 14, .004, 1)) for y in yt]; q = D.them(f'thanh_truyen_{"trai" if s < 0 else "phai"}', L, B['do_tt'] if 'do_tt' in B else B['thep'], B['gam'], goc=40)
        e = bpy.data.objects.new(f'{D.ma}_khop_thanh_truyen_{"trai" if s < 0 else "phai"}', None); D.col.objects.link(e); e.empty_display_size = .2; e.location = (s * 1.19, yt[1], zt); bpy.context.view_layer.update(); D.tu_do(e, lambda t, a0=a0: Matrix.Translation((0, rk * (math.cos(R(a0 + 720 * t)) - math.cos(R(a0))), rk * (math.sin(R(a0 + 720 * t)) - math.sin(R(a0)))))); D.gan(q, e)
    D.chung_goc(*[m for m in {id(m): m for m in [*MT, DO, *bat, go, B['gam'], B['gi'], B['son2']]}.values() if 'THONG_SO' in m.node_tree.nodes])
    def clip(t): u = t * t * (3 - 2 * t); return ((-7.0 - 1.5 * u, -18 + 60 * u, 2.3 + 1.4 * u), (0, -2 + 74 * u, 2.1), 28)   # máy lướt dọc đoàn tàu
    return dict(may={'preview.png': ((-6.7, -17.8, 2.2), (.75, 1.0, 2.3), 29), 'goc-02.png': ((13.5, -17, 4.6), (0, 9, 1.4), 26), 'goc-03.png': ((7.2, 180, 2.6), (-.4, 158, 2.1), 29), 'goc-04.png': ((-62, -52, 40), (6, 62, 0), 32), 'can-canh.png': ((-6.4, -10.8, 2.5), (-.6, -3.6, 2.15), 32), 'clip': clip}, khung=40, note='Đầu máy và 15 toa, toa 15 đỏ sẫm, không số, có đèn riêng. Các toa cùng kiểu dùng chung lưới. Khớp: 34 trục bánh, hai thanh truyền đầu máy.')

def m068(D):  # tàu cao tốc Bắc Đẩu: mũi nhọn dài, lưng gù khí động, vỏ bạc xước, dải xanh đêm với bảy ngôi sao nối nhau; tám toa cửa sổ có ô còn sáng ấm
    _dem_mat(D); rnd = random.Random(68); B = bo_xuong(D, ((.070, .085, .110), (.13, .15, .18)), 68.0, gi=.14, ban=.45); bac = lambda sd, t, **k: D.paint((.46, .475, .49), (.56, .565, .57), lot=(.20, .19, .18), **{**dict(rough=.30, ban=.42, xuoc=.95, gi=.10, tl=.35, seed=68 + sd, ten=t, coat=.05, chip=-.05), **k}); V0 = D.vl('007', .48, .85, .10, .55, 68.0); V1_ = D.vl('007', .85, .9, .22, .7, 68.4)
    xd = D.paint((.012, .026, .085), (.030, .050, .130), lot=(.30, .29, .28), rough=.34, ban=.40, xuoc=.85, gi=.08, tl=.35, seed=68.2, ten='dai_xanh_dem', coat=.12, chip=-.04); cam = D.paint((.72, .25, .025), (.78, .36, .10), lot=(.3, .28, .26), rough=.4, ban=.4, xuoc=.6, gi=.1, tl=.4, seed=68.3, ten='chi_cam', coat=.05); sao = D.tron('sao_bac_dau', (.92, .90, .80), .45); kinh = D.vl('021', .10, .35, 0); kd = D.tron('kinh_lai_sam', (.010, .014, .020), .07); am = D.tron('cua_so_am', (1, .60, .25), .4, 0, 1.15); tat = D.tron('cua_so_tat', (.020, .028, .036), .12); den = D.tron('den_khe', (.86, .94, 1), .3, 0, 5.0)
    zt = muot([(-9.36, 1.50), (-9.28, 1.62), (-9.0, 1.80), (-8.2, 2.10), (-7.0, 2.50), (-5.6, 3.00), (-4.2, 3.48), (-2.6, 3.80), (-1.1, 3.90), (.2, 3.70), (1.5, 3.26)]); zd = muot([(-9.36, 1.40), (-9.28, 1.22), (-9.0, 1.00), (-8.2, .72), (-7.0, .60), (1.5, .60)]); hw = muot([(-9.36, .06), (-9.28, .28), (-9.0, .52), (-8.2, .88), (-7.0, 1.20), (-5.6, 1.42), (-4.2, 1.53), (1.5, 1.56)]); ex = muot([(-9.36, 2.0), (-8, 2.3), (-6, 2.7), (-4, 3.2), (1.5, 3.8)])
    def sf(y, a, o=0):
        zc, b, w, e = (zt(y) + zd(y)) / 2, (zt(y) - zd(y)) / 2, hw(y), ex(y); c, s = math.cos(a), math.sin(a); return Vector((w * math.copysign(abs(c) ** (2 / e), c), y, zc + b * math.copysign(abs(s) ** (2 / e), s))) + Vector((c, 0, s)) * o
    def hong(y, z, s, o=0): zc, b, e = (zt(y) + zd(y)) / 2, (zt(y) - zd(y)) / 2, ex(y); t = max(-.999, min(.999, (z - zc) / b)); return Vector((s * (hw(y) * (1 - abs(t) ** e) ** (1 / e) + o), y, z))
    vo = lambda y0, y1, ny, L, k, n=64: L.grid(n, ny, lambda u, v: sf(y1 + (y0 - y1) * v, math.tau * u), k, closeu=True)
    dai = lambda L, ya, yb, z0, z1, s, k, m=40, h=3, o=.006: L.raw([hong(ya + (yb - ya) * i / m, (z0(ya + (yb - ya) * i / m) if callable(z0) else z0) * (1 - j / h) + (z1(ya + (yb - ya) * i / m) if callable(z1) else z1) * j / h, s, o) for j in range(h + 1) for i in range(m + 1)], [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i)[::1 if s > 0 else -1] for j in range(h) for i in range(m)], k)
    # vỏ đầu tàu: mũi và thân, dải xanh vuốt dần về mũi, chỉ cam, khe ghép tấm
    L = Luoi(); vo(-9.36, -4.60, 48, L, 0, 104); z1d = lambda y: min(1.95 + .62 * min(1, max(0, (y + 9.0) / 5.0)), zt(y) - .17); z0d = lambda y: 1.80 - .06 * min(1, max(0, (y + 9.0) / 5.0)); [dai(L, -8.58, -4.60, z0d, z1d, s, 1, 80, 5, .011) for s in (-1, 1)]; [dai(L, -8.80, -4.60, lambda y: z0d(y) - .075, lambda y: z0d(y) - .035, s, 2, 80, 1, .011) for s in (-1, 1)]
    [L.tube([sf(y, math.tau * i / 56, .0015) for i in range(57)], .007, 4, 3, cap=False) for y in (-8.35, -6.75, -4.62)]; L.tube([sf(-8.36, R(90 + a), .002) for a in range(-52, 53, 8)], .009, 4, 3); [L.box(hong(y, .92, s, -.01), (.05, .42, .10), .02, 2, None, 3) for s in (-1, 1) for y in (-7.6, -7.0)]; L.lathe([(0, -.05), (.05, -.04), (.055, .02), (0, .03)], (0, -9.36, 1.45), 'Y', 18, 4); [L.hexb(sf(-8.5 + .1 * i, R(90 - e * 34), .001), .010, .006, tuple(sf(-8.5, R(90 - e * 34), 1) - sf(-8.5, R(90 - e * 34), 0)), 4, False) for i in range(3) for e in (-1, 1)]
    D.thay('mui_tau_nhon', L, V0, xd, cam, B['toi'], B['thep'], goc=36)
    L = Luoi(); vo(-4.60, 1.42, 24, L, 0, 104); L.raw([sf(1.42, math.tau * i / 64) for i in range(64)], [tuple(range(64))[::-1]], 3); [(dai(L, -4.60, 1.42, z0d, z1d, s, 1, 40, 5, .011), dai(L, -4.60, 1.42, lambda y: z0d(y) - .075, lambda y: z0d(y) - .035, s, 2, 40, 1, .011)) for s in (-1, 1)]
    for s in (-1, 1):
        [L.tube([hong(y, z, s, .001) for z in [.72 + .22 * i for i in range(13)] if z < zt(y) - .1], .006, 4, 3, cap=False) for y in (-3.1, .45)]; L.tube([hong(.62, .80, s, .003), hong(.62, 2.72, s, .003), hong(1.30, 2.72, s, .003), hong(1.30, .80, s, .003)], .009, 4, 3, closed=True); L.tube([hong(.72, 1.45, s, .01), hong(.72, 1.45, s, .05), hong(.72, 1.90, s, .05), hong(.72, 1.90, s, .01)], .013, 6, 4); [L.tube([hong(y, 1.05, s, .005), hong(y, 1.05, s, .06), hong(y, 2.6, s, .06), hong(y, 2.6, s, .005)], .012, 6, 4) for y in (.52, 1.38)]
        for i in range(7): L.tube([hong(-4.2 + .02 * i, .84 + .075 * i, s, .010), hong(-1.6, .84 + .075 * i, s, .010)], .011, 4, 5)   # sọc dập dọc sườn
        cuon(L, 'BẮC ĐẨU', .40, lambda u, v, o, s=s: hong(-1.65 + s * u, 2.02 + v, s, .014 + o), 6, .004, 6)
        P7 = [(-3.62, 2.30), (-3.98, 2.36), (-4.32, 2.24), (-4.66, 2.16), (-4.78, 1.93), (-5.42, 1.92), (-5.48, 2.26)]; Q = [hong(y, z, s, .018) for y, z in P7]; [L.tube([a, b], .006, 4, 6) for a, b in zip(Q, Q[1:] + [Q[3]])]   # gầu bốn sao khép kín, cán ba sao
        for q, r_ in zip(Q, (.060, .050, .055, .042, .055, .050, .062)): u = Vector((s, 0, 0)); L.raw([q + u * .003] + [q + Vector((0, math.cos(a) * r, math.sin(a) * r)) for i in range(8) for a, r in [(math.tau * i / 8 + math.pi / 2, r_ if i % 2 == 0 else r_ * .36)]], [(0, 1 + i, 1 + (i + 1) % 8)[::1 if s > 0 else -1] for i in range(8)], 6)
    D.thay('cab_tau', L, V0, xd, cam, B['toi'], B['thep'], V1_, sao, goc=36)
    # kính lái ôm ba mảnh, viền cao su, gạt nước; kính hông kéo dài
    L = Luoi(); g = lambda u, v, o=.010: sf(-6.55 + 1.55 * v, R(132 - 84 * u), o)
    for a, b in ((0, .30), (.315, .685), (.70, 1)): L.grid(10, 12, lambda u, v: g(a + (b - a) * u, v), 0); L.tube([g(a + (b - a) * i / 8, 0, .012) for i in range(9)] + [g(b, i / 10, .012) for i in range(1, 11)] + [g(b - (b - a) * i / 8, 1, .012) for i in range(1, 9)] + [g(a, 1 - i / 10, .012) for i in range(1, 10)], .017, 6, 1, closed=True)
    [(L.tube([g(.5 - e * .10, -.05, .02), g(.5 - e * .09, .06, .045), g(.5 - e * .03, .50, .035)], .010, 6, 1), L.tube([g(.5 - e * .055, .28, .028), g(.5 - e * .018, .62, .028)], .014, 5, 1)) for e in (-1, 1)]; D.thay('kinh_lai_xien', L, kd, B['cao'], goc=46)
    for q in D.nhom('kinh_doc_than_tau'):
        c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1; L = Luoi(); f = lambda u, v, o=.012: hong(-4.75 + 1.95 * u + .30 * (v - .5) * (1 - u), 2.66 + .40 * v, s, o); L.raw([f(i / 16, j / 6) for j in range(7) for i in range(17)], [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i)[::1 if s > 0 else -1] for j in range(6) for i in range(16)], 0); L.tube([f(i / 12, 0) for i in range(13)] + [f(1, i / 4) for i in range(1, 5)] + [f(1 - i / 12, 1) for i in range(1, 13)] + [f(0, 1 - i / 4) for i in range(1, 4)], .014, 6, 1, closed=True); D.thay(q.name, L, kd, B['cao'], goc=46)
    for q in D.nhom('den_truoc_tau'):   # đèn khe dài vuốt theo mũi, ba mắt cầu
        c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1; L = Luoi(); f = lambda u, v, o: hong(-8.85 + 1.15 * u, 1.50 + .10 * u + (.13 - .07 * u) * (v - .5) * 2 * .5, s, o); L.raw([f(i / 14, j / 3, .010) for j in range(4) for i in range(15)], [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i)[::1 if s > 0 else -1] for j in range(3) for i in range(14)], 1); L.tube([f(i / 10, 0, .012) for i in range(11)] + [f(1 - i / 10, 1, .012) for i in range(11)], .012, 6, 0, closed=True); [L.ell(f(.12 + .22 * i, .5, .012), (.020, .050 - .006 * i, .040 - .005 * i), None, 2, 14, 8) for i in range(4)]; D.thay(q.name, L, B['cao'], B['toi'], den, goc=50)
    # lưng gù: nắp khí động, khe hút gió, cần lấy điện gập, ăng ten
    L = Luoi(); top = lambda y, x: Vector((x, y, zt(y) - .015 * x * x)); L.grid(6, 24, lambda u, v: Vector((-.34 * (1 - v) * 1.0 + .68 * (1 - v) * u + (-.10 + .20 * u) * v, -3.1 + 4.4 * v, zt(-3.1 + 4.4 * v) + .012 + .03 * math.sin(math.pi * u))), 0); [L.box(top(-2.7 + .22 * i, 0) + Vector((0, 0, .035)), (.44 - .03 * i, .05, .03), .008, 1, None, 1) for i in range(6)]; [L.prism([(p.x, p.y) for p in bo_goc([(0, 0), (.34, 0), (.30, .20), (.20, .22)], .03, 3)], .03, top(y, 0) + Vector((0, 0, .0)), MX, .006, 1, 1) for y in (-1.15,)]; D.thay('mai_cabin_tau', L, V1_, B['gam'], goc=40)
    y0 = .10; z0 = zt(y0) + .02; L = Luoi(); [L.box((s * .30, y0 + .25, z0 + .03 - .0), (.07, .95, .05), .01, 1, (-15, 0, 0), 0) for s in (-1, 1)]; [L.lathe([(.05, 0), (.075, .02), (.05, .04), (.075, .06), (.05, .08), (0, .085)], (s * .30, y0 + e * .36 + .24, z0 - .02 - e * .10), 'Z', 14, 1) for s in (-1, 1) for e in (-1, 1)]; D.them('de_can_dien', L, B['gam'], D.vl('033', .3, .3, 0), goc=40)
    L = Luoi(); a0, a1, a2 = Vector((0, y0 + .60, z0 + .02)), Vector((0, y0 - .55, z0 + .30)), Vector((0, y0 + .50, z0 + .50)); [L.tube([a0 + X * s * .24, a1 + X * s * .06], .024, 8, 0) for s in (-1, 1)]; L.cyl(a0, .035, .62, 'X', 14, .004, 0); L.cyl(a1, .035, .22, 'X', 14, .004, 0); D1 = D.them('can_dien_duoi', L, B['thep'], goc=40)
    L = Luoi(); [L.tube([a1 + X * s * .05, a2 + X * s * .20], .018, 7, 0) for s in (-1, 1)]; [L.box(a2 + Y * e * .11 + Z * .03, (1.15, .045, .03), .008, 1, None, 1) for e in (-1, 1)]; [L.tube([a2 + Vector((s * .57, e * .11, .03)), a2 + Vector((s * .72, e * .11, -.06))], .012, 6, 0) for s in (-1, 1) for e in (-1, 1)]; D2 = D.them('can_dien_tren', L, B['thep'], D.vl('017', .4, .4, 0), goc=40)
    # khung gầm đầu tàu: váy che bánh, hộp máy, lưỡi gạt đá
    L = Luoi(); L.box((0, -3.2, .72), (2.2, 8.0, .20), .02, 1, None, 0); YB = (-6.55, -4.14, -1.96, 1.07)
    for s in (-1, 1):
        n = 130; V = []
        for i in range(n + 1): y = -8.15 + 9.55 * i / n; day = max([.22] + [.42 + .32 * math.sqrt(max(0, 1 - ((y - b) / .66) ** 2)) for b in YB if abs(y - b) < .66]); q = hong(y, zd(y) + .46, s, .014); V += [tuple(q), (q.x - s * .02, y, min(day, zd(y) + .40))]
        L.raw(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::1 if s < 0 else -1] for i in range(n)], 1); L.tube([Vector(V[2 * i + 1]) for i in range(n + 1)], .012, 4, 2, cap=False)
        for b in YB: xb = min(1.20, hw(b) - .18); L.box((s * (xb + .02 - (.30 if b < -6 else 0)), b, .53), (.14, .30, .26), .03, 2, None, 0); [L.spring((s * xb, b + e * .24, .62), (s * xb, b + e * .24, .86), .055, .014, 4, 3, 5, 8) for e in (-1, 1) if b > -6]
    dg = lambda u, v: (lambda a: Vector((1.02 * math.sin(a), -7.92 - .62 * math.cos(a) - .10 * (1 - v) * math.cos(a), .16 + .78 * v)))(R(-86 + 172 * u)); L.grid(24, 4, dg, 1); L.grid(24, 4, lambda u, v: dg(1 - u, v) + Y * .04, 0); L.tube([dg(i / 24, 0) for i in range(25)], .022, 6, 2); [L.box(dg(u, .55) + Vector((0, -.012, 0)), (.05, .03, .46), .006, 1, (0, 0, -(-86 + 172 * u)), 0) for u in (.2, .35, .5, .65, .8)]
    D.thay('dau_may_nguon', L, B['gam'], V1_, B['thep'], B['thep'], goc=38)
    # ===== toa khách: mặt cắt hông cong, dải xanh, sọc dập, cửa hai đầu, ống nối mềm, hộp máy dưới sàn
    TH, MU = sorted(D.nhom('toa_hang'), key=lambda q: D.bb(q)[0].y), sorted(D.nhom('mui_toa_sach'), key=lambda q: D.bb(q)[0].y); YC = [D.bb(q)[0].y for q in TH]; HZ = [(1.40, .62), (1.50, .74), (1.555, 1.00), (1.575, 1.60), (1.575, 2.10), (1.560, 2.52), (1.515, 2.80), (1.42, 2.98)]
    def xz(z): return next(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(HZ, HZ[1:]) if a[1] <= z <= b[1] + 1e-6)
    def than_toa(yc, ho=False, cuoi=False):   # ho: toa 1 khoét ô cửa thật bên trái; cuoi: toa cuối không có ống nối
        L = Luoi(); m = len(HZ); yh = yc - 4.35
        for s in (-1, 1):
            mo = ho and s < 0; YY = [-4.98, -4.90] + ([-4.75, -3.95] if mo else []) + [4.90, 4.98]; HV = sorted(HZ + ([(xz(.82), .82), (xz(2.70), 2.70)] if mo else []), key=lambda q: q[1]); n_ = len(HV); V = [(s * (x - (.05 if abs(y) > 4.95 else 0)), yc + y, z) for y in YY for x, z in HV]; L.raw(V, [(j * n_ + i, (j + 1) * n_ + i, (j + 1) * n_ + i + 1, j * n_ + i + 1)[::1 if s > 0 else -1] for j in range(len(YY) - 1) for i in range(n_ - 1) if not (mo and j == 2 and HV[i][1] >= .81 and HV[i + 1][1] <= 2.71)], 0)
            for ya, yb in (((-4.9, -4.75), (-3.95, 4.9)) if mo else ((-4.9, 4.9),)): L.raw([(s * (xz(z) + .006), yc + y, z) for z in (1.80, 2.10, 2.40, 2.62) for y in (ya, yb)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::1 if s > 0 else -1] for i in range(3)], 1); L.raw([(s * (xz(z) + .008), yc + y, z) for z in (1.725, 1.765) for y in (ya, yb)], [(0, 1, 3, 2)[::1 if s > 0 else -1]], 2)
            [L.tube([(s * (xz(.86 + .10 * i) + .004), yc - 3.55, .86 + .10 * i), (s * (xz(.86 + .10 * i) + .004), yc + 3.55, .86 + .10 * i)], .014, 4, 3) for i in range(8)]   # sọc dập
            for e in (-1, 1):   # cửa lên xuống, bậc, tay nắm
                y = yc + e * 4.35; L.tube([(s * (xz(z) + .008), y + d, z) for d, z in ((-.40, .82), (-.40, 1.6), (-.40, 2.72), (.40, 2.72), (.40, 1.6), (.40, .82))], .010, 4, 4, closed=True); L.box((s * 1.42, y, .50), (.24, .74, .04), .008, 1, None, 6); L.tube([(s * 1.575, y + .50, 1.15), (s * 1.63, y + .50, 1.15), (s * 1.63, y + .50, 2.0), (s * 1.575, y + .50, 2.0)], .012, 5, 6)
        for e in (-1, 1):
            L.raw([(s * (x - .05), yc + e * 4.98, z) for s in (-1, 1) for x, z in HZ], [tuple([i for i in range(m)] + [2 * m - 1 - i for i in range(m)])[::1 if e < 0 else -1]], 3)
            for j in range(0 if cuoi and e > 0 else 4): q = yc + e * (5.02 + .075 * j); L.tube([(-1.12, q, .92), (-1.12, q, 2.72), (-.95, q, 2.88), (.95, q, 2.88), (1.12, q, 2.72), (1.12, q, .92)], .046, 6, 4, closed=True)   # nửa ống nối mềm
        L.box((0, yc, .68), (2.5, 9.7, .16), .02, 1, None, 6); [L.box((x, yc + y, .46), (w, l, .34), .04, 1, None, 6) for x, y, w, l in ((-.55, -1.1, 1.0, 1.7), (.55, .4, 1.0, 2.3), (-.5, 1.5, 1.1, 1.3))]
        for s in (-1, 1):
            for b in (-3.31, 3.31): L.box((s * 1.20, yc + b, .53), (.13, .28, .24), .02, 1, None, 6); L.prism([(p.x, p.y) for p in bo_goc([(yc + b - .75, .62), (yc + b - .70, .74), (yc + b + .70, .74), (yc + b + .75, .62), (yc + b + .25, .60), (yc + b + .20, .40), (yc + b - .20, .40), (yc + b - .25, .60)], .04, 2)], .07, (s * 1.16, 0, 0), MX, 0, 6, 1)
            L.raw([(s * x, yc + y, z) for y in (-2.45, 2.45) for x, z in ((1.40, .62), (1.36, .26))], [(0, 1, 3, 2)[::1 if s < 0 else -1]], 3)
        return L
    def noc_toa(yc):
        L = Luoi(); n = 14; f = lambda x: 2.98 + .215 * (1 - (abs(x) / 1.42) ** 2.3); XS = [-1.42 + 2.84 * i / n for i in range(n + 1)]; YY = [-5.0, -4.9, 4.9, 5.0]; L.raw([(x * (1 if abs(y) < 4.95 else .97), yc + y, f(x) - (0 if abs(y) < 4.95 else .02)) for y in YY for x in XS], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(3) for i in range(n)] + [tuple(range(n + 1)), tuple(range(4 * n + 3, 3 * n + 2, -1))], 0)
        [L.tube([Vector((x, yc - 4.0 + 2.0 * j, f(x) + .001)) for x in XS], .008, 4, 1, cap=False) for j in range(5)]; [(L.box((0, yc + y, 3.215), (1.25, 1.7, .09), .04, 2, None, 0), [L.box((-.42 + .12 * i, yc + y, 3.262), (.05, 1.3, .012), 0, 1, None, 1) for i in range(8)]) for y in (-2.4, 2.4)]; return L
    a = D.thay(TH[0].name, than_toa(YC[0], ho=True), V0, xd, cam, V1_, B['toi'], kinh, B['gam'], goc=34); b = D.thay(MU[0].name, noc_toa(YC[0]), V1_, B['toi'], goc=36); toa_giua = D.thay(TH[1].name, than_toa(YC[1]), V0, xd, cam, V1_, B['toi'], kinh, B['gam'], goc=34); [dung_chung(D, q, toa_giua) for q in TH[2:-1]]; D.thay(TH[-1].name, than_toa(YC[-1], cuoi=True), V0, xd, cam, V1_, B['toi'], kinh, B['gam'], goc=34); [dung_chung(D, q, b) for q in MU[1:]]
    src = {}
    for i, q in enumerate(sorted(D.nhom('kinh_tau_xanh'), key=lambda q: (D.bb(q)[0].x, D.bb(q)[0].y))):
        c, lo, hi = D.bb(q); s = 1 if c.x > 0 else -1
        jt = min(range(8), key=lambda j: abs(YC[j] - c.y)); dy = c.y - YC[jt]; kieu = 0 if abs(dy) < 3.8 else (1 if dy > 0 else -1); cy, hw_, z0_, z1_ = (c.y, .375, 1.98, 2.46) if not kieu else (YC[jt] + kieu * 4.35, .21, 1.86, 2.50)   # ô sát hai đầu toa là kính của cửa lên xuống
        if (s, kieu) not in src: L = Luoi(); P = bo_goc([(s * (xz(z0_) + .020), cy - hw_, z0_), (s * (xz(z0_) + .020), cy + hw_, z0_), (s * (xz(z1_) + .020), cy + hw_, z1_), (s * (xz(z1_) + .020), cy - hw_, z1_)], .09, 4); L.raw(P, [tuple(range(len(P)))[::1 if s > 0 else -1]], 0); L.tube(P, .017, 5, 1, closed=True); L.raw([(s * (xz(z) + .024), cy + y, z) for y, z in ((-hw_ * .8, z0_ + .06), (hw_ * .8, z0_ + .06), (hw_ * .8, z0_ + .12), (-hw_ * .8, z0_ + .12))], [(0, 1, 2, 3)[::1 if s > 0 else -1]], 1); src[(s, kieu)] = D.thay(q.name, L, tat, B['cao'], goc=40)
        else: dung_chung(D, q, src[(s, kieu)])
        if jt == 0 and s < 0 and kieu < 0: kinh_cua = q
        doi_mau(q, {0: am if rnd.random() < .42 else kinh if rnd.random() < .5 else tat})
    MN = sorted(D.nhom('khop_tau_tinh'), key=lambda q: D.bb(q)[0].y); a = D.thay(MN[0].name, moc_toa(D, B, MN[0]), B['gam'], B['thep'], B['cao'], goc=42); [dung_chung(D, q, a) for q in MN[1:]]
    # số toa, đèn đuôi
    L = Luoi(); [cuon(L, f'{i + 1}', .44, lambda u, v, o, s=s, y=YC[i]: Vector((s * (xz(2.0) + .010 + o), y + s * 4.35 * 0 - 3.72 * 1 + s * u * 1.0, 1.98 + v)) if False else Vector((s * (xz(1.2) + .022 + o), y + 0 + s * u, 1.12 + v)), 0, .004, 5) for i in range(8) for s in (-1, 1)]; D.them('so_toa', L, xd, goc=60)
    L = Luoi(); ye = YC[-1] + 4.99; [(L.box((s * 1.05, ye + .0, 2.62), (.30, .05, .14), .03, 2, None, 0), L.box((s * 1.05, ye + .03, 2.62), (.24, .02, .08), .02, 2, None, 1)) for s in (-1, 1)]; L.box((0, ye + .02, 1.80), (.86, .05, 1.84), .03, 2, None, 2); L.box((0, ye + .05, 2.28), (.44, .03, .56), .05, 3, None, 3); D.them('duoi_tau', L, B['toi'], B['do'], V1_, am, goc=40)
    # cửa toa 1 trượt mở, cho thấy đèn trong
    yk = YC[0] - 4.35; L = Luoi(); zz_ = (.84, 1.2, 1.6, 2.1, 2.5, 2.70); L.raw([(-(xz(z) + o), yk + y, z) for o in (.018, -.02) for z in zz_ for y in (-.385, .385)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(5)] + [(12 + 2 * i, 12 + 2 * i + 1, 12 + 2 * i + 3, 12 + 2 * i + 2) for i in range(5)] + [(2 * i + a, 2 * i + 2 + a, 14 + 2 * i + a, 12 + 2 * i + a) for i in range(5) for a in (0, 1)], 0); L.raw([(-(xz(z) + .0215), yk + y, z) for z in (1.80, 2.10, 2.40, 2.62) for y in (-.385, .385)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-1] for i in range(3)], 1); L.raw([(-(xz(z) + .0225), yk + y, z) for z in (1.725, 1.765) for y in (-.385, .385)], [(0, 1, 3, 2)[::-1]], 3); L.tube([(-(xz(1.2) + .02), yk + .29, 1.15), (-(xz(1.2) + .065), yk + .29, 1.15), (-(xz(1.6) + .065), yk + .29, 1.62), (-(xz(1.6) + .02), yk + .29, 1.62)], .012, 5, 2); cua = D.them('cua_toa_1', L, V0, xd, B['thep'], cam, goc=36)
    L = Luoi(); x0, x1 = -1.50, -.35; L.box(((x0 + x1) / 2, yk, .84), (x1 - x0, .84, .05), .01, 1, None, 0); L.box((x1, yk, 1.78), (.04, .84, 1.9), 0, 1, None, 1); [L.box(((x0 + x1) / 2, yk + e * .42, 1.78), (x1 - x0, .04, 1.9), 0, 1, None, 1) for e in (-1, 1)]; L.box(((x0 + x1) / 2, yk, 2.73), (x1 - x0, .84, .04), 0, 1, None, 1); L.box(((x0 + x1) / 2, yk, 2.700), (.50, .56, .03), .01, 1, None, 2); L.tube([(-1.30, yk + .30, .86), (-1.30, yk + .30, 2.71)], .017, 8, 3); L.box((x1 - .20, yk - .05, 1.22), (.34, .62, .08), .03, 2, None, 4); L.box((x1 - .05, yk - .05, 1.55), (.08, .62, .60), .03, 2, None, 4); [L.box((-(xz(1.7) + .0), yk + e * .405, 1.76), (.10, .03, 1.90), .008, 1, None, 3) for e in (-1, 1)]; L.box((-1.545, yk, .835), (.12, .82, .03), .006, 1, None, 3); D.them('khoang_cua_sang', L, B['toi'], D.tron('vach_kem', (.52, .46, .36), .6), D.tron('den_tran', (1, .74, .44), .4, 0, 14.0), B['thep'], D.tron('ghe_xanh', (.030, .070, .110), .75), goc=40)
    bo_banh_ray(D, B, 3)
    e1 = D.xoay('can_dien_duoi', tuple(a0), 'X', [D1], lambda t: -46 * nhe(t, .10, .45) * (1 - nhe(t, .80, .98))); D.xoay('can_dien_tren', tuple(a1), 'X', [D2], lambda t: 84 * nhe(t, .10, .45) * (1 - nhe(t, .80, .98)), e1); D.xoay('cua_toa_1', (-1.6, yk, 1.7), ('Y', 'T'), [cua, kinh_cua], lambda t: .84 * nhe(t, .25, .45) * (1 - nhe(t, .70, .90)))
    D.chung_goc(*[m for m in {id(m): m for m in [V0, V1_, xd, cam, B['gam'], B['thep'], B['gi']]}.values() if 'THONG_SO' in m.node_tree.nodes])
    def clip(t): u = t * t * (3 - 2 * t); return ((-8.0 - 1.0 * u, -19 + 46 * u, 2.2 + 1.5 * u), (0, -3 + 52 * u, 2.0), 28)
    return dict(may={'preview.png': ((-7.2, -17.6, 2.0), (.75, .2, 2.2), 30), 'goc-02.png': ((13.5, -17, 4.4), (0, 8, 1.4), 26), 'goc-03.png': ((6.6, 98.5, 2.7), (-.3, 80, 1.95), 29), 'goc-04.png': ((-42, -34, 24), (4, 34, 0), 32), 'can-canh.png': ((-6.6, -11.6, 2.2), (-.4, -5.0, 2.1), 30), 'clip': clip}, khung=40, note='Đầu máy mũi nhọn và 8 toa dùng chung lưới, cửa sổ sáng tối khác nhau theo toa. Khớp: 20 trục bánh, cần lấy điện hai khúc, cửa toa 1 trượt.')
