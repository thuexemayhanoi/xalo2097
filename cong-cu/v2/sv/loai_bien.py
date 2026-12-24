"""Quái vật biển: SV-009 con lớn 120 m và con non 30 m, SV-010 quái vật nhiều vòi 150 m."""
import os
from nen_sv import *
from do_sv import *
from do_sv import _tt, _vor, _meo, _keo
from loai_2chan import xoay_ham, bung_, gan_doan
from loai_bang import khoi_da, manh_vang
def san_bien(S_, z, chan, dinh, nang, nuoc=(.012, .040, .044), bot=(.42, .50, .48), song=3.2, co=220., lap=5, vien=.15, ds=.0, N=120, seed=2):
    """Mặt biển sóng thật (bộ mô phỏng sóng của Blender) + trời dốc màu + nắng xiên."""
    sc = S_.sc; C = S_.san = bpy.data.collections.new(f'{S_.ma}_san_xem'); sc.collection.children.link(C); W = bpy.data.worlds.new(f'{S_.ma}_troi'); sc.world = W; W.use_nodes = True; T, K = W.node_tree.nodes, W.node_tree.links; T.clear(); tc = T.new('ShaderNodeTexCoord'); sp = T.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'], sp.inputs[0]); nz = T.new('ShaderNodeTexNoise'); mp = T.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 7.); K.new(tc.outputs['Generated'], mp.inputs[0]); K.new(mp.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 1.7; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = .6; rp = T.new('ShaderNodeValToRGB'); K.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = 0., (*chan, 1); e[1].position, e[1].color = .5, (*dinh, 1); mx = T.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .75; r2 = T.new('ShaderNodeValToRGB'); K.new(nz.outputs[0], r2.inputs[0]); r2.color_ramp.elements[0].position, r2.color_ramp.elements[1].position = .36, .66; r2.color_ramp.elements[0].color = (.42, .42, .44, 1); r2.color_ramp.elements[1].color = (1.25, 1.2, 1.15, 1); K.new(rp.outputs[0], mx.inputs[6]); K.new(r2.outputs[0], mx.inputs[7]); bg = T.new('ShaderNodeBackground'); K.new(mx.outputs[2], bg.inputs[0]); o = T.new('ShaderNodeOutputWorld'); K.new(bg.outputs[0], o.inputs[0])
    den = []
    for t, el, rz, en, col, an in (('nang', nang[0], nang[1], nang[2], nang[3], 1.6), ('vien', 26, nang[1] + 165, nang[2] * vien, (.55, .80, .92), 10)): l = bpy.data.lights.new(f'{S_.ma}_{t}', 'SUN'); l.energy = en; l.color = col; l.angle = R(an); q = bpy.data.objects.new(l.name, l); C.objects.link(q); q.rotation_euler = (R(90 - el), 0, R(rz)); den.append(q)
    S_.den = den; n = Nut(S_, 'nuoc'); g = n.N.new('ShaderNodeNewGeometry'); p = g.outputs['Position']; n.pos = p; vu = n.nhieu(p, .09, 5, .65); mi = n.nhieu(p, .55, 4, .7); sz = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(p, sz.inputs[0]); cao = n.mul(n.sub(sz.outputs[2], z), 1 / song); fo = n.mul(n.buoc(n.add(n.add(cao, n.mul(n.sub(vu, .5), 1.4)), n.mul(n.sub(mi, .5), 1.2)), .95, 1.7), .85); at = n.N.new('ShaderNodeAttribute'); col = n.tron(n.buoc(cao, -.6, 1.4), nuoc, tuple(a * 2.4 + .008 for a in nuoc)); col = n.tron(fo, col, bot); cd = n.N.new('ShaderNodeCameraData'); m = n.xong(S_, col, n.add(.20, n.mul(fo, .6)), noi=n.add(n.mul(vu, 1.), n.mul(mi, .35)), cao=1.1); N_, K_ = n.N, n.K; em_ = N_.new('ShaderNodeEmission'); em_.inputs[0].default_value = (*chan, 1); ou = next(x for x in N_ if x.type == 'OUTPUT_MATERIAL'); mo = n.buoc(cd.outputs['View Distance'], 420, 1500); ms = N_.new('ShaderNodeMixShader'); K_.new(mo, ms.inputs[0]); K_.new(ou.inputs['Surface'].links[0].from_socket, ms.inputs[1]); K_.new(em_.outputs[0], ms.inputs[2]); K_.new(ms.outputs[0], ou.inputs['Surface'])
    me = bpy.data.meshes.new(f'{S_.ma}_bien'); me.from_pydata([(0, 0, 0), (1, 0, 0), (0, 1, 0)], [], [(0, 1, 2)]); me.materials.append(m); o = bpy.data.objects.new(me.name, me); C.objects.link(o); md = o.modifiers.new('song', 'OCEAN'); md.geometry_mode = 'GENERATE'; md.repeat_x = md.repeat_y = lap; md.spatial_size = int(co); md.resolution = md.viewport_resolution = 9; md.wave_scale = song; md.choppiness = .9; md.wind_velocity = 17; md.random_seed = seed; md.wave_alignment = .3; md.time = 0; md.keyframe_insert('time', frame=1); md.time = N / FPS * .55; md.keyframe_insert('time', frame=N); [setattr(k, 'interpolation', 'LINEAR') for k in o.animation_data.action.fcurves[0].keyframe_points]; o.location = (-co * lap / 2, -co * lap / 2, z); S_.bien = o
    r = 9000.; me = bpy.data.meshes.new(f'{S_.ma}_bien_xa'); me.from_pydata([(-r, -r, z - song * .55), (r, -r, z - song * .55), (r, r, z - song * .55), (-r, r, z - song * .55)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new(me.name, me); C.objects.link(o); S_.bien_xa = o; return C
def ham_hau(c, ds, vl, seed=4, ten='hau'):
    """Hàu bám: nón cụt hở miệng, mọc theo pháp tuyến da."""
    rd = random.Random(seed); L = Luoi(); xg = []
    for P, d, r, x in ds:
        h = c.K.cham(P, d, c.scale * 60)
        if not h or abs(float(c.K.f(np.array([h], F32))[0])) > c.K.k * .3: continue
        N = Vector(c.K.grad(np.array([h], F32), c.K.k * .1)[0]).normalized(); a = N.orthogonal().normalized(); b = N.cross(a); m = 7; n0 = len(L.v); vs = []
        for rr, z in ((1., -.15), (.86, .55), (.52, 1.), (.36, .55)): vs += [h + (a * math.cos(math.tau * k / m + .3 * z) + b * math.sin(math.tau * k / m + .3 * z)) * r * rr * rd.uniform(.88, 1.12) + N * r * z * .95 for k in range(m)]
        L.raw(vs, [[q * m + k, q * m + (k + 1) % m, (q + 1) * m + (k + 1) % m, (q + 1) * m + k] for q in range(3) for k in range(m)] + [[3 * m + k for k in range(m)]], 0); xg += [x] * (len(L.v) - n0)
    o = c.gan(ten, L, xg, vl, goc=40); cung_tt(o, hoc=.8, lung=.7); return o
def rong(c, ds, vl, seed=5, ten='rong', nga=(0, 0, -1)):
    """Rong biển rủ: dải mỏng gợn sóng, treo từ mặt da."""
    rd = random.Random(seed); L = Luoi(); xg = []
    for P, d, dai, rg, x in ds:
        h = c.K.cham(P, d, c.scale * 60)
        if not h or abs(float(c.K.f(np.array([h], F32))[0])) > c.K.k * .3: continue
        N = Vector(c.K.grad(np.array([h], F32), c.K.k * .1)[0]).normalized(); g = Vector(nga).normalized(); s = N.cross(g); s = s.normalized() if s.length > .1 else N.orthogonal().normalized(); s = (s + N * rd.uniform(-.5, .5)).normalized(); n = 11; vs = []; ph = rd.uniform(0, 6); p = h - N * rg * .4
        for a in range(n + 1): t = a / n; q = p + N * rg * (.9 * math.sin(math.pi * min(1, t * 2.2)) + .25 * math.sin(t * 9 + ph)) + g * dai * t; w = rg * (.55 + .45 * math.sin(math.pi * min(1, t * 1.6 + .15))) * (1 - t ** 5); vs += [q - s * w + N * rg * .22 * math.sin(t * 13 + ph), q + N * rg * .10, q + s * w - N * rg * .22 * math.sin(t * 11 + ph)]
        n0 = len(L.v); L.raw(vs, [[a * 3 + k, a * 3 + k + 1, (a + 1) * 3 + k + 1, (a + 1) * 3 + k] for a in range(n) for k in (0, 1)], 0); xg += [x] * (len(L.v) - n0)
    o = c.gan(ten, L, xg, vl, goc=0); cung_tt(o, hoc=.8, lung=.5); return o
def vl_hau(D, ten, sang, toi, reu, u): n = Nut(D, ten); p = _tt(n, 'nghi', True); n.pos = p; a = n.nhieu(p, .8 / u, 4, .65); b = n.nhieu(p, 6 / u, 3, .7); col = n.tron(n.buoc(a, .35, .62), sang, toi); col = n.tron(n.mul(n.buoc(b, .5, .7), .6), col, reu); return n.xong(D, col, .82, noi=b, cao=.05 * u)
def _quai_bien(S_, ten, non, M, vb, vr, vm, vp, rg):
    """Đầu búa rộng, hàm sừng lược, ba mắt mỗi bên. non: thân bơi 30 m; không thì thân đứng 120 m."""
    s = .092 if non else 1.; c = Con(S_, ten, k=.36 if non else 3.4, kc=.085 if non else .95); K = c.K; q = K.them; c.scale = 1.2 if non else 14.; g_ham = 13.; nb0 = Vector((0, -15, 103)); nb = Vector((0, -8.2, 3.0)) if non else nb0; hd = lambda p: nb + (Vector(p) - nb0) * s; pv0 = (0, -17.5, 95.5); mo = lambda p: hd(xoay_ham(p, pv0, g_ham)); f_ = lambda p, e: Vector((p[0] * e, p[1], p[2]))
    if non:
        c.xuong('hip', (0, 4.5, 2.3), (0, 1.5, 2.5)); c.xuong('spine', (0, 1.5, 2.5), (0, -1.5, 2.6), 'hip'); c.xuong('chest', (0, -1.5, 2.6), (0, -4.5, 2.6), 'spine'); NP = [(0, -4.5, 2.6), (0, -6.4, 2.75), tuple(nb)]; TP = [(0, 4.5, 2.3), (0, 7.2, 2.05), (0, 9.9, 1.8), (0, 12.6, 1.6), (0, 15.2, 1.45), (0, 17.6, 1.4)]; BT = [(1.7, -3.4, 1.9), (3.8, -2.0, 1.4), (5.4, .4, 1.1), (6.5, 2.8, .95)]
        q('hip', (0, 4.6, 2.2), (0, 1.5, 2.4), 1.35, 1.95, 1.1); q('spine', (0, 1.5, 2.4), (0, -1.5, 2.45), 1.95, 2.15, 1.12); q('chest', (0, -1.5, 2.45), (0, -4.6, 2.5), 2.15, 1.65, 1.12); q('neck_1', NP[0], NP[1], 1.60, 1.32, 1.1); q('neck_2', NP[1], NP[2], 1.32, 1.18, 1.1)
        for j, (r0, r1) in enumerate(((1.30, .95), (.95, .66), (.66, .44), (.44, .27), (.27, .14))): q(f'tail_{j + 1}', TP[j], TP[j + 1], r0, r1, cung=j > 1)
        for a, b, r0, r1 in (((.3, 16.6, 1.42), (3.3, 19.0, 1.5), .30, .07), ((.3, 17.2, 1.42), (1.6, 18.7, 1.45), .26, .08)): q('tail_5', a, b, r0, r1, doi=True, cung=True)
        q('truoc?_thigh', BT[0], BT[1], .80, .52, doi=True); q('truoc?_shin', BT[1], BT[2], .50, .34, doi=True); q('truoc?_foot', BT[2], BT[3], .33, .10, doi=True, cung=True); q('truoc?_shin', (3.7, -1.6, 1.35), (4.6, 1.7, 1.0), .30, .12, doi=True, cung=True); q('truoc?_foot', (5.2, .6, 1.08), (5.5, 2.9, .95), .22, .07, doi=True, cung=True)
    else:
        c.xuong('hip', (0, 6, 52), (0, 3, 66)); c.xuong('spine', (0, 3, 66), (0, -1, 76), 'hip'); c.xuong('chest', (0, -1, 76), (0, -4, 88), 'spine'); NP = [(0, -4, 88), (0, -9, 97), tuple(nb)]; TP = [(0, 7, 52), (0, 22, 41), (0, 37, 27), (0, 52, 15), (0, 67, 8), (0, 80, 5)]; BT = [(19, -5, 86), (36, -1, 62), (40, -14, 38), (40, -19, 25)]; CH = [(11, 5, 50), (14, -5, 27), (13.5, 7, 8.5), (13.5, -1, 2.4), (13.5, -11, 1.6)]
        for i, e in (('L', 1), ('R', -1)): c.chuoi([f'sau{i}_{n}' for n in ('thigh', 'shin', 'foot', 'toe')], [f_(p, e) for p in CH], 'hip')
        q('hip', (0, 7, 50), (0, 3, 64), 15, 16.5, 1.1); q('spine', (0, 3, 64), (0, -1, 76), 16.5, 18, 1.12); q('chest', (0, 2, 77), (0, -3, 87), 18, 15.5, 1.18); q('chest', (0, 8, 84), (0, 2, 95), 12, 10, 1.3); q('spine', (0, -8, 60), (0, -10, 74), 11, 10.5, 1.15); q('chest', (10, -4, 86), (19, -5, 86), 10.5, 8.5, doi=True); q('neck_1', NP[0], NP[1], 12.5, 11.5, 1.15); q('neck_2', NP[1], NP[2], 11.5, 11, 1.15)
        for j, (r0, r1) in enumerate(((13.5, 10), (10, 7), (7, 4.6), (4.6, 2.8), (2.8, 1.0))): q(f'tail_{j + 1}', TP[j], TP[j + 1], r0, r1, .95, cung=j > 2)
        q('truoc?_thigh', BT[0], BT[1], 8.2, 5.4, doi=True); q('truoc?_shin', BT[1], BT[2], 5.6, 3.9, doi=True); q('truoc?_shin', (36.3, -2, 58), (38, -8, 48), 5.6, 4.6, doi=True); q('truoc?_foot', BT[2], (40, -18, 29), 4.0, 3.6, 1.2, doi=True)
        for dx, dy, dz in ((-4.6, -3, 13), (-1.4, -6, 11), (2.2, -5.5, 11.5), (5.4, -2, 14)): q('truoc?_foot', (40 + dx * .45, -18.5, 29), (40 + dx, -18.5 + dy, dz + 3), 1.9, 1.05, doi=True, cung=True)
        q('sau?_thigh', CH[0], CH[1], 11.5, 7.6, doi=True); q('sau?_shin', CH[1], CH[2], 7.4, 5.2, doi=True); q('sau?_foot', CH[2], CH[3], 5.4, 4.6, 1.2, doi=True)
        for dx, dy in ((-5, -8.5), (0, -11.5), (5, -8.5)): q('sau?_toe', (13.5 + dx * .4, -.5, 3), (13.5 + dx, dy, 2), 3.0, 1.9, doi=True, cung=True)
    c.chuoi('neck', NP, 'chest'); c.xuong('head', nb, hd((0, -42, 102)), 'neck_2'); c.xuong('jaw', hd(pv0), mo((0, -40, 93)), 'head'); c.chuoi('tail', TP, 'hip')
    for i, e in (('L', 1), ('R', -1)): c.chuoi([f'truoc{i}_{n}' for n in ('thigh', 'shin', 'foot')], [f_(p, e) for p in BT], 'chest')
    H = dict(xg='head', cung=True); Q = lambda a, b, r0, r1, w=1., soft=False, **k: q(a=tuple(hd(a)), b=tuple(hd(b)), ra=r0 * s, rb=r1 * s, w=w, **({'xg': 'head'} if soft else H), **k); Q((0, -14, 102), (0, -29, 103.5), 12.5, 10.5, 1.25, True); Q((3, -31, 105.5), (29, -20, 110.5), 8.2, 4.2, 1., doi=True); Q((29, -20, 110.5), (35, -12, 113), 4.2, 1.6, doi=True); Q((0, -36, 103.5), (15, -31, 104.5), 5.6, 4.6, doi=True); Q((0, -12, 113), (0, -31, 113.5), 4.5, 3.0, .8)
    J_ = lambda a, b, r0, r1, w=1., **k: q(a=tuple(mo(a)), b=tuple(mo(b)), ra=r0 * s, rb=r1 * s, w=w, xg='jaw', cung=True, **k); J_((8.5, -18.5, 91.5), (6.0, -37.0, 92.5), 5.0, 3.8, doi=True); J_((0, -20, 89.5), (0, -36.5, 90.5), 5.0, 4.0, 2.0); J_((0, -30, 87), (0, -20, 84), 3.6, 4.5, 1.8)
    es = []
    for (x, y, z), r in (((26.5, -40, 110.6), 1.35), ((20.0, -48, 108.0), 1.0), ((13.5, -52, 106.4), .75)): h = K.cham(tuple(hd((x, y, z))), (0, 1, 0), 80 * s); es.append((h, r * s * (1.15 if non else 1.)))
    [K.tru(tuple(h + Vector((0, -r * .5, 0))), tuple(h + Vector((0, -r * 1.3, 0))), r * 1.22, doi=True) for h, r in es]
    for i, e in (('L', 1), ('R', -1)): h, r = es[0]; mat(c, i, (h.x * e, h.y + r * .28, h.z), (.35 * e, -.93, .05), r, 'head', vp, M, mo=(34, -38))
    L = Luoi(); [L.ell((h.x * e, h.y + r * .28, h.z), (r * 2,) * 3, None, 0, 16, 10) for h, r in es[1:] for e in (1, -1)]; c.gan('mat_phu', L, 'head', vp, goc=0); L = Luoi(); rd = random.Random(3)   # hàm lược: bản sừng treo dưới hàm trên
    for k in range(116):
        t = k / 115 * 2 - 1; x = t * 17.5; y = -37.5 + 15.5 * abs(t) ** 2.2; h = K.cham(tuple(hd((x, y, 92))), (0, 0, 1), 20 * s)
        if h: l = (8.2 - 3.0 * abs(t)) * rd.uniform(.72, 1.12) * s; w = .13 * s; d = 2.6 * s; a = math.atan2(15.5 * 2.2 * abs(t) ** 1.2 * (1 if t > 0 else -1), 17.5); u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0)); z = Vector((0, 0, 1)); h = h + z * .8 * s; L.raw([h - u * w - v * d * .5, h + u * w - v * d * .5, h + u * w + v * d * .5, h - u * w + v * d * .5, h - z * l - u * w * .15 - v * d * .34, h - z * l + u * w * .15 - v * d * .34, h - z * l * .5 + u * w * .5 + v * d * .42, h - z * l * .5 - u * w * .5 + v * d * .42], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 0)
    o = c.gan('ham_luoc', L, 'head', rg, goc=30)
    def nep(P, N): x, y, z = P.T; w = .030 if non else .32; dc = y if non else z; b = bung_(-N[:, 1] if not non else -N[:, 2], .1, .7); r1 = np.sin(x * (7. if non else .75) + .6 * np.sin(dc * (1.1 if non else .11))); return w * r1 * b * ((bung_(z, 48, 56) * bung_(-z, -92, -84)) if not non else bung_(-y, -3, 0) * bung_(y, -7.5, -6.5)) + w * .7 * np.sin(dc * (3.1 if non else .42) + 1.8 * np.sin(x * (.9 if non else .11))) * (1 - b)
    o = c.da(h=.092 if non else .86, tam=34000 if non else 53000, nep=nep, kw=.17 if non else 1.7); o.data.materials.append(M); pv_ = np.array(hd(pv0), F32)
    def mieng(P, N): lo = hd((0, 0, 97.5)).z; tr = (P[:, 1] < hd((0, -20, 0)).y) * bung_(-N[:, 2], .35, .75) * (np.abs(P[:, 0]) < 16 * s) * (P[:, 2] < hd((0, 0, 103)).z) * (P[:, 2] > hd((0, 0, 93)).z); X = P - pv_; a = R(-g_ham); y = X[:, 1] * math.cos(a) - X[:, 2] * math.sin(a); z = X[:, 1] * math.sin(a) + X[:, 2] * math.cos(a); nz = N[:, 1] * math.sin(a) + N[:, 2] * math.cos(a); return np.maximum(tr, (y < -2.5 * s) * (z > -7 * s) * (z < 2.5 * s) * bung_(nz, .3, .7) * (np.abs(P[:, 0]) < 14 * s))
    to_da(c, lung=lambda P, N: np.clip(.5 + .28 * N[:, 2] + (.38 * N[:, 1] if not non else .2 * N[:, 2]), 0, 1), mieng=mieng, vay_to=lambda P, N: np.full(len(P), .45), nhan=lambda P, N: np.full(len(P), .9)); ds, dr = [], []; rd = random.Random(8)
    for k in range(190 if non else 470):
        if non: y = rd.uniform(-7, 9); x = rd.gauss(0, .9); ds.append(((x, y, 9), (0, 0, -1), rd.uniform(.05, .17), 'neck_1' if y < -4.5 else 'chest' if y < -1.5 else 'spine' if y < 1.5 else 'hip' if y < 4.5 else f'tail_{min(5, 1 + int((y - 4.5) / 2.7))}'))
        elif k < 240: z = rd.uniform(46, 100); x = max(-15, min(15, rd.gauss(0, 10))); ds.append(((x, 60, z), (0, -1, 0), rd.uniform(.5, 1.9) ** 1.1, 'hip' if z < 64 else 'spine' if z < 76 else 'chest' if z < 92 else 'neck_1'))
        elif k < 340: x = rd.uniform(-29, 29); y = rd.uniform(-34, -12); ds.append(((x, y, 140), (0, 0, -1), rd.uniform(.4, 1.3), 'head'))
        elif k < 410: z = rd.uniform(50, 94); x = rd.choice((-1, 1)) * rd.uniform(4, 17); ds.append(((x, -70, z), (0, 1, 0), rd.uniform(.4, 1.4), 'hip' if z < 64 else 'spine' if z < 76 else 'chest'))
        else: e = rd.choice((-1, 1)); i = 'L' if e > 0 else 'R'; z = rd.uniform(67, 82) if rd.random() < .6 else rd.uniform(42, 54); ds.append(((e * 70, rd.uniform(-10, 1), z), (-e, 0, 0), rd.uniform(.4, 1.5), f'truoc{i}_thigh' if z > 62 else f'truoc{i}_shin'))
    ham_hau(c, ds, vb)
    for k in range(40 if non else 190):
        if non: y = rd.uniform(-6, 8); e = rd.choice((-1, 1)); dr.append(((e * rd.uniform(.4, 1.6), y, 9), (0, 0, -1), rd.uniform(.9, 2.2), rd.uniform(.07, .14), 'neck_1' if y < -4.5 else 'chest' if y < -1.5 else 'spine' if y < 1.5 else 'hip' if y < 4.5 else f'tail_{min(5, 1 + int((y - 4.5) / 2.7))}'))
        elif k < 52: z = rd.uniform(58, 99); x = max(-15, min(15, rd.gauss(0, 11))); dr.append(((x, 60, z), (0, -1, 0), rd.uniform(9, 26), rd.uniform(.7, 1.5), 'hip' if z < 64 else 'spine' if z < 76 else 'chest' if z < 92 else 'neck_1'))
        elif k < 76: e = rd.choice((-1, 1)); t = rd.random(); dr.append(((e * (6 + 8 * t), rd.uniform(-3, 5), 130), (0, 0, -1), rd.uniform(5, 11), rd.uniform(.6, 1.2), 'chest'))
        elif k < 116: x = rd.uniform(-32, 32); dr.append(((x, -70, 109 + abs(x) * .05), (0, 1, 0), rd.uniform(5, 15), rd.uniform(.35, .8), 'head'))
        elif k < 160: z = rd.uniform(66, 95); x = rd.choice((-1, 1)) * rd.uniform(5, 15); dr.append(((x, -70, z), (0, 1, 0), rd.uniform(9, 24), rd.uniform(.5, 1.2), 'spine' if z < 76 else 'chest'))
        else: e = rd.choice((-1, 1)); i = 'L' if e > 0 else 'R'; z = rd.uniform(68, 80) if rd.random() < .6 else rd.uniform(44, 53); dr.append(((e * 70, rd.uniform(-9, 1), z), (-e, 0, 0), rd.uniform(3.5, 7.5), rd.uniform(.45, .9), f'truoc{i}_thigh' if z > 62 else f'truoc{i}_shin'))
    rong(c, dr, vr, nga=(0, .75, -.35) if non else (0, .10, -1)); c.g_ham = g_ham; return c
def luong_sang(S_, ten, dai, r, sang, mau=(1, .85, .58), r0=0.):
    """Luồng sáng giả sương: nón trong suốt phát sáng mờ dần theo chiều dài, chĩa về -Z."""
    n = 32; vs = [(math.cos(k * math.tau / n) * q, math.sin(k * math.tau / n) * q, z) for q, z in ((max(r0, .01), 0.), (r, -dai)) for k in range(n)]; me = bpy.data.meshes.new(f'{S_.ma}_xem_{ten}'); me.from_pydata(vs, [], [[k, (k + 1) % n, n + (k + 1) % n, n + k] for k in range(n)]); me.polygons.foreach_set('use_smooth', [True] * n); m = bpy.data.materials.get(f'{S_.ma}_luong_sang') or bpy.data.materials.new(f'{S_.ma}_luong_sang')
    if not m.use_nodes:
        m.use_nodes = True; T, K = m.node_tree.nodes, m.node_tree.links; T.clear(); tc = T.new('ShaderNodeTexCoord'); sp = T.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Object'], sp.inputs[0]); mr = T.new('ShaderNodeMapRange'); K.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = -dai; mr.inputs[3].default_value = sang; mr.inputs[4].default_value = .0; lw = T.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; mu = T.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; iv = T.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.; K.new(lw.outputs['Facing'], iv.inputs[1]); K.new(mr.outputs[0], mu.inputs[0]); K.new(iv.outputs[0], mu.inputs[1]); tr = T.new('ShaderNodeBsdfTransparent'); em_ = T.new('ShaderNodeEmission'); em_.inputs[0].default_value = (*mau, 1); em_.inputs[1].default_value = 1.; ms = T.new('ShaderNodeMixShader'); K.new(mu.outputs[0], ms.inputs[0]); K.new(tr.outputs[0], ms.inputs[1]); K.new(em_.outputs[0], ms.inputs[2]); ou = T.new('ShaderNodeOutputMaterial'); K.new(ms.outputs[0], ou.inputs[0])
    me.materials.append(m); o = bpy.data.objects.new(me.name, me); o.visible_shadow = False; S_.san.objects.link(o); return o
def m009(S_):
    kw = dict(cao_bun=.01, bun=(.075, .085, .050), nham=.36, mieng=(.105, .080, .072)); M1 = vl_da(S_, 'da_lon', (.020, .040, .034), (.050, .088, .066), (.150, .185, .125), (.012, .022, .018), vay=1.15, to=3.4, u=55., nhan=1.6, nut=.42, **kw); M2 = vl_da(S_, 'da_non', (.036, .066, .054), (.085, .130, .098), (.24, .27, .185), (.020, .034, .028), vay=.10, to=.30, u=6., nhan=1.1, nut=.36, **kw); vm = vl_mat(S_, 'mat', (.62, .80, .28), khe=False, sang=1.6); vp = S_.don('mat_phu', (.40, .55, .16), .2); b = vp.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.62, .85, .25, 1); b.inputs['Emission Strength'].default_value = .55; rg = vl_hau(S_, 'sung_luoc', (.20, .175, .115), (.085, .070, .045), (.050, .062, .035), 6.)
    lon = _quai_bien(S_, 'SV-009_lon', False, M1, vl_hau(S_, 'hau_lon', (.40, .38, .31), (.20, .19, .15), (.085, .105, .055), 5.), vl_hau(S_, 'rong_lon', (.050, .072, .020), (.095, .070, .022), (.030, .045, .014), 6.), vm, vp, rg); non = _quai_bien(S_, 'SV-009_non', True, M2, vl_hau(S_, 'hau_non', (.42, .40, .33), (.22, .21, .16), (.09, .11, .06), .5), vl_hau(S_, 'rong_non', (.055, .080, .022), (.10, .075, .024), (.032, .048, .015), .6), vm, vp, rg)
    gi = S_.don('thep_gi', (.155, .058, .026), .86, .35); L = Luoi(); xg = []; rd = random.Random(5); vo = lon.K   # mảnh vỏ tàu gỉ và xích mắc trên vai
    for P, d, x, sz in (((-21, 60, 88), (0, -1, 0), 'chest', (13, 1.0, 9)), ((9, 60, 70), (0, -1, 0), 'spine', (10, .9, 12)), ((-27, -6, 140), (0, 0, -1), 'truocR_thigh', (8, 11, .9))):
        h = vo.cham(P, d, 200); n0 = len(L.v); ro = Matrix.Rotation(R(rd.uniform(-25, 25)), 3, 'Y') @ Matrix.Rotation(R(rd.uniform(-14, 14)), 3, 'X'); h and [L.box(tuple(h + ro @ Vector(q)), z, .12, 1, ro, 0) for q, z in [((0, 0, 0), sz)] + [((sz[0] * (k / 4 - .5), (.9 if sz[1] < 2 else 0), (0 if sz[1] < 2 else .9)), (.6, 1.4 if sz[1] < 2 else sz[1] * .95, sz[2] * .95 if sz[1] < 2 else 1.4)) for k in range(5)]]; xg += [x] * (len(L.v) - n0)
    for k in range(20): t = k / 19; x_ = -20 + 27 * t; z_ = 90 - 15 * math.sin(math.pi * t); h_ = vo.cham((x_, -70, z_), (0, 1, 0), 200); p = (h_ or Vector((x_, -21, z_))) + Vector((0, -.75, 0)); n0 = len(L.v); g = math.atan2(-15 * math.pi * math.cos(math.pi * t) / 27, 1); ro = Matrix.Rotation(-g, 3, 'Y') @ Matrix.Rotation(R(90 * (k % 2)), 3, 'X'); L.tube([p + ro @ Vector((1.35 * math.cos(a * math.tau / 12), .72 * math.sin(a * math.tau / 12), 0)) for a in range(12)], .26, 7, 0, closed=True); xg += ['chest'] * (len(L.v) - n0)
    lon.gan('sat_vun', L, xg, gi, goc=35)
    for c in (lon, non): c.dung_xuong()
    lon.dat = {i: (f'sau{i}_foot', lon.B[f'sau{i}_toe'][0]) for i in 'LR'}; lon.truot = {}; non.truot = {}; sm = math.sin; tau = math.tau; N = 120; PH = dict(L=.10, R=.60); a = dict(u=52., sx=.05, sz=.018, p0=2., yaw=5., roll=2.6, got=14., got2=10., ngon=20, mui=1.1, duoi=3.2, ham_mo=13., tay=11., khuyu=.035, gat_co=1.6, hep=.18, tho=.18)
    b1 = Buoc(N, lambda t: .235 * (1 - em((t - 3.2) / 1.2)), lambda t: 62., .66, 11 / 52, PH); d_ = lambda bu, ax, x: (lambda f: dang_2chan(lon, bu, f, ax, x)); A1 = lon.dien('clip', N, d_(b1, a, lambda t: dict(quay=26 * xung(t, .7, 1.7, 2.3, 3.2), gam=.62 * xung(t, 2.9, 3.6, 4.4, 5.2), ham=22 * xung(t, 3.0, 3.6, 4.4, 5.0), rung=.35 * xung(t, 3.4, 3.7, 4.2, 4.6), chop=xung(t, 1.2, 1.3, 1.4, 1.6)))); do_truot(lon, 'loi_quay_gam')
    b2 = Buoc(72, lambda t: .46, lambda t: 78., .56, 14 / 52, PH); a2 = dict(a, p0=7., yaw=7., khuyu=.09, tay=18., got2=14.); A2 = lon.dien('chay', 72, d_(b2, a2, lambda t: dict(ham=6))); do_truot(lon, 'chay'); b3 = Buoc(96, lambda t: 1e-5, lambda t: 1., .66, .1, PH)
    QT = [Vector(a).rotation_difference(Vector(b)).to_matrix() for a, b in (((17, 4, -24), (19, -21, -8)), ((4, -13, -24), (-15, -19, 13)), ((0, -5, -13), (-17, -4, 17)))]   # hướng cánh tay, cẳng tay, bàn tay khi che mặt
    def so_den(f):   # đèn chiếu vào mặt: ngửa, quay đi, nhắm mắt, giơ tay che
        t = f / FPS; k = xung(t, .8, 2.7, 3.4, 5.); vt, D = dang_2chan(lon, b3, f, a, lambda t: dict(quay=-14 + 14 * em((t - .7) / .3) + 44 * k, hit=.55 * k, ham=12 * xung(t, .85, 1.4, 2.2, 2.9), chop=1.25 * xung(t, .75, 1.25, 3.4, 5.), lac=-10 * k, rung=.35 * xung(t, 2.4, 2.8, 3.4, 4.), duoi=8 * k)); W = D['chest']; s_ = lambda A, B: A.to_quaternion().slerp(B.to_quaternion(), k).to_matrix(); D['truocL_thigh'] = s_(D['truocL_thigh'], W @ QT[0]); D['truocL_shin'] = s_(D['truocL_shin'], W @ QT[1]); D['truocL_foot'] = s_(D['truocL_foot'], W @ QT[2]); D['truocR_thigh'] = s_(D['truocR_thigh'], W @ E(-24, 6, 14)); return vt, D
    A3 = lon.dien('so_den', 96, so_den); lon.truot = {}
    def boi(f):   # con non: lặn ngụp, trồi đầu, kêu
        t = f / FPS; w = tau * .55 * t; k = xung(t, .9, 1.6, 2.5, 3.2); D = {'hip': E(-3 * sm(w), 3 * sm(w * .7))}; D['spine'] = E(-5 * sm(w + .6) - 4 * k, 3 * sm(w * .7 + .5)); D['chest'] = E(-6 * sm(w + 1.1) - 10 * k, 4 * sm(w * .7 + .9)); D['neck_1'] = E(-5 * sm(w + 1.5) - 19 * k, 4 * sm(w * .7 + 1.2) + 10 * k); D['neck_2'] = E(-3 * sm(w + 1.8) - 23 * k, 5 * sm(w * .7 + 1.4) + 20 * k); D['head'] = E(-2 * sm(w + 2.) - 13 * k, 5 * sm(w * .7 + 1.5) + 26 * k, 6 * k); D['jaw'] = D['head'] @ E(2 - 13. + 20 * xung(t, 1.4, 1.7, 2.3, 2.7))
        for j in range(5): D[f'tail_{j + 1}'] = E((8 + 5 * j) * sm(w - .6 * (j + 1)))
        for i, e in (('L', 1), ('R', -1)): z = sm(w - .4); D[f'truoc{i}_thigh'] = D['chest'] @ E(10 * z, 12 * e * z, -16 * e * z); D[f'truoc{i}_shin'] = D['chest'] @ E(16 * sm(w - .8), 14 * e * z, -26 * e * sm(w - .8)); D[f'truoc{i}_foot'] = D['chest'] @ E(20 * sm(w - 1.2), 14 * e * z, -34 * e * sm(w - 1.2))
        import do_sv; [do_sv.chop(non, D, i, xung(t, .5, .54, .6, .68) + xung(t, 2.8, 2.85, 2.9, 3.)) for i in 'LR']; return Vector((0, 4.5 - 6.5 * t, 2.3 + zn - 1.15 + .45 * sm(w - .5) - .75 * k)), D
    zn = 17.; A4 = non.dien('boi', 72, boi); C = san_bien(S_, zn, (.30, .335, .30), (.050, .085, .095), (15, 48, 2.7, (1, .74, .52)), N=N); da = vl_hau(S_, 'da_bien', (.13, .135, .115), (.055, .060, .050), (.045, .065, .030), 4.); L = Luoi(); HD = Vector((56, -84, 0)); rd = random.Random(12)
    for k in range(26): vs, fs = khoi_da(rd, (rd.uniform(3, 8), rd.uniform(3, 8), rd.uniform(3, 6))); an = rd.uniform(0, 6.3); rr = rd.uniform(0, 11); L.raw([v + HD + Vector((math.cos(an) * rr, math.sin(an) * rr, zn - .5 + rd.uniform(-1, 1.4) * (1 - rr / 14))) for v in vs], fs, 0)
    L.cyl(tuple(HD + Vector((0, 0, zn + 14))), 3.7, 25, k=1); L.cyl(tuple(HD + Vector((0, 0, zn + 19))), 3.78, 4, k=2); L.cyl(tuple(HD + Vector((0, 0, zn + 9))), 3.78, 4, k=2); L.cyl(tuple(HD + Vector((0, 0, zn + 27))), 4.8, .8, k=2); L.cyl(tuple(HD + Vector((0, 0, zn + 29))), 2.4, 3.6, k=3); L.cyl(tuple(HD + Vector((0, 0, zn + 31.4))), 3.0, 1.2, k=2); den_ = S_.don('kinh_den', (1, .85, .55), .3); b = den_.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .80, .48, 1); b.inputs['Emission Strength'].default_value = 9.
    me = bpy.data.meshes.new('SV-009_xem_hai_dang'); me.from_pydata([tuple(v) for v in L.v], [], L.f); [me.materials.append(m) for m in (da, S_.don('voi_trang', (.48, .47, .41), .85), gi, den_)]; [setattr(p, 'material_index', k or 0) for p, k in zip(me.polygons, L.k)]; tt(me, 'nghi', np.array([tuple(v) for v in L.v], F32)); C.objects.link(bpy.data.objects.new(me.name, me)); goc = HD + Vector((0, 0, zn + 29)); dich = Vector((0, -36, 107)); l = bpy.data.lights.new('SV-009_xem_den_pha', 'SPOT'); l.energy = 9e6; l.color = (1, .88, .66); l.spot_size = R(17); l.spot_blend = .5; l.shadow_soft_size = 1.; dp = bpy.data.objects.new(l.name, l); C.objects.link(dp); dp.location = goc
    ls = luong_sang(S_, 'luong_sang', 135, 15, .30); ls.location = goc
    y = lambda f: -float(b1.quang[min(f, N - 1)])
    def cam1(f): t = f / 119; k = em((t - .45) / .4); return Vector((96., -205 + y(f) * .5, zn + 5)).lerp(Vector((66., -190 + y(f) * .5, zn + 7)), k), Vector((4, y(f) * .75, 62)).lerp(Vector((3, y(f) * .85 - 8, 80)), k), 26 + 5 * k
    def cam2(f): return Vector((118., -188., zn + 9)), Vector((18, -30, 66)), 25
    def cam3(f): y_ = -6.5 * f / FPS; return Vector((15.5, y_ - 24.5, zn + 3.6)), Vector((0, y_ - 2.0, zn + 1.4)), 30
    def dc(t, f):
        n_ = t in ('goc-04.png', 'boi-con-non.mp4') or t[:3] == 'c2-'; s_ = t in ('goc-02.png', 'so-den.mp4') or t[:3] == 'c1-'; [setattr(o, 'hide_render', n_) for o in [lon.o] + lon.phu]; [setattr(o, 'hide_render', not n_) for o in [non.o] + non.phu]; k = em(((f - 1) / FPS - .15) / .6); h = (dich - goc).normalized(); xa = (Vector((-150, -260, 60)) - goc).normalized(); d = (xa * (1 - k) + h * k).normalized(); q = d.to_track_quat('-Z', 'Y').to_euler(); dp.rotation_euler = q; ls.rotation_euler = q; dp.hide_render = ls.hide_render = not s_; vp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .55 * (1 - .9 * k * s_); [setattr(o, 'hide_viewport', n_) for o in [lon.o] + lon.phu]; [setattr(o, 'hide_viewport', not n_) for o in [non.o] + non.phu]; S_.den[0].rotation_euler.z = R(48 if t != 'goc-03.png' else -118); md = S_.bien.modifiers['song']; md.wave_scale = .55 if n_ else 3.2; md.spatial_size = 60 if n_ else 220; w = 60 if n_ else 220; S_.bien.location = (-w * 2.5, -w * 2.5 + (-10 if n_ else 0), zn); S_.bien_xa.location.z = 1.4 if n_ else 0.
    A = {lon: A1}; y0 = y(28); yk = y(96)
    return dict(anh=[('preview.png', A, 29, (92., -202 + y0 * .5, zn + 5), (4, y0 * .75, 63), 26), ('goc-02.png', {lon: A3}, 70, (112., -186., zn + 9), (18, -30, 68), 26), ('goc-03.png', A, 60, (-150., 128., 74), (0, y(59) + 4, 62), 27), ('goc-04.png', {non: A4}, 50, (14., -6.5 * 49 / 24 - 23., zn + 3.4), (0, -6.5 * 49 / 24 - 2.5, zn + 1.7), 31), ('can-canh.png', A, 98, (48., yk - 128, 92), (3, yk - 26, 104), 48)], clip=[('dong-tac.mp4', A, N, cam1), ('so-den.mp4', {lon: A3}, 96, cam2), ('boi-con-non.mp4', {non: A4}, 72, cam3)], note=['Rong bám cứng theo xương, chưa mô phỏng vải.', 'Bọt nước quanh chân và nước chảy từ người để phần kỹ xảo làm.', 'Da dùng gồ bề mặt thủ tục, chưa nướng ra ảnh.'], them=dc)

# ---------------------------------------------------------------- SV-010
def khung_tt(d, n):
    """Khung (cạnh, dọc, bụng) theo hướng đốt và hướng mặt giác bám."""
    d = d.normalized(); n = n - d * n.dot(d); n = n.normalized() if n.length > 1e-4 else d.orthogonal().normalized(); b = d.cross(n); return Matrix((b, d, n)).transposed()
def theo_duong(c, D, T, Q, In, in0=Vector((0, 0, -1))):
    """Đặt chuỗi xương T đi theo đường gấp khúc Q (điểm dày) với hướng mặt trong In."""
    p = Q[0]; j = 0; n = len(Q)
    for b in T:
        h, t, _ = c.B[b]; l = (t - h).length; j0 = j
        while j < n - 1 and (Q[j + 1] - p).length < l: j += 1
        if j < n - 1: a_, b_ = Q[j], Q[j + 1]; u = b_ - a_; w = a_ - p; A = u.dot(u); B = 2 * u.dot(w); C = w.dot(w) - l * l; k = (-B + math.sqrt(max(0, B * B - 4 * A * C))) / (2 * A); q = a_ + u * min(1, max(0, k))
        else: q = p + (Q[-1] - Q[-2]).normalized() * l
        d = q - p; D[b] = khung_tt(d, In[min(n - 1, (j0 + j) // 2)]) @ khung_tt(t - h, in0).transposed(); p = p + d.normalized() * l
def duong_quan(H0, d0, in0, C2, R_, z0, th0, sg, La, Lw, buoc, rv, L, duoi, ds=.6):
    """Đường vòi: từ gốc tới cột (độ dài La giữ nguyên nên vòng quấn không trượt), quấn Lw mét, rồi đuôi tự do."""
    rr = R_ + rv(La) * .96; C = Vector((C2[0] + rr * math.cos(th0), C2[1] + rr * math.sin(th0), z0)); g = math.atan(buoc / (math.tau * rr)); T0 = Vector((-sg * math.sin(th0) * math.cos(g), sg * math.cos(th0) * math.cos(g), math.sin(g))); n = 44
    def her(m): return [H0 * (2 * t ** 3 - 3 * t * t + 1) + d0 * m * (t ** 3 - 2 * t * t + t) + C * (3 * t * t - 2 * t ** 3) + T0 * m * (t ** 3 - t * t) for t in (k / n for k in range(n + 1))]
    dai = lambda P: sum((b - a).length for a, b in zip(P, P[1:])); lo, hi = 2., 160.
    for _ in range(16):
        m = (lo + hi) / 2
        if dai(her(m)) < La: lo = m
        else: hi = m
    P = her(lo); tr = Vector((-math.cos(th0), -math.sin(th0), 0)); In = [in0.lerp(tr, em(k / n)) for k in range(n + 1)]; th = th0; z = z0; s = La; q = 0.
    while q < Lw: rr = R_ + rv(s) * .96; th += sg * ds * math.cos(g) / rr; z += ds * math.sin(g); s += ds; q += ds; P.append(Vector((C2[0] + rr * math.cos(th), C2[1] + rr * math.sin(th), z))); In.append(Vector((-math.cos(th), -math.sin(th), 0)))
    az = th + sg * math.pi / 2; el = g; q = 0.; p = P[-1]
    while s < L + 4: k, e_ = duoi(q); w = em(q / 9.); az += sg * ds * ((1 - w) / rr + w * k); el = g * (1 - w) + w * e_; p = p + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * ds; P.append(p); In.append(Vector((-sg * math.sin(az), sg * math.cos(az), 0))); s += ds; q += ds
    return P, In
def duong_tu_do(H0, az, el, L, ds=.8):
    """Đường vòi thả: hướng (az, el) theo tỉ lệ chiều dài; mặt giác bám luôn ở phía bụng của đường cong."""
    P = [H0.copy()]; In = []; p = H0.copy()
    for k in range(int(L / ds) + 6): u = min(1.15, k * ds / L); a, e_ = az(u), el(u); p = p + Vector((math.cos(a) * math.cos(e_), math.sin(a) * math.cos(e_), math.sin(e_))) * ds; P.append(p); In.append(Vector((math.cos(a) * math.sin(e_), math.sin(a) * math.sin(e_), -math.cos(e_))))
    return P, In + [In[-1]]
def nuoc_duc(S_, day, tren, bat=9., sau=150.):
    """Nước đục: lớp nền chỉ có trời nước, trộn theo lớp sương khoảng cách ở khâu ghép hình."""
    sc = S_.sc; W = bpy.data.worlds.new(f'{S_.ma}_nuoc_duc'); W.use_nodes = True; T, K = W.node_tree.nodes, W.node_tree.links; T.clear(); tc = T.new('ShaderNodeTexCoord'); sp = T.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'], sp.inputs[0]); mr = T.new('ShaderNodeMapRange'); K.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -.8; mr.inputs[2].default_value = 1.; rp = T.new('ShaderNodeValToRGB'); K.new(mr.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = .10, (*day, 1); e[1].position, e[1].color = .92, (*tren, 1); q = e.new(.52); q.color = (*[a * .62 + b * .38 for a, b in zip(day, tren)], 1); bg = T.new('ShaderNodeBackground'); K.new(rp.outputs[0], bg.inputs[0]); o = T.new('ShaderNodeOutputWorld'); K.new(bg.outputs[0], o.inputs[0]); W.mist_settings.start = bat; W.mist_settings.depth = sau; W.mist_settings.falloff = 'INVERSE_QUADRATIC'
    v1 = sc.view_layers[0]; v1.use_pass_mist = True; v2 = sc.view_layers.new('nen_nuoc'); [setattr(l, 'exclude', True) for l in v2.layer_collection.children]; sc.use_nodes = True; T, K = sc.node_tree.nodes, sc.node_tree.links; T.clear(); a = T.new('CompositorNodeRLayers'); a.layer = v1.name; b = T.new('CompositorNodeRLayers'); b.layer = v2.name; m = T.new('CompositorNodeMixRGB'); K.new(a.outputs['Mist'], m.inputs[0]); K.new(a.outputs['Image'], m.inputs[1]); K.new(b.outputs['Image'], m.inputs[2]); o = T.new('CompositorNodeComposite'); K.new(m.outputs[0], o.inputs[0]); sc.render.use_compositing = True; S_.lop_nuoc = v2; S_.troi_nuoc = W
    def bat_(duoi): v2.use = duoi; sc.use_nodes = duoi; sc.world = W if duoi else S_.troi_tren
    return bat_
def m010(S_):
    c = Con(S_, 'SV-010', k=2.6, kc=.55); K = c.K; K.kx = 2.0; q = K.them; c.scale = 14.; L_ = 78.; NV = 22; rv = lambda s: 4.5 * max(0, 1 - s / L_) ** 1.10 + .62; w = [1.55 - .95 * k / (NV - 1) for k in range(NV)]; dl = [x * L_ / sum(w) for x in w]
    dz = 4.5; c.xuong('dau', (0, -4, 12 + dz), (0, 8, 14 + dz)); c.chuoi('ao', [(0, 8, 14 + dz), (0, 20, 19 + dz), (0, 32, 24 + dz), (0, 43, 27 + dz)], 'dau'); TH = [R(-90 + 22.5 + 45 * i) for i in range(8)]; TV = []; TRUC = []
    for i, th in enumerate(TH):
        P = [Vector((math.cos(th) * 8, math.sin(th) * 8, 7.2 + dz))]; s = 0.
        for k in range(NV): s += dl[k]; u = s / L_; a = th + (1 if i % 2 else -1) * (.10 + .34 * u * u) + .10 * math.sin(u * 5 + i); z = max(rv(s) * 1.05 + .85, 7.2 + dz - .36 * s); d = Vector((math.cos(a), math.sin(a), 0)); f = z - P[-1].z; P.append(P[-1] + d * math.sqrt(max(.1, dl[k] ** 2 - f * f)) + Vector((0, 0, f)))
        TV.append(c.chuoi(f'voi{i + 1}', P, 'dau')); TRUC.append(P); s = 0.
        for k in range(NV): q(TV[i][k], P[k], P[k + 1], rv(s), rv(s + dl[k]), cung=True); s += dl[k]
    q_ = q; nang_ = lambda p: (p[0], p[1], p[2] + dz); q = lambda x, a, b, *r, **k: q_(x, nang_(a), nang_(b), *r, **k)   # thân cao hơn đáy để gốc vòi không chìm
    q('dau', (0, -3, 10.5), (0, 6, 13), 9.6, 9.6, 1.1); q('dau', (0, -8.5, 17), (0, 3, 20), 7.2, 8.6, 1.32); q('dau', (5.5, -12, 18.5), (10.5, -8, 21), 3.0, 2.6, doi=True); q('ao_1', (0, 8, 14.5), (0, 20, 19.5), 9.2, 11.6, 1.12); q('ao_2', (0, 20, 19.5), (0, 32, 24), 11.6, 9.4, 1.12); q('ao_3', (0, 32, 24), (0, 43, 27), 9.2, 3.2, 1.05)
    q('dau', (4.0, -13.5, 23.5), (12.5, -8.5, 25.5), 2.3, 1.7, doi=True, cung=True); q('dau', (12.5, -8.5, 25.5), (18.0, 0, 29.5), 1.8, .5, doi=True, cung=True); q('ao_2', (9, 18, 22), (19, 30, 25), 3.4, .9, .6, doi=True, cung=True); q('ao_3', (6, 31, 25), (14, 43, 28), 2.8, .7, .6, doi=True, cung=True); q('dau', (7, 6, 7.5), (11, 13, 7), 2.6, 1.9)
    for k in range(9): y = 1 + 4.7 * k; z = 21.5 + (y * .62 if y < 20 else 12.4 + (y - 20) * .36) - .018 * max(0, y - 24) ** 2; x = 'dau' if y < 8 else 'ao_1' if y < 20 else 'ao_2' if y < 32 else 'ao_3'; r = 3.1 - .2 * abs(k - 4); q(x, (0, y - 2, z - 1.4), (0, y + 4.6, z + 2.0), r, .7, 1.5, cung=True)   # gờ giáp lưng chồng nhau
    kw = dict(cao_bun=.01, bun=(.06, .07, .04), nham=.40, mieng=(.17, .14, .11)); M = vl_da(S_, 'da', (.034, .040, .026), (.085, .070, .046), (.21, .185, .135), (.014, .018, .012), vay=.55, to=1.5, u=50., nhan=1.2, nut=.32, **kw); vm = vl_mat(S_, 'mat', (.75, .46, .08), khe=True, trang=(.09, .06, .03), sang=.9)
    MT = {}
    for x, y, z, r, ten in ((11.4, -40, 20.6 + dz, 1.9, ''), (17.6, -20, 20.5 + dz, 1.05, '2')):
        for i, e in (('L', 1), ('R', -1)):
            h = K.cham((x * .72, y, z), (0, 1, 0), 80) if not ten else K.cham((60, -4.5, z), (-1, 0, 0), 80); wd = Vector((.42 * e, -.88, .20)) if not ten else Vector((.93 * e, -.36, .05)); MT[i + ten] = (Vector((h.x * e, h.y, h.z)), wd.normalized()); i == 'L' and K.tru(tuple(h + Vector((0, -r * .5, 0)) if not ten else h + Vector((r * .5, 0, 0))), tuple(h + Vector((0, -r * 1.4, 0)) if not ten else h + Vector((r * 1.4, 0, 0))), r * 1.2, doi=True); mat(c, i + ten, tuple(Vector((h.x * e, h.y, h.z)) - wd * r * .3), tuple(wd), r, 'dau', vm, M, mo=(24, -26))
    gi = [np.array([p[:] for p in P], F32) for P in TRUC]
    def nep(P, N):   # vòng cơ quanh vòi + nếp dọc trên áo
        r = np.hypot(P[:, 0], P[:, 1]); vo = bung_(r, 12, 17) * bung_(-P[:, 2], -9.5 - dz, -6.5 - dz); ao = bung_(P[:, 1], 6, 12) * bung_(P[:, 2], 9 + dz, 13 + dz); a = np.arctan2(P[:, 0], P[:, 2] - 14 - dz - P[:, 1] * .3); return (.13 * np.sin(r * 3.1 + .7 * np.sin(r * .43)) * np.clip((86 - r) / 60, .15, 1) * (.4 + .6 * np.clip(N[:, 2] + .5, 0, 1))) * vo + ao * (.22 * np.sin(a * 17 + 1.6 * np.sin(P[:, 1] * .33)) + .10 * np.sin(P[:, 1] * 1.9 + 2 * np.sin(a * 3)))
    o = c.da(h=.62, tam=72000, nep=nep, kw=1.5); o.data.materials.append(M); to_da(c, lung=lambda P, N: np.clip(.52 + .50 * N[:, 2], 0, 1), mieng=lambda P, N: (N[:, 2] < -.6) * (P[:, 2] < 6 + dz) * .6, vay_to=lambda P, N: np.clip((P[:, 2] - 9 - dz) / 8, .1, .8), nhan=lambda P, N: np.full(len(P), .85))
    L = Luoi(); xg = []; rd = random.Random(4)   # giác bám hai hàng dưới bụng vòi
    for i, P in enumerate(TRUC):
        s = 3.5; hang = 0
        while s < L_ - 5:
            t = s; k = 0
            while k < NV - 1 and t > dl[k]: t -= dl[k]; k += 1
            a_, b_ = P[k], P[k + 1]; d = (b_ - a_).normalized(); sd = d.cross(Vector((0, 0, 1))).normalized(); r = rv(s); ax = a_ + (b_ - a_) * (t / dl[k])
            for e in (1, -1):
                h = K.cham(tuple(ax + sd * e * r * .42 + d * (.35 * r if e > 0 else 0) - Vector((0, 0, r * 2.2))), (0, 0, 1), r * 3)
                if not h: continue
                N = Vector(K.grad(np.array([h], F32), .3)[0]).normalized(); A = N.orthogonal().normalized(); B = N.cross(A); m = 9; n0 = len(L.v); g = r * .33; L.raw([h + (A * math.cos(math.tau * j / m) + B * math.sin(math.tau * j / m)) * g * rr + N * g * z for rr, z in ((.72, -.2), (1.02, .34), (.86, .50), (.42, .10)) for j in range(m)], [[a * m + j, a * m + (j + 1) % m, (a + 1) * m + (j + 1) % m, (a + 1) * m + j] for a in range(3) for j in range(m)] + [[3 * m + j for j in range(m)]], 0); xg += [TV[i][k]] * (len(L.v) - n0)
            s += r * 1.05
    o = c.gan('giac_bam', L, xg, S_.don('giac_bam', (.27, .20, .14), .45), goc=0); L = Luoi(); L.lathe([(2.5, 4.6), (2.3, 2.8), (1.5, 1.2), (.05, -.2)], (0, -.6, dz), n=16, k=0); c.gan('mo_sung', L, 'dau', S_.don('sung_toi', (.020, .017, .014), .35), goc=50); c.dung_xuong(); zn = 70.; sm = math.sin; tau = math.tau; N = 120
    S_.do['vong_quan'] = {}
    CT = {'A': (-17., -27.), 'B': (17., -27.), 'C': (-17., -61.), 'D': (17., -61.)}; RC = 1.75; G0 = {i: (c.B[TV[i][0]][0], Vector((math.cos(TH[i]), math.sin(TH[i]), -.10)).normalized()) for i in range(8)}
    def goc_voi(vt, W, i): h, d = G0[i]; return vt + W @ (h - c.B['dau'][0]), W @ d, W @ Vector((0, 0, -1))
    def than(t, z, ng, lac=1.): p = tau * .16 * t; vt = Vector((.5 * lac * sm(p), .4 * lac * sm(p * .7 + 1), z + .55 * sm(p + .6))); W = E(ng + 1.6 * sm(p), 1.5 * sm(p * .6), 1.8 * lac * sm(p * .5)); D = {'dau': W}; D['ao_1'] = W @ E(2.2 * sm(p - .5), 1.5 * sm(p * .6 - .4), 0); D['ao_2'] = D['ao_1'] @ E(2.8 * sm(p - .9), 2 * sm(p * .6 - .8), 0); D['ao_3'] = D['ao_2'] @ E(3.4 * sm(p - 1.4), 2.5 * sm(p * .6 - 1.2), 0); return vt, D
    def tha(i, t, e0, e1, uon, bd=1., f=.13): ph = i * 1.7; th = TH[i]; return (lambda u: th + bd * (.50 * u * sm(tau * (.75 * u - f * t) + ph) + uon * u ** 3)), (lambda u: e0 + e1 * u + bd * .42 * u * sm(tau * (.9 * u - f * 1.2 * t) + ph * .7))
    def quan(f):   # hai vòi quấn chân giàn, một vòi vươn khỏi nước, còn lại đảo dưới sâu
        t = f / FPS; vt, D = than(t, 47.5, 24.); W = D['dau']
        H, d, n = goc_voi(vt, W, 0); si = .6 * sm(tau * .3 * t); P, In = duong_quan(H, d, n, CT['B'], RC, zn - 3.5, R(200), 1, 34., 38. + si, 7.6, rv, L_, lambda q: (.05 + .05 * sm(q * .22 - t * 1.1), .35 + .35 * sm(q * .16 - t * .9))); theo_duong(c, D, TV[0], P, In)
        H, d, n = goc_voi(vt, W, 7); Lw = 3 + 34 * em((t - .4) / 4.0); P, In = duong_quan(H, d, n, CT['A'], RC, zn - 3.0, R(-20), -1, 34., Lw, 7.4, rv, L_, lambda q: (.045 + .07 * sm(q * .20 - t * 1.4), .30 + .42 * sm(q * .15 - t * 1.0))); theo_duong(c, D, TV[7], P, In)
        H, d, n = goc_voi(vt, W, 1); az = lambda u: TH[1] + .25 * sm(tau * (.5 * u - .1 * t)) + .5 * u * u; el = lambda u: R(28) + R(75) * em(u * 2.2) + R(95) * em((u - .42) / .6) + .22 * u * sm(tau * (.8 * u - .22 * t)); P, In = duong_tu_do(H, az, el, L_); theo_duong(c, D, TV[1], P, In)
        H, d, n = goc_voi(vt, W, 6); az = lambda u: TH[6] - .30 * sm(tau * (.5 * u - .1 * t) + 1) - .7 * u * u; el = lambda u: R(35) + R(30) * em(u * 3) - R(118) * em((u - .30) / .42) + .15 * u * sm(tau * (.8 * u - .18 * t)); P, In = duong_tu_do(H, az, el, L_); theo_duong(c, D, TV[6], P, In)
        for i in (2, 3, 4, 5): H, d, n = goc_voi(vt, W, i); az, el = tha(i, t, -.45, -.25 + .5 * (i % 2), .9 * (1 if i % 2 else -1)); P, In = duong_tu_do(H, az, el, L_); theo_duong(c, D, TV[i], P, In)
        import do_sv; [do_sv.chop(c, D, i, xung(t, 1.6, 1.75, 1.85, 2.1) + xung(t, 3.9, 4.05, 4.1, 4.3)) for i in ('L', 'R', 'L2', 'R2') if f'mi_tren_{i}' in c.B]; return vt, D
    A1 = c.dien('quan_chan_gian', N, quan)
    def do_quan(i, leg, La, Lw):   # khoảng hở giữa mặt da vòi và cột, chỉ tính các đốt đã quấn
        lo, hi = 9., -9.; s_ = 0.; X = CT[leg]
        for f in range(0, N, 6):
            H, D = c.dau[f]; s_ = 0.
            for k, b in enumerate(TV[i]):
                if s_ > La + 2 and s_ + dl[k] < La + Lw - 1: p = H[b]; v = math.hypot(p.x - X[0], p.y - X[1]) - RC - rv(s_); lo = min(lo, v); hi = max(hi, v)
                s_ += dl[k]
        return round(lo, 2), round(hi, 2)
    S_.do['vong_quan'] = dict(khe_ho_vong_quan_m_nho_nhat_lon_nhat=do_quan(0, 'B', 34., 37.), so_vong=round(38. / (tau * (RC + 2.1)), 2))
    def do_da(i, leg):   # mặt da thật (đã uốn theo xương) cách mặt cột bao nhiêu
        lo = 9.; Gm = {g.name: g.index for g in c.o.vertex_groups}; T = {Gm[b]: b for b in TV[i]}; J = np.nonzero(np.isin(c.WI[:, 0], list(T)))[0]; X = CT[leg]
        for f in (60, 119):
            H, D = c.dau[f]; Q = np.zeros((len(J), 3), F32)
            for q_ in range(4):
                for g in np.unique(c.WI[J, q_]):
                    b = list(c.B)[g]; m = np.nonzero(c.WI[J, q_] == g)[0]; Q[m] += c.W[J[m], q_][:, None] * ((c.P[J[m]] - np.array(c.B[b][0], F32)) @ np.array(D[b], F32).T + np.array(H[b], F32))
            r = np.hypot(Q[:, 0] - X[0], Q[:, 1] - X[1]) - RC; r = r[(Q[:, 2] < zn + 25)]; lo = min(lo, float(r.min())); hi = float(np.quantile(r, .02))
        return round(lo, 2), round(hi, 2)
    S_.do['vong_quan'] |= dict(da_that_cach_mat_cot_m=dict(chan_B=do_da(0, 'B'), chan_A=do_da(7, 'A')))
    def boi(f):   # bơi lùi bằng phụt nước: vòi chụm lại rồi xoè
        t = f / FPS; ph = (t * .42) % 1.; op = math.exp(-((ph - .12) / .16) ** 2) + math.exp(-((ph - 1.12) / .16) ** 2); vt = Vector((0, 58 + 11 * t + 2.2 * sm(tau * .42 * t - 1.2), 42 + 1.2 * sm(t))); W = E(-62 + 3 * sm(t)); D = {'dau': W, 'ao_1': W @ E(17 + 2 * sm(t * 1.1))}; D['ao_2'] = D['ao_1'] @ E(13 + 2 * sm(t * 1.1 - .5)); D['ao_3'] = D['ao_2'] @ E(9 + 3 * sm(t * 1.1 - 1))
        for i in range(8):
            H, d, n = goc_voi(vt, W, i); ax = W @ Vector((0, 0, -1)); si = Vector(d); m = .16 + .50 * op; P = [H.copy()]; In = []; p = H.copy()
            for k in range(int(L_ / .8) + 6): u = min(1.1, k * .8 / L_); wv = .20 * u * sm(tau * (1.1 * u - .42 * t) + i * .9); g = (si * (math.exp(-u * 7) * 1.1 + m * math.exp(-u * 2.2) + wv - .10 * u) + ax * (1.05 - math.exp(-u * 9)) + Vector((.10 * sm(i * 2.1 + t * .8 + u * 3), 0, -.10 * u))).normalized(); p = p + g * .8; P.append(p); In.append(ax * 0 - si + ax * .2)
            theo_duong(c, D, TV[i], P, In + [In[-1]])
        return vt, D
    A2 = c.dien('boi', 72, boi); H_, D_ = c.dau[40]; me_, hu_ = MT['R']; me_ = H_['dau'] + D_['dau'] @ (me_ - c.B['dau'][0]); hu_ = (D_['dau'] @ hu_).normalized(); m2_, _ = MT['R2']; m2_ = H_['dau'] + D_['dau'] @ (m2_ - c.B['dau'][0]); mc_ = me_ + (hu_ * .7 + (D_['dau'] @ Vector((-.75, -.25, .25)))).normalized() * 34; md_ = (me_ + m2_) / 2; san_bien(S_, zn, (.26, .29, .25), (.055, .075, .072), (17, 118, 2.6, (1, .76, .52)), nuoc=(.016, .034, .022), song=2.2, co=200., N=N, seed=6); S_.troi_tren = S_.sc.world; C = S_.san
    # giàn khoan hư cấu
    gt = S_.don('gian_thep_gi', (.20, .085, .035), .82, .3); gv = S_.don('gian_son_vang', (.52, .27, .035), .62, .2); gx = S_.don('gian_xam', (.15, .16, .15), .72, .3); kd = S_.don('gian_den', (1, .8, .5), .4); b = kd.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .72, .36, 1); b.inputs['Emission Strength'].default_value = 11.; ran = vl_hau(S_, 'gian_ha_bam', (.10, .10, .075), (.045, .050, .035), (.040, .060, .024), 3.); L = Luoi(); V = Vector; zs = zn + 25; tb = lambda a, b, r, k, m=12: L.tube([V(a), V(b)], r, m, k)
    for n_, (x, y) in CT.items():
        L.lathe([(RC + .10, 0), (RC + .10, zn - 1.2)], (x, y, 0), n=26, k=4); L.lathe([(RC, zn - 1.2), (RC, zs)], (x, y, 0), n=26, k=0)
        for z in (8, 30, 52, zn + 17.5): L.lathe([(RC, z - 1.8), (RC + .42, z - 1.5), (RC + .42, z + 1.5), (RC, z + 1.8)], (x, y, 0), n=26, k=0 if z > zn else 4)
        L.box((x, y - RC - .05, zn + 20.8), (2.6, .14, 1.9), .03, k=1)
    for a, b in (('A', 'B'), ('C', 'D'), ('A', 'C'), ('B', 'D')):
        p, q_ = CT[a], CT[b]
        for z in (8, 30, 52, zn + 17.5): tb((*p, z), (*q_, z), .62, 0 if z > zn else 4)
        for z0, z1 in ((8, 30), (30, 52)): tb((*p, z0), (*q_, z1), .5, 4); tb((*q_, z0), (*p, z1), .5, 4)
    for x in (-3, 0, 3): tb((x, -44, 0), (x, -44, zs), .55, 0)
    cx, cy = 0., -44.; L.box((cx, cy, zs + 1.0), (50, 50, 2.2), .15, k=2); L.box((cx, cy, zs + 8.5), (44, 43, 1.0), .1, k=2); [L.box((cx + x, cy + y, zs + 5), (1.0, 1.0, 6.4), .05, k=0) for x in (-20, -7, 7, 20) for y in (-20, 20)]; rd = random.Random(9)
    for x, y, z, sx, sy, sz, k in ((-13, -12, 9, 14, 15, 9, 2), (-14, 9, 9, 13, 14, 6, 1), (12, -14, 9, 13, 10, 5, 2), (11, 12, 9, 8, 9, 7.5, 1), (-14, -4, 2.1, 12, 26, 5.6, 2), (13, 6, 2.1, 13, 16, 5.2, 1)):
        L.box((cx + x, cy + y, zs + z + sz / 2), (sx, sy, sz), .12, k=k)
        for ax_ in (0, 1):
            for e in (-1, 1):
                for w_ in range(int((sy if ax_ == 0 else sx) / 2.4)):
                    for h_ in range(int(sz / 2.7)):
                        if rd.random() < .55: o_ = -((sy if ax_ == 0 else sx) / 2) + 1.6 + w_ * 2.4; p = V((cx + x + (e * (sx / 2 + .03) if ax_ == 0 else o_), cy + y + (o_ if ax_ == 0 else e * (sy / 2 + .03)), zs + z + 1.5 + h_ * 2.7)); L.box(tuple(p), (.08 if ax_ == 0 else 1.1, 1.1 if ax_ == 0 else .08, .8), 0, k=3)
    for e in (-1, 1):   # lan can, tháp khoan, cần cẩu
        for z, r in ((zs + 3.1, .06), (zs + 2.6, .05)): tb((cx + e * 24.8, cy - 24.8, z), (cx + e * 24.8, cy + 24.8, z), r, 1, 6); tb((cx - 24.8, cy + e * 24.8, z), (cx + 24.8, cy + e * 24.8, z), r, 1, 6)
    zt = zs + 9; TT = lambda k, e, g_: V((3 + e * (5.4 - 4.4 * k / 8), -2 + cy + g_ * (5.4 - 4.4 * k / 8), zt + 5 * k))
    for k in range(8):
        for e, g_ in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            tb(TT(k, e, g_), TT(k + 1, e, g_), .30, 0, 6); e2, g2 = -g_, e; tb(TT(k, e, g_), TT(k + 1, e2, g2), .16, 0, 5); tb(TT(k + 1, e, g_), TT(k + 1, e2, g2), .18, 0, 5)
    L.box((3, cy - 2, zt + 41), (3, 3, 1.4), .1, k=1); L.ell((3, cy - 2, zt + 42.4), (.9, .9, .9), None, 3, 10, 7); L.cyl((18, cy + 20, zs + 13), 1.6, 9, k=1); tb((18, cy + 20, zs + 16), (37, cy + 36, zs + 33), .55, 1, 8); tb((18, cy + 20, zs + 19), (37, cy + 36, zs + 33.4), .12, 0, 5); tb((37, cy + 36, zs + 33), (37, cy + 36, zs + 15), .07, 2, 5); L.box((37, cy + 36, zs + 14.4), (.7, .7, 1.3), .1, k=1)
    me = bpy.data.meshes.new('SV-010_xem_gian_khoan'); me.from_pydata([tuple(v) for v in L.v], [], L.f); [me.materials.append(m) for m in (gt, gv, gx, kd, ran)]; [setattr(p, 'material_index', k or 0) for p, k in zip(me.polygons, L.k)]; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(35)); tt(me, 'nghi', np.array([tuple(v) for v in L.v], F32)); C.objects.link(bpy.data.objects.new(me.name, me))
    for k, (x, y, z, r) in enumerate(((23, -62, 2.1, 60), (22, -30, 2.1, 100), (-22.5, -24, 2.1, -40), (-6, -20.8, 2.1, 10))): nguoi_moc(S_, (x, y, zs + z), r, f'tho_{k}')
    ld = []
    for k, (p, h, en, sz) in enumerate((((8, -44, 44), (1, -8, 57), 1.3e6, 58), ((-36, -48, 32), (-4, -6, 48), 1.0e6, 55), ((22, -22, zs - .4), (17, -27, zn), 2.6e5, 95), ((-22, -22, zs - .4), (-17, -27, zn), 2.6e5, 95))): l = bpy.data.lights.new(f'SV-010_xem_den_{k}', 'SPOT'); l.energy = en; l.color = (1, .74, .40); l.spot_size = R(sz); l.spot_blend = .7; l.shadow_soft_size = .5; q_ = bpy.data.objects.new(l.name, l); C.objects.link(q_); q_.location = p; q_.rotation_euler = (V(h) - V(p)).to_track_quat('-Z', 'Y').to_euler(); ld.append(q_)
    L = Luoi(); rd = random.Random(2); [L.ell((rd.uniform(-75, 75), rd.uniform(-125, 40), rd.uniform(18, 69)), (rd.uniform(.05, .16),) * 3, None, 0, 4, 3) for _ in range(1500)]; me = bpy.data.meshes.new('SV-010_xem_bui_nuoc'); me.from_pydata([tuple(v) for v in L.v], [], L.f); me.materials.append(S_.don('bui_nuoc', (.30, .34, .22), .9)); bn = bpy.data.objects.new(me.name, me); bn.visible_shadow = False; C.objects.link(bn); tia = []
    for k in range(7): o = luong_sang(S_, f'tia_nang_{k}', 62, 9 + 2 * (k % 3), .055, (.50, .72, .42), 4.); o.location = (-48 + 17 * k + 5 * sm(k * 3), -44 + 20 * sm(k * 2.3), zn + 2); o.rotation_euler = (R(12 + 4 * sm(k)), R(9), 0); tia.append(o)
    lop = nuoc_duc(S_, (.006, .014, .010), (.165, .235, .135), 18., 420.); nang, vien = S_.den; g_n = tuple(nang.rotation_euler); e_n = (nang.data.energy, tuple(nang.data.color), nang.data.angle)
    def dc(t, f):
        if os.environ.get('GO') and t in ('goc-02.png', 'can-canh.png'): S_.bien.hide_render = S_.bien_xa.hide_render = True; cm_ = S_.sc.camera; g_ = [float(x) for x in os.environ['GO'].split(',')]; cm_.location = g_[:3]; cm_.rotation_euler = (V(g_[3:6]) - cm_.location).to_track_quat('-Z', 'Y').to_euler(); cm_.data.lens = g_[6]; nang.rotation_euler = (R(50), 0, R(-25)); nang.data.energy = 4.; [setattr(o, 'hide_render', True) for o in tia]; lop(False); return
        d_ = t in ('goc-02.png', 'goc-04.png', 'can-canh.png', 'duoi-nuoc.mp4', 'boi.mp4') or t[:3] in ('c1-', 'c2-'); lop(d_); S_.bien.hide_render = S_.bien_xa.hide_render = d_; bn.hide_render = not d_; [setattr(o, 'hide_render', not d_) for o in tia]; S_.sc.view_settings.exposure = -.35 if t == 'goc-03.png' else 0.; nang.rotation_euler = (R(9), R(6), 0) if d_ else g_n; nang.data.energy, nang.data.color, nang.data.angle = (4.2, (.66, .90, .52), R(35)) if d_ else e_n; vien.hide_render = d_; bo_ = t in ('goc-04.png', 'can-canh.png', 'boi.mp4') or t[:3] == 'c2-'; ld[0].location = (8, -44 + 52 * bo_, 44); ld[1].location = (-36, -48 + 52 * bo_, 32); [setattr(o, 'hide_render', (k < 2) != d_) for k, o in enumerate(ld)]
    def cam1(f): k = em(f / 119); return V((78 - 8 * k, -106 + 8 * k, zn + 6.5)), V((3, -32, zn + 13)), 27 + 2 * k
    def cam2(f): k = f / 71; return V((-76 + 9 * k, -86 + 5 * k, 43 + 2 * k)), V((0, -14, 56)), 28
    def cam3(f): t = f / FPS; return V((-150, 58 + 9 * t, 26)), V((0, 36 + 10.5 * t, 43)), 28
    A = {c: A1}
    return dict(anh=[('preview.png', A, 100, (76., -104., zn + 6.5), (3, -32, zn + 13), 27), ('goc-02.png', A, 60, (-72., -88., 44), (0, -14, 56), 27), ('goc-03.png', A, 112, (-62., -86., zn + 15), (-8, -30, zn + 6), 30), ('goc-04.png', {c: A2}, 30, (-150., 66., 26), (0, 46, 43), 27), ('can-canh.png', {c: A2}, 41, tuple(mc_), tuple(md_), 40)], clip=[('dong-tac.mp4', A, N, cam1), ('duoi-nuoc.mp4', A, 72, cam2), ('boi.mp4', {c: A2}, 72, cam3)], note=['Nước đục làm bằng lớp sương khoảng cách khi ghép hình, chưa phải khối nước mô phỏng.', 'Bọt và nước rơi khỏi vòi để phần kỹ xảo làm.', 'Vòi chỉ bẻ theo 22 đốt, chưa phồng cơ khi siết.'], them=dc)
