"""KX-020…025, 027: nước bắn, sóng biển, tia điện, bảng Lõi, vệt lửa khí quyển, bão mặt trời, màng năng lượng."""
import math, random, bpy, bmesh
import numpy as np
import hat_gn as hg
from nen import Luoi, R, Vector, Matrix
from kx_001 import san, goc_xuong
from kx_004 import ngoai, lap_loe, manh_vang, LUA

class Vl:  # viết nút vật liệu gọn
    def __init__(s, D, ten): s.m = bpy.data.materials.new(f'{D.ma}_{ten}'); s.m.use_nodes = True; s.N, s.K = s.m.node_tree.nodes, s.m.node_tree.links; s.N.clear()
    g = hg.Nut.g; noi = hg.Nut.noi
    def mt(s, op, a, b=None, c=None, kep=False): return s.g('ShaderNodeMath', a, b, c, operation=op, use_clamp=kep)
    def at(s, ten, ra='Fac'): return s.g('ShaderNodeAttribute', attribute_name=ten, ra=ra)
    def tg(s): return s.mt('DIVIDE', s.g('ShaderNodeValue', ra=None) and s.tg_(), 24.0)
    def tg_(s): n = s.N.new('ShaderNodeValue'); n.outputs[0].driver_add('default_value').driver.expression = 'frame'; return n.outputs[0]
    def map(s, v, a, b, c=0.0, d=1.0, kieu='LINEAR'): return s.g('ShaderNodeMapRange', v, a, b, c, d, interpolation_type=kieu)
    def dai(s, v, moc):
        n = s.g('ShaderNodeValToRGB', v, ra=None); e = n.color_ramp.elements
        for i, (t, c) in enumerate(moc): q = e[i] if i < 2 else e.new(t); q.position = t; q.color = (*c, 1)
        return n.outputs[0]
    def nhieu(s, v, sc=5.0, de=2.0, ro=.55, k='3D', w=None): return s.g('ShaderNodeTexNoise', Vector=v, Scale=sc, Detail=de, Roughness=ro, noise_dimensions=k, W=w) if w is not None else s.g('ShaderNodeTexNoise', Vector=v, Scale=sc, Detail=de, Roughness=ro, noise_dimensions=k)
    def sang(s, mau, manh): return s.g('ShaderNodeEmission', mau, manh)
    def tron(s, f, a, b): return s.g('ShaderNodeMixShader', f, a, b)
    def cong(s, a, b): return s.g('ShaderNodeAddShader', a, b)
    def trong(s, c=(1, 1, 1, 1)): return s.g('ShaderNodeBsdfTransparent', c)
    def xong(s, x, khoi=None):
        o = s.N.new('ShaderNodeOutputMaterial')
        if x is not None: s.K.new(x, o.inputs[0])
        if khoi is not None: s.K.new(khoi, o.inputs[1])
        s.m.cycles.emission_sampling = 'NONE'; return s.m

def vl_nuoc(D, ten='nuoc', than=(.16, .27, .30), duc=.35, bot=False, dem=(.75, .86, .95)):
    """Nước trong, mép phản chiếu theo Fresnel, thân hơi đục để đọc được khối; bọt trắng theo thuộc tính bot."""
    v = Vl(D, ten); f = v.mt('MULTIPLY_ADD', v.g('ShaderNodeFresnel', 1.33), 1.25, .03, kep=True); d = v.g('ShaderNodeBsdfDiffuse', (*than, 1)); x = v.tron(duc, v.trong((.86, .95, .97, 1)), d); x = v.tron(f, x, v.g('ShaderNodeBsdfGlossy', (.96, .98, 1, 1), .03))
    if bot: q = v.nhieu(v.g('ShaderNodeTexCoord', ra='Object'), 9, 4, .7); b = v.mt('MULTIPLY', v.map(v.mt('ADD', v.at('bot'), v.mt('MULTIPLY', v.mt('SUBTRACT', q, .5), .9)), .30, .62), 1.0, kep=True); x = v.tron(b, x, v.g('ShaderNodeBsdfDiffuse', (*dem, 1)))
    return v.xong(x)

def k020(D):  # nước bắn và tràn: a vật nặng rơi vào vũng, b thùng đầy tràn miệng
    san(D, '027', 12, .7, .5, tl=.5, y0=-6, y1=6); D.phong((.10, .125, .155), (.022, .028, .040), y=5.6, cao=7); thep = D.vl('002', .6, .5, .5); cam = D.vl('004', .6, .55, .45); vl = vl_nuoc(D, than=(.20, .32, .36), duc=.30); [D.long(k, vl) for k in 'ab']; L = Luoi().vanh((0, 0, .03), lambda a: .90, lambda a: .97, .06, .008, 72, 'Z'); o = D.them('go_vung', L, D.vl('028', .6, .5, .3)); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'a')
    L = Luoi().ell((0, 0, 0), (.135, .135, .135), u=32, v=20); o = D.them('qua_ta', L, D.vl('001', .5, .6, .3), goc=180); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'a'); D.dong(o, 'location', lambda f: max(.118, .82 - 4.905 * max(0, (f - 12) / 24) ** 2), 2, 1); L = Luoi().lathe([(0, 0), (.255, 0), (.255, .16), (.262, .17), (.262, .18), (.255, .19), (.255, .33), (.262, .34), (.262, .35), (.255, .36), (.255, .49), (.262, .50), (.255, .51), (.222, .50), (.215, .49), (.215, .08), (0, .08)], (0, 0, 0), 'Z', 56); o = D.them('thung_tran', L, thep); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'b')
    L = Luoi().tube([(0, .75, .30), (0, .75, 1.02), (0, .72, 1.10), (0, .60, 1.14), (0, .16, 1.14), (0, .05, 1.10), (0, .02, 1.02), (0, .02, .93)], .032, 16, cap=True); L.vanh((0, .02, .935), lambda a: .030, lambda a: .042, .03, .004, 24, 'Z'); L.cyl((0, .40, 1.18), .012, .10, 'Z', 12); L.ring((0, .40, 1.235), .045, .008, 'Z', 24, 8); L.cyl((0, .75, .15), .06, .30, 'Z', 24, .006, 1); o = D.them('voi_nuoc', L, cam); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'b')
    D.den('nguoc', 'AREA', (.9, 2.6, 1.7), 150, (.70, .85, 1), 1.0, (0, 0, .25)); D.den('chinh', 'AREA', (-2.2, -1.2, 2.1), 95, (1, .78, .52), .8, (0, 0, .2)); D.den('phu', 'AREA', (2.4, -2.2, 1.6), 35, (.55, .72, 1), 1.4, (0, 0, .2)); return dict(goc=((-.95, -1.75, .92), (0, 0, .17), 36), canh2=((-1.05, -1.95, 1.05), (0, .05, .40), 36), phoi=.35, anh=(26, 84), spp=12, vsteps=16, note='Mặt nước lưu thành khối VDB mức nước rồi dựng lưới trong nút; giải bằng Mantaflow')

def k021(D):  # sóng biển lớn: đêm bão, trăng và mưa; b gió dịu hơn lúc chạng vạng
    SA = [(262, 58, 2.05, .85, .3), (241, 36, 1.15, .9, 1.7), (287, 27, .80, .9, 4.0), (255, 16, .42, .9, 2.2), (305, 11, .27, .9, 5.1), (222, 8.3, .19, .9, .8), (272, 5.1, .11, .9, 3.3), (318, 3.4, .062, .8, 1.1), (236, 2.3, .040, .8, 2.7)]; D.phong((.085, .115, .165), (.010, .015, .030), y=150, cao=90); X0, Y0 = 0, -30; nx, ny = 230, 250
    V = [(x, Y0 + d, 0) for v in np.linspace(0, 1, ny) for d in [2.0 + 176 * v ** 2.4] for x in np.linspace(-1, 1, nx) * (7 + d * .92)]; F = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; me = bpy.data.meshes.new('KX-021_mat_bien'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F))
    v = Vl(D, 'nuoc_bien'); p = v.g('ShaderNodeTexCoord', ra='Object'); q1 = v.nhieu(p, .9, 5, .62, '4D', v.mt('MULTIPLY', v.mt('DIVIDE', v.tg_(), 24.0), .8)); bp = v.g('ShaderNodeBump', Strength=.55, Distance=.22, Height=q1); q2 = v.nhieu(p, 1.6, 6, .72); q3 = v.g('ShaderNodeTexVoronoi', Vector=p, Scale=.9, feature='DISTANCE_TO_EDGE', ra=0); vet = v.mt('MULTIPLY', v.map(q3, .10, .0), v.map(q2, .52, .72)); b = v.mt('ADD', v.map(v.mt('ADD', v.at('bot'), v.mt('MULTIPLY', v.mt('SUBTRACT', q2, .5), 1.3)), .30, .78), v.mt('MULTIPLY', vet, .30), kep=True); n = v.g('ShaderNodeBsdfPrincipled', ra=None); [v.noi(a, n.inputs[k]) for k, a in (('Base Color', (.008, .030, .042, 1)), ('Roughness', .10), ('IOR', 1.33), ('Normal', bp))]; xuyen = v.g('ShaderNodeBsdfTranslucent', (.02, .16, .17, 1)); x = v.tron(.16, n.outputs[0], xuyen); vl = v.xong(v.tron(b, x, v.g('ShaderNodeBsdfDiffuse', (.62, .70, .76, 1), Normal=bp)))
    vm = D.tron('nuoc_mua', (.55, .65, .78), .3, 0, .10); vb = D.tron('bui_nuoc', (.75, .82, .90), .6, 0, .22)
    for k, cao, nguong in (('a', 1.0, .40), ('b', .52, .24)):
        o = bpy.data.objects.new(f'KX-021_mat_bien_{k}', me); hg.gan(o, hg.nhom_bien(SA, nguong, 2.6), Khung__bắt__đầu=1, Vật__liệu=vl, Cao=cao); D.vao(o, k); D.hat_.append(o); D.soat(o, k, 'mat_bien'); G = np.random.default_rng(21 + ord(k)); n = 26000 if k == 'a' else 7000; t0 = np.sort(G.uniform(-.8, 5, n)); d = 4 + 60 * G.random(n) ** 1.6; x = G.uniform(-1, 1, n) * (4 + d * .8); y = Y0 + d; bx, by, bz, J = hg.bien(SA, x, y, 0, cao); K = np.zeros(n, bool)
        for i0 in range(0, n, 400): i = slice(i0, i0 + 400); q = hg.bien(SA, x[i], y[i], t0[i].mean(), cao); bx[i], by[i], bz[i], J[i] = q
        I = J > nguong + .10; P0 = np.stack([bx, by, bz], 1)[I]; t0 = t0[I]; m = len(t0); W = np.stack([G.normal(-1.0, .7, m), G.normal(-3.4, 1.1, m), G.uniform(.3, 2.6, m)], 1); r = G.gamma(3, .0045, m) + .004; doi = G.uniform(.4, 1.1, m)
        def khung(f, P0=P0, t0=t0, W=W, r=r, doi=doi): t = (f - 1) / 24 - t0; I = (t >= 0) & (t < doi); t = t[I, None]; p = P0[I] + W[I] * t; p[:, 2] -= 3.2 * t[:, 0] ** 2; return D.vet(p, W[I], r[I] * (1 - t[:, 0] / doi[I]), .05, np.ones(I.sum()))
        D.hat(k, 'bui_nuoc', khung, vb); g = np.random.default_rng(5); n = 5200 if k == 'a' else 1200; lo = np.array((-7, -28.5, -2.5)); S_ = np.array((14, 12, 8.0)); D.roi(k, 'mua', g.random((n, 3)) * S_, lo, S_, (-3.2, -2.0, -9.5), g.uniform(.8, 1.2, n), np.zeros(n), np.ones((n, 2)), np.zeros((n, 2)), g.uniform(.0012, .0024, n), np.ones(n), .040, (0, -30, 3.2), 1.6, vm)
        cam = D.vl('004', .6, .6, .7); e = bpy.data.objects.new(f'KX-021_phao_{k}', None); D.vao(e, k); L = Luoi().lathe([(0, -1.2), (.5, -1.1), (1.15, -.35), (1.2, .1), (1.05, .35), (.3, .45), (0, .45)], (0, 0, 0), 'Z', 40); [L.tube([(.75 * math.cos(a), .75 * math.sin(a), .35), (.22 * math.cos(a), .22 * math.sin(a), 2.3)], .035, 8) for a in [math.tau * i / 4 + .4 for i in range(4)]]; [L.ring((0, 0, z), .75 - (z - .35) * .272, .022, 'Z', 28, 6) for z in (.95, 1.6)]; L.cyl((0, 0, 2.34), .26, .06, 'Z', 24); q = D.them(f'than_phao_{k}', L, cam); q.parent = e; h = D.them(f'den_phao_{k}', Luoi().ell((0, 0, 2.52), (.13, .13, .17), u=16, v=10), D.tron('kinh_den', (1, .42, .10), .4, 0, 14)); h.parent = e; [D.chon(w, k) for w in (q, h)]; pl = bpy.data.lights.new(f'KX-021_anh_phao_{k}', 'POINT'); pl.color = (1, .46, .14); pl.shadow_soft_size = .14; po = bpy.data.objects.new(pl.name, pl); D.cl.objects.link(po); po.parent = e; po.location = (0, 0, 2.52); D.chon(po, k); D.dong(pl, 'energy', lambda f: 260 * (.35 + .65 * max(0, math.sin((f - 1) / 24 * math.tau * .45)) ** .6), buoc=2); xp, yp = 4.2, -12.0
        for i in range(3): D.dong(e, 'location', lambda f, i=i, cao=cao: float(hg.bien(SA, xp, yp, (f - 1) / 24, cao)[i]) + (xp, yp, 0)[i] * 0 + (.18 if i == 2 else 0), i, 2)
        for i, s_ in ((0, 1), (1, -1)): D.dong(e, 'rotation_euler', lambda f, i=i, s_=s_, cao=cao: s_ * .9 * math.atan2(float(hg.bien(SA, xp + (i == 1), yp + (i == 0), (f - 1) / 24, cao)[2]) - float(hg.bien(SA, xp - (i == 1), yp - (i == 0), (f - 1) / 24, cao)[2]), 2), i, 2)
    q = D.them('trang', Luoi().ell((-46, 135, 50), (5.5, 5.5, 5.5), u=32, v=20), D.tron('mat_trang', (.9, .94, 1), .5, 0, 9), goc=180); D.xa(q); D.den('anh_trang', 'SUN', (-3.2, 9.5, 3.6), 1.9, (.62, .76, 1), 1.0, (0, 0, 0)); D.den('phu', 'AREA', (6, -36, 9), 900, (.45, .60, .85), 9, (0, -12, 0)); D.choi = (2.2, 7, -.8)
    return dict(goc=((0, -30, 3.3), (.6, 0, 1.9), 26), phoi=.55, anh=(40, 70), spp=10, note='Mặt biển là nút Gerstner tính thẳng theo thời gian, không cần bộ nhớ đệm, chạy dài bao lâu cũng được; Cao chỉnh cỡ sóng')

def tia_gay(g, a, b, n, lech):
    """Đường gãy kiểu sét giữa hai điểm, chẻ đôi dần."""
    P = [np.array(a, float), np.array(b, float)]
    while len(P) < n:
        Q = [P[0]]
        for p, q in zip(P, P[1:]): d = np.linalg.norm(q - p); Q += [(p + q) / 2 + g.normal(0, lech * d, 3), q]
        P = Q
    return np.array(P[:n])
def ong(P, r, c=5):
    """Ống quanh đường gãy: trả đỉnh (n*c,3)."""
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; a = np.cross(d, (.3, .2, .93)); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9; b = np.cross(d, a); t = np.arange(c) * math.tau / c; r = np.broadcast_to(r, (len(P),)); return (P[:, None] + (a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]) * r[:, None, None]).reshape(-1, 3)
def ong_mat(n, c=5, b=0): return [(b + j * c + i, b + j * c + (i + 1) % c, b + (j + 1) * c + (i + 1) % c, b + (j + 1) * c + i) for j in range(n - 1) for i in range(c)]

def k022(D):  # tia điện: a tủ điện hở phóng hồ quang giữa hai cực, b cáp đứt chạm sàn thép ướt
    goc = san(D, '031', 12, .6, .5, y0=-6, y1=6); D.phong((.030, .038, .052), (.006, .009, .015), y=5.6, cao=7); D.xa(D.them('tuong', Luoi().box((0, 1.0, 1.6), (9, .2, 3.4), 0, 1), D.vl('029', .6, .5, .3))); vo = D.vl('002', .6, .6, .5); trong = D.vl('014', .5, .4, .3); dong_ = D.vl('005', .5, .5, 0) if False else D.tron('dong', (.60, .27, .11), .32, 1); su = D.tron('su_cach_dien', (.42, .15, .07), .35); den = D.vl('019', .6, .4, 0)
    L = Luoi(); x0, z0, W, H, dp = -.35, .55, .95, 1.35, .34; L.box((x0, .88, z0 + H / 2), (W, .02, H), 0, 1); [L.box((x0 + e * W / 2, .72, z0 + H / 2), (.025, dp, H), .004, 2) for e in (-1, 1)]; [L.box((x0, .72, z), (W + .025, dp, .025), .004, 2) for z in (z0, z0 + H)]; D.them('vo_tu', L, vo); L = Luoi().box((-W / 2, 0, 0), (W, .02, H), .006, 2); L.box((-W + .08, -.03, 0), (.03, .05, .16), .006, 2); [L.box((-W / 2, -.013, .35 - i * .045), (.40, .012, .014), .003, 1) for i in range(6)]; q = D.them('canh_tu', L, vo); q.location = (x0 - W / 2 + .01, .55, z0 + H / 2); q.rotation_euler.z = R(62) + math.pi; L = Luoi(); C_ = []
    for i, x in enumerate((-.62, -.35, -.08)): [L.lathe([(0, 0), (.035, 0), (.035, .02), (.025, .03), (.035, .045), (.035, .06), (.025, .07), (.035, .085), (.03, .10), (0, .10)], (x, .865, z), '-Y', 20) for z in (1.62, .98)]; C_.append(x)
    D.them('su', L, su); L = Luoi(); [L.box((x, .755, 1.62), (.05, .018, .34), .004, 2) for x in C_]; [L.box((x, .755, .98), (.05, .018, .30), .004, 2) for x in C_]; [L.hexb((x, .744, z), .012, .012, '-Y') for x in C_ for z in (1.74, 1.50, 1.09, .87)]; D.them('thanh_cai', L, dong_); L = Luoi(); rn = random.Random(4); [L.tube([(x, .75, .84), (x + rn.uniform(-.05, .05), .72, .74), (x + rn.uniform(-.1, .1), .70, .60), (x * 1.1, .74, .30), (x * 1.3, .85, .02)], .016, 10) for x in C_]; [L.tube([(x, .75, 1.78), (x, .74, 1.86), (x, .80, 1.95), (x, .84, 2.6)], .016, 10) for x in C_]; D.them('cap', L, den)
    L = Luoi().tube([(1.35, .55, 2.75), (1.30, .30, 1.7), (1.18, .05, .95), (.98, -.18, .42), (.80, -.30, .23)], .021, 12); D.them('cap_dut', L, den); L = Luoi(); [L.tube([(.80, -.30, .23), (.80 - .05 + rn.uniform(-.03, .03), -.33 + rn.uniform(-.03, .03), .17), (.72 + rn.uniform(-.05, .05), -.36 + rn.uniform(-.05, .05), .13)], .0035, 6, cap=True) for _ in range(7)]; D.them('loi_dong', L, dong_); D.them('vung_nuoc', Luoi().prism([(.55 + (.62 + .10 * math.sin(a * 3 + 1) + .06 * math.sin(a * 5)) * math.cos(a), -.55 + (.44 + .06 * math.sin(a * 4)) * math.sin(a)) for a in [math.tau * i / 60 for i in range(60)]], .004, (0, 0, .001), (0, 0, 0), .001), D.tron('nuoc_dong', (.012, .016, .020), .03, 0)); D.dat('DAOCU-012', (-1.55, .45, 0), 20); D.dat('DAOCU-088', (1.55, -.15, 0), 0)
    vl = Vl(D, 'ho_quang'); vl = vl.xong(vl.sang((.50, .70, 1, 1), vl.mt('MULTIPLY', vl.at('bot'), 60.0)))
    def cum(k):
        n = 33; g0 = np.random.default_rng(22 + ord(k)); cap = [((-.62, .74, 1.45), (-.62, .74, 1.13)), ((-.35, .74, 1.45), (-.35, .74, 1.13)), ((-.62, .74, 1.47), (-.35, .74, 1.12))] if k == 'a' else [((.72, -.36, .13), (.62, -.48, .006)), ((.70, -.36, .13), (.40, -.62, .006)), ((.72, -.37, .13), (.78, -.70, .006)), ((.72, -.36, .13), (.33, -.40, .006))]; T = []; b = 0
        for _ in cap:
            for q in (n, 17, 17): T += ong_mat(q, 5, b); b += q * 5
        def fn(f):
            m = int(f // 3); V = []; B = []
            for i, (p, q) in enumerate(cap):
                g = np.random.default_rng((22, m, i, ord(k))); P = tia_gay(g, p, q, n, .15 if k == 'a' else .13); s = .55 + .45 * math.sin(f / 24 * math.tau * (.8 + .3 * i) + i * 2.1); s = max(.0, s) ** .8; V.append(ong(P, .0036 * (.3 + s))); B.append(np.full(n * 5, s))
                for z in (8, 20): d = g.normal(0, 1, 3); d /= np.linalg.norm(d); u = P[z] + d * (.10 if k == 'a' else .07) + (q - np.array(p)) * .25; w = tia_gay(g, P[z], u, 17, .20); V.append(ong(w, .0017 * np.linspace(1, .2, 17) * (.3 + s))); B.append(np.full(17 * 5, s * .55))
            return np.concatenate(V), np.concatenate(B)
        o = D.luoi_dong(k, 'tia_dien', fn, T, vl, buoc=3); return o
    [cum(k) for k in 'ab']; tia = D.vl_sang('tia_lua', [(0, (.6, .10, .02)), (.5, (1, .46, .14)), (1, (.85, .92, 1))], 34)
    for k, n, c in (('a', 900, (-.48, .72, 1.28)), ('b', 1500, (.62, -.47, .03))):
        g = np.random.default_rng(3 + ord(k)); T = np.sort(g.uniform(-.8, 5, n)); T += .06 * np.sin(T * 5); a = g.uniform(0, math.tau, n); v = g.gamma(3, .55, n); W = np.stack([np.cos(a) * v * .7, -np.abs(np.sin(a) * v) * .8 if k == 'a' else np.sin(a) * v * .7, g.uniform(-.2, 1.0, n) * v + (.5 if k == 'b' else 0)], 1); P0 = np.array(c) + g.normal(0, .03, (n, 3)) * (3 if k == 'a' else 1); P0[:, 2] = np.maximum(P0[:, 2], .02); doi = g.uniform(.2, .75, n)
        def khung(f, T=T, W=W, P0=P0, doi=doi): t = (f - 1) / 24 - T; I = (t > 0) & (t < doi); t = t[I, None]; p = P0[I] + W[I] * t; p[:, 2] -= 4.905 * t[:, 0] ** 2; u = W[I].copy(); u[:, 2] -= 9.81 * t[:, 0]; H = p[:, 2] > .003; return D.vet(p[H], u[H], np.full(H.sum(), .0009), .026, (1 - t[:, 0] / doi[I])[H])
        D.hat(k, 'tia_lua', khung, tia); p = bpy.data.lights.new(f'KX-022_anh_{k}', 'POINT'); p.color = (.55, .72, 1); p.shadow_soft_size = .05; o = bpy.data.objects.new(p.name, p); D.cl.objects.link(o); o.location = (c[0], c[1] - .10, max(.10, c[2])); D.chon(o, k); D.dong(p, 'energy', lambda f: 26 * (.62 + .22 * math.sin(f / 24 * math.tau * .8) + .16 * math.sin(f / 24 * math.tau * 1.4 + 2)), buoc=2)
    D.den('chinh', 'AREA', (-2.4, -2.6, 2.8), 34, (1, .72, .44), 1.0, (0, .4, 1)); D.den('phu', 'AREA', (2.8, -2.4, 2.4), 18, (.45, .60, 1), 1.6, (0, .3, .8)); D.choi = (1.4, 6, -.68); return dict(goc=((-1.25, -1.85, 1.42), (-.38, .7, 1.22), 38), canh2=((-.55, -2.15, .92), (.66, -.30, .30), 36), phoi=.35, anh=(40, 60), spp=8, note='Độ sáng hồ quang lên xuống dưới 1,5 lần mỗi giây; hình tia đổi liên tục nhưng không chớp tắt')

def k023(D):  # bảng Lõi: chữ Việt vàng ấm nổi trên bàn điều khiển; a sẵn sàng → phân tích → đã khớp, b cảnh báo
    goc = san(D, '026', 12, .5, .4, y0=-6, y1=6); D.phong((.030, .036, .046), (.007, .009, .014), y=5.6, cao=6); thep = D.vl('002', .5, .5, .35); den = D.vl('014', .5, .4, .3); L = Luoi().box((0, .15, .40), (1.7, .70, .05), .012, 3); [L.box((e * .76, .15, .19), (.06, .60, .38), .008, 2) for e in (-1, 1)]; L.box((0, .42, .20), (1.5, .03, .30), .006, 1); D.them('ban_dieu_khien', L, thep); D.dat('DAOCU-050', (-.60, .16, .425), 16); D.dat('DAOCU-044', (.60, .14, .425), -14) if False else None; L = Luoi().vanh((0, .12, .435), lambda a: .16, lambda a: .20, .022, .004, 48, 'Z'); L.cyl((0, .12, .432), .155, .014, 'Z', 48, .003, 1); D.them('mam_chieu', L, den); D.them('vanh_sang', Luoi().vanh((0, .12, .446), lambda a: .165, lambda a: .172, .004, .001, 48, 'Z'), D.tron('vang_vanh', (1, .62, .22), .4, 0, 9))
    VANG = (1, .56, .16); DO = (1, .17, .045)
    def anh(ten, col, manh, soc=True):
        v = Vl(D, ten); z = v.g('ShaderNodeSeparateXYZ', v.g('ShaderNodeNewGeometry', ra='Position'), ra='Z'); t = v.mt('DIVIDE', v.tg_(), 24.0); q = v.mt('MULTIPLY_ADD', v.mt('SINE', v.mt('MULTIPLY', z, 1400.0)), .10, .90); q = v.mt('MULTIPLY', q, v.mt('MULTIPLY_ADD', v.map(v.mt('ABSOLUTE', v.mt('SUBTRACT', v.mt('FLOORED_MODULO', v.mt('SUBTRACT', z, v.mt('MULTIPLY', t, .22)), 1.1), .5)), .04, 0), .5, 1)); return v.xong(v.cong(v.trong((1, 1, 1, 1)), v.sang((*col, 1), v.mt('MULTIPLY', q, manh)))) if soc else v.xong(v.sang((*col, 1), manh))
    chu = anh('chu_vang', VANG, 2.6); net = anh('net_vang', VANG, 1.5); mo = anh('nen_vang', VANG, .055); do_ = anh('chu_do', DO, 3.2); nd = anh('net_do', DO, 1.9); nm = anh('nen_do', DO, .07); tr = anh('trang_am', (1, .82, .52), 3.4); Y = .12
    def them(k, ten, L, vl, tu=None, den_=None, quay=None, tam=None, mo_=6):
        if tam: L.v = [Vector(p) - Vector(tam) for p in L.v]
        o = D.them(f'{ten}_{k}', L, vl, goc=180); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, k); o.visible_shadow = False
        if tam: o.location = tam
        if quay: D.dong(o, 'rotation_euler', quay, 1, 2)
        if tu is not None:  # mở theo chiều cao, đóng gọn: chuyển trạng thái không chớp
            zc = sum(p.z for p in L.v) / len(L.v) + o.location.z; e = lambda f: min(1, max(0, (f - tu) / mo_)) * min(1, max(0, (den_ - f) / mo_)) if den_ else min(1, max(0, (f - tu) / mo_)); D.dong(o, 'scale', lambda f: max(.0001, e(f)), 2, 1); D.dong(o, 'location', lambda f: (o.location.z if tam else 0) + (0 if tam else zc * (1 - max(.0001, e(f)))), 2, 1) if not tam else None
        return o
    T = lambda s, sz, x, z, L=None: (L or Luoi()).text(s, sz, (x, Y - .004, z), (90, 0, 0), 0, .0008)
    for k in 'ab':
        c, n, m = (chu, net, mo) if k == 'a' else (do_, nd, nm); them(k, 'nen', Luoi().prism([(-.70, .56), (.66, .56), (.70, .60), (.70, 1.24), (.66, 1.28), (-.66, 1.28), (-.70, 1.24)], .0006, (0, Y, 0), (90, 0, 0), 0), m); L = Luoi(); [L.box((0, Y, z), (1.36, .001, .0035), 0, 1) for z in (1.262, .578)]; [L.box((e * .682, Y, z), (.0035, .001, .10), 0, 1) for e in (-1, 1) for z in (1.21, .63)]; L.box((0, Y, 1.16), (1.30, .001, .0018), 0, 1); [L.box((-.64 + i * .0325, Y, .600 + (.006 if i % 5 == 0 else .003)), (.0016, .001, .012 if i % 5 == 0 else .006), 0, 1) for i in range(41)]; them(k, 'khung', L, n)
        L = T('LÕI 09', .062, -.52, 1.205); T('TRÂU SẮT · 1998', .024, .50, 1.205, L); them(k, 'tieu_de', L, tr); O = (0, Y, .885)
        for j, (r0, r1, nn, w, v_) in enumerate(((.232, .243, 60, .55, .5), (.205, .212, 24, .8, -.8), (.176, .182, 8, .72, 1.3))):  # vành đồng hồ quay ngược chiều nhau
            L = Luoi()
            for i in range(nn):
                a0 = math.tau * i / nn; a1 = a0 + math.tau / nn * w; ss = 3 if nn > 30 else 8; p = [(r0 * math.cos(a0 + (a1 - a0) * s / ss), r0 * math.sin(a0 + (a1 - a0) * s / ss)) for s in range(ss + 1)] + [(r1 * math.cos(a1 - (a1 - a0) * s / ss), r1 * math.sin(a1 - (a1 - a0) * s / ss)) for s in range(ss + 1)]; L.raw([Vector((O[0] + x, Y, O[2] + z)) for x, z in p], [tuple(range(len(p)))])
            them(k, f'vanh_{j}', L, n if j else c, quay=lambda f, v_=v_: v_ * f / 24, tam=O)
        for i, (a, b) in enumerate((('Dầu', '62 %'), ('Điện', '24,6 V'), ('Nước', '81 °C' if k == 'a' else '108 °C'), ('Lốp', '6 / 6'))): z = 1.09 - i * .115; L = T(a, .034, -.575, z); T(b, .034, -.375, z, L); them(k, f'so_{i}', L, c if k == 'a' or i != 2 else tr, tu=6 + i * 4); them(k, f'gach_{i}', Luoi().box((-.47, Y, z - .040), (.34, .001, .002), 0, 1), n, tu=6 + i * 4)
        for i in range(9): o = them(k, f'cot_{i}', Luoi().box((0, 0, .09), (.022, .001, .18), 0, 1), n if i % 3 else c, tam=(.345 + i * .036, Y, .70)); D.dong(o, 'scale', lambda f, i=i, b=k == 'b': (.55 + .40 * math.sin(f / 24 * (1.6 + .23 * i) + i * 1.3)) * (.9 if not b else .5 + .8 * min(1, f / 80)), 2, 2)
        L = T('TẢI MÁY', .026, .485, .665); them(k, 'nhan_cot', L, n); ST = ((1, 44, 'SẴN SÀNG', c), (46, 86, 'ĐANG PHÂN TÍCH', c), (88, None, 'ĐÃ KHỚP', tr)) if k == 'a' else ((1, 40, 'KIỂM TRA MÁY', chu), (42, 82, 'NƯỚC QUÁ NÓNG', c), (84, None, 'TẮT MÁY TRONG 05 GIÂY', tr)); [them(k, f'trang_thai_{i}', T(s, .040 if len(s) < 18 else .032, 0, .622), v_, tu=a - (5 if i == 0 else 0), den_=b) for i, (a, b, s, v_) in enumerate(ST)]
        L = Luoi(); th = lambda f, u: .025 * math.sin(u * 19 - f / 24 * 5) * math.exp(-((u - .5) / .3) ** 2) + .012 * math.sin(u * 47 + f / 24 * 7); nn = 90; F = [(i, i + 1, nn + i + 1, nn + i) for i in range(nn - 1)]
        def song(f): u = np.linspace(0, 1, nn); z = .025 * np.sin(u * 19 - f / 24 * 5) * np.exp(-((u - .5) / .3) ** 2) + .012 * np.sin(u * 47 + f / 24 * 7); x = .345 + u * .29; return np.concatenate([np.stack([x, 0 * u + Y, z + 1.045], 1), np.stack([x, 0 * u + Y, z + 1.050], 1)]), np.ones(2 * nn)
        D.luoi_dong(k, 'song', song, F, c, buoc=2); them(k, 'khung_song', Luoi().box((.49, Y, .985), (.31, .001, .002), 0, 1).box((.49, Y, 1.11), (.31, .001, .002), 0, 1), n); xe = D.dat('MAY-001', (0, Y, .795), 0, .030)  # xe thu nhỏ giữa vành
        for q in ([xe] if not isinstance(xe, (list, tuple)) else xe): D.chon(q, k); D.dong(q, 'rotation_euler', lambda f: f / 24 * .7, 2, 2)
    v = Vl(D, 'xe_ao_anh'); w = v.g('ShaderNodeLayerWeight', .35, ra='Facing'); xm = v.xong(v.cong(v.trong((.62, .62, .62, 1)), v.sang((*VANG, 1), v.mt('MULTIPLY_ADD', v.mt('POWER', w, 1.6), 1.5, .035)))); D.ao_anh = xm; n = 0
    for o in list(bpy.data.objects):  # phủ vật liệu ảo ảnh lên bản xe thu nhỏ, không đụng bản gốc
        if o.type == 'EMPTY' and o.instance_collection and 'MAY-001' in o.instance_collection.name:
            c = o.instance_collection
            for q in c.all_objects:
                if q.type != 'MESH': continue
                for sl in q.material_slots: sl.link = 'OBJECT'; sl.material = xm; n += 1
    print('V2_KX023 mảnh xe ảo ảnh', n); p = bpy.data.lights.new('KX-023_anh_bang', 'AREA'); p.shape = 'RECTANGLE'; p.size = 1.3; p.size_y = .6; p.color = VANG; p.energy = 9; o = bpy.data.objects.new(p.name, p); D.cl.objects.link(o); o.location = (0, Y - .02, .90); o.rotation_euler = (R(90), 0, math.pi) if False else (R(78), 0, 0); D.gia(p, 'color', VANG[1], DO[1], 1); D.den('chinh', 'AREA', (-2.0, -2.0, 2.4), 16, (.50, .66, 1), 1.2, (0, .1, .6)); D.den('ven', 'AREA', (1.8, 1.8, 1.8), 26, (1, .62, .32), 1.0, (0, 0, .6)); D.choi = (1.1, 6, -.72)
    return dict(goc=((-.42, -1.95, 1.02), (0, .12, .86), 42), phoi=.25, anh=(66, 100), spp=8, note='Mỗi trạng thái là vật thể riêng, mở và đóng theo chiều cao trong 6 khung nên không chớp. Chữ là lưới thật, sửa chữ trong kx_020.py')
