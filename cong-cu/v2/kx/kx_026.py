"""KX-026: mặt đường nứt theo đường vẽ, mảng nhựa gãy rơi, bụi phụt, hố sụt lan dần."""
import math, random, bpy
import numpy as np
from mathutils import noise
from nen import Luoi, R, Vector, Matrix
from kx_001 import san, vl_nha

def nut_x(y): return .35 * math.sin(y * .9) + .16 * math.sin(y * 2.7 + 1) + .05 * math.sin(y * 7.3)  # đường vẽ của vết nứt
def o_voronoi(P, w, y0, y1):
    """Ô Voronoi 2D cắt trong khung chữ nhật, bằng cách xén đa giác theo đường trung trực."""
    O = []
    for i, p in enumerate(P):
        G = [(-w, y0), (w, y0), (w, y1), (-w, y1)]; J = np.argsort(((P - p) ** 2).sum(1))[1:26]
        for j in J:
            q = P[j]; n = q - p; c = float(((q + p) / 2) @ n); H = []
            for a, b in zip(G, G[1:] + G[:1]):
                da, db = a[0] * n[0] + a[1] * n[1] - c, b[0] * n[0] + b[1] * n[1] - c
                if da <= 0: H.append(a)
                if da * db < 0: t = da / (da - db); H.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            G = H
            if len(G) < 3: break
        O.append(G)
    return O

def nhua_vach(D):
    """Nhựa đường cũ có vạch sơn đứt giữa đường và vạch mép, vân liền giữa các mảng vỡ."""
    m = D.vl('026', .35, .4, 0, 1.0, 3).copy(); m.name = f'{D.ma}_mat_duong'; nt = m.node_tree; N, K = nt.nodes, nt.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); cu = out.inputs['Surface'].links[0].from_socket; b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (.52, .47, .34, 1); b.inputs['Roughness'].default_value = .8; tc = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'], s.inputs[0])
    def mt(op, x, y=None, z=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, w in enumerate((x, y, z)):
            if w is not None: K.new(w, n.inputs[i]) if not isinstance(w, (int, float)) else setattr(n.inputs[i], 'default_value', w)
        return n.outputs[0]
    X, Y, Z = s.outputs; giua = mt('MULTIPLY', mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', X, -.85)), .075), mt('LESS_THAN', mt('FRACT', mt('DIVIDE', Y, 2.6)), .55)); mep = mt('LESS_THAN', mt('ABSOLUTE', mt('SUBTRACT', mt('ABSOLUTE', X), 3.55)), .07); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 9; no.inputs['Detail'].default_value = 8; K.new(tc.outputs['Object'], no.inputs['Vector']); mon = mt('GREATER_THAN', no.outputs[0], .46); f = mt('MULTIPLY', mt('MULTIPLY', mt('MAXIMUM', giua, mep), mon), mt('GREATER_THAN', Z, -.02)); x = N.new('ShaderNodeMixShader'); K.new(f, x.inputs[0]); K.new(cu, x.inputs[1]); K.new(b.outputs[0], x.inputs[2]); K.new(x.outputs[0], out.inputs['Surface']); return m

def dat_da(D, ten, c0, c1, sc):
    """Đất hoặc đá dăm ở mặt gãy: hạt to nhỏ theo ô, gồ ghề, lớp ngang."""
    m = D.tron(ten, c0, .95); nt = m.node_tree; N, K = nt.nodes, nt.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc * 1.6; v.inputs['Randomness'].default_value = 1; n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .68; [K.new(tc.outputs['Object'], q.inputs['Vector']) for q in (v, n)]; x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MIX'; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; h = N.new('ShaderNodeSeparateColor'); K.new(v.outputs['Color'], h.inputs[0]); K.new(h.outputs[0], a.inputs[0]); a.inputs[1].default_value = .55 if sc > 20 else .18; K.new(n.outputs[0], a.inputs[2]); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .42; r.inputs['From Max'].default_value = .92 if sc > 20 else .74; K.new(a.outputs[0], r.inputs[0]); K.new(r.outputs[0], x.inputs[0]); x.inputs[6].default_value = (*c0, 1); x.inputs[7].default_value = (*c1, 1); K.new(x.outputs[2], b.inputs['Base Color']); s = N.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; K.new(v.outputs['Distance'], s.inputs[0]); s.inputs[1].default_value = -1.0 if sc > 20 else -.4; K.new(n.outputs[0], s.inputs[2]); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .9; u.inputs['Distance'].default_value = .5 / sc; K.new(s.outputs[0], u.inputs['Height']); K.new(u.outputs[0], b.inputs['Normal']); return m

def k026(D):
    D.san_khoet = True; nhua = nhua_vach(D); dat, dam = dat_da(D, 'dat_nau', (.115, .070, .040), (.30, .215, .140), 5.5), dat_da(D, 'da_dam', (.085, .078, .070), (.34, .315, .28), 34); gay = D.tron('nhua_gay', (.022, .021, .021), .82); g = np.random.default_rng(26); w, y0, y1 = 6.5, -5, 11; P = []
    while len(P) < 330:  # mảnh nhỏ dày quanh vết nứt, mảng lớn ở xa
        x, y = g.uniform(-w, w), g.uniform(y0, y1); d = abs(x - nut_x(y)); r = .28 + .34 * min(3, d)
        if all((x - a) ** 2 + (y - b) ** 2 > r * r for a, b in P): P.append((x, y))
        elif g.random() < .002: break
    P = np.array(P); O = o_voronoi(P, w, y0, y1); C = [np.mean(o, 0) for o in O]; day = .36
    so_ = lambda p, q: Vector((noise.noise(Vector((p[0] * q, p[1] * q, 3.1))), noise.noise(Vector((p[0] * q, p[1] * q, 8.7))), 0)); lech_ = lambda p: Vector((*p, 0)) + so_(p, 3.4) * .085 + so_(p, 12) * .034 + so_(p, 31) * .010   # mép lởm chởm, hai mảng kề nhau vẫn khớp
    TANG = ((0, 1.0, 0, 0), (-.030, .996, .004, 1), (-.082, .985, .010, 1), (-.096, .955, .016, 2), (-.150, .962, .022, 2), (-.200, .940, .020, 2), (-.215, .915, .022, 3), (-.290, .925, .026, 3), (-.360, .82, .034, 3))   # nhựa · đá dăm · đất
    def lan(L, o, tinh=False, phan=0):
        Q = []
        for a, b in zip(o, o[1:] + o[:1]): d = math.dist(a, b); n = max(1, round(d / .085)); Q += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
        P_ = [lech_(p) for p in Q]; n = len(P_); c = sum(P_, Vector()) / n; rnd = random.Random(int(c.x * 977 + c.y * 3571)); V = []
        for z, tl, nh, _ in TANG: V += [c + (p - c) * tl + Vector((rnd.uniform(-nh, nh), rnd.uniform(-nh, nh), z + rnd.uniform(-nh, nh) * .7)) for p in P_]
        if phan != 2: L.raw(V[:n], [tuple(range(n))], 0)
        if phan == 1: return
        if tinh and not tinh(c): return
        for j in range(1, len(TANG)): L.raw(V[(j - 1) * n:(j + 1) * n], [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], TANG[j][3])
        L.raw(V[-n:], [tuple(range(n))[::-1]], 3)
    def t_roi(c, k):  # vết nứt chạy từ gần ra xa rồi hố loang ngang
        d = abs(c[0] - nut_x(c[1])); r = (1.75 if k == 'a' else .52) * math.exp(-((c[1] - 2.4) / (4.2 if k == 'a' else 7)) ** 2) + (.10 if k == 'a' else .16); t = .35 + (c[1] - y0 - 1.0) / 6.2; return (t + (d / r) ** 1.3 * (2.1 if k == 'a' else 1.0), d < r)
    TT = {k: [t_roi(c, k) for c in C] for k in 'ab'}; L = Luoi(); [lan(L, o, phan=1) for o, a, b in zip(O, TT['a'], TT['b']) if not a[1] and not b[1]]; q = D.them('duong_tinh', L, nhua, goc=30); L = Luoi(); [lan(L, o, lambda c: abs(c.x - nut_x(c.y)) < 3.2, 2) for o, a, b in zip(O, TT['a'], TT['b']) if not a[1] and not b[1]]; q = D.them('vach_duong_tinh', L, nhua, gay, dam, dat, goc=30); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, 'ab')   # vách gãy nằm ở lớp hiệu ứng để ghép sang cảnh khác vẫn có hố
    for k in 'ab':
        for i, (o, (t0, roi)) in enumerate(zip(O, TT[k])):
            if not roi and not TT['b' if k == 'a' else 'a'][i][1]: continue
            L = Luoi(); lan(L, o); q = D.them(f'mang_{k}_{i:03d}', L, nhua, gay, dam, dat, goc=30); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, k); c = Vector((*C[i], -day / 2)); s_ = 1 if C[i][0] < nut_x(C[i][1]) else -1
            if not roi: continue
            tr = g.uniform(.10, .45); ax = Vector((g.normal(0, .35), s_, g.normal(0, .15))).normalized(); om = g.uniform(.5, 1.7); lech = g.uniform(.03, .14); D_ = 3.0 + g.uniform(-.4, .5); q.rotation_mode = 'QUATERNION'; ck = None
            for f in range(1, 121, 2):
                t = (f - 1) / 24 - t0
                if t < -tr: ang, dz, dx = 0, 0, 0
                elif t < 0: u = 1 + t / tr; ang, dz, dx = lech * u * u, -.05 * u * u, 0
                else: z = .5 * 7.2 * t * t; T_ = math.sqrt(2 * D_ / 7.2); tt = min(t, T_); ang, dz, dx = lech + om * tt * (1 if t < T_ else 1), -.05 - min(z, D_), s_ * .25 * tt
                M = Matrix.Translation(c + Vector((dx, 0, dz))) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-c); l, r_, _ = M.decompose(); key = (round(ang, 4), round(dz, 4))
                if key == ck and f not in (119,): continue
                if ck is not None and f > 1 and ck == (0, 0): q.location = (0, 0, 0); q.rotation_quaternion = (1, 0, 0, 0); q.keyframe_insert('location', frame=f - 2); q.keyframe_insert('rotation_quaternion', frame=f - 2)
                q.location = l; q.rotation_quaternion = r_; q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_quaternion', frame=f); ck = key
    for k, r0 in (('a', 1.0), ('b', .34)):  # lòng hố đất, thành lởm chởm
        no = lambda x, y: .16 * math.sin(x * 5 + y * 3) + .12 * math.sin(y * 7 - x * 2) + .07 * math.sin(x * 13 + y * 11)
        def ho(u, v):
            le = max(0, .10 - u, u - .90) / .10; u = min(1, max(0, (u - .10) / .80)); y = y0 + (y1 - y0) * v; r = (1.95 if k == 'a' else .70) * math.exp(-((y - 2.4) / (4.4 if k == 'a' else 7.3)) ** 2) + .22; x = nut_x(y) + (u - .5) * 2 * (r + .55); e = max(0, 1 - (abs(u - .5) * 2 * (r + .55) / r) ** 5); return Vector((x + no(u * 6, y) * .3 * (1 - e) + (0 if not le else ((w if u > .5 else -w) - x) * le), y, -day - .02 - 3.0 * e ** .5 * (1 if k == 'a' else .8) + no(x * 1.4, y) * e))
        q = D.them(f'long_ho_{k}', Luoi().grid(56, 130, ho), dat, goc=50); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, k)
    L = Luoi(); [L.box((e * 5.9, 3, .07), (1.2, 16, .16), .02, 2) for e in (-1, 1)]; [L.box((e * 5.26, -5 + i * 1.0 + .5, .08), (.10, .97, .19), .015, 2) for e in (-1, 1) for i in range(16)]; D.them('via_he', L, D.vl('028', .5, .45)); D.them('vach_cuoi', Luoi().box((0, 11.07, -1.78), (13.4, .12, 3.46), 0, 1), dat); D.phong((.52, .45, .37), (.20, .235, .28), y=30, cao=22)
    L = Luoi(); [L.raw([Vector((x, y, 0)) for x, y in ((a, c), (b, c), (b, d), (a, d))], [(0, 1, 2, 3)]) for a, b, c, d in ((-30, 30, 11, 32), (-30, -6.5, -12, 11), (6.5, 30, -12, 11), (-6.5, 6.5, -12, -5))]; D.xa(D.them('dat_xa', L, D.vl('026', .35, .4, 0, 1.0, 5)))
    L = Luoi(); rnd = random.Random(4)
    for i in range(18): x = -26 + i * 3.1; h = rnd.uniform(5, 13); L.box((x, 24 + rnd.uniform(-2, 2), h / 2), (rnd.uniform(2.2, 3.4), 3, h), 0, 1)
    D.xa(D.them('nha_xa', L, vl_nha(D, (.23, .215, .20)))); vl = D.vl_khoi('bui_dat', (.62, .50, .37), 3.0, hap=(.5, .4, .3), di=.3, hat=2.6, mon=.36, troi=(0, .1, .5), tro=.5); [D.khoi(k, vl, nang=((-5, 5.0, 2.2), 3)) for k in 'ab']
    D.den('nang', 'SUN', (0, 0, 8), 4.0, (1, .80, .56), 1.2, (-5, 5.0, 2.2)); D.den('phu', 'AREA', (5, -7, 6), 420, (.60, .75, 1), 5, (0, 2, 0))
    return dict(goc=((3.7, -5.6, 3.3), (-.15, 2.6, -.25), 30), phoi=.0, spp=9, spn=4, anh=(92, 100), note='a hố sụt lan rộng, b chỉ nứt hẹp. Đường nứt theo hàm nut_x trong script; mảng vỡ là object có khóa chuyển động')
