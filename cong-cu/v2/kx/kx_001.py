"""KX-001, 002, 003, 005: tia lửa hàn, khói xả, khói mỏng và bụi trong luồng sáng."""
import math, random, bpy
import numpy as np
from nen import Luoi, R, Vector, Matrix
from lo_001 import arc, smooth

def san(D, code='026', kho=16, ban=.5, xuoc=.4, gi=0, tl=1.0, y0=-18, y1=18):
    L = Luoi().grid(24, 24, lambda u, v: Vector(((u - .5) * kho, y0 + (y1 - y0) * v, 0))); return D.xa(D.them('mat_san', L, D.vl(code, ban, xuoc, gi, tl), goc=180))

def vl_nha(D, c, sang=.0, ten='nha_mo', tat=(.55, .60, .68), o=(1.25, 1.55)):
    """Nhà phía xa: tường mờ sương, lưới cửa sổ theo hướng từng mặt tường, vài ô vỡ hoặc còn đèn."""
    m = D.tron(ten, c, .95, 0, 0); nt = m.node_tree; N, K = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); g = N.new('ShaderNodeNewGeometry')
    def mt(op, x, y=None, z=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, w in enumerate((x, y, z)):
            if w is not None: K.new(w, n.inputs[i]) if not isinstance(w, (int, float)) else setattr(n.inputs[i], 'default_value', w)
        return n.outputs[0]
    P, Q = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeSeparateXYZ'); tc = N.new('ShaderNodeTexCoord'); K.new(tc.outputs['Object'], P.inputs[0]); K.new(g.outputs['True Normal'], Q.inputs[0]); u = mt('DIVIDE', mt('SUBTRACT', mt('MULTIPLY', P.outputs[1], Q.outputs[0]), mt('MULTIPLY', P.outputs[0], Q.outputs[1])), o[0]); v = mt('DIVIDE', P.outputs[2], o[1]); trong = lambda x, a, b_: mt('MULTIPLY', mt('GREATER_THAN', x, a), mt('LESS_THAN', x, b_)); fu, fv = mt('FRACT', u), mt('FRACT', v); cs = mt('MULTIPLY', mt('MULTIPLY', trong(fu, .24, .76), trong(fv, .28, .80)), mt('LESS_THAN', mt('ABSOLUTE', Q.outputs[2]), .5)); W = N.new('ShaderNodeTexWhiteNoise'); W.noise_dimensions = '3D'; cb = N.new('ShaderNodeCombineXYZ'); K.new(mt('FLOOR', u), cb.inputs[0]); K.new(mt('FLOOR', v), cb.inputs[1]); K.new(Q.outputs[0], cb.inputs[2]); K.new(cb.outputs[0], W.inputs[0])
    no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 5; K.new(tc.outputs['Object'], no.inputs['Vector']); x0 = N.new('ShaderNodeMix'); x0.data_type = 'RGBA'; K.new(no.outputs[0], x0.inputs[0]); x0.inputs[6].default_value = (*[q * .80 for q in c], 1); x0.inputs[7].default_value = (*[min(1, q * 1.22) for q in c], 1); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; K.new(mt('MULTIPLY', cs, mt('ADD', .55, mt('MULTIPLY', W.outputs[0], .45))), x.inputs[0]); K.new(x0.outputs[2], x.inputs[6]); x.inputs[7].default_value = (*[q * t for q, t in zip(c, tat)], 1); K.new(x.outputs[2], b.inputs['Base Color'])
    if sang: b.inputs['Emission Color'].default_value = (1, .66, .30, 1); K.new(mt('MULTIPLY', mt('MULTIPLY', cs, mt('GREATER_THAN', W.outputs[0], .90)), sang), b.inputs['Emission Strength'])
    else: K.new(x.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .28
    return m

def k001(D):  # tia lửa hàn: hạt nóng nảy sàn, tắt dần từ trắng vàng sang đỏ; ánh hàn chập chờn dưới 3 lần mỗi giây
    thep = D.vl('001', .55, .55, .30); den_ = D.vl('014', .6, .5, .3); san(D, '026', 16, .6, .5, y0=-8, y1=8); D.phong((.030, .036, .050), (.006, .008, .012), y=7.5)
    L = Luoi().box((0, .10, .305), (1.10, .030, .60), .004, 2); L.box((0, -.17, .021), (1.10, .56, .022), .004, 2); [L.box((e * .42, .28, .16), (.020, .34, .30), .003, 1) for e in (-1, 1)]; D.them('tam_han', L, thep); L = Luoi(); rnd = random.Random(1)
    for i in range(44): x = -.50 + i * .0125; L.ell((x, .078, .040), (.016, .026, .022), (0, 0, rnd.uniform(-8, 8)), u=9, v=6)
    D.them('moi_han', L, den_); D.dat('DAOCU-017', (-1.05, .62, 0), 30); D.dat('DAOCU-012', (.92, .70, 0), -25)
    F_ = 120; g = 9.81; Q = []
    def quy(k):  # quỹ đạo cả đám hạt cùng lúc, nảy sàn và nảy tấm thép
        a_ = k == 'a'; rnd = np.random.default_rng(11 if a_ else 12); n = 5600 if a_ else 2000; t0 = np.sort(rnd.uniform(-.6, 5.0, n)); v = rnd.gamma(3.2, .62 if a_ else .42, n); a = rnd.uniform(0, math.tau, n); e = np.arccos(rnd.uniform(-.15, .98, n)); u = np.stack([np.sin(e) * np.cos(a), -np.abs(np.sin(e) * np.sin(a)) * .95 - .12, np.cos(e)], 1) * v[:, None]; p = np.stack([.045 + .05 * np.sin(t0 * .7), np.full(n, .062), np.full(n, .050)], 1); doi = rnd.uniform(.35, 1.25, n); s0 = rnd.uniform(.55, 1, n); w = rnd.uniform(.0004, .0010, n); dt = 1 / 96; T = []
        for _ in range(int(1.26 / dt)):
            T.append((p.copy(), u.copy())); u[:, 2] -= g * dt; u *= 1 - .55 * dt; p = p + u * dt; z0 = np.where((np.abs(p[:, 0]) < .55) & (p[:, 1] > -.45) & (p[:, 1] < .1), .034, .004); b = (p[:, 2] < z0) & (u[:, 2] < 0); p[b, 2] = z0[b]; m = int(b.sum()); u[b, 2] *= -rnd.uniform(.25, .55, m); u[b, :2] = u[b, :2] * rnd.uniform(.5, .9, (m, 1)) + rnd.normal(0, .10, (m, 2)); c = (p[:, 1] > .080) & (np.abs(p[:, 0]) < .55) & (p[:, 2] < .6) & (u[:, 1] > 0); u[c, 1] *= -.4
        return t0, doi, s0, w, np.stack([q[0] for q in T]), np.stack([q[1] for q in T])
    vl = D.vl_sang('hat_nong', [(0, (.25, .012, .001)), (.35, (1, .13, .012)), (.7, (1, .46, .10)), (1, (1, .86, .55))], 46)
    for k in 'ab':
        H = quy(k)
        def khung(f, H=H):
            t0, doi, s0, w, P, V = H; q = (f - 1) / 24 - t0; I = np.nonzero((q >= 0) & (q < doi))[0]; J = np.minimum(len(P) - 1, (q[I] * 96).astype(int)); return D.vet(P[J, I], V[J, I], w[I], .045, s0[I] * (1 - q[I] / doi[I]) ** .75)
        D.hat(k, 'hat_tia_lua', khung, vl)
    q = bpy.data.lights.new('KX-001_anh_han', 'POINT'); q.color = (.72, .84, 1); q.shadow_soft_size = .012; o = bpy.data.objects.new(q.name, q); D.cl.objects.link(o); o.location = (.045, .040, .075); no = np.random.default_rng(5).random(400); nh = lambda f: .72 + .28 * math.sin(f / 24 * math.tau * 1.3) * math.sin(f / 24 * math.tau * .37 + 1) + .05 * (no[f] - .5); D.dong(q, 'energy', lambda f: 30 * max(.35, nh(f))); D.dong(o, 'location', lambda f: .045 + .05 * math.sin((f - 1) / 24 * .7), 0, 3)
    hq = D.tron('ho_quang_vl', (.8, .9, 1), .5, 0, 90); hq.cycles.emission_sampling = 'NONE'; L = Luoi().ell((0, 0, 0), (.016, .016, .016), u=12, v=8); h = D.them('ho_quang', L, hq); h.location = (.045, .060, .052); D.dong(h, 'location', lambda f: .045 + .05 * math.sin((f - 1) / 24 * .7), 0, 3); D.cs.objects.unlink(h); D.cf['a'].objects.link(h); D.gia(D.sc.view_settings, 'exposure', .3, .3) if False else None
    p = bpy.data.lights.new('KX-001_anh_tia_lua', 'POINT'); p.color = (1, .50, .16); p.shadow_soft_size = .25; o = bpy.data.objects.new(p.name, p); D.cl.objects.link(o); o.location = (.05, -.35, .22); D.gia(p, 'energy', 9, 4)
    D.den('den_mat', 'AREA', (-2.4, -2.2, 2.8), 26, (.45, .62, 1), 1.6, (0, 0, .2)); D.den('den_ven', 'AREA', (1.8, 2.6, 2.0), 45, (1, .62, .32), 1.0, (0, 0, .3)); D.choi = (1.2, 6, -.72)
    return dict(goc=((1.15, -1.75, .62), (.04, -.02, .22), 42), phoi=.35, spp=5, spn=4, anh=(52, 70), note='Biến thể a bắn mạnh, b hàn nhẹ. Ánh hàn dao động chậm dưới 3 lần mỗi giây')

def k002(D):  # khói xả diesel: ống xả đứng của Trâu Sắt, khói đen loãng dần; a nổ tại chỗ, b tăng tốc
    san(D, '027', 40, .5, .4); D.phong((.34, .33, .32), (.10, .125, .16), y=17, cao=12); D.dat('DAOCU-041', (0, 0, 0), 180); vl = D.vl_khoi('khoi_den', (.115, .105, .095), 19, hap=(.06, .057, .052), di=.25, hat=9.5, mon=.34, troi=(0, .8, .9)); [D.khoi(k, vl, tu=(0, .055, 1.27), toi=(0, .13, 1.635), tl=1.45) for k in 'ab']
    cam = D.vl('004', .55, .55, .35); thep = D.vl('001', .5, .5, .3); kinh = D.kinh('kinh_sau', .3); den_ = D.tron('trong_toi', (.012, .012, .013), .8); V_ = [(-1.05, 0), (.62, 0), (.62, 1.44), (.50, 1.56), (-.93, 1.56), (-1.05, 1.44)]; L = Luoi().prism(V_, .10, (0, -.255, 0), (90, 0, 0), .012, seg=3); [L.box((x, -.200, .78), (.030, .022, 1.44), .005, 2) for x in (-.98, -.30, .30, .55)]; [L.box((-.21, -.200, z), (1.60, .022, .032), .005, 2) for z in (.10, .86, 1.46)]; D.them('vach_cabin', L, cam)  # vách sau cabin cam bạc của Trâu Sắt
    L = Luoi().box((-.64, -.190, 1.16), (.58, .012, .46), .03, 3); D.them('kinh_sau', L, den_); L = Luoi().vanh((-.64, -.186, 1.16), lambda a: .20, lambda a: .235, .02, .004, 40, 'Y') if False else Luoi().box((-.64, -.183, .915), (.62, .02, .022), .004, 1).box((-.64, -.183, 1.405), (.62, .02, .022), .004, 1).box((-.94, -.183, 1.16), (.022, .02, .50), .004, 1).box((-.34, -.183, 1.16), (.022, .02, .50), .004, 1); [L.hexb((x, -.200, z), .011, .010, 'Y') for x in (-.98, -.30, .55) for z in (.18, .45, .72, .98, 1.34)]; D.them('vien_kinh', L, thep)
    D.den('nang', 'SUN', (0, 0, 5), 3.4, (1, .84, .64), 3, (-2.6, -1.6, 1.2)); D.den('phu', 'AREA', (3, -4, 3), 90, (.55, .72, 1), 3, (0, .5, 1.2)); D.den('ven', 'AREA', (-2, 3.5, 3.2), 120, (1, .70, .42), 2, (0, .8, 1.8))
    return dict(goc=((2.7, 3.1, 1.75), (-.08, .55, 1.80), 32), phoi=.15, anh=(66, 80), note='Mật độ và hướng khói theo tốc độ xe: a xe nổ tại chỗ, b xe tăng tốc có gió lùa')

def goc_xuong(D, w=1100, bui=.0):
    """Góc xưởng tối: tường gạch, cửa sổ chia ô, bàn thợ, nắng chiếu xiên qua ô cửa; trả về đèn nắng và hướng nắng."""
    tuong = D.vl('030', .5, .4); go = D.vl('034', .5, .5, 0, 1.2); thep = D.vl('002', .5, .5, .4); toi = D.vl('028', .5, .4); San = D.vl('031', .6, .5, .4); y = 1.9
    D.xa(D.them('san_xuong', Luoi().grid(2, 2, lambda u, v: Vector((-8 + 18 * u, -7 + 8.9 * v, 0))), San)); L = Luoi()
    for c, d in (((-4.45, y + .1, 2.1), (7.1, .2, 4.2)), ((5.45, y + .1, 2.1), (9.1, .2, 4.2)), ((0, y + .1, .62), (1.8, .2, 1.24)), ((0, y + .1, 3.37), (1.8, .2, 1.66))): L.box(c, d, 0, 1)
    L.box((-3.4, -1.0, 1.6), (.2, 6, 3.2), 0, 1); D.them('tuong_gach', L, tuong); L = Luoi().box((0, y - .02, 1.23), (1.96, .34, .05), .008, 2); [L.box((x, y + .06, 1.89), (.045, .06, 1.30), .006, 1) for x in (-.90, -.45, 0, .45, .90)]; [L.box((0, y + .06, z), (1.84, .055, .045), .006, 1) for z in (1.27, 1.68, 2.10, 2.52)]; D.them('khung_cua_so', L, go)
    L = Luoi().box((1.65, 1.35, .86), (1.9, .78, .06), .008, 2); [L.box((x, yy, .415), (.07, .07, .83), .006, 1) for x in (.78, 2.52) for yy in (1.05, 1.65)]; L.box((1.65, 1.35, .22), (1.74, .60, .03), .004, 1); D.them('ban_tho', L, go); D.dat('DAOCU-011', (1.10, 1.22, .89), 20); D.dat('DAOCU-012', (-1.75, 1.25, 0), 18); D.dat('DAOCU-017', (.35, 1.45, 0), -20)
    D.phong((1.0, .86, .62), (.62, .70, .80), y=9, cao=8, manh=1.6); q = D.den('nang_cua', 'SPOT', (1.5, 6.4, 5.4), w * 4.2, (1, .80, .52), .05, (-.55, -.55, .30)); q.data.spot_size = R(24); q.data.spot_blend = .05; q.data.use_shadow_jitter = False if hasattr(q.data, 'use_shadow_jitter') else False
    D.den('phu', 'AREA', (-2.6, -3.0, 2.8), 34, (.50, .66, 1), 2.4, (0, 1, .8)); D.den('troi_cua', 'AREA', (0, y - .15, 1.9), 26, (.70, .82, 1), (1.7, 1.2), (0, -2, .8)); return Vector((1.5, 6.4, 5.4)), (Vector((-.55, -.55, .30)) - Vector((1.5, 6.4, 5.4))).normalized()

def vl_suong(D, ten, day, col=(.95, .92, .86), hat=1.1, troi=(.05, -.03, .035), tro=0.0):
    """Sương thể tích trong hộp, trôi chậm, dày mỏng không đều."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); v = N.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = .45; c = N.new('ShaderNodeTexCoord'); p = N.new('ShaderNodeMapping'); K.new(c.outputs['Object'], p.inputs[0]); p.inputs['Scale'].default_value = (1, 1, 1.7)
    for i in range(3): p.inputs['Location'].driver_add('default_value', i).driver.expression = f'{-troi[i] / 24 * hat:.6g} * frame'
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = hat; n.inputs['Detail'].default_value = 3; n.inputs['Distortion'].default_value = .7; K.new(p.outputs[0], n.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .34; r.inputs['From Max'].default_value = .68; r.inputs['To Min'].default_value = .25; r.inputs['To Max'].default_value = 1.9; K.new(n.outputs[0], r.inputs['Value']); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.name = 'do_dac'; a.inputs[1].default_value = day; K.new(r.outputs[0], a.inputs[0]); K.new(a.outputs[0], v.inputs['Density'])
    if tro: e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = tro; K.new(a.outputs[0], q.inputs[0]); K.new(q.outputs[0], e.inputs[1]); w = N.new('ShaderNodeAddShader'); K.new(v.outputs[0], w.inputs[0]); K.new(e.outputs[0], w.inputs[1]); v = w
    K.new(v.outputs[0], o.inputs['Volume']); return m

def k003(D):  # khói mỏng trong xưởng: sương thể tích trôi chậm, luồng nắng hiện rõ qua ô cửa sổ; a mỏng, b dày sau khi hàn cắt
    goc_xuong(D)
    for k, day in (('a', .085), ('b', .22)): L = Luoi().box((-.2, -1.1, 1.45), (6.0, 5.8, 2.85), 0, 1); q = D.them(f'vung_suong_{k}', L, vl_suong(D, f'suong_{k}', day)); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, k)
    return dict(goc=((-2.3, -3.3, 1.35), (.35, 1.2, 1.25), 27), phoi=.35, spp=12, spn=4, anh=(40, 90), buoc_tich=4, vsteps=64, note='Độ dày chỉnh ở nút do_dac trong vật liệu sương; a mỏng, b dày. Sương tính bằng nhiễu trôi trong vật liệu nên không cần tệp bộ nhớ đệm')

def k005(D):  # bụi lơ lửng trong luồng sáng: hạt nhỏ trôi rất chậm, chỉ sáng khi đi qua vệt nắng
    P0, h = goc_xuong(D, 900); L = Luoi().box((-.2, -1.1, 1.45), (6.0, 5.8, 2.85), 0, 1); q = D.them('vung_suong', L, vl_suong(D, 'suong_nen', .070)); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, 'ab')
    vl = D.vl_sang('hat_bui', [(0, (1, .62, .30)), (1, (1, .84, .58))], 6)
    for k, n, ds in (('a', 5200, 1.0), ('b', 2100, 2.1)):  # a bụi mịn dày, b hạt to thưa, trôi nhanh hơn
        g = np.random.default_rng(50 + ord(k)); X = np.stack([g.uniform(-1.9, 1.7, n), g.uniform(-2.2, 1.7, n), g.uniform(.1, 2.7, n)], 1); ph = g.uniform(0, math.tau, (n, 3, 3)); w = g.gamma(4, .00042, n) * (1.35 if k == 'b' else 1) + .0006; tan = g.uniform(.25, 1, n); wf = g.uniform(.3, 1.1, (n, 3)); troi = np.array([.030, -.018, -.010]) * ds
        def khung(f, X=X, ph=ph, w=w, tan=tan, wf=wf, ds=ds):
            t = (f - 1) / 24; A = np.array([.06, .035, .016]) * ds; p = X + troi * t; v = np.repeat(troi[None], len(X), 0).copy()
            for j, a in enumerate(A): p = p + a * np.sin(wf * (j + 1) * t + ph[:, :, j]); v = v + a * wf * (j + 1) * np.cos(wf * (j + 1) * t + ph[:, :, j])
            P = np.array(P0); d = p - P; s_ = (1.9 - P[1]) / d[:, 1]; c = P + d * s_[:, None]; x, z = c[:, 0], c[:, 2]; m = lambda q, G: np.min([np.abs(q - g_) for g_ in G], axis=0); trong_ = np.clip((np.minimum.reduce([.90 - np.abs(x), z - 1.27, 2.52 - z, m(x, (-.45, 0, .45)) - .022, m(z, (1.68, 2.10)) - .022])) / .03, 0, 1); lap = .65 + .35 * np.sin(wf[:, 0] * 5 * t + ph[:, 0, 0]); s = trong_ * tan * lap + .012; I = s > .02
            return D.vet(p[I], v[I], w[I], .01, s[I])
        D.hat(k, 'hat_bui', khung, vl)
    return dict(goc=((-1.55, -2.5, 1.25), (.30, 1.1, 1.30), 36), phoi=.35, spp=8, spn=4, anh=(40, 90), buoc_tich=4, vsteps=64, co=(640, 360), note='Hạt sáng theo luồng nắng của cảnh mẫu (tính theo ô cửa); a bụi mịn, b hạt to thưa')
