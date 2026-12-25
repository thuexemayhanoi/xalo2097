"""Đồ đeo tự dựng dùng chung: găng tay, kính bảo hộ, dây lưng đồ nghề, khăn quàng."""
from nen_ng import *
import nen_ng as G
from nen import Luoi
def gang(s, vl_, day=.0016, ten='gang_tay', den=('lowerarm02',), dai=.045):
    """Găng: nhân đôi mặt bàn tay của thân, phồng ra và giữ trọng số xương nên cử động theo ngón."""
    vg = {g.index: g.name for g in s.body.vertex_groups}; tay = ('wrist', 'metacarpal', 'finger'); P = G.hinh_goc(s); n = len(P); ok = np.zeros(n, bool); co = {sd: np.array(s.rig.data.bones['wrist.' + sd].head_local) for sd in 'LR'}; tr = {sd: np.array((s.rig.data.bones['lowerarm02.' + sd].tail_local - s.rig.data.bones['lowerarm02.' + sd].head_local).normalized()) for sd in 'LR'}
    for v in s.body.data.vertices:
        if v.index >= 13380: continue
        w = sum(g.weight for g in v.groups if vg[g.group].startswith(tay)); sd = 'L' if P[v.index][0] > 0 else 'R'; d = (P[v.index] - co[sd]) @ tr[sd]
        if w > .5 or (-dai < d < .05 and np.linalg.norm(P[v.index] - co[sd] - d * tr[sd]) < .07): ok[v.index] = True
    F = [tuple(p.vertices) for p in s.body.data.polygons if all(ok[i] for i in p.vertices)]; dung = sorted({i for f in F for i in f}); m = {v: i for i, v in enumerate(dung)}; me = bpy.data.meshes.new(f'{s.ma}_{ten}'); me.from_pydata([tuple(P[i]) for i in dung], [], [tuple(m[i] for i in f) for f in F]); me.materials.append(vl_); o = bpy.data.objects.new(me.name, me); s.sc.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]
    for g in s.body.vertex_groups:
        if g.name in s.rig.data.bones: o.vertex_groups.new(name=g.name)
    for v in dung:
        for g in s.body.data.vertices[v].groups:
            t = vg[g.group]
            if t in o.vertex_groups: o.vertex_groups[t].add([m[v]], g.weight, 'REPLACE')
    o.parent = s.rig; a = o.modifiers.new('xuong', 'ARMATURE'); a.object = s.rig; d = o.modifiers.new('phong', 'DISPLACE'); d.strength = day; d.mid_level = 0; k = o.modifiers.new('day', 'SOLIDIFY'); k.thickness = .0012; k.offset = 1; u = o.modifiers.new('min', 'SUBSURF'); u.levels = u.render_levels = 1; return o
def luoi(s, ten, L, *mt, goc=35):
    me = bpy.data.meshes.new(f'{s.ma}_{ten}'); me.from_pydata([tuple(v) for v in L.v], [], L.f); [me.materials.append(m) for m in mt]; me.polygons.foreach_set('material_index', L.k); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new(me.name, me); s.sc.collection.objects.link(o); e = o.modifiers.new('goc', 'EDGE_SPLIT'); e.split_angle = R(goc); return o
def kinh(s, vien, kinh_, day_, tran=True, tren=()):
    """Kính bảo hộ đẩy lên trán (tran) hoặc đeo trước mắt; dây ôm quanh đầu."""
    A, B = G.moc_mat(s); d = (A - B).length; P = G.hinh_goc(s); bv = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(q.vertices) for q in s.body.data.polygons if q.vertices[0] < 13380]); z0 = A.z + (.060 if tran else .0); L = Luoi(); t = (A + B) / 2
    if tren: V_, F_ = [Vector(p) for p in P], [tuple(q.vertices) for q in s.body.data.polygons if q.vertices[0] < 13380]; [(F_.extend(tuple(len(V_) + i for i in q.vertices) for q in o.data.polygons), V_.extend(Vector(p) for p in G.hinh_goc(s, o))) for o in tren]; bv = BVHTree.FromPolygons(V_, F_)   # đeo ngoài mũ, khăn
    mep = {}
    for e in (-1, 1):
        p = Vector((e * d * .52, -1, z0)); h = bv.ray_cast(Vector((p.x, -.6, z0)), Vector((0, 1, 0))); c = h[0]; n = (h[1] + Vector((0, -1, 0)) * .8).normalized(); Q = n.to_track_quat('Z', 'Y').to_matrix(); r = d * .40; mep[e] = max((c + Q @ Vector((k * r * 1.13, 0, .004)) for k in (-1, 1)), key=lambda q: e * q.x)
        for a, b, k, h0, h1 in ((1.0, .86, 0, .004, .020), (1.05, .90, 2, -.001, .006)):
            n_ = 28; V = [c + Q @ Vector((r * q * math.cos(i / n_ * math.tau) * 1.12, r * q * math.sin(i / n_ * math.tau) * .92, z)) for q, z in ((a, h0), (a, h1), (b, h1), (b, h0)) for i in range(n_)]; L.raw(V, [(j * n_ + i, j * n_ + (i + 1) % n_, ((j + 1) % 4) * n_ + (i + 1) % n_, ((j + 1) % 4) * n_ + i) for j in range(4) for i in range(n_)], k)
        V = [c + Q @ Vector((r * .88 * math.cos(i / 28 * math.tau) * 1.12, r * .88 * math.sin(i / 28 * math.tau) * .92, .014)) for i in range(28)] + [c + Q @ Vector((0, 0, .018))]; L.raw(V, [(i, (i + 1) % 28, 28) for i in range(28)], 1)
    a = bv.ray_cast(Vector((0, -.6, z0)), Vector((0, 1, 0)))[0]; L.box((0, a.y - .011, z0), (d * .28, .006, .010), .002, 2, None, 0); V = []; m = 56; y0 = t.y + .085
    for i in range(m + 1):
        g = R(38 + 284 * i / m) - math.pi / 2; q = Vector((math.cos(g), math.sin(g), 0)); zz = z0 - .012 * (1 + math.cos((i / m - .5) * math.tau)) * .5; h = bv.ray_cast(Vector((0, y0, zz)) + q * .30, -q); p = (h[0] if h[0] else Vector((0, y0, zz)) + q * .09) + q * .010; V += [p + Vector((0, 0, w)) for w in (-.010, .010)]
    V = [mep[1] + Vector((0, 0, w)) for w in (-.008, .008)] + V + [mep[-1] + Vector((0, 0, w)) for w in (-.008, .008)]   # hai đầu dây nối đúng mép gọng
    L.raw(V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(m + 2)], 2); o = luoi(s, 'kinh_bao_ho', L, vien, kinh_, day_); k = o.modifiers.new('day', 'SOLIDIFY'); k.thickness = .0014; G.gan_xuong(s, o, 'head'); return o
def day_lung(s, da_, kl, vai_, z=None, tui=True):
    """Thắt lưng da có túi đồ nghề, búa và cờ lê, gắn vào chậu."""
    o0 = [o for o in s.rig.children if o.type == 'MESH' and any(k in o.name for k in ('suit',)) and not o.hide_render]; V0, F0 = [], []; GL = {o for o in o0 if 'day_ra' in o.modifiers}; gl = .002 if GL else 0   # có áo ghi lê thì đo mặt ngoài thật của áo, đai thắt ra ngoài
    for o in GL: bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; b = len(V0); V0 += [v.co.copy() for v in e.vertices]; F0 += [tuple(b + i for i in q.vertices) for q in e.polygons]
    for o in o0 or [s.body]: P = G.hinh_goc(s, o); b = len(V0); V0 += [Vector(p) for p in P]; F0 += [tuple(b + i for i in q.vertices) for q in o.data.polygons if max(q.vertices) < (13380 if o is s.body else 1e9)]
    bv = BVHTree.FromPolygons(V0, F0); z = z or s.rig.data.bones['upperleg01.L'].head_local.z + .075; L = Luoi(); m = 60; pt = lambda g, h, x=.006: (lambda q: (lambda r: (r[0] if r[0] else q * .16 + Vector((0, 0, h))) + q * (x + gl))(bv.ray_cast(Vector((0, -.01, h)) + q * .45, -q)))(Vector((math.cos(g), math.sin(g), 0)))
    C = [pt(i / m * math.tau, z - .012 * math.cos(i / m * math.tau * 2)) for i in range(m)]; C = [(C[i - 1] + C[i] * 2 + C[(i + 1) % m]) / 4 for i in range(m)]; c0 = Vector((0, -.01, 0)); V = []
    for _ in range(14 if gl else 0):   # đai căng qua khe hở trước ngực áo ghi lê, không lõm vào
        r_ = [Vector((p.x, p.y + .01, 0)).length for p in C]; C = [(lambda k, p: Vector((p.x * k, (p.y + .01) * k - .01, p.z)))(max(1., (r_[i - 1] + r_[(i + 1) % m]) / 2 / r_[i]), p) for i, p in enumerate(C)]
    for i, p in enumerate(C): q = (p - c0); q.z = 0; q.normalize(); V += [p + q * x + Vector((0, 0, w)) for x, w in ((0, -.021), (.0035, -.021), (.0035, .021), (0, .021))]
    L.raw(V, [(4 * i + j, 4 * ((i + 1) % m) + j, 4 * ((i + 1) % m) + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(m) for j in range(4)], 0)
    def goc_(g): p = pt(g, z, .010); q = Vector((math.cos(g), math.sin(g), 0)); return p, Matrix((Vector((-q.y, q.x, 0)), q, Vector((0, 0, 1)))).transposed()
    p, M = goc_(-math.pi / 2)
    if gl: p = C[m * 3 // 4] + Vector((0, -.006, 0))   # khoá nằm trên mặt đai
    L.box(tuple(p), (.052, .006, .050), .003, 2, M, 1)
    g1, g2, g3 = (-2.45, -.62, -.18) if s.ma == 'NGUOI-001' else (2.62, .52, .10)   # túi đeo lệch ra sau hông: ngồi không cắm vào đùi
    for g, w, h in ((g1, .085, .115), (g2, .070, .095), (g3, .060, .13)) if tui else (): p, M = goc_(g); L.box(tuple(p + M @ Vector((0, .016, -h * .42))), (w, .030, h), .008, 3, M, 0); L.box(tuple(p + M @ Vector((0, .020, -.004))), (w * 1.04, .036, .034), .007, 3, M, 2)
    if tui: p, M = goc_(g1); L.box(tuple(p + M @ Vector((.012, .016, .040))), (.016, .010, .085), .003, 2, M, 1); L.box(tuple(p + M @ Vector((-.018, .016, .028))), (.012, .012, .075), .004, 2, M, 2); p, M = goc_(g3); L.box(tuple(p + M @ Vector((0, .018, -.012))), (.022, .018, .10), .006, 3, M, 2); L.box(tuple(p + M @ Vector((0, .018, .043))), (.075, .022, .024), .004, 2, M, 1)
    o = luoi(s, 'day_lung_do_nghe', L, da_, kl, vai_); o.parent = s.rig; gr = {k: o.vertex_groups.new(name=k) for k in ('root', 'upperleg01.L', 'upperleg01.R')}
    for v in o.data.vertices:   # túi treo: phần dưới lưng quần đi theo đùi khi ngồi, không chìm vào chân
        w = (.72 if s.ma == 'NGUOI-001' else .35) * max(0., min(1., (z - .026 - v.co.z) / .055)); gr['root'].add([v.index], 1 - w, 'REPLACE'); w and gr['upperleg01.' + ('L' if v.co.x > 0 else 'R')].add([v.index], w, 'REPLACE')
    q = o.modifiers.new('xuong', 'ARMATURE'); q.object = s.rig; o.modifiers.move(len(o.modifiers) - 1, 0)
    if s.ma != 'NGUOI-001': from do_them import ngoai_ao; ngoai_ao(s, o, .003)   # ngồi gập bụng: thắt lưng không chìm vào áo quần
    return o
def khan(s, m, day=1.0, ten='khan_co', che=False, seed=3, long_=0., ha=0.):
    """Khăn quàng dày quấn hai vòng, lộn xộn có nếp; che=True kéo lên tới mũi."""
    c = s.rig.data.bones['neck01']; zc = (c.head_local.z + c.tail_local.z) / 2; G_ = random.Random(seed); L = Luoi(); rows, cols = 26, 84; V = []; yc = c.head_local.y - .012; hi = .115 if che else .062
    if not che: P_ = G.hinh_goc(s)[:13380]; Lm, _r = G.moc_mat(s); cam = P_[(np.abs(P_[:, 0]) < .02) & (P_[:, 1] < Lm.y + .012) & (P_[:, 2] > c.head_local.z)][:, 2].min(); hi = max(.012, min(hi, cam - zc - .034 - ha))   # khăn dừng dưới cằm
    for j in range(rows + 1):
        v = j / rows; prof = math.sin(math.pi * (.04 + .92 * v)) ** .45
        for i in range(cols): a = i / cols * math.tau; f = .0060 * math.sin(3 * a + 7 * v) + .0032 * math.sin(5 * a - 9 * v) + .0014 * math.sin(11 * a + 13 * v); lop = .010 * (1 if (v * 3 + .25 * math.sin(a + 1)) % 1 < .5 else 0) * prof; r = (.062 + long_ * (.55 + .45 * v) + .034 * prof * day) * (1.10 - .34 * v) + f + lop; ty = 1.12 + .10 * (1 - v); V.append((r * math.cos(a), yc + r * ty * math.sin(a) - (.018 * v if che else 0) * max(0, -math.sin(a)), zc - .042 + (hi + .042) * v + .012 * math.cos(a - 1) * (1 - v) + .006 * math.sin(2 * a + 5 * v)))
    from do_them import cay   # đẩy khăn ra ngoài cổ áo để mũi ve áo không đâm qua
    kt = getattr(s, 'ti_khan', 1.); zh = getattr(s, 'ha_khan', 0.); V = [(x * kt, yc + (y - yc) * kt, zc + (z - zc) * kt - zh) for x, y, z in V] if kt != 1 else V   # trẻ em: khăn nhỏ theo cổ
    bv = cay(s, True, True); D = np.zeros((rows + 1, cols)); Va = np.array(V).reshape(rows + 1, cols, 3)
    for j in range(rows + 1):
        for i in range(cols):
            p = Vector(Va[j, i]); g = Vector((0, yc, p.z)); q = p - g; r0 = q.length; q /= r0; h = bv.ray_cast(g + q * .17, -q, .17)[0]
            if h: D[j, i] = min(.045, max(0, (h - g).length + .007 - r0))
    for _ in range(6): D = np.maximum(D, (np.roll(D, 1, 1) + np.roll(D, -1, 1) + np.vstack([D[1:], D[-1:]]) + np.vstack([D[:1], D[:-1]])) / 4)
    for j in range(rows + 1):
        for i in range(cols): p = Vector(Va[j, i]); q = p - Vector((0, yc, p.z)); V[j * cols + i] = tuple(p + q.normalized() * D[j, i])
    F = [(j * cols + i, j * cols + (i + 1) % cols, (j + 1) * cols + (i + 1) % cols, (j + 1) * cols + i) for j in range(rows) for i in range(cols)]; L.raw([Vector(v) for v in V], F, 0)
    n0 = len(V); vat_ = []; bn = cay(s, True, False)
    for e, x0, dai in ((0, -.045, .20), (1, -.012, .155)):
        W = []; nr = 18
        for j in range(nr + 1):
            v = j / nr
            for i in range(9): u = i / 8 - .5; W.append(Vector((x0 + .035 * v * (1 - 2 * e) + u * (.070 - .012 * v), yc - .118 - .022 * math.sin(v * 2.2) - .008 * e + .008 * math.sin(u * 9 + 4 * v + e), zc - .012 - dai * v + .006 * math.cos(5 * u + v))))
        if kt != 1: W = [Vector((p.x * kt, yc + (p.y - yc) * kt, zc + (p.z - zc) * kt - zh)) for p in W]
        for k_, p in enumerate(W):   # vạt khăn rủ sát ngực áo, còn nếp gợn, chỗ thắt vẫn phồng
            j, i = divmod(k_, 9); v = j / nr; h_ = bn.ray_cast(Vector((p.x, -.8, p.z)), Vector((0, 1, 0)))[0]; y_ = min((h_.y if h_ else p.y) - .0075 - .009 * (1 - e) * (1 - v) - .0045 * (1 + math.sin((i / 8 - .5) * 11 + 5 * v + 2 * e)), yc - .03); t_ = max(0, min(1, (v - .04) / .42)); t_ = t_ * t_ * (3 - 2 * t_); p.y += (y_ - p.y) * t_; vat_.append(t_)
        L.raw(W, [(j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i) for j in range(nr) for i in range(8)], 0)
    o = luoi(s, ten, L, m, goc=180); [o.modifiers.remove(q) for q in list(o.modifiers)]; u = o.modifiers.new('min', 'SUBSURF'); u.levels = u.render_levels = 1; k = o.modifiers.new('day', 'SOLIDIFY'); k.thickness = .0035
    if len(o.data.vertices) != n0 + len(vat_): G.gan_xuong(s, o, 'spine01'); return o
    from do_them import trong_so   # vòng khăn theo ngực trên, hai vạt theo mặt áo nên cúi người thì vạt cúi theo
    trong_so(s, o, True, False); g0 = o.vertex_groups.get('spine01') or o.vertex_groups.new(name='spine01'); ten_ = [g.name for g in o.vertex_groups]
    for v in o.data.vertices:
        t_ = vat_[v.index - n0] if v.index >= n0 else 0.; w_ = {ten_[g.group]: g.weight * t_ for g in v.groups}; w_['spine01'] = w_.get('spine01', 0) + 1 - t_
        for a_, x_ in w_.items(): o.vertex_groups[a_].add([v.index], x_, 'REPLACE')
    return o
