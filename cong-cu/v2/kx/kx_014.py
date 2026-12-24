"""KX-014, 015, 017…019: tuyết rơi, bão tuyết, bão cát, cát phun, mưa."""
import math, random, bpy
import numpy as np
from nen import Luoi, R, Vector, Matrix
from kx_001 import vl_suong
from kx_004 import ngoai, lap_loe

def san_tuyet(D, r=34, song=.10, seed=2, ma='036'):
    """Nền tuyết có ụ gió thổi."""
    g = random.Random(seed); P = [(g.uniform(-9, 9), g.uniform(-9, 9), g.uniform(1.2, 3.4), g.uniform(-1, 1)) for _ in range(26)]
    h = lambda x, y: song * sum(a * math.exp(-((x - px) ** 2 + ((y - py) * .6) ** 2) / s ** 2) for px, py, s, a in P); D.xa(D.them('san_tuyet', Luoi().grid(90, 90, lambda u, v: (lambda x, y: Vector((x, y, h(x, y))))(math.copysign(abs(u * 2 - 1) ** 1.8, u - .5) * r, math.copysign(abs(v * 2 - 1) ** 1.8, v - .5) * r)), D.vl(ma, .25, .3, 0, 1.0), goc=180)); return h

def hat_roi(D, k, ten, n, hop, v, bk, vl, seed, dai=0.0, lac=.12, sang=(.5, 1), may=None, gan=1.5, bong=False):
    """Hạt rơi tuần hoàn trong hộp (lo, hi): v vận tốc chung, lac biên độ lắc lư, bk dải bán kính."""
    g = np.random.default_rng(seed); lo, hi = np.array(hop[0], float), np.array(hop[1], float); S_ = hi - lo; X = g.random((n, 3)) * S_; ph = g.uniform(0, math.tau, (n, 2)); w = g.uniform(1.0, 2.6, (n, 2)); r = g.uniform(*bk, n); ts = g.uniform(.75, 1.25, n)[:, None]; A = g.uniform(.3, 1, (n, 1)) * lac; s0 = g.uniform(*sang, n); v = np.array(v, float)
    return D.roi(k, ten, X, lo, S_, v, ts[:, 0], A[:, 0], w, ph, r, s0, dai, may or (0, 0, -99), gan if may is not None else 0, vl, bong)

def vl_tuyet(D, ten='bong_tuyet', col=(.86, .92, 1), em=.10, che=False, mem=0):
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .7; b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = em; b.inputs['Subsurface Weight'].default_value = 0; q = m.node_tree.nodes.new('ShaderNodeOutputAOV') if che else None
    if che: q.name = 'che'; q.aov_name = 'hat_che'; q.inputs['Value'].default_value = 1.0
    if mem:   # vệt bay nhanh: giữa đục, mép tan mềm như nhòe chuyển động
        N, K = m.node_tree.nodes, m.node_tree.links; lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; a = N.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; a.inputs[0].default_value = 1; K.new(lw.outputs['Facing'], a.inputs[1]); p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 1.5; K.new(a.outputs[0], p.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = mem; K.new(p.outputs[0], k.inputs[0]); t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); K.new(k.outputs[0], mx.inputs[0]); K.new(t.outputs[0], mx.inputs[1]); K.new(b.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N['Material Output'].inputs[0]); (K.new(k.outputs[0], q.inputs['Value']) if che else None)
    return m

def phu_tuyet(D, o_, day=.05, ten='tuyet_dong'):
    """Mảng tuyết đọng: danh sách (tâm, kích thước, xoay z)."""
    L = Luoi(); g = random.Random(9)
    for c, k, rz in o_:
        nx, ny = max(6, int(k[0] / .09)), max(6, int(k[1] / .09)); M = Matrix.Rotation(R(rz), 3, 'Z'); p = [g.uniform(0, 6) for _ in range(6)]
        def f(u, v): x, y = u * 2 - 1, v * 2 - 1; e = max(0, (1 - abs(x) ** 7) * (1 - abs(y) ** 7)) ** .4; return Vector(c) + M @ Vector((x * k[0] / 2 * (1 + .03 * math.sin(y * 5 + p[0])), y * k[1] / 2 * (1 + .04 * math.sin(x * 6 + p[1])), (day * (1 + .30 * math.sin(x * 4 + p[2]) * math.sin(y * 5 + p[3]) + .12 * math.sin(x * 13 + p[4])) + .012) * e - .012))
        L.grid(nx, ny, f)
    return D.them(ten, L, D.vl('036', .2, .2, 0, 1.0), goc=180)

def tuyet_dong(D, vung, z0=.25, day=.07, buoc=.055, ten='tuyet_dong_vat', cao=9.0, ma='035'):
    """Tuyết đọng thật trên mọi mặt ngửa: thả tia thẳng xuống vật đã đặt, mép mỏng dần."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); x0, x1, y0, y1 = vung; nx, ny = int((x1 - x0) / buoc), int((y1 - y0) / buoc); Z_ = np.full((ny + 1, nx + 1), -9.0)
    for j in range(ny + 1):
        for i in range(nx + 1):
            ok, p, no, *_ = D.sc.ray_cast(dg, Vector((x0 + buoc * i, y0 + buoc * j, cao)), Vector((0, 0, -1)))
            if ok and p.z > z0 and no.z > .62: Z_[j, i] = p.z
    m = Z_ > -5; e = np.zeros_like(Z_); k = m.copy()
    for _ in range(5):
        e += k; q = k.copy()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)): r = np.roll(Z_, (a, b), (0, 1)); q &= np.roll(k, (a, b), (0, 1)) & (np.abs(r - Z_) < .09)
        k = q
    g = random.Random(4); h = np.where(m, day * (np.clip(e - 1, 0, 4) / 4) ** .55, 0); L = Luoi(); id_ = {}
    def v(j, i):
        if (j, i) not in id_: id_[j, i] = len(L.v); t = h[j, i]; L.v.append(Vector((x0 + buoc * i + g.uniform(-.01, .01), y0 + buoc * j + g.uniform(-.01, .01), Z_[j, i] + (t * (1 + .35 * math.sin(i * .31 + j * .17) * math.sin(j * .23)) if t > 0 else -.004))))
        return id_[j, i]
    for j in range(ny):
        for i in range(nx):
            c = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)); z = [Z_[q] for q in c]
            if min(z) > -5 and max(z) - min(z) < .10 and max(h[q] for q in c) > 0: L.f.append(tuple(v(*q) for q in c)); L.k.append(0)
    return D.them(ten, L, D.vl(ma, .15, .1, 0, 1.0), goc=180)

def k014(D):  # tuyết rơi ba mức: a vừa, b nhẹ, c dày
    D.phong((.30, .35, .42), (.075, .095, .135), y=33, cao=26); san_tuyet(D, ma='035'); g = random.Random(3); L = Luoi()
    for i in range(40): a = math.tau * i / 40; q = 33 * g.uniform(.80, .93); h = g.uniform(4, 13); L.box((q * math.cos(a), q * math.sin(a), h / 2), (g.uniform(1.8, 3.6), 2.4, h), 0, 1, (0, 0, math.degrees(a)))
    D.xa(D.them('nha_xa', L, D.tron('nha_mo', (.20, .235, .285), .95, 0, .32))); D.dat('MAY-001', (1.7, 2.2, .02), 152); D.dat('DAOCU-082', (-2.6, 1.0, 0), 0); D.dat('DAOCU-088', (-1.2, -1.4, .0), 0); q = D.den('nang_mo', 'SUN', (-4, 5, 6), 1.0, (.72, .82, 1), 30, (0, 0, 0)); D.den('den_duong', 'POINT', (-2.1, .7, 4.6), 260, (1, .66, .34), .12); D.den('phu', 'AREA', (5, -6, 5), 170, (.62, .76, 1), 5, (0, 1, 1)); tuyet_dong(D, (-1.9, 5.4, -1.2, 5.6)); tuyet_dong(D, (-3.1, -1.0, -1.8, 1.6), .06, .035, .022, 'tuyet_dong_nho'); D.co_che = True; vl = vl_tuyet(D, em=.16, che=True)
    for k, n, v, bk, sd in (('b', 2600, (.12, -.05, -.85), (.0062, .0140), 2), ('a', 8000, (.45, -.15, -1.05), (.0066, .0165), 1), ('c', 21000, (1.0, -.35, -1.35), (.0066, .0180), 3)): hat_roi(D, k, 'bong_tuyet', n, ((-7, -5.2, 0), (7, 7.5, 6.5)), v, bk, vl, sd, lac=.16, may=(-2.0, -6.4, 1.65), gan=1.0, bong=True)
    for k, d in (('a', .010), ('b', .004), ('c', .034)): q = D.them(f'man_tuyet_{k}', Luoi().box((0, 4.4, 3.5), (26, 17, 7), 0, 1), vl_suong(D, f'mu_tuyet_{k}', d, (.80, .88, 1), .35, (.5, 0, -.3))); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, k)
    return dict(goc=((-2.0, -6.4, 1.65), (.35, 1.4, 1.55), 30), phoi=.10, anh=(50, 50), spp=8, buoc_tich=5, vsteps=48, note='Ba mức: b nhẹ, a vừa, c dày')

def k015(D):  # bão tuyết: tầm nhìn chừng 5 m, tuyết bay ngang; b gió giật mạnh hơn
    D.phong((.40, .46, .54), (.24, .29, .36), y=26, cao=20); san_tuyet(D, 26, .16, ma='035'); D.lop_tron = True; D.dat('DAOCU-077', (.9, .5, 0), -14); D.dat('DAOCU-082', (3.0, 4.6, 0), 0); D.dat('MAY-001', (-2.6, 5.4, .02), 118); D.dat('DAOCU-079', (-1.5, -.2, 0), 25); D.den('troi', 'SUN', (-3, 4, 8), 1.1, (.76, .85, 1), 40, (0, 0, 0)); D.den('pha', 'SPOT', (-3.4, 2.4, 1.1), 900, (1, .74, .42), .12, (-1.2, -3.5, .9)); tuyet_dong(D, (-4.8, .0, 3.0, 7.6), .30, .075, .055, 'tuyet_dong_xe'); tuyet_dong(D, (-2.55, -.45, -.95, .55), .12, .060, .009, 'tuyet_dong_rao'); tuyet_dong(D, (-.35, 2.15, -.05, 1.0), .12, .060, .009, 'tuyet_dong_bien'); tuyet_dong(D, (1.8, 3.6, 3.2, 5.4), .10, .05, .028, 'tuyet_dong_cot'); vl = vl_tuyet(D, em=.60)
    for k, n, V, d in (('a', 15000, 9.0, .54), ('b', 22000, 14.0, .70)):
        hat_roi(D, k, 'tuyet_ngang', n, ((-6, -4.4, 0), (6, 4.5, 4.6)), (V, -1.2, -1.1), (.0026, .0074), vl, 5 + ord(k), dai=.0095, lac=.45, may=(-.3, -4.6, 1.6), gan=1.5, bong=True)
        q = D.them(f'man_{k}', Luoi().box((0, 3.4, 2.6), (24, 15.4, 5.6), 0, 1), vl_suong(D, f'mu_{k}', d * .55, (.84, .90, 1), .55, (V * .8, 0, .2), tro=.26)); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, k)
    return dict(goc=((-.3, -4.6, 1.60), (.1, 1.0, 1.25), 28), phoi=.0, anh=(50, 50), spp=8, buoc_tich=4, vsteps=48, note='Màn tuyết che dần: vật ở 5 m còn thấy bóng, chừng 9 m chỉ còn vệt mờ và quầng đèn. Ghép lên cảnh khác thì dùng lop-alpha-khong-khoet.webm; lop-alpha.webm đã khoét theo đạo cụ của cảnh mẫu')

def luong_cat(m, scat, phat, manh, keo=(.32, 1., 1.5)):
    """Biến sương thành bão cát: tách màu tán xạ với màu phát để không ngả xám, luồng cát kéo ngang theo gió, chỗ dày sáng hơn chỗ mỏng."""
    nt = m.node_tree; N, K = nt.nodes, nt.links; v = next(n for n in N if n.type == 'VOLUME_SCATTER'); v.inputs['Color'].default_value = (*scat, 1); e = next(n for n in N if n.type == 'EMISSION'); e.inputs[0].default_value = (*phat, 1); next(n for n in N if n.type == 'MAPPING').inputs['Scale'].default_value = keo; r = next(n for n in N if n.type == 'MAP_RANGE'); n2 = N.new('ShaderNodeMath'); n2.operation = 'MULTIPLY'; K.new(N['do_dac'].outputs[0], n2.inputs[0]); K.new(r.outputs[0], n2.inputs[1]); n3 = N.new('ShaderNodeMath'); n3.operation = 'MULTIPLY'; K.new(n2.outputs[0], n3.inputs[0]); n3.inputs[1].default_value = manh; K.new(n3.outputs[0], e.inputs[1]); return m
def k017(D):  # bão cát: bức tường cát cuộn tới rồi trùm qua máy quay; b đã ở trong bão, tầm nhìn 2 m
    ngoai(D, '040', 60, .3, .4, ((.62, .46, .28), (.30, .27, .24)), (3.2, (1, .78, .50), (-7, -5, 4.2)), 0, 0, cao=1.5); D.dat('MAY-001', (3.4, 3.5, 0), 100); D.dat('DAOCU-079', (-2.4, -3.4, 0), 14); D.dat('DAOCU-083', (-3.6, 1.6, 0), 20)
    vl = D.vl_khoi('tuong_cat', (.72, .52, .31), .95, hap=(.62, .42, .24), di=.25, hat=.42, mon=.34, troi=(0, -2.4, .8), tro=.52); D.khoi('a', vl, nang=((-7, -5, 4.2), 1.3)).scale.x = 1.75; D.lop_tron = True; q = D.them('man_cat_b', Luoi().box((0, 0, 3), (24, 15, 6.4), 0, 1), luong_cat(vl_suong(D, 'cat_mu', .95, (.84, .54, .27), .85, (6.5, -2.4, .3), tro=.055), (.62, .54, .44), (.80, .43, .165), .17)); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, 'b'); m2 = D.dat('DAOCU-078', (.42, -7.35, 0), 8); [c.objects.unlink(m2) for c in list(m2.users_collection)]; D.vao(m2, 'b'); e = D.tron('hat_cat', (.66, .45, .24), .85, 0, .12)
    hat_roi(D, 'a', 'hat_cat', 5000, ((-6, -9.4, 0), (6, -2, 2.4)), (2.4, -6.5, -.3), (.0014, .0034), e, 17, dai=.010, lac=.2, may=(-.6, -9.6, 1.65), gan=1.8); hat_roi(D, 'b', 'hat_cat', 16000, ((-5, -9.4, 0), (5, 0, 3.6)), (7.5, -3.4, -.4), (.0009, .0030), e, 18, dai=.0045, lac=.25, may=(-.6, -9.6, 1.65), gan=1.5)
    return dict(goc=((-.6, -9.6, 1.65), (.4, 0, 4.4), 20), phoi=-.10, anh=(26, 50), spp=8, buoc_tich=2.5, vsteps=96, note='a tường cát cao chừng 14 m lăn tới, b đứng trong bão')

def k018(D):  # cát phun từ bánh xe: vòi cát theo tốc độ
    ngoai(D, '040', 34, .3, .4, ((.60, .50, .38), (.20, .25, .31)), (4.0, (1, .80, .54), (-6, 3.2, 3.6)), 0, 22); cam = D.vl('004', .6, .6, .4); den = D.vl('019', .6, .5, 0); thep = D.vl('002', .6, .5, .5); o = D.dat('DAOCU-027', (0, 0, 0)); e = bpy.data.objects.new('KX-018_truc_quay', None); D.cs.objects.link(e); e.location = (.16, 0, .43); o.parent = e; o.rotation_euler = (0, 0, R(90)); o.location = (0, 0, -.478); dr = e.driver_add('rotation_euler', 0).driver; v_ = dr.variables.new(); v_.name = 'b'; v_.targets[0].id_type = 'SCENE'; v_.targets[0].id = D.sc; v_.targets[0].data_path = '["bien_the"]'; dr.expression = 'frame / 24 * (3.5 if b < 1.5 else 6.0)'; D.lop_tron = True   # đáy lốp chạy về phía sau xe cùng chiều cát văng
    L = Luoi().lathe([(0, -.16), (.10, -.16), (.13, -.12), (.25, -.10), (.275, -.13), (.275, .13), (.12, .06), (.10, .16), (0, .16)], (.0, 0, .43), 'X', 40); [L.hexb((-.135, .095 * math.cos(R(a)), .43 + .095 * math.sin(R(a))), .016, .014, '-X') for a in range(0, 360, 72)]; [L.cyl((-.118, .190 * math.cos(R(a)), .43 + .190 * math.sin(R(a))), .036, .030, 'X', 16, .002, 1) for a in range(36, 396, 72)]; L.box((-.140, .150, .43), (.012, .05, .022), .003, 1, None, 1); o = D.them('mam', L, cam, den); o.parent = e; o.matrix_parent_inverse = Matrix.Translation(-Vector(e.location)); L = Luoi().prism([(.64 * math.cos(R(a)), .64 * math.sin(R(a))) for a in range(28, 168, 8)] + [(.62 * math.cos(R(a)), .62 * math.sin(R(a))) for a in range(167, 27, -8)], .46, (0, 0, .47), (90, 0, 90), .002); D.them('chan_bun', L, den); L = Luoi().box((.42, -.9, .985), (.10, 4.2, .235), .008, 2); L.cyl((.52, 0, .43), .050, .80, 'X', 18, .004); L.cyl((.24, 0, .43), .115, .10, 'X', 24, .01); [L.tube([(.42, -.52 * w + 1.04 * w * i / 8, .60 + .018 * j + .17 * (2 * i / 8 - 1) ** 2 * w * w) for i in range(9)], .013, 6) for j, w in enumerate((.55, .75, .90, 1.0))]; [L.box((.42, y, .60), (.13, .022, .22), .004, 1) for y in (-.055, .055)]; [L.box((.42, y, .85), (.07, .06, .10), .006, 1) for y in (-.52, .52)]; D.them('khung_xe', L, thep); L = Luoi().box((0, -1.0, 1.13), (1.1, 4.6, .06), .01, 2); [L.box((-.55, -1.0, 1.27 + i * .20), (.05, 4.6, .17), .008, 2) for i in range(4)]; [L.box((x, 1.27, 1.27 + i * .20), (.52, .05, .17), .008, 2) for i in range(4) for x in (-.27, .27)]; D.them('thung_go', L, D.vl('034', .6, .5, .4, 1.0, 2)); L = Luoi(); [L.box((-.59, y, 1.52), (.035, .06, .86), .006, 1) for y in (-2.8, -1.6, -.4, .8)]; D.them('nep_thung', L, thep)
    L = Luoi().grid(44, 26, lambda u, v: (lambda x, y: Vector((x, y, .11 * math.exp(-((abs(x) - .24) / .10) ** 2) * (1 if y < 2.6 else math.exp(-(y - 2.6) ** 2)) * (1 / (1 + math.exp(-(y + .1) * 12))) - .110 * max(0, min(1, (max(abs(x) / 1.1, abs(y - 1.5) / 2.2) - .46) / .50)) ** 1.7 - .045 * math.exp(-(x / .16) ** 2) / (1 + math.exp(-(y - .02) * 12)) + .012)))(-1.1 + 2.2 * u, -.7 + 4.4 * v)); D.them('vet_lun', L, D.vl('040', .3, .5, 0, .4, 3), goc=180)
    hc = D.tron('hat_cat', (.58, .425, .265), .9); G0 = np.random.default_rng(18)
    for k, n, V, goc0, sd in (('a', 20000, 4.2, 30, 1), ('b', 36000, 7.2, 42, 2)):
        G = np.random.default_rng(sd); t0 = np.sort(G.uniform(-1.2, 5, n)); a = np.radians(G.normal(goc0, 9, n)); v = V * G.uniform(.45, 1.05, n) * (.8 + .2 * np.sin(t0 * 5)); P0 = np.stack([G.uniform(-.13, .13, n), G.uniform(.12, .30, n), G.uniform(.0, .10, n)], 1); W = np.stack([G.normal(0, .32, n), np.cos(a) * v, np.sin(a) * v], 1); r = (G.gamma(3, .00085, n) + .0009) * (1 if k == 'a' else .62); doi = (W[:, 2] + np.sqrt(W[:, 2] ** 2 + 2 * 9.81 * P0[:, 2])) / 9.81; tc = np.maximum(0, .60 - P0[:, 1]) / W[:, 1]; td = np.maximum(0, 1.34 - P0[:, 1]) / W[:, 1]; cz = lambda q: P0[:, 2] + W[:, 2] * q - 4.905 * q * q; doi = np.where((cz(tc) > .70) | (cz(td) > 1.04) | (cz(td * .7) > 1.04), 0, doi)   # hạt sẽ đập vào chắn bùn, sàn thùng thì không phun
        def khung(f, t0=t0, P0=P0, W=W, r=r, doi=doi): t = (f - 1) / 24 - t0; I = (t >= 0) & (t < doi); t = t[I, None]; p = P0[I] + W[I] * t; p[:, 2] -= .5 * 9.81 * t[:, 0] ** 2; u = W[I].copy(); u[:, 2] -= 9.81 * t[:, 0]; return D.vet(p, u, r[I], .0060 if sd == 1 else .0030, np.ones(len(p)))
        D.hat(k, 'voi_cat', khung, hc)
    vl = D.vl_khoi('bui_cat', (.74, .56, .35), 9, hap=(.66, .48, .28), di=.3, hat=3.6, mon=.42, troi=(0, 1.2, .2), tro=.62); [D.khoi(k, vl, nang=((-6, 3.2, 3.6), 7)) for k in 'ab']
    return dict(goc=((-2.9, 2.2, .85), (.05, .95, .55), 30), phoi=.0, anh=(70, 90), spp=8, note='a bốc bánh vừa, b đạp hết ga; hạt cát có bóng, bụi mịn là khối riêng')

def k019(D):  # mưa: vệt rơi, tóe nước trên mặt đường, giọt chảy trên kính; a mưa vừa, b mưa lớn
    ngoai(D, '027', 58, .75, .5, ((.17, .205, .255), (.045, .060, .085)), None, 15, 30, pho=True, suong=((.120, .148, .188), .85)); D.lop_tron = True; [D.den(f'cua_so_{i}', 'POINT', (x, y, z), 60, (1, .66, .34), .5) for i, (x, y, z) in enumerate(((-13, 33, 2.2), (9, 36, 2.6)))]; D.dat('DAOCU-082', (-2.4, 2.6, 0), 0); D.dat('DAOCU-093', (2.3, 3.2, 0), 60); D.dat('DAOCU-088', (.6, .4, 0), 0); D.den('den_duong', 'SPOT', (-1.9, 2.3, 4.7), 2600, (1, .68, .36), .10, (-1.0, .8, 0)); D.den('nguoc', 'AREA', (3.5, 8, 5), 700, (.50, .68, 1), 3, (0, 0, 1)); D.den('phu', 'AREA', (-5, -5, 4), 90, (.55, .70, 1), 3, (0, 1, .5))
    m = bpy.data.materials.new('KX-019_nuoc_mua'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .18; t = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.55, .68, .85, 1); e.inputs[1].default_value = .22; a = N.new('ShaderNodeAddShader'); K.new(g.outputs[0], a.inputs[0]); K.new(e.outputs[0], a.inputs[1]); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .42; K.new(t.outputs[0], x.inputs[1]); K.new(a.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs[0])
    for k, n, V, dai, sd in (('a', 5200, 7.5, .036, 1), ('b', 12500, 9.0, .044, 2)):
        gio = -1.0 if k == 'a' else -2.6; hat_roi(D, k, 'vet_mua', n, ((-6, -4.2, 0), (6, 6.5, 5.5)), (gio, -.3, -V), (.0010, .0021), m, sd, dai=dai, lac=0, may=(-.35, -4.6, 1.25), gan=1.3); G = np.random.default_rng(sd + 9); nt_ = 2600 if k == 'a' else 6000; T0 = np.sort(G.uniform(-.4, 5, nt_)); Q = np.stack([G.uniform(-4.5, 4.5, nt_), G.uniform(-3.9, 4.5, nt_)], 1); s_ = G.uniform(.6, 1.3, nt_); m_ = 6; an = G.uniform(0, math.tau, (nt_, m_)); vz = G.uniform(.7, 1.6, (nt_, m_)); vr = G.uniform(.25, .7, (nt_, m_))
        def khung(f, T0=T0, Q=Q, s_=s_, an=an, vz=vz, vr=vr):  # vương miện nước: mỗi giọt chạm đất bắn 6 tia nhỏ
            t = (f - 1) / 24 - T0; I = np.nonzero((t >= 0) & (t < .26))[0]; q = t[I, None]; z = vz[I] * q - .5 * 9.81 * q * q; p = np.stack([Q[I, 0, None] + np.cos(an[I]) * vr[I] * q, Q[I, 1, None] + np.sin(an[I]) * vr[I] * q, z + .004], 2).reshape(-1, 3); u = np.stack([np.cos(an[I]) * vr[I], np.sin(an[I]) * vr[I], vz[I] - 9.81 * q], 2).reshape(-1, 3); r = np.repeat(s_[I] * .0021, 6); H = p[:, 2] > 0; return D.vet(p[H], u[H], r[H], .012, np.ones(H.sum()))
        D.hat(k, 'toe_nuoc', khung, m); sd_ = np.random.default_rng(sd + 31); ng = 900 if k == 'a' else 2100; Tg = np.sort(sd_.uniform(-.6, 5, ng)); Pg = np.stack([sd_.uniform(-3.6, 3.6, ng), sd_.uniform(-3.6, 3.4, ng)], 1); Rg = sd_.uniform(.06, .17, ng); ag = np.arange(14) / 14 * math.tau; cg, sg = np.cos(ag), np.sin(ag)
        def gon(f, Tg=Tg, Pg=Pg, Rg=Rg):   # vòng gợn loang trên mặt nước đọng, mảnh dần rồi tắt
            t = (f - 1) / 24 - Tg; I = np.nonzero((t >= .02) & (t < .55))[0]; q = t[I, None] / .55; ban = Rg[I, None] * q ** .62; p = np.stack([Pg[I, 0, None] + cg * ban, Pg[I, 1, None] + sg * ban, np.full((len(I), 14), .004)], 2).reshape(-1, 3); L_ = ban * math.tau / 14 / .012; u = np.stack([-sg * L_, cg * L_, np.zeros((len(I), 14))], 2).reshape(-1, 3); return D.vet(p, u, np.repeat(.0021 * (1 - q[:, 0]) ** .8 + .0002, 14), .012, np.ones(len(p)))
        D.hat(k, 'vong_gon', gon, m)
    from kx_mau import giot_kinh; giot_kinh(D)
    return dict(goc=((-.35, -4.6, 1.25), (.05, 1.0, 1.15), 28), phoi=.55, anh=(50, 50), spp=8, note='Có tấm kính gần ống kính để thấy giọt đọng và vệt chảy; tắt collection giọt kính khi chỉ cần mưa')
