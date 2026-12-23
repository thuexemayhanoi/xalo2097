"""KX-004, 006…010, 016: bụi bánh xe, hơi nước, lửa thùng phuy, đám cháy, nổ nhiên liệu, sóng xung kích, hơi thở lạnh."""
import math, random, bpy
import numpy as np
import hat_gn as hg
from nen import Luoi, R, Vector, Matrix
from kx_001 import san, vl_nha
LUA = [(.0, (.10, .008, .001)), (.22, (.75, .09, .010)), (.50, (1, .30, .04)), (.80, (1, .56, .16)), (1.0, (1, .80, .42))]

def ngoai(D, vl='027', r=34, trat=.5, tl=.45, troi=((.40, .36, .31), (.14, .17, .22)), nang=(3.2, (1, .80, .56), (-6, 4, 3.2)), nha=9, ph=14, seed=3, manh=1.0, cao=.8):
    """Bãi trống ngoài trời: sàn tròn, trời, dãy nhà xa mờ, nắng xiên."""
    n = 48; V = [(0, 0, 0)] + [(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), 0) for i in range(n)]; D.xa(D.them('mat_dat', Luoi().raw(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), D.vl(vl, .6, .5, trat, tl, 3))); D.phong(*troi, y=r * .98, cao=r * cao, manh=manh)
    if nha:
        g = random.Random(seed); L = Luoi()
        for i in range(46): a = math.tau * (i + g.uniform(-.3, .3)) / 46; q = r * g.uniform(.80, .93); h = g.uniform(.35, 1) * nha; L.box((q * math.cos(a), q * math.sin(a), h / 2), (g.uniform(1.6, 3.6), g.uniform(1.6, 3), h), 0, 1, (0, 0, math.degrees(a) + g.uniform(-8, 8)))
        c = [x * .62 + y * .25 for x, y in zip(troi[0], (.12, .12, .13))]; D.xa(D.them('nha_xa', L, vl_nha(D, c)))
    if nang: D.den('nang', 'SUN', nang[2], nang[0], nang[1], 1.2, (0, 0, 0))
    if ph: D.den('phu', 'AREA', (4, -5, 5), ph * 10, (.58, .74, 1), 4, (0, 0, .5))

def lap_loe(D, ten, loc, col, gia, size=.3, k='a', seed=1, tan=(2.1, 3.3, 1.2)):
    """Đèn lửa chập chờn mềm, biên độ nhỏ, không chớp."""
    q = bpy.data.lights.new(f'{D.ma}_{ten}', 'POINT'); q.color = col; q.shadow_soft_size = size; o = bpy.data.objects.new(q.name, q); D.cl.objects.link(o); o.location = loc; g = random.Random(seed); P = [g.uniform(0, 6) for _ in tan]; D.dong(q, 'energy', lambda f: gia * (.86 + .14 * sum(math.sin(f / 24 * t * 2 + p) for t, p in zip(tan, P)) / len(tan)), buoc=2); D.dong(o, 'location', lambda f: loc[2] + size * .35 * math.sin(f / 24 * 2.6 + P[0]), 2, 2); return q

def k004(D):  # bụi đường cuốn sau bánh: bánh quay tại chỗ, mặt đường trôi về sau; a chậm, b nhanh
    ngoai(D, '043', 32, .3, .5, ((.50, .43, .34), (.17, .20, .25)), (4.2, (1, .82, .58), (-6, 3.2, 3.6)), 0, 26); V_ = (2.3, 5.3); g = random.Random(8); L = Luoi(); y = -52
    while y < 24: r_ = g.uniform(2.6, 5.4); h = g.uniform(2.4, 7.5); L.box((g.uniform(24, 27), y + r_ / 2, h / 2), (4, r_, h), 0, 1); y += r_ + g.choice((.25, .3, 2.4))
    nha = D.xa(D.them('nha_xa', L, vl_nha(D, (.335, .295, .240)))); mat = D.sc.objects['KX-004_mat_dat']; mat.data.transform(Matrix.Diagonal((2.1, 2.1, 1, 1)))
    def chay(idb, path, i, he):  # quãng đường theo tốc độ từng biến thể
        d = idb.driver_add(path, i).driver; v = d.variables.new(); v.name = 'b'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = D.sc; v.targets[0].data_path = '["bien_the"]'; d.expression = f'(frame-1)/24*({V_[0]} if b < 1.5 else {V_[1]})*{he:.6g}'
    [chay(q, 'location', 1, 1.0) for q in (mat, nha)]; cam = D.vl('004', .6, .6, .4); thep = D.vl('002', .6, .5, .5); den = D.vl('019', .6, .5, 0); go = D.vl('034', .6, .5, .4, 1.0, 2)
    for i, x in enumerate((-.34, .02)):  # bánh kép: lốp kho quay quanh trục x
        o = D.dat('DAOCU-027', (0, 0, 0)); o.name = f'KX-004_lop_quay_{i}'; e = bpy.data.objects.new(f'KX-004_truc_quay_{i}', None); D.cs.objects.link(e); e.location = (x + .16, 0, .478); o.parent = e; o.rotation_euler = (0, 0, R(90)); o.location = (0, 0, -.478); chay(e, 'rotation_euler', 0, 1 / .478)
    L = Luoi().lathe([(0, -.16), (.10, -.16), (.13, -.12), (.25, -.10), (.265, -.13), (.275, -.13), (.275, .13), (.25, .10), (.12, .06), (.10, .16), (0, .16)], (.18, 0, .478), 'X', 40); [L.hexb((.045, .095 * math.cos(R(a)), .478 + .095 * math.sin(R(a))), .016, .014, '-X') for a in range(0, 360, 45)]; mam = D.them('mam', L, cam); mam.parent = e; mam.matrix_parent_inverse = Matrix.Translation(-e.location); L = Luoi().box((.62, -.4, .92), (.10, 5.2, .20), .008, 2); L.box((-.02, -.3, 1.16), (1.9, 5.0, .06), .01, 2); D.them('khung', L, thep); L = Luoi(); [L.box((-1.0, -.3, 1.30 + i * .20), (.05, 5.0, .17), .008, 2) for i in range(4)]; D.them('thanh_thung', L, go)
    L = Luoi().prism([(.62 * math.cos(R(a)), .62 * math.sin(R(a))) for a in range(20, 165, 8)] + [(.60 * math.cos(R(a)), .60 * math.sin(R(a))) for a in range(164, 19, -8)], .72, (0, 0, .52), (90, 0, 90), .002); D.them('chan_bun', L, den); L = Luoi().box((0, .66, .44), (.66, .012, .50), .004, 1); D.them('tam_chan_bun', L, den)
    vl = D.vl_khoi('bui_duong', (.74, .62, .46), 15, hap=(.72, .60, .46), di=.30, hat=3.8, mon=.40, troi=(0, 1.2, .2), tro=.62); [D.khoi(k, vl, tl=1.0, nang=((-6, 3.2, 3.6), 9)) for k in 'ab']
    return dict(goc=((-3.6, 2.9, 1.05), (.1, 1.25, .62), 30), phoi=.0, anh=(70, 90), spp=9, note='Xe chạy về -Y: đỉnh bánh đi tới trước, mặt đất và nhà xa trôi về +Y đúng tốc độ; a 2,3 m/s (8 km/h), b 5,3 m/s (19 km/h), góc quay bánh = quãng đường / 0,478 m')

def k006(D):  # hơi nước phụt mạnh rồi tan: a từ miệng két nước nóng, b xì ngang từ khớp ống
    san(D, '031', 12, .6, .5, y0=-6, y1=6); D.phong((.055, .066, .080), (.012, .015, .020), y=5.6, cao=7); thep = D.vl('002', .6, .5, .5); cam = D.vl('004', .6, .55, .45); L = Luoi().box((0, .46, .34), (1.5, .7, .06), .008, 2); [L.box((x, y, .155), (.06, .06, .31), .006, 1) for x in (-.68, .68) for y in (.16, .76)]; D.them('be_ke', L, thep); D.dat('DAOCU-032', (0, .42, .37), 0)
    L = Luoi().cyl((-1.02, .30, 1.05), .055, 2.1, 'Z', 28, .002); L.cyl((-1.02, .30, 1.30), .085, .05, 'Z', 28, .004, 1); L.cyl((-1.02, .30, 1.36), .085, .05, 'Z', 28, .004, 1); [L.hexb((-1.02 + .070 * math.cos(R(a)), .30 + .070 * math.sin(R(a)), 1.385), .010, .010, 'Z', 1) for a in range(0, 360, 60)]; L.cyl((-1.02, .30, .62), .075, .10, 'Z', 24, .004, 1); D.them('ong_hoi', L, cam, thep)
    vl = D.vl_khoi('hoi_nuoc', (.93, .95, .97), 26, hap=(.80, .84, .88), di=.55, hat=9, mon=.42, troi=(0, 0, 2.6)); D.khoi('a', vl, tu=(0, 0, 0), toi=(-.415, .42, .845)); D.khoi('b', vl, tu=(0, 0, 0), toi=(-.955, .30, 1.33))
    D.den('chinh', 'AREA', (-2.4, 2.6, 2.9), 190, (1, .78, .52), 1.0, (-.3, .3, 1.1)); D.den('phu', 'AREA', (2.6, -2.8, 2.4), 60, (.50, .68, 1), 1.8, (0, .3, .8)); D.den('ven', 'AREA', (2.2, 2.4, 1.8), 70, (.55, .72, 1), 1.0, (-.2, .3, 1.2)); return dict(goc=((1.25, -3.3, 1.35), (-.25, .3, 1.12), 34), phoi=.25, anh=(48, 22), spp=9, note='a phụt đều 3,4 giây rồi yếu dần, b xì theo hai đợt')

def k007(D):  # lửa thùng phuy: vòng lặp 10 giây, ánh lửa chập chờn hắt lên tường và thùng gỗ
    D.sc.frame_end = 240; san(D, '026', 14, .6, .5, y0=-7, y1=7); D.phong((.020, .028, .046), (.004, .006, .011), y=6.8, cao=8); thung = D.vl('002', .7, .5, .85, 1.0, 3); den = D.vl('014', .6, .5, .6); go = D.vl('034', .6, .6, .5, 1.0, 5); r = .285
    P = [(r, .012)] + [(r + .010 * math.exp(-(((z - z0) / .012) ** 2)), z) for z0 in (.29, .58) for z in [z0 + (i - 4) * .006 for i in range(9)]] + [(r, .858), (r + .008, .868), (r + .008, .880), (r - .004, .884), (r - .008, .875), (r - .008, .10), (0, .09)]; L = Luoi().lathe([(0, .012)] + P, (0, 0, 0), 'Z', 56)
    q = D.them('thung_phuy', L, thung, goc=50); L = Luoi(); g = random.Random(7)
    for i in range(16): a = g.uniform(0, 360); b = g.uniform(8, 34); h = g.uniform(.35, .62); c = Vector((g.uniform(-.13, .13), g.uniform(-.13, .13), .72)); L.box(c, (g.uniform(.035, .06), g.uniform(.02, .04), h), .004, 1, (b, 0, a))
    D.them('cui_chay', L, den); L = Luoi(); [L.cyl((r + .001) and (r * math.cos(R(a)), r * math.sin(R(a)), .17), .028, .03, (math.cos(R(a)), math.sin(R(a)), 0), 16, .002) for a in range(0, 360, 45)]; D.them('lo_gio', L, D.tron('than_do', (1, .16, .02), .8, 0, 5)); D.dat('DAOCU-099', (-1.25, .55, 0), 24); D.dat('DAOCU-099', (1.30, .95, 0), -32); L = Luoi().box((0, 2.0, 1.4), (7, .2, 2.8), 0, 1); D.them('tuong', L, D.vl('030', .7, .5, .6))
    vl = D.vl_khoi('lua', (.05, .045, .04), 2.2, di=.2, hat=7.5, mon=.46, troi=(0, 0, 2.6), lua=(34, LUA)); [D.khoi(k, vl, tu=(0, 0, -.06), toi=(0, 0, .80), lap=True, tl=.98) for k in 'ab']; a = lap_loe(D, 'anh_lua', (0, 0, 1.22), (1, .42, .12), 85, .16); D.gia(a, 'exposure', 0, -1.2) if hasattr(a, 'exposure') else None
    D.den('trang', 'AREA', (-3, -3, 4), 60, (.36, .52, 1), 2.4, (0, 0, .6)); D.choi = (1.6, 7, -.7); return dict(goc=((1.0, -2.75, 1.25), (0, .10, .98), 34), phoi=.15, anh=(60, 100), spp=10, buoc_a=2, buoc_b=3, note='Bộ nhớ đệm 240 khung lặp liền 10 giây; b là lửa sắp tàn')

def k008(D):  # đám cháy lớn: dãy nhà thấp, lửa phụt cửa sổ và mái; b mới bén
    ngoai(D, '026', 36, .4, .5, ((.050, .055, .075), (.008, .011, .020)), None, 9, 0, manh=1.0); tuong = D.vl('030', .7, .5, .7); mai = D.vl('014', .7, .5, .7); L = Luoi(); y0 = .35
    for x in (-4.6, -1.65, 1.65, 4.6): L.box((x, y0 + .1, 1.75), (1.2 if abs(x) > 4 else 1.9, .22, 3.5), 0, 1)
    for x in (-3.3, 0, 3.3): L.box((x, y0 + .1, .55), (1.42, .22, 1.1), 0, 1); L.box((x, y0 + .1, 2.95), (1.42, .22, 1.1), 0, 1)
    [L.box((e * 5.1, y0 + 1.3, 1.75), (.22, 2.5, 3.5), 0, 1) for e in (-1, 1)]; D.them('tuong_nha', L, tuong); L = Luoi(); g = random.Random(8); [L.box((-4.9 + i * .82, y0 + 1.25 + g.uniform(-.1, .1), 3.62 + g.uniform(-.12, .10)), (.12, 2.9, .16), .01, 1, (g.uniform(-6, 6), g.uniform(-9, 9), 0)) for i in range(13)]; D.them('xa_mai_chay', L, mai); L = Luoi(); [L.box((x + e * .70, y0 - .02, 1.75), (.07, .09, 1.35), .006, 1) for x in (-3.3, 0, 3.3) for e in (-1, 1)]; D.them('khung_cua', L, mai)
    D.dat('DAOCU-099', (-3.4, -1.6, 0), 15); D.dat('DAOCU-086', (2.2, -.7, 0), 5); D.dat('MAY-001', (6.9, -4.2, 0), 118); vl = D.vl_khoi('lua_lon', (.055, .048, .043), 2.6, hap=(.02, .016, .013), di=.2, hat=1.9, mon=.36, troi=(.3, 0, 3.6), lua=(30, LUA)); [D.khoi(k, vl) for k in 'ab']
    for i, (p, w) in enumerate((((-3.3, -.9, 2.1), 200), ((0, -.9, 2.1), 200), ((3.3, -.9, 2.1), 170), ((0, 1.2, 5.0), 1300))): q = lap_loe(D, f'anh_lua_{i}', p, (1, .40, .11), w, .5, seed=i);
    D.den('trang', 'AREA', (-9, -9, 9), 900, (.34, .48, 1), 6, (0, 0, 1)); D.choi = (2.0, 7, -.75); return dict(goc=((-4.6, -11.2, 1.75), (.35, .4, 3.35), 28), phoi=.15, anh=(70, 60), spp=9, buoc_tich=2.0, note='Mô phỏng một lần, lưu bộ nhớ đệm trong v2/cache để cảnh khác nạp lại; b mới bén lửa')

def manh_vang(D, k, ten, n, v0, cao, vl, seed, t0=.32, r=(.02, .07), g=9.81, lui=0.0, x0=(0, 0, .3), dai=5.0, chieu=None):
    """Mảnh vỡ bay theo đạn đạo và nằm lại, một lưới chung ghi bộ nhớ đệm."""
    G = np.random.default_rng(seed); a = G.uniform(0, math.tau, n); e = np.arcsin(G.uniform(.15, .95, n)); v = G.uniform(.35, 1, n) * v0; V = np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e) * cao], 1) * v[:, None]; s = G.uniform(*r, n)[:, None] * G.uniform(.45, 1, (n, 3)); ax = G.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); om = G.uniform(3, 12, n); P0 = np.array(x0) + G.uniform(-.2, .2, (n, 3)) * v0 * .1; h = s.min(1) * .5; tb = V[:, 2] / g + np.sqrt(np.maximum(0, (V[:, 2] / g) ** 2 + 2 * np.maximum(0, P0[:, 2] - h) / g)); C = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float) * .5 * G.uniform(.55, 1, (n, 8, 3)); F = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    def fn(f):
        t = max(0, (f - 1) / 24 - t0); q = np.minimum(t, tb); p = P0 + V * q[:, None]; p[:, 2] -= .5 * g * q * q; tr = np.clip(t - tb, 0, .8); p[:, :2] += V[:, :2] * (.22 * (1 - np.exp(-tr * 4)))[:, None]; p[:, 2] = np.maximum(p[:, 2], h); return p, hg.q_truc(ax, om * (q + .12 * (1 - np.exp(-tr * 5)))), 1.0 if t > 0 else 1e-4
    return D.manh(k, ten, (C * s[:, None, :]).reshape(-1, 3), np.repeat(np.arange(n), 8), (np.arange(n)[:, None, None] * 8 + F[None]).reshape(-1, 4), fn, vl)

def k009(D):  # nổ nhiên liệu hư cấu ba cỡ: khối lửa phình, cuộn thành khói đen; b nhỏ, a vừa, c lớn
    ngoai(D, '026', 60, .2, .4, ((.15, .17, .21), (.035, .045, .065)), (1.0, (.62, .74, 1), (-6, 5, 5)), 13, 30); thep = D.vl('014', .7, .5, .6); vl = D.vl_khoi('lua_no', (.040, .035, .031), 5.0, hap=(.02, .016, .013), di=.15, hat=2.6, mon=.42, troi=(.2, 0, 1.6), lua=(26, LUA)); vb = D.vl_khoi('lua_no_nho', (.040, .035, .031), 11, hap=(.02, .016, .013), di=.15, hat=5.5, mon=.42, troi=(.2, 0, 1.2), lua=(52, LUA)); vc = D.vl_khoi('lua_no_lon', (.040, .035, .031), 2.4, hap=(.02, .016, .013), di=.15, hat=1.25, mon=.42, troi=(.2, 0, 2.2), lua=(13, LUA)); [D.khoi(k, v) for k, v in (('a', vl), ('b', vb), ('c', vc))]
    for k, n, v0, r, sd in (('a', 150, 13, (.05, .20), 1), ('b', 70, 7, (.03, .10), 2), ('c', 240, 21, (.08, .36), 3)): manh_vang(D, k, 'manh_vang', n, v0, 1.0, thep, sd, r=r)
    D.dat('DAOCU-093', (-6.2, 3.0, 0), 35); D.dat('DAOCU-080', (5.2, -1.6, 0), 80); D.dat('DAOCU-080', (5.6, .7, 0), 86); D.dat('DAOCU-086', (-4.2, -2.6, 0), 10); q = bpy.data.lights.new('KX-009_anh_no', 'POINT'); q.color = (1, .46, .14); q.shadow_soft_size = 1.2; q.specular_factor = .2; o = bpy.data.objects.new(q.name, q); D.cl.objects.link(o); o.location = (0, 0, 2.2); D.dong(q, 'energy', lambda f: 5200 * (lambda t: 0 if t < .30 else min(1, (t - .30) / .10) * math.exp(-max(0, t - .5) * 1.25))((f - 1) / 24)); D.choi = (1.8, 7, -.70)
    return dict(goc=((-3.2, -15.0, 1.9), (.2, 0, 2.7), 35), phoi=.2, anh=(22, 26), spp=9, note='Một lần loé rồi tắt dần, không nháy lặp. Kích thước khối lửa: b khoảng 2 m, a 5 m, c 10 m')

def k010(D):  # sóng xung kích: vành bụi chạy sát đất và màng không khí khúc xạ mỏng
    ngoai(D, '043', 46, .3, .4, ((.44, .40, .35), (.15, .18, .23)), (3.0, (1, .82, .60), (7, 5, 3.6)), 9, 25); D.dat('MAY-001', (3.2, 5.2, 0), 62); D.dat('DAOCU-079', (-4.6, -2.6, 0), 12); D.dat('DAOCU-088', (-3.0, -4.6, 0), 0); D.dat('DAOCU-088', (1.4, -5.0, 0), 0); D.dat('DAOCU-093', (-7.0, 3.6, 0), 130)
    vl = D.vl_khoi('vanh_bui', (.60, .50, .39), 2.4, hap=(.45, .36, .27), di=.35, hat=1.5, mon=.36, troi=(0, 0, .8), tro=.42); [D.khoi(k, vl, nang=((7, 5, 3.6), 1.6)) for k in 'ab']; m = bpy.data.materials.new('KX-010_khong_khi_meo'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeBsdfRefraction'); g.inputs['IOR'].default_value = 1.016; g.inputs['Roughness'].default_value = 0; t = N.new('ShaderNodeBsdfTransparent'); w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .55; r.inputs['From Max'].default_value = .95; K.new(w.outputs['Facing'], r.inputs[0]); x = N.new('ShaderNodeMixShader'); K.new(r.outputs[0], x.inputs[0]); K.new(t.outputs[0], x.inputs[1]); K.new(g.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs[0])
    for k, V in (('a', 17), ('b', 10)):
        q = D.them(f'mang_khi_{k}', Luoi().grid(64, 20, lambda u, v: Vector((math.cos(u * math.tau) * math.cos(v * 1.55), math.sin(u * math.tau) * math.cos(v * 1.55), math.sin(v * 1.55) * .8)), closeu=True), m, goc=180); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, k); fn = lambda f, V=V: (lambda t: .001 if t <= 0 else .8 + V * .66 * (1 - math.exp(-t / .62)) + V * .10 * t)((f - 1) / 24 - .22); [D.dong(q, 'scale', fn, i) for i in range(3)]
    return dict(goc=((-2.2, -12.5, 2.6), (.3, 1.2, 1.0), 26), phoi=.05, anh=(20, 30), spp=9, note='Vành bụi theo bán kính giải tích R(t); màng khí là lưới cầu khúc xạ nhẹ, tắt được riêng')

def k016(D):  # hơi thở lạnh: khói mảnh phả ra từ miệng, gắn theo nhịp thoại; người mẫu trùm mũ lông kín mặt
    san(D, '036', 10, .3, .2, y0=-5, y1=5); D.phong((.075, .10, .14), (.014, .020, .034), y=4.6, cao=6); from kx_mau import mu_trum; mu_trum(D, (0, 0, 1.55), D.vl('049', .45, .35, 0, 1.0), D.tron('long', (.40, .33, .26), .8), D.vl('055', .4, .3, 0)); vl = D.vl_khoi('hoi_tho', (.88, .93, 1), 46, hap=(.75, .82, .90), di=.62, hat=26, mon=.40, troi=(.35, 0, .05)); [D.khoi(k, vl, toi=(.150, 0, 1.520), tu=(0, 0, 0)) for k in 'ab']
    D.den('nguoc', 'AREA', (.9, 1.5, 2.1), 60, (.62, .78, 1), .7, (.35, 0, 1.5)); D.den('chinh', 'AREA', (1.4, -1.6, 2.0), 22, (1, .80, .58), .8, (0, 0, 1.55)); D.den('phu', 'AREA', (-1.5, -1.5, 1.4), 7, (.45, .62, 1), 1.2, (0, 0, 1.5)); return dict(goc=((.62, -1.30, 1.58), (.17, 0, 1.52), 52), phoi=.25, anh=(30, 40), spp=9, buoc_tich=2, note='Object gốc KX-016_goc: gắn làm con của xương hàm là hơi thở đi theo miệng; nhịp a theo 8 tiếng nói, b thở dốc. Mũ trùm chỉ để đo cỡ, không phải nhân vật')
