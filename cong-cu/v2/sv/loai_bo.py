"""Sinh vật vỏ cứng nhiều chân: SV-007 bọ giáp khổng lồ, có bản bầy bám đất."""
from nen_sv import *
from do_sv import *
from do_sv import _tt, _vor, _meo, _keo
from loai_2chan import bung_
def vl_giap(D, ten, day, giua, mon, bun, u=1., ro=.40, cao_bun=.35, vay=.03):
    """Vỏ kitin: nâu sẫm loang, mép mòn sáng màu, lỗ chân lông thô, xước, bụi đọng khe và bùn dưới chân. Bóng mờ, không bóng nhựa."""
    n = Nut(D, ten); p = _tt(n, 'nghi', True); n.pos = p; sp = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(p, sp.inputs[0]); x, y, z = sp.outputs; hoc = _tt(n, 'hoc'); lg = _tt(n, 'lung')
    lo = n.nhieu(p, 1.5 / u, 4, .6); vu = n.nhieu(p, 7 / u, 4, .65); mi = n.nhieu(p, 60 / u, 3, .6); ro_ = n.buoc(_vor(n, _meo(n, p, 1.2 / vay / 5, vay), 1 / vay, 'F1'), .10, .42); xu = n.buoc(n.nhieu(_keo(n, _meo(n, p, 3 / u, .1 * u), (30, 2.2, 14)), 2.2 / u, 2, .5), .66, .72)
    col = n.tron(n.buoc(n.add(lo, n.mul(n.sub(vu, .5), .7)), .34, .68), day, giua); mm = n.mul(n.buoc(n.add(hoc, n.mul(n.sub(vu, .5), .35)), 1.01, 1.17), .70); col = n.tron(mm, col, mon); col = n.tron(n.mul(xu, .22), col, mon); col = n.tron(n.mul(n.sub(1., ro_), .55), col, tuple(a * .4 for a in day))
    toi = n.buoc(hoc, .0, .7, .38, 1.); m = n.N.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs[0].default_value = 1.; n.K.new(col, m.inputs[6]); n.K.new(n.tron(toi, (0, 0, 0), (1, 1, 1)), m.inputs[7]); col = m.outputs[2]
    bui = n.mul(n.add(n.mul(n.buoc(hoc, .25, .75, 1, 0), .55), n.mul(n.buoc(lg, .55, .95), n.mul(n.buoc(vu, .42, .66), .55))), 1.); col = n.tron(bui, col, bun); b_ = n.buoc(n.add(z, n.mul(n.sub(vu, .5), cao_bun * .9)), cao_bun * .2, cao_bun, 1, 0); col = n.tron(n.mul(b_, .8), col, tuple(a * .75 for a in bun))
    rg = n.add(n.add(ro, n.mul(n.sub(vu, .5), .30)), n.add(n.mul(bui, .45), n.mul(b_, .4))); n.p.inputs['Coat Weight'].default_value = .05; n.p.inputs['Coat Roughness'].default_value = .42; n.p.inputs['Specular IOR Level'].default_value = .40
    return n.xong(D, col, rg, noi=n.add(n.add(n.mul(ro_, 1.), n.mul(mi, .30)), n.mul(xu, -.35)), cao=vay * .16)
def vo_canh(c, tam, bk, goc=(1.5, 104), nu=46, nv=66, day=.032, ranh=8):
    """Hai nắp cánh cứng: vỏ dày, rãnh dọc, hàng lỗ; mỗi bên một xương nên mở ra được."""
    L = Luoi(); xg, H = [], []; tam = Vector(tam)
    for e, i in ((1, 'L'), (-1, 'R')):
        vs = []; ho = []
        for lop in (0, 1):
            for a in range(nv + 1):
                t = a / nv; th = math.pi * (.10 + .885 * t)
                for b in range(nu + 1):
                    s = b / nu; ph = R(goc[0] + (goc[1] - goc[0]) * s); ra = abs(math.sin(ranh * math.pi * s)); g = (1 - ra) ** 3; hat = max(0, math.sin(t * 62 + b % 2 * 3.1)) ** 8 * (1 - ra) ** 2; wn = max(0, 1 - min(s, 1 - s) / .035); r = 1 - .020 * g - .012 * hat + .016 * wn - (day / bk[0] if lop else 0) + .012 * math.sin(t * 9 + s * 5)
                    st = math.sin(th) ** .72; vs.append(tam + Vector((e * bk[0] * st * math.sin(ph) * r, -bk[1] * math.cos(th), bk[2] * st * math.cos(ph) * r))); ho.append(np.clip(.82 - .6 * g - .3 * hat + .4 * wn, 0, 1.05))
        N_ = nu + 1; M_ = nv + 1; q = lambda l, a, b: l * N_ * M_ + a * N_ + b; fs = [[q(0, a, b), q(0, a, b + 1), q(0, a + 1, b + 1), q(0, a + 1, b)][::-e] for a in range(nv) for b in range(nu)] + [[q(1, a, b), q(1, a, b + 1), q(1, a + 1, b + 1), q(1, a + 1, b)][::e] for a in range(nv) for b in range(nu)]
        vien = [(0, b) for b in range(nu)] + [(a, nu) for a in range(nv)] + [(nv, nu - b) for b in range(nu)] + [(nv - a, 0) for a in range(nv)]; fs += [[q(0, *vien[k]), q(0, *vien[(k + 1) % len(vien)]), q(1, *vien[(k + 1) % len(vien)]), q(1, *vien[k])][::e] for k in range(len(vien))]; L.raw(vs, fs, 0); xg += [f'canh_{i}'] * len(vs); H += ho
    return L, xg, np.array(H, F32)
def dang_bo(c, bu, f, a, x):
    """Bò sáu chân + cánh cứng, càng, râu."""
    import loai_4chan
    t = f / FPS; vt, D = dang_4chan(c, bu, f, a, x); X = dict(canh=0., cang=0., rau=1.); X.update({k: v for k, v in x(t).items() if k in X}); s_ = math.sin; tau = math.tau; m = float(bu.manh[f])
    for i, e in (('L', 1), ('R', -1)):
        D[f'canh_{i}'] = D['hip'] @ E(-6 * X['canh'], 24 * e * X['canh'], -13 * e * X['canh'] + .35 * s_(tau * 2 * bu.pha[f]) * m); D[f'cang_{i}'] = D['head'] @ E(0, e * (34 * X['cang'] - 6), 0); cha = 'head'
        for j in range(3): b = f'rau_{i}_{j + 1}'; D[b] = D[cha] @ E((6 + 5 * j) * s_(tau * 1.1 * t + j * .9 + e) * X['rau'], e * (5 + 4 * j) * s_(tau * .8 * t + j * .7 + 2 * e) * X['rau']); cha = b
    return vt, D
def chup_pha(c, A, N, nhom, C=None, ten='pha'):
    """Chụp N pha của một vòng động tác thành N lưới đã rút gọn; bỏ phần tiến của gốc để cả bầy dùng chung."""
    sc = c.D.sc; tam = []
    for o, so in nhom:
        q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); q.modifiers.clear(); q.parent = None; n = sum(len(p.vertices) - 2 for p in o.data.polygons)
        if so < n: m = q.modifiers.new('rut', 'DECIMATE'); m.ratio = so / n; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(q.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); q.modifiers.clear(); q.data = me
        m = q.modifiers.new('xuong', 'ARMATURE'); m.object = c.rig; tam.append(q)
    c.rig.animation_data.action = A; C = bpy.data.collections.new(f'{c.ten}_ban_{ten}'); sc.collection.children.link(C); ra = []; vl = []; [vl.append(m) for q in tam for m in q.data.materials if m not in vl]
    for f in range(N):
        sc.frame_set(f + 1); dg = bpy.context.evaluated_depsgraph_get(); vs, fs, ks, at = [], [], [], {k: [] for k in ('nghi', 'hoc', 'lung')}; dy = c.dau_y[f]
        for q in tam:
            e = q.evaluated_get(dg); me = e.to_mesh(); n0 = len(vs); vs += [(v.co.x, v.co.y + dy, v.co.z) for v in me.vertices]; fs += [[n0 + i for i in p.vertices] for p in me.polygons]; ks += [vl.index(q.data.materials[p.material_index]) for p in me.polygons]
            for k, l in at.items():
                z = me.attributes.get(k); w = 3 if k == 'nghi' else 1; X = np.zeros(len(me.vertices) * w, F32)
                if z: z.data.foreach_get('vector' if w == 3 else 'value', X)
                l.append(X.reshape(-1, w))
            e.to_mesh_clear()
        me = bpy.data.meshes.new(f'{c.ten}_{ten}_{f:02d}'); me.from_pydata(vs, [], fs); [me.materials.append(m) for m in vl]; me.polygons.foreach_set('material_index', np.array(ks, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(ks), bool)); me.set_sharp_from_angle(angle=R(50)); me.update(); [tt(me, k, np.concatenate(l) if k == 'nghi' else np.concatenate(l)[:, 0]) for k, l in at.items()]; o = bpy.data.objects.new(me.name, me); o.location = (0, 0, -90); C.objects.link(o); ra.append(o)
    for q in tam: d = q.data; bpy.data.objects.remove(q); bpy.data.meshes.remove(d)
    return C, sum(len(p.vertices) - 2 for p in ra[0].data.polygons)
def dan_dat(S_, C, N, P, toc, ten='bay_dan'):
    """Bầy chạy trên mặt đất: mỗi điểm một con, tốc độ nhân theo cỡ con nên chân không trượt."""
    me = bpy.data.meshes.new(f'{S_.ma}_{ten}'); me.from_pydata([tuple(p) for p in P], [], []); o = bpy.data.objects.new(me.name, me); C2 = bpy.data.collections.new(f'{S_.ma}_{ten}'); S_.sc.collection.children.link(C2); C2.objects.link(o)
    g = bpy.data.node_groups.new(f'{S_.ma}_{ten}', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); T, K = g.nodes, g.links; nw = T.new; vao, ra = nw('NodeGroupInput'), nw('NodeGroupOutput'); tm = nw('GeometryNodeInputSceneTime')
    def m_(op, a, b): q = nw('ShaderNodeMath'); q.operation = op; [K.new(x, q.inputs[i]) if hasattr(x, 'links') else setattr(q.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return q.outputs[0]
    def rn(kieu, a, b, sd): q = nw('FunctionNodeRandomValue'); q.data_type = kieu; I = [x for x in q.inputs if x.enabled]; I[0].default_value = a; I[1].default_value = b; next(x for x in q.inputs if x.name == 'Seed').default_value = sd; return next(x for x in q.outputs if x.enabled)
    co = rn('FLOAT', .84, 1.14, 7); cb = nw('ShaderNodeCombineXYZ'); K.new(m_('MULTIPLY', m_('MULTIPLY', m_('SUBTRACT', tm.outputs['Frame'], 1.), -toc / FPS), co), cb.inputs[1]); st = nw('GeometryNodeSetPosition'); K.new(vao.outputs[0], st.inputs['Geometry']); K.new(cb.outputs[0], st.inputs['Offset']); ci = nw('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = C; ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    ii = nw('GeometryNodeInstanceOnPoints'); K.new(st.outputs[0], ii.inputs['Points']); K.new(ci.outputs[0], ii.inputs['Instance']); ii.inputs['Pick Instance'].default_value = True; K.new(m_('MODULO', m_('ADD', m_('SUBTRACT', tm.outputs['Frame'], 1.), rn('INT', 0, N - 1, 2)), N), ii.inputs['Instance Index']); K.new(co, ii.inputs['Scale']); K.new(ii.outputs[0], ra.inputs[0]); o.modifiers.new('bay', 'NODES').node_group = g; return o, C2
def m007(S_):
    c = Con(S_, 'SV-007', k=.035, kc=.012); K = c.K; q = K.them; c.scale = .8; c.K.kx = .010
    c.xuong('hip', (0, .55, .82), (0, .05, .86)); c.xuong('spine', (0, .05, .86), (0, -.22, .88), 'hip'); c.xuong('chest', (0, -.22, .88), (0, -.80, .88), 'spine'); c.xuong('head', (0, -.86, .80), (0, -1.28, .72), 'chest')
    for i, e in (('L', 1), ('R', -1)): c.xuong(f'canh_{i}', (.10 * e, -.30, 1.34), (.34 * e, 1.0, 1.1), 'hip'); c.xuong(f'cang_{i}', (.135 * e, -1.24, .655), (.20 * e, -1.62, .60), 'head'); c.chuoi([f'rau_{i}_{j}' for j in (1, 2, 3)], [(.17 * e, -1.18, .90), (.34 * e, -1.42, 1.08), (.50 * e, -1.66, 1.10), (.62 * e, -1.88, 1.02)], 'head')
    CH = dict(truoc=[(.34, -.62, .60), (.86, -.98, .96), (1.10, -1.20, .30), (1.18, -1.32, 0.)], giua=[(.42, -.14, .56), (1.00, -.08, 1.02), (1.30, .00, .32), (1.41, .03, 0.)], sau=[(.40, .42, .58), (1.00, .74, 1.04), (1.27, 1.18, .33), (1.35, 1.32, 0.)]); mg_ = dict(truoc='chest', giua='spine', sau='hip'); f_ = lambda p, e: Vector((p[0] * e, p[1], p[2])); PH = dict(truocL=0., giuaR=0., sauL=0., truocR=.5, giuaL=.5, sauR=.5); c.chan = {}
    for b, P in CH.items():
        for i, e in (('L', 1), ('R', -1)): c.chuoi([f'{b}{i}_{n}' for n in ('thigh', 'shin', 'foot')], [f_(p, e) for p in P], mg_[b]); c.chan[f'{b}{i}'] = (*[f_(p, e) for p in P], mg_[b], PH[f'{b}{i}'])
        H, Kn, A, T = map(Vector, P); lt = lambda t, a=Kn, b_=A: tuple(a.lerp(b_, t)); q(f'{b}?_thigh', tuple(H), tuple(H.lerp(Kn, .25)), .125, .115, .8, doi=True); q(f'{b}?_thigh', tuple(H.lerp(Kn, .18)), tuple(Kn), .118, .066, .72, doi=True, cung=True); q(f'{b}?_shin', tuple(Kn), lt(.94), .062, .052, .85, doi=True, cung=True); q(f'{b}?_shin', lt(.80), lt(.98), .050, .070, .8, doi=True, cung=True)
        for j in range(4): u0, u1 = A.lerp(T, j / 4 + .03), A.lerp(T, j / 4 + .24); q(f'{b}?_foot', tuple(u0 + Vector((0, 0, .018))), tuple(u1 + Vector((0, 0, .026))), .026, .036, doi=True, cung=True)
        ng = Vector((Kn.x - H.x, Kn.y - H.y, 0)).normalized()
        for t, l in ((.30, .10), (.50, .12), (.70, .14), (.90, .12)): p = Kn.lerp(A, t) + ng * .035; d = (ng * .8 + Vector((0, 0, -.55))).normalized(); q(f'{b}?_shin', tuple(p), tuple(p + d * l), .024, .004, doi=True, cung=True)
        for sx in (1, -1): d = (ng + Vector((-ng.y, ng.x, 0)) * .55 * sx).normalized(); q(f'{b}?_foot', tuple(T + Vector((0, 0, .030))), tuple(T + d * .12 + Vector((0, 0, .012))), .019, .005, doi=True, cung=True)
    q('hip', (0, .90, .78), (0, .05, .82), .34, .48, 1.12); q('hip', (0, 1.16, .74), (0, .85, .78), .17, .33, 1.1); q('spine', (0, .05, .74), (0, -.28, .76), .40, .38, 1.12)
    q('chest', (0, -.34, .90), (0, -.72, .90), .46, .39, 1.28, cung=True); q('chest', (.30, -.40, 1.06), (.36, -.74, 1.06), .22, .17, doi=True, cung=True); q('chest', (.40, -.58, 1.20), (.50, -.96, 1.36), .125, .055, doi=True, cung=True); q('chest', (.50, -.96, 1.36), (.40, -1.26, 1.44), .055, .010, doi=True, cung=True); q('chest', (.58, -.50, .92), (.76, -.42, .90), .10, .012, doi=True, cung=True); q('chest', (0, -.30, 1.32), (0, -.62, 1.34), .075, .050, .8, cung=True)
    q('head', (0, -.88, .80), (0, -1.16, .76), .265, .225, 1.22, cung=True); q('head', (0, -1.10, .72), (0, -1.32, .665), .19, .13, 1.25, cung=True); q('head', (0, -1.16, .92), (0, -1.40, 1.22), .105, .060, .9, cung=True); q('head', (0, -1.40, 1.22), (0, -1.43, 1.50), .060, .016, .9, cung=True); q('head', (.20, -1.12, .90), (.25, -1.24, .90), .070, .055, doi=True, cung=True); q('head', (.09, -1.34, .60), (.10, -1.44, .54), .030, .018, doi=True, cung=True)
    for y in (.18, .42, .66, .90): K.tru((-.9, y, .20), (.9, y, .20), .0, .0) if False else None
    M = vl_giap(S_, 'giap', (.030, .016, .009), (.098, .046, .020), (.30, .18, .09), (.36, .25, .155), 1., ro=.56); M2 = vl_giap(S_, 'canh_cung', (.040, .016, .008), (.125, .050, .020), (.36, .21, .10), (.36, .25, .155), 1., ro=.52, vay=.022); mm = S_.don('mat_kep', (.010, .008, .007), .16); mm.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = .6; cg = vl_giap(S_, 'cang', (.022, .014, .010), (.060, .030, .016), (.26, .15, .08), (.30, .21, .13), .6, ro=.46, vay=.016)
    L, xg, H = vo_canh(c, (0, .44, .84), (.70, 1.02, .70)); o = c.gan('canh_cung', L, xg, M2, goc=48); cung_tt(o, lung=.6); tt(o.data, 'hoc', H); tt(o.data, 'lung', np.clip(phap_(o.data)[:, 2] * .5 + .5, 0, 1))
    L = Luoi(); xg = []
    for i, e in (('L', 1), ('R', -1)):   # càng: hai lưỡi cong có răng
        P = [Vector((x * e, y, z)) for x, y, z in ((.12, -1.24, .65), (.225, -1.34, .64), (.265, -1.48, .625), (.225, -1.62, .61), (.115, -1.72, .60), (.02, -1.75, .60))]; n0 = len(L.v); n, m = 26, 12; vs = []; pt = lambda t: P[min(int(t * 5), 4)].lerp(P[min(int(t * 5), 4) + 1], t * 5 - min(int(t * 5), 4))
        for a in range(n + 1):
            t = a / n; p = sum((pt(min(1, max(0, t + d))) for d in (-.07, 0, .07)), Vector()) / 3; tg = (pt(min(1, t + .05)) - pt(max(0, t - .05))).normalized(); z = Vector((0, 0, 1)); s = tg.cross(z).normalized(); rr = .062 * (1 - t ** 2.2) ** .8 + .003; rg_ = .030 * max(0, math.sin(t * 24)) ** 3 * (t > .30) * (t < .86); vs += [p + s * math.cos(math.tau * k / m) * (rr * .72 + (rg_ if math.cos(math.tau * k / m) * -e > .8 else 0)) + z * math.sin(math.tau * k / m) * rr * .62 for k in range(m)]
        L.raw(vs, [[a * m + k, a * m + (k + 1) % m, (a + 1) * m + (k + 1) % m, (a + 1) * m + k] for a in range(n) for k in range(m)] + [[k for k in range(m)][::-1], [n * m + k for k in range(m)]], 0); xg += [f'cang_{i}'] * (len(L.v) - n0)
    o = c.gan('cang', L, xg, cg, goc=45); cung_tt(o, hoc=.86, lung=.5); L = Luoi(); xg = []
    for i, e in (('L', 1), ('R', -1)):
        P = [Vector((x * e, y, z)) for x, y, z in ((.17, -1.18, .90), (.34, -1.42, 1.08), (.50, -1.66, 1.10), (.62, -1.88, 1.02))]
        for j in range(3):
            for k in range(4 if j < 2 else 6): n0 = len(L.v); t0, t1 = k / (4 if j < 2 else 6), (k + .86) / (4 if j < 2 else 6); L.tube([P[j].lerp(P[j + 1], t0), P[j].lerp(P[j + 1], (t0 + t1) / 2), P[j].lerp(P[j + 1], t1)], .021 - .004 * j, 8, 0); xg += [f'rau_{i}_{j + 1}'] * (len(L.v) - n0)
        for k in range(5): n0 = len(L.v); p = P[2].lerp(P[3], .45 + .13 * k); L.ell(tuple(p + Vector((e * .05, .015, -.025))), (.15, .020, .050), Matrix.Rotation(R(-35 * e), 3, 'Z') @ Matrix.Rotation(R(20 * e), 3, 'Y'), 0, 10, 6); xg += [f'rau_{i}_3'] * (len(L.v) - n0)
    o = c.gan('rau', L, xg, cg, goc=0); cung_tt(o, hoc=.8, lung=.5); L = Luoi(); [L.ell((.262 * e, -1.165, .845), (.105, .150, .135), Matrix.Rotation(R(-18 * e), 3, 'Z'), 0, 24, 14) for e in (1, -1)]; c.gan('mat', L, 'head', mm, goc=0)
    def nep(P, N):
        x, y, z = P.T; bg = (y > .0) * (z < 1.1); a = -.018 * np.exp(-((((y - .02) * 6.2) % 1 - .5) / .13) ** 2) * bg * bung_(np.abs(x), .75, .60); a += .010 * np.sin(np.arctan2(x, z - .85) * 13) * np.exp(-((y + .55) / .22) ** 2) * bung_(N[:, 2], .1, .6); return a + .005 * np.sin(z * 90) * (np.abs(x) > .8) * (z < .95) * (z > .33)
    o = c.da(h=.0135, tam=66000, nep=nep, kw=.006, mo=2, san=0.); o.data.materials.append(M); o.data.set_sharp_from_angle(angle=R(55)); to_da(c); c.dat = {k: (f'{k}_foot', v[3]) for k, v in c.chan.items()}; c.truot = {}; c.dung_xuong(); lech = PH
    a = dict(u=.8, b=.60, sx=.02, sz=.012, yaw=2.2, roll=1.4, got=0., got2=0., duoi=0., ham_mo=0., gat_co=0., hep=0., khuyu=.02, gam_dau=-14., tho=.4, hz=9., ngua=9., gat_than=.6); N = 120; sm = math.sin; w0 = 2.7 / 2.25
    b1 = Buoc(N, lambda t: w0 * (1 - em((t - 1.8) / .9)), lambda t: .86, .60, .16, lech); A1 = c.dien('clip', N, lambda f: dang_bo(c, b1, f, a, lambda t: dict(quay=26 * xung(t, .7, 1.1, 1.6, 2.0) - 14 * xung(t, 2.6, 2.9, 3.0, 3.2), gam=1. * xung(t, 3.0, 3.35, 4.3, 4.8), rung=1. * xung(t, 3.3, 3.5, 4.2, 4.5), canh=xung(t, 3.05, 3.4, 4.3, 4.85) * (1 + .06 * sm(math.tau * 11 * t)), cang=xung(t, 1.2, 1.4, 1.5, 1.7) * .5 + xung(t, 3.1, 3.3, 3.7, 3.82) + xung(t, 3.9, 4.0, 4.2, 4.4)))); do_truot(c, 'bo_quay_doa')
    a2 = dict(a, sz=.022, yaw=3.4, roll=2.4, khuyu=.05); b2 = Buoc(72, lambda t: 2., lambda t: 1.36, .52, .20, lech); A2 = c.dien('chay', 72, lambda f: dang_bo(c, b2, f, a2, lambda t: dict(cang=.25 + .25 * sm(math.tau * 2 * t)))); do_truot(c, 'chay'); c.dau_y = [float(x) for x in b2.quang[:12]]; toc = float(b2.quang[12]) * 2
    CX, tx = chup_pha(c, A2, 12, [(c.o, 9000)] + [(o, s) for o, s in zip(c.phu, (5000, 700, 1200, 400))]); rd = random.Random(7); P = []
    for r in range(15):
        for k in range(9): P.append(((k - 4) * 3.5 + rd.uniform(-.8, .8) + (r % 2) * 1.7, 4.5 + r * 4.1 + rd.uniform(-1.1, 1.1), 0))
    od, CD = dan_dat(S_, CX, 12, P, toc); print('V2_BAN_BAY', tx, 'tam giác ×', len(P), 'tốc độ', round(toc, 2), flush=True)
    san_quay(S_, (.40, .285, .175), (.29, .195, .115), (.62, .52, .40), (.24, .33, .43), (34, 40, 4.8, (1, .84, .62)), .80, 85., 80, .8); nguoi_moc(S_, (-2.3, -1.9, 0), 110); y = lambda f: -float(b1.quang[min(f, N - 1)]); y2 = lambda f: -float(b2.quang[min(f, 71)])
    def cam1(f): t = f / 119; k = em((t - .45) / .35); return Vector((3.5, y(f) - 3.7, 1.0)).lerp(Vector((2.2, y(f) - 3.7, 1.15)), k), Vector((0, y(f) - .05, .74)).lerp(Vector((0, y(f) - .42, .92)), k), 32
    def cam2(f): return Vector((7.0, y2(f) - 7.5, 2.2)), Vector((.4, y2(f) + 4.6, .7)), 29
    def bay(t, f): b = t in ('goc-03.png', 'bay-chay.mp4') or t[:3] == 'c1-'; od.hide_render = not b; S_.den[0].rotation_euler.z = R(-42 if t == 'goc-02.png' else 40)
    A = {c: A1}; y0 = y(24); yk = y(88)
    return dict(anh=[('preview.png', A, 25, (3.1, y0 - 3.35, 1.05), (.05, y0 - .06, .72), 32), ('goc-02.png', A, 50, (-3.3, y(49) + 3.4, 1.9), (0, y(49) + .15, .72), 33), ('goc-03.png', {c: A2}, 30, (6.2, y2(29) - 7.4, 3.0), (.3, y2(29) + 5.0, .4), 28), ('goc-04.png', A, 92, (3.6, yk - 2.6, 1.3), (0, yk - .1, .95), 32), ('can-canh.png', A, 86, (1.55, yk - 2.9, 1.15), (.02, yk - 1.05, 1.0), 44)], clip=[('dong-tac.mp4', A, N, cam1), ('bay-chay.mp4', {c: A2}, 60, cam2)], note=[f'Bản bầy {tx} tam giác mỗi con, 12 pha chạy dùng chung lưới, thử {len(P)} con; tốc độ nhân theo cỡ nên chân không trượt.', 'Vỏ dùng gồ bề mặt thủ tục, chưa nướng ra ảnh.'], them=bay)
