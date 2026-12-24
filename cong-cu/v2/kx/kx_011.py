"""KX-011…013: kính vỡ, bê tông sập, thép bẻ cong rồi rách."""
import json
import math, random, bpy
import numpy as np
from kx_001 import vl_nha
from nen import Luoi, R, Vector, Matrix
from kx_001 import san, goc_xuong
from kx_004 import ngoai, lap_loe
import vat_ran as vr
import hat_gn as hg

def k011(D):  # kính vỡ: a ô cửa bị thanh sắt đập, mảnh văng về phía máy; b chai và ly rơi từ kệ, vỡ khi chạm sàn
    D.phong((.12, .145, .18), (.030, .036, .048), y=7, cao=7); L = Luoi().box((0, -.75, -.06), (18, 17.5, .12), 0, 1); D.xa(D.them('san', L, D.vl('031', .5, .5, .3, .5))); t = D.vl('030', .5, .4, .3); W, H, z0 = 1.5, 1.15, .95; L = Luoi(); L.box((-2.45, .11, 1.6), (3.4, .22, 3.2), 0, 1); L.box((2.45, .11, 1.6), (3.4, .22, 3.2), 0, 1); L.box((0, .11, z0 / 2), (1.5, .22, z0), 0, 1); L.box((0, .11, (z0 + H + 3.2) / 2), (1.5, .22, 3.2 - z0 - H), 0, 1); D.them('tuong', L, t); g = D.vl('002', .5, .5, .5); L = Luoi(); zc = z0 + H / 2
    [L.box((e * (W / 2 + .012), .06, zc), (.07, .13, H + .10), .006, 2) for e in (-1, 1)]; [L.box((0, .06, zc + e * (H / 2 + .012)), (W - .046, .122, .07), .006, 2) for e in (-1, 1)]; [L.box((e * (W / 2 - .02), -.003, zc + d * (H / 2 - .02)), (.11, .006, .11), .002, 1, (0, 0, 0)) for e in (-1, 1) for d in (-1, 1)]; [L.hexb((e * (W / 2 - .02 + a), -.007, zc + d * (H / 2 - .02 + a * e * d)), .009, .006, '-Y') for e in (-1, 1) for d in (-1, 1) for a in (-.03, .03)]; L.box((0, -.03, z0 - .035), (W + .24, .22, .05), .006, 2); D.them('khung_cua', L, g)
    kinh = D.kinh('kinh_vo', (.72, .90, .86), .02) if hasattr(D, 'kinh') and False else kinh_mong(D); ve_chai = kinh_mong(D, chai=True); tam = (.18, .10); M = vr.cat_kinh(W, H, tam, 260, 11); G = random.Random(4); A = []
    for q in M:
        q['c'] = q['c'] + np.array((0, .06, zc)); r = q['r']
        if r < .52 + G.uniform(-.12, .16): s = max(.12, 1 - r / .75); q['v'] = (q['c'][0] * .7 + G.gauss(0, .25), -(2.0 * s * G.uniform(.5, 1.2) + G.uniform(.05, .5)), .9 * s + G.gauss(.1, .35)); q['w'] = tuple(G.gauss(0, 7 * s + 1.5) for _ in range(3)); q['t'] = 10 + int(r * 5)
        elif r < .80 and G.random() < .55: q['v'] = (0, -.12, 0); q['w'] = (G.uniform(.4, 1.3), 0, G.gauss(0, .3)); q['t'] = int(22 + r * 26 + G.uniform(0, 22))
        else: q['t'] = 400
        X_ = q['V'][:, 0] + q['c'][0]; Z_ = q['V'][:, 2] + q['c'][2] - zc
        if q['t'] > 18 and np.abs(X_).max() < W / 2 - .004 and np.abs(Z_).max() < H / 2 - .004: q['v'] = (G.gauss(0, .08), -G.uniform(.05, .22), 0); q['w'] = (G.uniform(.4, 1.5), G.gauss(0, .4), G.gauss(0, .3)); q['t'] = 11 + int(r * 9)   # không chạm khung thì rơi ngay sau vết nứt, không mảnh nào lơ lửng
        A.append(q)
    TINH = [((0, 0, -.25), (60, 60, .5), (0, 0, 0)), ((0, -.03, z0 - .035), (W + .24, .20, .05), (0, 0, 0)), ((0, .16, z0 / 2 - .06), (6, .22, z0 - .1), (0, 0, 0))]; P, Q = vr.chay(A, TINH); canh(vr.dat(D, 'a', 'manh_kinh', A, P, Q, kinh, hien=10), .0072); lanh = kinh_mong(D, True); q = D.them('kinh_nguyen', Luoi().box((0, .06, zc), (W, .006, H), 0, 1), lanh); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, 'a'); D.dong(q, 'location', lambda f: 0 if f < 10 else -90, 2); x0 = Vector((tam[0], .06, zc + tam[1])); L = Luoi().tube([Vector((0, -.45, 0)), Vector((0, .45, 0))], .017, 14, cap=True); [L.vanh((0, y_, 0), lambda a: .016, lambda a: .024, .03, .002, 18, 'Y') for y_ in (-.42, .42)]; o = D.them('thanh_sat', L, D.vl('003', .5, .5, .4)); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'a'); 
    zb = x0.z; vz, g_ = .5, 9.81; T_ = (vz + math.sqrt(vz * vz + 2 * g_ * (zb - .025))) / g_   # thanh sắt bay từ ngoài vào, lộn nửa vòng rồi nằm xuống sàn
    def bay(f):
        t = (f - 10) / 24; u = max(0, t - T_)
        if t < 0: return x0.x + .10 * t, .51 - 4.4 * t, zb, 0.0, .0
        if t < T_: return x0.x + .10 * t, .51 - 3.0 * t, zb + vz * t - .5 * g_ * t * t, math.pi * t / T_, .25 * t / T_
        return x0.x + .10 * T_ + .10 * (1 - math.exp(-3 * u)), .51 - 3.0 * T_ - .42 * (1 - math.exp(-3.2 * u)), .025 + .07 * abs(math.sin(u * 11)) * math.exp(-6 * u), math.pi, .25 + .5 * (1 - math.exp(-2.6 * u))
    [D.dong(o, 'location', lambda f, i=i: bay(f)[i], i) for i in range(3)]; D.dong(o, 'rotation_euler', lambda f: bay(f)[3], 0); D.dong(o, 'rotation_euler', lambda f: bay(f)[4], 2)
    L = Luoi(); gn = random.Random(21); [L.box((-6.2 + i * 1.05 + gn.uniform(-.2, .2), 5.6 + gn.uniform(-.3, .6), .5 * h_), (gn.uniform(.7, 1.15), .8, h_), 0, 1) for i in range(13) for h_ in (gn.uniform(1.3, 3.3),)]; D.xa(D.them('nha_ngoai', L, vl_nha(D, (.16, .175, .20), o=(.30, .40))))
    # b: hàng chai thủy tinh trên kệ, rung rồi rơi, vỡ khi chạm sàn
    q = D.them('kinh_lanh', Luoi().box((0, .06, zc), (W, .005, H), 0, 1), lanh); [c.objects.unlink(q) for c in list(q.users_collection)]; D.vao(q, 'b'); L = Luoi().box((-.42, -1.56, 1.02), (1.72, .30, .035), .004, 2); [L.box((x, -1.56, .50), (.045, .28, 1.0), .004, 1) for x in (-1.22, .38)]; o = D.them('ke', L, D.vl('034', .5, .5, .3)); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'b'); B = []
    # rung chấn: kệ chồm tới trước theo nhịp 13 khung, mỗi nhịp hất một chai khỏi mép
    nga = lambda f: R(6.0) * math.cos(math.pi * (f - 8) / 13) ** 2 * (1 if f <= 66 else math.exp(-(f - 66) / 7)); lech = lambda f: .010 * math.sin(f * 1.9) * (min(1, f / 5) if f <= 66 else math.exp(-(f - 66) / 7)); KE = lambda f: Matrix.Translation((lech(f), -1.70, 0)) @ Matrix.Rotation(nga(f), 4, 'X') @ Matrix.Translation((0, 1.70, 0)); [D.dong(o, 'location', lambda f, i=i: KE(f).translation[i], i) for i in range(3)]; D.dong(o, 'rotation_euler', nga, 0)
    bt_ = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
    for i, x in enumerate((-1.02, -.74, -.42, -.10, .18)):
        t0 = 8 + i * 13; h = .33 + .05 * (i % 2); yb = -1.80; n = 14; Gb = random.Random(40 + i); fz = [0, .17, .37, .60, .78, 1]; ban = lambda z: np.interp(z / h, (0, .03, .60, .78, .82, 1), (.046, .054, .054, .024, .020, .0215))   # chai nghiêng dần khi rơi, chạm sàn bằng mép đáy rồi vỡ thành mảnh cong
        ax = Vector((math.cos(a0 := Gb.uniform(-.5, .5)), math.sin(a0), 0)); th1 = Gb.uniform(.55, 1.25) * (1 if i % 3 else -1); R1 = np.array(Matrix.Rotation(th1, 3, ax)); c0 = np.array((0, 0, h * .45)); rang = [[h * z + (Gb.uniform(-.055, .055) * h if 0 < b_ < 5 else 0) for _ in range(n)] for b_, z in enumerate(fz)]; MA = []
        dia = lambda k, d: math.tau * k / n
        for b_ in range(5):
            k = Gb.randrange(n); het = k + n
            while k < het:
                g_ = n if b_ == 4 else min(het - k, Gb.choice((1, 2, 2, 3, 4, 5))); m_ = g_ + 1; V = np.array([((ban(z) - d) * math.cos(math.tau * q / n), (ban(z) - d) * math.sin(math.tau * q / n), z) for d in (0, .0028) for q in range(k, k + m_) for z in (rang[b_][q % n], rang[b_ + 1][q % n])]); I_ = lambda d, q, l: d * 2 * m_ + q * 2 + l; F_ = []
                for q in range(g_): F_ += [(I_(0, q, 0), I_(0, q + 1, 0), I_(0, q + 1, 1), I_(0, q, 1)), (I_(1, q, 1), I_(1, q + 1, 1), I_(1, q + 1, 0), I_(1, q, 0)), (I_(0, q, 0), I_(1, q, 0), I_(1, q + 1, 0), I_(0, q + 1, 0)), (I_(0, q, 1), I_(0, q + 1, 1), I_(1, q + 1, 1), I_(1, q, 1))]
                F_ += [(I_(0, 0, 0), I_(0, 0, 1), I_(1, 0, 1), I_(1, 0, 0)), (I_(0, g_, 1), I_(0, g_, 0), I_(1, g_, 0), I_(1, g_, 1))] if g_ < n else []; MA.append((V, F_)); k += g_
        V = np.array([(.044 * math.cos(math.tau * q / n), .044 * math.sin(math.tau * q / n), z) for z in (.001, .005) for q in range(n)]); MA.append((V, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(q, (q + 1) % n, n + (q + 1) % n, n + q) for q in range(n)]))
        thap = min(((V - c0) @ R1.T)[:, 2].min() for V, _ in MA); goc_ = np.array((x, yb, .003 - thap)); ha = 1.034 + c0[2] - goc_[2]; tr = math.sqrt(2 * ha / 9.81) * 24; T1 = int(t0 + tr)
        for V, F_ in MA: V = (V - c0) @ R1.T; c = V.mean(0); w = np.array((c[0], c[1], 0)); w = w / max(1e-4, np.linalg.norm(w)); v = Gb.uniform(.35, 1.7); B.append(dict(V=V - c, F=F_, c=c + goc_, m=.002 * len(F_), t=T1, v=(w[0] * v + Gb.gauss(0, .3), w[1] * v + Gb.gauss(-.1, .3), Gb.uniform(.2, 1.7) * max(.2, 1.1 - (c[2] - thap) / .3)), w=tuple(Gb.gauss(0, 9) for _ in range(3)), t0=t0, tr=tr, goc=goc_, ax=ax, th1=th1, ha=ha, i=i, R1=R1, h=h, ban=ban))
    P, Q = vr.chay(B, TINH[:1])
    def chai(q, f):   # trước khi chạm sàn: đứng trên kệ đang chồm, trượt dần tới mép, lật rồi rơi → (tâm chai, góc quay)
        i, t0 = q['i'], q['t0']; u = min(1, max(0, f - t0) / (q['t'] - t0)); q1 = Matrix.Rotation(q['th1'] * u ** 1.15, 3, q['ax']).to_quaternion(); p1 = Vector(q['goc'] + np.array((0, 0, q['ha'] * (1 - u * u))))
        nho = sum(.016 * bt_((f - (8 + 13 * k) + 4) / 6) for k in range(i)); tr_ = nho + (.15 - .016 * i) * bt_((f - t0 + 7) / 8); q0 = Matrix.Rotation(nga(f), 3, 'X').to_quaternion(); h_ = q['h'] * .45; p0 = KE(f) @ Vector((q['goc'][0], -1.56 - tr_, 1.0385)) + q0 @ Vector((0, 0, h_)); w = bt_((f - t0 + 2) / 6); return p0.lerp(p1, w), q0.slerp(q1, w)
    DUNG = {}
    for i, q in enumerate(B):
        for f in range(1, min(q['t'], len(P)) + 1):
            key = (q['i'], f)
            if key not in DUNG: a, b = chai(q, f); DUNG[key] = (np.array(a), np.array(b.to_matrix()) @ q['R1'].T, b)
            p, Rr, _ = DUNG[key]; P[f - 1, i] = p + Rr @ (q['c'] - q['goc']); Q[f - 1, i] = Rr
    for i in range(5):   # chai liền khối tới đúng lúc chạm sàn, sau đó mới thay bằng mảnh
        q = next(b for b in B if b['i'] == i); h = q['h']; ban = q['ban']; z_ = [h * t / 26 for t in range(27)]; pr = [(0, .001)] + [(float(ban(z)), z) for z in z_] + [(float(ban(z)) - .0028, z) for z in z_[::-1][:-1]] + [(0, .006)]; L = Luoi().lathe(pr, (0, 0, -h * .45), 'Z', 40); o = D.them(f'chai_{i + 1}', L, ve_chai, goc=50); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, 'b'); o.rotation_mode = 'QUATERNION'; T1 = q['t']; lay = lambda f, i=i, T1=T1: DUNG[(i, max(1, min(T1, int(round(f)))))]
        [D.dong(o, 'location', lambda f, k=k, T1=T1, lay=lay: (lay(f)[0][k] if f <= T1 else -90.), k) for k in range(3)]; [D.dong(o, 'rotation_quaternion', lambda f, k=k, lay=lay: lay(f)[2][k], k) for k in range(4)]
    P[..., 2] = np.maximum(P[..., 2], .002); canh(vr.dat(D, 'b', 'manh_kinh', B, P, Q, ve_chai, hien=[q['t'] + 1 for q in B]), .0034)
    for k in 'ab':   # hai dải sáng sau lưng máy, chỉ hiện trong phản chiếu: kính có vệt bóng thật
        L = Luoi(); [L.raw([(x, -4.6, .3), (x + w_, -4.6, .3), (x + w_ + .5, -4.6, 3.3), (x + .5, -4.6, 3.3)], [(3, 2, 1, 0)]) for x, w_ in ((1.05, .34), (1.62, .12), (2.7, .50), (3.5, .16))]; o = D.them(f'phan_chieu_{k}', L, D.tron('dai_sang', (.80, .90, 1.0), .5, 0, 5.0)); [c.objects.unlink(o) for c in list(o.users_collection)]; D.vao(o, k); [setattr(o, 'visible_' + t, False) for t in ('camera', 'diffuse', 'shadow', 'transmission', 'volume_scatter')]
    D.den('ngoai_troi', 'AREA', (.6, 3.2, 2.6), 420, (.62, .78, 1), 2.4, (0, 0, 1.4)); D.den('chinh', 'AREA', (-2.6, -2.6, 2.7), 170, (1, .80, .56), .9, (0, 0, .9)); D.den('phu', 'AREA', (2.8, -3.2, 2.0), 60, (.55, .70, 1), 1.6, (0, 0, .8)); D.choi = (1.6, 6, -.8)
    return dict(goc=((-1.45, -3.9, 1.35), (.05, -.3, 1.0), 31), canh2=((-1.75, -5.0, 1.10), (-.38, -1.65, .56), 32), phoi=.45, anh=(16, 60), spp=16, note='Va chạm giải bằng Bullet: mảnh nảy và trượt trên bệ cửa, sàn; mảnh rìa còn bám khung rồi rụng sau')

def canh(o, day):
    """Đánh dấu mặt cạnh của mảnh kính (bề hẹp không quá bề dày) để cạnh bắt sáng xanh."""
    me = o.data; a = me.attributes.new('canh', 'FLOAT', 'FACE'); V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    for p in me.polygons: X = V[list(p.vertices)]; dai = max(np.linalg.norm(X - np.roll(X, 1, 0), axis=1)); a.data[p.index].value = float(p.area / max(1e-6, dai) < day)
    return o
def kinh_mong(D, lanh=False, chai=False):
    """Kính mỏng: mặt vào phản xạ nhẹ, mặt ra để tia đi thẳng (không kẹt trong mảnh), cạnh gãy xanh sáng, bóng đổ nhạt."""
    m = bpy.data.materials.new(D.ma + ('_kinh_chai' if chai else '_kinh_lanh' if lanh else '_kinh_vo')); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; ge = N.new('ShaderNodeNewGeometry'); lp = N.new('ShaderNodeLightPath'); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'canh'
    def bs(kieu, mau, **kw):
        n = N.new('ShaderNode' + kieu); n.inputs[0].default_value = (*mau, 1); [n.inputs[k].__setattr__('default_value', v) for k, v in kw.items()]; return n.outputs[0]
    def tron(h, a, b):
        x = N.new('ShaderNodeMixShader'); (K.new(h, x.inputs[0]) if not isinstance(h, float) else x.inputs[0].__setattr__('default_value', h)); K.new(a, x.inputs[1]); K.new(b, x.inputs[2]); return x.outputs[0]
    def tinh(op, a, b): x = N.new('ShaderNodeMath'); x.operation = op; [K.new(q, x.inputs[i]) if not isinstance(q, float) else x.inputs[i].__setattr__('default_value', q) for i, q in enumerate((a, b))]; return x.outputs[0]
    trong = bs('BsdfTransparent', (.60, .86, .68) if chai else (.965, .990, .983) if lanh else (.955, .988, .980)); fr = tinh('MULTIPLY', tinh('ADD', tinh('MULTIPLY', f.outputs[0], .70), .03), tinh('SUBTRACT', 1.0, ge.outputs['Backfacing'])); mat_ = tron(fr, trong, bs('BsdfGlossy', (.95, 1, .98), Roughness=.03)); tan = tron(.5, bs('BsdfTranslucent', (.66, .95, .88)), bs('BsdfDiffuse', (.66, .95, .88))); 
    if lanh:   # kính còn nguyên: trong, chỉ có bụi bám mỏng dồn về mép khung và vệt lau
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (5, 1, 1.6); mp.inputs['Rotation'].default_value = (0, .5, 0); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.5; no.inputs['Detail'].default_value = 6; K.new(tc.outputs['Object'], mp.inputs[0]); K.new(mp.outputs[0], no.inputs['Vector']); r_ = N.new('ShaderNodeMapRange'); r_.inputs['From Min'].default_value = .45; r_.inputs['From Max'].default_value = .75; r_.inputs['To Min'].default_value = .004; r_.inputs['To Max'].default_value = .075; K.new(no.outputs['Fac'], r_.inputs[0]); mat_ = tron(r_.outputs[0], mat_, bs('BsdfDiffuse', (.62, .60, .54)))
    else: mat_ = tron(.02 if chai else .014, mat_, tan)
    vien = tron(.52, tron(.30, tan, bs('BsdfGlossy', (.80, 1, .95), Roughness=.12)), trong); K.new(tron(lp.outputs['Is Shadow Ray'], tron(at.outputs['Fac'], mat_, vien), bs('BsdfTransparent', (.90, .97, .955))), o.inputs[0]); return m

def vl_mat_gay(D):
    """Mặt bê tông mới gãy: vữa xám ẩm, đá dăm lộ ra nhiều cỡ, gồ ghề."""
    m = bpy.data.materials.new(f'{D.ma}_mat_gay'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N['Principled BSDF']; uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .2
    def n(kieu, vao=(), **kw):
        q = N.new('ShaderNode' + kieu); [setattr(q, a, v) for a, v in kw.items()]
        for a, v in vao: K.new(v, q.inputs[a]) if hasattr(v, 'links') else setattr(q.inputs[a], 'default_value', v)
        return q
    cao = None; mau = n('RGB').outputs[0]; mau.default_value = (.205, .190, .168, 1); no = n('TexNoise', [('Vector', uv.outputs[0]), ('Scale', 5.0), ('Detail', 7), ('Roughness', .7)]); r = n('MapRange', [(0, no.outputs[0]), (1, .3), (2, .7), (3, .55), (4, 1.25)]); mau = n('MixRGB', [(0, 1.0), (1, mau), (2, r.outputs[0])], blend_type='MULTIPLY').outputs[0]
    for sc, ng in ((26, .30), (62, .27)):
        v = n('TexVoronoi', [('Vector', uv.outputs[0]), ('Scale', sc)]); da = n('MapRange', [(0, v.outputs['Distance']), (1, ng), (2, ng * .8), (3, 0), (4, 1)]); c = n('ValToRGB', [(0, n('SeparateColor', [(0, v.outputs['Color'])]).outputs[0])]); e = c.color_ramp.elements; e[0].color = (.085, .080, .078, 1); e[1].color = (.40, .37, .33, 1); q = e.new(.5); q.color = (.23, .19, .15, 1); mau = n('MixRGB', [(0, da.outputs[0]), (1, mau), (2, c.outputs[0])]).outputs[0]; cao = da.outputs[0] if cao is None else n('Math', [(0, cao), (1, da.outputs[0])], operation='MAXIMUM').outputs[0]
    K.new(mau, b.inputs['Base Color']); h = n('Math', [(0, no.outputs[0]), (1, 2.2), (2, cao)], operation='MULTIPLY_ADD'); bp = n('Bump', [('Height', h.outputs[0]), ('Strength', 1.0), ('Distance', .016)]); K.new(bp.outputs[0], b.inputs['Normal']); m.diffuse_color = (.2, .19, .17, 1); return m

def k012(D):  # bê tông sập nhiều lớp: góc nhà ba sàn, sàn trên rơi đè sàn dưới; khối lớn, vụn, cốt thép và bụi là các lớp riêng
    ngoai(D, '026', 60, .5, .4, ((.34, .36, .40), (.12, .145, .19)), (3.2, (1, .84, .62), (-6, -5, 5)), 11, 0, pho=True, suong=((.30, .315, .34), .80)); D.khoi_xa_nen = True; D.den('phu', 'AREA', (15, -24, 12), 2600, (.58, .74, 1), 12, (0, 2, 3)); be = D.vl('029', .6, .5, .4); gay = vl_mat_gay(D); thep = D.vl('003', .5, .5, .9); X0, X1, Y0, Y1 = -3.6, 3.6, 0, 5.2; L = Luoi()
    [L.box((x, 5.35, 4.6), (.42, .42, 9.2), .02, 2) for x in (-3.4, 0, 3.4)]; [L.box((0, 6.1, z), (7.6, 1.6, .26), .02, 2) for z in (3.0, 6.0, 9.0)]; [L.box((x, 6.75, 1.5 + 3 * i), (2.9, .16, 2.7), 0, 1) for i in range(3) for x in (-1.75, 1.75)]; D.them('phan_con_lai', L, be); L = Luoi(); g = random.Random(5)
    for z in (3.0, 6.0, 9.0):  # cốt thép lòi ra ở mép gãy
        for i in range(17): x = -3.5 + i * .44 + g.uniform(-.05, .05); L.tube([Vector((x, 5.32, z)), Vector((x + g.uniform(-.05, .05), 4.9, z - .05)), Vector((x + g.uniform(-.2, .2), 4.9 - g.uniform(.25, .75), z - g.uniform(.15, .65)))], .009, 6)
    D.them('cot_thep', L, thep); XE = ((-5.6, -3.0, 0), 25); RAO = ((4.9, -3.6, 0), 95)
    def hop_can(goc, rz, tam, k): c, s_ = math.cos(R(rz)), math.sin(R(rz)); return ((goc[0] + tam[0] * c - tam[1] * s_, goc[1] + tam[0] * s_ + tam[1] * c, tam[2]), k, (0, 0, R(rz)))
    def tach(q, lo, hi):   # chia mặt: mặt ngoài của tấm và mặt gãy
        W = q['V'] + np.asarray(q['c']); n = [any(all(abs(W[i][k] - b[k]) < 1e-4 for i in f) for k in range(3) for b in (lo, hi)) for f in q['F']]; q['ngoai'] = [f for f, a in zip(q['F'], n) if a]; q['gay'] = [f for f, a in zip(q['F'], n) if not a]; return q
    for k, sd, tt in (('a', 12, (12, 24, 38)), ('b', 13, (12, 70, 999))):
        G = random.Random(sd); A, C, S_ = [], [], []
        for i, z in enumerate((9.0, 6.0, 3.0)):
            t0 = tt[i]; lo, hi = (X0, Y0, z - .13), (X1, Y1, z + .13)
            for q in vr.cat_khoi(lo, hi, 46, sd * 10 + i): tach(q, lo, hi); q['san'] = 1; d = q['c'][1] / Y1; q['t'] = (t0 + int((1 - d) * 3 + abs(q['c'][0]) * .9 + G.uniform(0, 5))) if t0 < 900 else 400; q['v'] = (G.gauss(0, .12), -.25 - .5 * (1 - d), -.4 - (1.6 if i else 0)); q['w'] = (G.gauss(.25, .25), G.gauss(0, .25), 0); A.append(q)
            for x in (-3.4, 0, 3.4):
                lo, hi = (x - .2, .0, z - 2.87), (x + .2, .4, z - .13)
                for q in vr.cat_khoi(lo, hi, 7, sd * 20 + i * 3 + int(x)): tach(q, lo, hi); q['t'] = t0 + G.randint(0, 5) if t0 < 900 else 400; q['v'] = (G.gauss(0, .5), -G.uniform(.2, 1.4), -.2); q['w'] = (G.gauss(.5, .8), G.gauss(0, .6), G.gauss(0, .3)); A.append(q)
        nl = len(A); FB = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        for i in range(300):
            z = G.choice([w for w, t in zip((9, 6, 3), tt) if t < 900]); s = G.uniform(.04, .17) * (1.35 if i % 9 == 0 else 1); V = np.array([(x * s * G.uniform(.35, 1), y * s * G.uniform(.35, 1), w * s * G.uniform(.3, 1)) for x in (-.5, .5) for y in (-.5, .5) for w in (-.5, .5)]); A.append(dict(V=V, F=FB, c=np.array((G.uniform(-3.5, 3.5), G.uniform(-.25, 4.8), z - .28)), m=s ** 3 * 1200, t=tt[(9, 6, 3).index(z)] + G.randint(2, 18), v=(G.gauss(0, .9), -G.uniform(0, 2.2), G.gauss(-.5, .5)), w=tuple(G.gauss(0, 4) for _ in range(3))))
        CAN = [((0, 0, -.5), (40, 40, 1), (0, 0, 0)), ((0, 6.2, 4.5), (8, 1.5, 9), (0, 0, 0)), hop_can(*XE, (0, 0, .48), (1.95, 4.5, .82)), hop_can(*XE, (0, .25, 1.10), (1.55, 2.2, .58)), hop_can(*RAO, (0, 0, .35), (1.9, .56, .70))]
        P, Q = vr.chay(A, CAN, buoc=8); P, Q, so = vr.giu_xuong(A, P, Q, tinh=CAN)
        T1 = [min(q['t'] + 1, 121) for q in A]; lo_ = vr.kiem_treo(A, P, Q, CAN); lo_.pop('tat_ca'); print('V2_KX012 kiểm treo', k, lo_, flush=True); dat_ = lambda ten, B, i0, vl, **kw: vr.dat(D, k, ten, B, P[:, i0], Q[:, i0], vl, **kw); idx = np.arange(nl)
        dat_('khoi_lon', [dict(V=q['V'], F=q['ngoai']) for q in A[:nl]], idx, be); dat_('mat_gay', [dict(V=q['V'], F=q['gay']) for q in A[:nl]], idx, gay)
        W = []; IT = []   # cốt thép mắc trong tấm sàn vỡ, thò ra hai đầu, hơi oằn
        for i, q in enumerate(A[:nl]):
            if not q.get('san'): continue
            lo, hi = q['V'].min(0), q['V'].max(0)
            for ax in (0, 1):
                if hi[ax] - lo[ax] < .5 or G.random() < .25: continue
                for n_ in range(G.choice((1, 2, 2, 3))):
                    o = 1 - ax; h = G.uniform(lo[o] * .6, hi[o] * .6); a, b = lo[ax] * .75 - G.uniform(.05, .28), hi[ax] * .75 + G.uniform(.05, .28); e1, e2 = G.uniform(-.10, .04), G.uniform(-.10, .04); D_ = Luoi(); pt = lambda u, z: Vector((u, h, z)) if ax == 0 else Vector((h, u, z)); D_.tube([pt(a, e1), pt(a * .72, e1 * .25), pt(b * .72, e2 * .25), pt(b, e2)], .0085, 6); W.append(dict(V=np.array([tuple(v) for v in D_.v]), F=[tuple(f) for f in D_.f])); IT.append(i)
        dat_('cot_thep_gay', W, np.array(IT), thep); dat_('manh_vun', A[nl:], np.arange(nl, len(A)), gay, hien=T1[nl:])
        E = vr.va_cham(A[:nl], P[:, :nl]); r_ = random.Random(sd)   # chỗ chạm → bụi; thêm bụi rơi từ mép gãy khi sàn vừa đứt
        for z, t0 in zip((9.0, 6.0, 3.0), tt):
            if t0 < 900: E += [[t0 + r_.randint(0, 16), r_.uniform(-3.5, 3.5), r_.uniform(4.7, 5.1), z - .1, 0, 1] for _ in range(16)] + [[t0 + r_.randint(0, 9), r_.uniform(-3.4, 3.4), r_.uniform(.2, 4.6), z - .15, 0, 1] for _ in range(12)]
        D.ck.mkdir(parents=True, exist_ok=True); (D.ck / f'va-cham-{k}.json').write_text(json.dumps(E)); print('V2_KX012', k, len(A), 'mảnh; kéo lại', so, 'mảnh bật ngược; chỗ chạm', len(E), 'cao nhất mọi khung', round(float(P[:, :, 2].max()), 2), 'cao nhất cuối', round(float(P[-1, :, 2].max()), 2))
    vl = D.vl_khoi('bui_be_tong', (.43, .40, .355), 1.05, hap=(.32, .295, .26), di=.35, hat=1.5, mon=.42, troi=(.2, -.6, .5), tro=.42); [D.khoi(k, vl, nang=((-6, -5, 5), 1.5)) for k in 'ab']; D.dat('DAOCU-093', *XE); D.dat('DAOCU-080', *RAO)
    return dict(goc=((-7.4, -13.2, 1.8), (.1, 1.6, 4.1), 26), phoi=.05, anh=(38, 44), spp=9, buoc_tich=2, note='a sập cả ba sàn chồng lên nhau, b sập hai đợt và sàn dưới còn trụ. Các lớp riêng, bật tắt được: khoi_lon + mat_gay, manh_vun, cot_thep_gay, bụi (khoi). Bụi sinh theo lúc và chỗ mảnh chạm đất')

def buoc_goc(m, k):
    """Bản sao vật liệu đọc tọa độ và pháp tuyến lúc tấm còn phẳng (vt0, pt0), nên vân sơn, gỉ bám theo thép khi thép cong."""
    m = m.copy(); m.name = f'{m.name.split(".")[0]}_bam_{k}'
    def sua(nt):
        N, K = nt.nodes, nt.links; A = {}
        def at(t):
            if t not in A: A[t] = N.new('ShaderNodeAttribute'); A[t].attribute_name = t
            return A[t].outputs['Vector']
        for l in list(K):
            a, b = l.from_node, l.to_node; t = 'vt0' if (a.type == 'TEX_COORD' and l.from_socket.name == 'Object') or (a.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Position') else 'pt0' if a.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Normal' and b.type in ('VECT_TRANSFORM', 'SEPXYZ') else None
            if t: d = l.to_socket; K.remove(l); K.new(at(t), d)
        for q in N:
            if q.type == 'GROUP' and q.node_tree: q.node_tree = q.node_tree.copy(); sua(q.node_tree)
    sua(m.node_tree); return m

def vien_tran(m, tran, tien):
    """Viền thép trần dọc mép rách, chỉ lộ ra khi vết rách đã chạy tới (tien: danh sách khung, độ rách)."""
    nt = m.node_tree; N, K = nt.nodes, nt.links; o = next(q for q in N if q.type == 'OUTPUT_MATERIAL'); cu = o.inputs[0].links[0].from_socket; b = N.new('ShaderNodeBsdfPrincipled'); g = next(q for q in tran.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); [setattr(b.inputs[t], 'default_value', g.inputs[t].default_value) for t in ('Base Color', 'Roughness', 'Metallic')]
    def at(t): q = N.new('ShaderNodeAttribute'); q.attribute_name = t; return q
    def tinh(op, x, y, kep=False):
        q = N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = kep
        for i, v in enumerate((x, y)): (K.new(v, q.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(q.inputs[i], 'default_value', v))
        return q.outputs[0]
    ng = N.new('ShaderNodeTexNoise'); ng.inputs['Scale'].default_value = 26; ng.inputs['Detail'].default_value = 5; K.new(at('vt0').outputs['Vector'], ng.inputs['Vector']); r = tinh('ADD', tinh('MULTIPLY', tinh('SUBTRACT', ng.outputs[0], .38), .17), .012); f1 = tinh('MULTIPLY', tinh('SUBTRACT', r, at('mep').outputs['Fac']), 260, True); v = N.new('ShaderNodeValue'); v.name = 'do_rach'
    for f, x in tien: v.outputs[0].default_value = x; v.outputs[0].keyframe_insert('default_value', frame=f)
    f2 = tinh('MULTIPLY', tinh('SUBTRACT', v.outputs[0], at('ra').outputs['Fac']), 30, True); x = N.new('ShaderNodeMixShader'); K.new(tinh('MULTIPLY', f1, f2), x.inputs[0]); K.new(cu, x.inputs[1]); K.new(b.outputs[0], x.inputs[2]); K.new(x.outputs[0], o.inputs[0])

def k013(D):  # thép bị bẻ cong rồi rách: tấm thép tường tàu bị đẩy phồng, rách theo mép răng cưa rồi bung hai cánh
    san(D, '031', 12, .6, .5, y0=-6, y1=6); D.phong((.050, .060, .075), (.010, .013, .019), y=5.6, cao=7); thep = D.vl('002', .6, .6, .5, 1.0, 2); son = D.vl('004', .6, .6, .45, 1.0, 4); trong = D.vl('014', .5, .5, .4); W, H, z0 = 2.2, 1.7, .35; L = Luoi(); [L.box((e * (W / 2 + .09), .02, z0 + H / 2), (.20, .20, H + .5), .012, 2) for e in (-1, 1)]; [L.box((0, .02, z0 + H / 2 + e * (H / 2 + .09)), (W + .12, .185, .20), .012, 2) for e in (-1, 1)]
    for i in range(9): [L.hexb((-W / 2 + .02 + (W - .04) * i / 8, -.082, z0 + H / 2 + e * (H / 2 + .09)), .020, .016, '-Y') for e in (-1, 1)]
    [L.hexb((e * (W / 2 + .09), -.082, z0 + .12 + (H - .24) * i / 6), .020, .016, '-Y') for i in range(7) for e in (-1, 1)]; D.them('khung', L, thep); L = Luoi().box((0, 1.0, 1.4), (4.6, .1, 3.4), 0, 1); D.them('vach_sau', L, trong); G = np.random.default_rng(13); nx, nz = 44, 96; zz = np.linspace(0, H, nz + 1)
    # đường rách gãy khúc: các đoạn thẳng dài ngắn khác nhau, thêm răng nhỏ
    kz = np.concatenate([[0], np.cumsum(G.uniform(.035, .13, 40))]); kz = kz[kz < H - .04]; kz = np.append(kz, H); kx = G.uniform(.018, .055, len(kz)) * np.where(np.arange(len(kz)) % 2, 1, -1) + .03 * np.sin(kz * 3 + 1); kx[[0, -1]] *= .3; rang = np.interp(zz, kz, kx) + G.normal(0, .0035, nz + 1); u = np.linspace(0, 1, nx + 1) ** 1.6; rs = np.convolve(np.pad(rang, 14, 'edge'), np.hanning(29) / np.hanning(29).sum(), 'valid')   # bản lề cuộn theo đường rách đã làm trơn, răng cưa không hằn thành nếp
    nep = {e: np.interp(zz, np.linspace(0, H, 10), G.normal(0, 1, 10)) for e in (-1, 1)}; tau = lambda f, a, b: float(np.clip((f - a) / (b - a), 0, 1)); mem = lambda q: q * q * (3 - 2 * q); C_ = dict(a=H * .52, b=H * .60); RA = dict(a=(40, 92, 1.0), b=(80, 118, .47)); mo_ = lambda f, k: mem(tau(f, RA[k][0], RA[k][1])) * RA[k][2]; cong_ = lambda f, k: mem(tau(f, 8, 46)) if k == 'a' else mem(tau(f, 6, 84)); DR = H * .52 * 1.55
    def phong_(f, k, X, Z): c = cong_(f, k); B = (1 - np.clip(np.abs(X) / (W / 2), 0, 1) ** 2) ** 1.3 * np.sin(np.pi * np.clip(Z / H, 0, 1)) ** .8; return -.30 * c * B - .010 * np.sin(X * 11 + Z * 5 + 1) * np.sin(Z * 7.3 - X * 3) * c * B
    def tam(f, e, k):
        """e=-1 cánh trái, +1 cánh phải. Trả (mặt sơn, mặt lưng): cánh cuộn giữ nguyên chiều dài cung, mặt lưng dời theo pháp tuyến đã uốn."""
        Z = zz[:, None] * np.ones(nx + 1); mep = rang[:, None]; X = mep + (e * W / 2 - mep) * u; Y = phong_(f, k, X, Z); mo = np.clip(mo_(f, k) * 1.55 - np.abs(zz - C_[k]) / (H * .52), 0, 1) ** .75; rung = 1 + .05 * math.exp(-max(0, f - 92) / 11) * math.sin((f - 92) * .52) * (f > 92); X2, Y2 = X.copy(), Y.copy(); s_ = (X - rs[:, None]) * e
        for j in range(nz + 1):
            if mo[j] <= 0: continue
            Lz = .10 + .50 * mo[j]; th = mo[j] * (2.15 if e > 0 else 1.65) * (1 + .07 * nep[e][j]) * rung; v = np.linspace(0, 1.6, 48); a_ = th * np.minimum(v, 1.0) ** 1.15; tich = lambda h: np.concatenate([[0], np.cumsum((h[1:] + h[:-1]) / 2)]) / 47 * 1.6 * Lz; Cx, Cy = tich(np.cos(a_)), tich(np.sin(a_)); I = s_[j] < Lz; t = (Lz - s_[j][I]) / Lz; xb = rs[j] + e * Lz; yb = float(phong_(f, k, np.array(xb), np.array(zz[j]))); X2[j, I] = xb - e * np.interp(t, v, Cx); Y2[j, I] = yb + (Y[j, I] - yb) * (1 - mo[j]) - np.interp(t, v, Cy)
        P = np.stack([X2, Y2, Z + z0], 2); n = np.cross(np.gradient(P, axis=1) * e, np.gradient(P, axis=0)); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; return P, P - n * .010
    KF = dict(a=[1, 8, 14, 20, 26, 32, 40, *range(43, 93, 3), 92, *range(95, 120, 3)], b=[1, 6, 18, 30, 42, 54, 66, 76, 80, *range(83, 119, 3), 118])
    def tao(ten, e, lung, vl, k):
        KH = [(lambda P, Q: np.concatenate([Q.reshape(-1, 3), P[:, 0], Q[:, 0]]) if lung else P.reshape(-1, 3))(*tam(f, e, k)) for f in KF[k]]; V = KH[0]; M_ = nx + 1; F = [(j * M_ + i, j * M_ + i + 1, (j + 1) * M_ + i + 1, (j + 1) * M_ + i) for j in range(nz) for i in range(nx)]; F = F if (e > 0) != lung else [f[::-1] for f in F]; nF = len(F)
        if lung: o0 = M_ * (nz + 1); o1 = o0 + nz + 1; F += [(o0 + j, o0 + j + 1, o1 + j + 1, o1 + j)[::e] for j in range(nz)]   # bề dày thép trần ở mép rách
        me = bpy.data.meshes.new(f'{D.ma}_{ten}'); me.from_pydata(V.tolist(), [], F); [me.materials.append(m) for m in vl]; me.polygons.foreach_set('material_index', [0] * nF + [1] * (len(F) - nF)); me.polygons.foreach_set('use_smooth', [True] * nF + [False] * (len(F) - nF)); zq = V[:, 2] - z0; mep = np.abs(V[:, 0] - np.interp(zq, zz, rang)); vt = V.copy(); vt[:, 1] = 0
        for t, kieu, d in (('vt0', 'FLOAT_VECTOR', vt), ('pt0', 'FLOAT_VECTOR', np.tile((0, 1.0 if lung else -1.0, 0), (len(V), 1))), ('mep', 'FLOAT', mep), ('ra', 'FLOAT', np.abs(zq - C_[k]) / DR)): a = me.attributes.new(t, kieu, 'POINT'); a.data.foreach_set('vector' if kieu != 'FLOAT' else 'value', np.asarray(d, np.float32).ravel())
        o = bpy.data.objects.new(me.name, me); D.vao(o, k); o.shape_key_add(name='goc'); K_ = []
        for f, v in zip(KF[k][1:], KH[1:]): s = o.shape_key_add(name=f'k{f}'); s.data.foreach_set('co', v.ravel().astype(np.float32)); K_.append(s)
        for i, s in enumerate(K_):
            f = KF[k][i + 1]; s.value = 0; s.keyframe_insert('value', frame=KF[k][i]); s.value = 1; s.keyframe_insert('value', frame=f)
            if i + 2 < len(KF[k]): s.value = 0; s.keyframe_insert('value', frame=KF[k][i + 2])
        for q in o.data.shape_keys.animation_data.action.fcurves: [setattr(p, 'interpolation', 'LINEAR') for p in q.keyframe_points]
    tran = D.tron('thep_moi_rach', (.80, .78, .74), .48, .75)
    for k in 'ab':
        sk, lk = buoc_goc(son, k), buoc_goc(thep, k); vien_tran(sk, tran, [(f, mo_(f, k)) for f in KF[k]])
        for e in (-1, 1): n = 't' if e < 0 else 'p'; tao(f'tam_{n}_{k}', e, False, [sk], k); tao(f'lung_{n}_{k}', e, True, [lk, tran], k)
    tia = D.vl_sang('tia_lua', [(0, (1, .16, .02)), (.5, (1, .48, .12)), (1, (1, .86, .55))], 40)
    def dau_rach(f, k, h): z = np.clip(C_[k] + h * DR * mo_(f, k), .03, H - .03); x = float(np.interp(z, zz, rang)); return np.array((x, float(phong_(f, k, np.array(x), np.array(z))) - .012, z + z0))
    for k, n in (('a', 900), ('b', 420)):  # tia lửa bắn ra đúng ở hai đầu vết đang rách, tắt khi đầu rách dừng
        g = np.random.default_rng(ord(k)); t0 = RA[k][0] + (1 if k == 'a' else 2); fs = np.linspace(t0, RA[k][1], 200); hs = g.choice([-1, 1], n); T = np.zeros(n); P0 = np.zeros((n, 3))
        for h in (-1, 1): Zt = np.array([dau_rach(f, k, h)[2] for f in fs]); d = np.abs(np.diff(Zt)); w = np.concatenate([[0], np.cumsum(d + (d > 1e-6) * .002)]); I = hs == h; T[I] = np.interp(g.uniform(0, 1, I.sum()), w / w[-1], fs) / 24; P0[I] = [dau_rach(t * 24, k, h) for t in T[I]]
        t1 = T.max() * 24; P0 += g.normal(0, .006, (n, 3)); V = np.stack([g.normal(0, .9, n), -np.abs(g.normal(1.5, .8, n)), g.normal(.5, .8, n) + hs * .7], 1); doi = g.uniform(.25, .8, n)
        def khung(f, T=T, P0=P0, V=V, doi=doi): t = f / 24 - T; I = (t > 0) & (t < doi); t = t[I, None]; p = P0[I] + V[I] * t; p[:, 2] -= 4.905 * t[:, 0] ** 2; u = V[I].copy(); u[:, 2] -= 9.81 * t[:, 0]; H_ = p[:, 2] > .005; return D.vet(p[H_], u[H_], np.full(H_.sum(), .0011), .020, (1 - t[:, 0] / doi[I])[H_])
        D.hat(k, 'tia_lua', khung, tia)
        for h in (-1, 1):   # ánh cam đi theo đầu rách, sáng tắt đều, không chớp
            o = D.den(f'anh_tia_{k}_{"tren" if h > 0 else "duoi"}', 'POINT', (0, 0, 0), 1, (1, .50, .16), .05); D.chon(o, k); [D.dong(o, 'location', lambda f, i=i, h=h, k=k: float(dau_rach(f, k, h)[i]) - (.14 if i == 1 else 0), i) for i in range(3)]; D.dong(o.data, 'energy', lambda f, t0=t0, t1=t1, m=(7.5 if k == 'a' else 5.5): m * mem(tau(f, t0, t0 + 6)) * (1 - mem(tau(f, t1 + 2, t1 + 14))))
        m = 420; X1, Z1 = g.uniform(-.5, .5, m), g.uniform(.3, H - .2, m); T2 = g.uniform(t0 - 26, t1 + 18, m) / 24; P1 = np.stack([X1, np.array([float(phong_(t * 24, k, np.array(x), np.array(z))) for t, x, z in zip(T2, X1, Z1)]) - .012, Z1 + z0], 1); V2 = np.stack([g.normal(0, .35, m), -g.uniform(.1, .9, m), g.normal(.2, .4, m)], 1); S2 = g.uniform(.004, .014, m); ax = g.normal(size=(m, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); om = g.uniform(4, 14, m)
        a_ = np.cross(ax, (0, 0, 1.0)); a_ /= np.linalg.norm(a_, axis=1, keepdims=True) + 1e-9; dang = np.array([(1, 0, 0), (0, .7, 0), (-.8, 0, 0), (0, -.6, 0)]); V_ = (dang[None] * S2[:, None, None]).reshape(-1, 3)
        def vay(f, P1=P1, T2=T2, V2=V2, ax=ax, om=om, a_=a_):
            t = np.maximum(0, f / 24 - T2); tb = (V2[:, 2] + np.sqrt(V2[:, 2] ** 2 + 2 * 9.81 * (P1[:, 2] - .003))) / 9.81; q = np.minimum(t, tb); p = P1 + V2 * q[:, None]; p[:, 2] -= 4.905 * q * q; nam = t >= tb; Q = hg.q_truc(ax, om * q); Q[nam] = (1, 0, 0, 0); return p, Q, np.where(t > 0, 1.0, 1e-4)
        D.manh(k, 'vay_son', V_, np.repeat(np.arange(m), 4), np.arange(m * 4).reshape(-1, 4), vay, son)
    D.den('chinh', 'AREA', (-2.7, -1.25, 2.6), 230, (1, .86, .66), .6, (0, 0, 1.1)); D.den('ven', 'AREA', (2.6, -.9, 2.3), 130, (.50, .68, 1), 1.0, (0, -.2, 1.2)); D.den('sau', 'AREA', (0, .85, 1.3), 60, (1, .42, .16), 1.2, (0, -2, 1.2)); D.den('phu', 'AREA', (1.5, -4, 1.2), 40, (.55, .70, 1), 2.0, (0, 0, 1.2)); return dict(goc=((-1.75, -3.1, 1.45), (.02, -.1, 1.15), 34), phoi=.30, anh=(68, 106), spp=12, note='Tấm thép là khóa hình: phồng, rách từ giữa ra hai đầu, hai cánh cuộn ngược giữ nguyên chiều dài, vết tróc sơn bám theo tọa độ lúc còn phẳng; b cong lâu rồi mới rách một nửa. Ghép tia lửa bằng lop-tia-cong.mp4 (chế độ cộng sáng hoặc screen), không dùng tia trong lop-alpha.webm')
