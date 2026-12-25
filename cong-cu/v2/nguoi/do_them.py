"""Khối dựng đồ dùng chung cho mọi nhân vật V2: chọn mảnh áo, lớp đắp bám thân, tấm vải rủ, miếng vá theo mặt áo, mũ, kính, râu, tóc dài."""
from nen_ng import *
import nen_ng as G
from nen import Luoi
from do_dung import luoi
from mathutils.kdtree import KDTree
from mathutils import noise as NOI_
import bmesh
XT = ('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger', 'shoulder', 'clavicle')
def z_(s, t):
    """Cao độ theo thân: 0 = khớp háng, 1 = gốc cổ (hệ bộ xương, chưa nhân tỉ lệ)."""
    B = s.rig.data.bones; a, b = B['upperleg01.L'].head_local.z, B['neck01'].head_local.z; return a + (b - a) * t
def vai_dinh(s, x):
    """Điểm trên mặt áo ở đỉnh vai tại hoành độ x."""
    c = s.rig.data.bones['neck01'].head_local; h = cay(s, True, True).ray_cast(Vector((x, c.y + .01, c.z + .06)), Vector((0, 0, -1)))[0]; return h or Vector((x, c.y, c.z - .02))
def bam_truoc(s, D, cao=.008, n=60):
    """Đường gấp khúc → đường cong nằm trên mặt áo phía trước ngực, dùng cho ống, dây tròn."""
    bv = cay(s, True, True); D = [Vector(p) for p in D]; tg = [0]; yc = s.rig.data.bones['neck01'].head_local.y; P = []
    for a, b in zip(D, D[1:]): tg.append(tg[-1] + (b - a).length)
    for i in range(n + 1): t = tg[-1] * i / n; k = max(q for q in range(len(D) - 1) if tg[q] <= t + 1e-9); P.append(D[k].lerp(D[k + 1], (t - tg[k]) / max(1e-6, tg[k + 1] - tg[k])))
    for _ in range(4): P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, n)] + [P[-1]]
    for p in P:
        if p.y < yc: h = bv.ray_cast(Vector((p.x, -1, p.z)), Vector((0, 1, 0)))[0]; p.y = min(p.y, h.y - cao) if h else p.y
    for _ in range(2): P = [P[0]] + [Vector((P[i].x, min(P[i].y, (P[i - 1].y + P[i + 1].y) / 2), P[i].z)) for i in range(1, n)] + [P[-1]]
    return P
def mo_mat(s, key, tren=.040, rong=.052):
    """Cắt mái tóc CC0 che mắt: bỏ mảng tóc nằm trước mặt, thấp hơn lông mày."""
    o = s.phu[key]; H = G.hinh_goc(s, o); L, Rr = G.moc_mat(s); xau = lambda p, k=0.: p[1] < L.y + .030 + k * .6 and abs(p[0]) < rong + k and p[2] < L.z + tren + k; s.xau_toc = xau; return o
def vanh_tai(s):
    """Chỉ số các đỉnh vành tai trên lưới người MPFB, đọc từ bộ target CC0 chỉnh cỡ tai."""
    if getattr(s, '_vanh_tai', None) is None:
        import gzip, sys; goc_ = next(Path(m.__file__).parent for k, m in list(sys.modules.items()) if k.endswith('mpfb') and getattr(m, '__file__', None)); R_ = set()
        for b in 'lr':
            T_ = [l.split() for l in gzip.open(goc_ / 'data' / 'targets' / 'ears' / f'{b}-ear-wing-incr.target.gz', 'rt') if l.strip() and l[0] != '#']; D = {int(t[0]): sum(float(q) ** 2 for q in t[1:4]) ** .5 for t in T_}; to = max(D.values()); R_ |= {k for k, v in D.items() if v > .10 * to}
        s._vanh_tai = R_
    return s._vanh_tai
def mep_buoc(s, key):
    """Đường chân tóc cho kiểu buộc sau gáy: vát từ thái dương tới trước tai; quanh tai chỉ khoét đúng hình vành tai, tóc trên và sau tai giữ nguyên."""
    L, Rr = G.moc_mat(s); X0, Y0 = [-.02, .008, .020, .034, .050, .064], [.046, .034, .012, -.004, -.013, -.012]; P = G.hinh_goc(s); T2, xo = {}, {}
    for e in (-1, 1): I = [i for i in vanh_tai(s) if P[i][0] * e > 0]; K_ = KDTree(len(I)); [K_.insert((0, P[i][1], P[i][2]), n) for n, i in enumerate(I)]; K_.balance(); T2[e] = K_; xo[e] = min(abs(P[i][0]) for i in I)
    def xau(p, k=0.):
        y = p[1] - L.y; e = 1 if p[0] > 0 else -1
        if y < .058: return abs(p[0]) > .030 and p[2] - L.z < float(np.interp(y, X0, Y0)) + k
        return abs(p[0]) > xo[e] - .004 and T2[e].find((0, p[1], p[2]))[2] < .0030 + k * .35
    s.xau_toc = xau; return (0., L.y + .158, L.z + .026)
def ha_rang(s, tren=.0036, duoi=.0030, luoi_=.0045):
    """Hạ hai hàm răng vài mm để há miệng thấy cả răng trên; lúc ngậm miệng môi vẫn che kín."""
    o = s.phu.get('teeth_base')
    if o is None: return
    g = phan(o); P = G.hinh_goc(s, o); tb = {i: P[g == i][:, 2].mean() for i in np.unique(g)}; giua = np.median(P[:, 2]); d = np.array([-(tren if tb[i] > giua else duoi) for i in g]); kb = o.data.shape_keys.key_blocks if o.data.shape_keys else None
    for D in ([k.data for k in kb] if kb else [o.data.vertices]):
        for i, v in enumerate(D): v.co = v.co + Vector((0, 0, d[i]))
    if kb and s.ma != 'NGUOI-001':   # chu môi (O, Ô, U): răng ở nguyên trong hàm, lùi vào và tách ra để thấy khoang miệng chứ không lấp kín khe môi
        goc_ = np.empty(len(o.data.vertices) * 3); kb[0].data.foreach_get('co', goc_); goc_ = goc_.reshape(-1, 3); D_ = np.zeros_like(goc_); D_[:, 1] = 1.; D_[:, 2] = [tren if tb[i] > giua else -duoi for i in g]
        for u, y_, z_ in (('bc_mouth-protusion', .0045, .9), ('bc_mouth-pursing', .0090, 1.6)):
            if u in kb: kb[u].data.foreach_set('co', (goc_ + D_ * np.array([0, y_, z_])).ravel())
        for sl in o.material_slots:   # môi chúm che sáng: răng tối dần theo độ chu môi
            nt = sl.material.node_tree; N_, K_, b_ = G._nut(sl.material)
            if not b_: continue
            v_ = N_.new('ShaderNodeValue'); v_.name = 'bong_moi'; dr = v_.outputs[0].driver_add('default_value').driver; dr.type = 'SCRIPTED'
            for ten, u in (('a', 'mouth-protusion'), ('b', 'mouth-pursing')): w_ = dr.variables.new(); w_.name = ten; w_.targets[0].id_type = 'KEY'; w_.targets[0].id = s.body.data.shape_keys; w_.targets[0].data_path = f'key_blocks["bc_{u}"].value'
            dr.expression = '1-0.86*min(1,0.55*a+0.95*b)'; c_ = N_.new('ShaderNodeCombineXYZ'); [K_.new(v_.outputs[0], q) for q in c_.inputs]; K_.new(G._tron(N_, K_, 1., G._mau(K_, b_), c_.outputs[0], 'MULTIPLY'), b_.inputs['Base Color']); i_ = b_.inputs['Emission Strength']; e_ = i_.links[0].from_socket if i_.is_linked else i_.default_value; K_.new(G._mt(N_, K_, 'MULTIPLY', v_.outputs[0], e_), b_.inputs['Emission Strength'])
    l = s.phu.get('tongue01')
    if l is not None and s.ma != 'NGUOI-001':   # nâng lưỡi để há miệng thấy lưỡi hồng, không phải hố đen
        kb = l.data.shape_keys.key_blocks if l.data.shape_keys else None
        for D in ([k.data for k in kb] if kb else [l.data.vertices]):
            for v in D: v.co = v.co + Vector((0, 0, luoi_))
        for sl in l.material_slots: b = G._nut(sl.material)[2]; b.inputs['Emission Color'].default_value = (.62, .20, .17, 1); b.inputs['Emission Strength'].default_value = .035
        m = bpy.data.materials.new(s.ma + '_khoang_mieng'); m.use_nodes = True; b = G._nut(m)[2]; b.inputs['Base Color'].default_value = (.20, .035, .03, 1); b.inputs['Roughness'].default_value = .6; b.inputs['Emission Color'].default_value = (.30, .05, .04, 1); b.inputs['Emission Strength'].default_value = .10
        y0 = P[:, 1].min(); L = Luoi(); V = [Vector((.021 * math.cos(i / 24 * math.tau), y0 + .024 - .006 * abs(math.cos(i / 24 * math.tau)), giua - .006 + .021 * math.sin(i / 24 * math.tau))) for i in range(24)]; L.raw(V + [Vector((0, y0 + .032, giua - .006))], [(i, (i + 1) % 24, 24) for i in range(24)], 0); bo_xuong(s, luoi(s, 'khoang_mieng', L, m), 'head')   # vòm miệng đỏ sẫm thay hố đen
def ep_toc(s, key, k=.22, tu=.009):
    """Ép khối tóc CC0 sát đầu và cổ hơn, bớt phồng kiểu mũ bảo hiểm."""
    o = s.phu[key]; H = G.hinh_goc(s, o); bv = cay(s, False); n = len(H); D = np.zeros((n, 3))
    for i, p in enumerate(H):
        h, nn, _, d = bv.find_nearest(Vector(p))
        if h and d > tu: D[i] = np.array(h - Vector(p)) / d * (d - tu) * (1 - k)
    E = np.array([tuple(e.vertices) for e in o.data.edges]); C = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]
    for _ in range(12): A = np.zeros_like(D); np.add.at(A, E[:, 0], D[E[:, 1]]); np.add.at(A, E[:, 1], D[E[:, 0]]); D = .4 * D + .6 * A / C
    for i, v in enumerate(o.data.vertices): v.co = v.co + Vector(D[i])
    o.data.update()
def cat_the(s, key, le=.030):
    """Sau khi đã mọc sợi: bỏ hẳn mảng thẻ tóc quanh vùng mặt, chỉ còn sợi thật tạo đường mái."""
    o = s.phu[key]; H = G.hinh_goc(s, o); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i, p in enumerate(H) if s.xau_toc(p, le)], context='VERTS'); bm.to_mesh(o.data); bm.free()
def nen_da_dau(s, key, mau):
    """Nhuộm sẫm da đầu dưới tóc để khe tóc không lộ da sáng."""
    P = G.hinh_goc(s); o = s.phu[key]; H = G.hinh_goc(s, o); th = BVHTree.FromPolygons([Vector(p) for p in H], [tuple(q.vertices) for q in o.data.polygons]); L, Rr = G.moc_mat(s); al = G.anh_alpha(o); v = np.zeros(len(P)); TAI = vanh_tai(s)
    for i in range(13380):
        if P[i][2] > L.z - .06 and P[i][1] > L.y + (.012 if P[i][2] > L.z + .055 else .062):
            h = th.find_nearest(Vector(P[i]), .022)
            if i in TAI or key.startswith('ponytail') and P[i][1] < L.y + .048 and s.xau_toc(P[i], -.002): continue   # đúng vành tai và thái dương giữ màu da, sau tai vẫn sẫm
            if h[0]: v[i] = 1 if P[i][1] > L.y + .10 else min(1, al(h[0], h[2]) * 1.2)
    if key == 'short01': i = np.nonzero((P[:, 2] > L.z - .06) & (np.arange(len(P)) < 13380))[0]; v[i] = np.clip((G.lam_mem(P[i], P[i], v[i], .014) - .30) * 2.4, 0, 1)
    G.thuoc_tinh(s, 'da_dau', v)
    for sl in s.body.material_slots:
        N, K, b = G._nut(sl.material)
        if b: a = N.new('ShaderNodeAttribute'); a.attribute_name = 'da_dau'; K.new(G._tron(N, K, G._map(N, K, a.outputs['Fac'], .35, .85, 0, .92), G._mau(K, b), tuple(x * .8 for x in mau)), b.inputs['Base Color'])
def so_mi_chi_tiet(s, mt, nut, tui_=(.62, .080), so=6, x=.004, day_=(.93, .06), chi=None):
    """Áo sơ mi, áo khoác vải: nẹp cúc, hàng cúc, hai túi ngực có nắp."""
    a, b = z_(s, day_[0]), z_(s, day_[1]); ao_ = cay(s, True, False)
    while a > b + .1 and not all((lambda h: h is not None and h.y < s.rig.data.bones['spine01'].head_local.y)(ao_.ray_cast(Vector((x + q, -.7, a)), Vector((0, 1, 0)))[0]) for q in (-.016, 0, .016)): a -= .004   # đỉnh nẹp dừng ở đáy cổ áo, không đứng trơ trên da
    a -= .006; mieng(s, 'nep_cuc', mt, (x, (a + b) / 2), .032, abs(a - b), day=.0022, nx=3, nz=30, off=.0016); bv = cay(s, True, True); L = Luoi()
    for i in range(so):
        z = a + (b - a) * (i + .5) / so; h, n, _, _ = bv.ray_cast(Vector((x, -.7, z)), Vector((0, 1, 0)))
        if h: L.lathe([(.0066, 0), (.0070, .0016), (.0058, .0026), (.0048, .0020), (0, .0020)], h + Vector((0, -.0040, 0)), (0, -1, 0), 18, 0)
    vat_ = luoi(s, 'cuc_ao', L, nut); trong_so(s, vat_, True, False); ngoai_ao(s, vat_, .0016)
    if tui_: [tui(s, f'tui_nguc_{k}', mt, (k * tui_[1], z_(s, tui_[0])), .092, .105, .005) for k in (-1, 1)]
def do_dang_mac(s): return [o for o in s.rig.children if o.type == 'MESH' and 'suit' in o.name and not o.hide_render]
def mac(s, key, giu=None, VL=None, luat=None, day=0., nep=1.):
    """Mặc món CC0: giu = số hiệu các mảnh rời cần giữ (0 = mảnh to nhất), VL = vật liệu cho từng mảnh theo thứ tự trong giu."""
    o = s.them_do('clothes', key, 'Clothes'); g = phan(o); giu = giu if giu is not None else sorted(set(g))
    if len(giu) < len(set(g)):
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in range(len(g)) if g[i] not in giu], context='VERTS'); bm.to_mesh(o.data); bm.free(); g = np.array([q for q in g if q in giu])
    if VL:
        o.data.materials.clear(); [o.data.materials.append(m) for m in VL]; bang = {q: min(i, len(VL) - 1) for i, q in enumerate(giu)}; me = o.data
        for f in me.polygons: f.material_index = luat(f) if luat else bang[g[f.vertices[0]]]
    if key == 'male_casualsuit05' and VL and len(VL) > 2 and 2 in giu: lot_nguc(s, o, VL[2])
    if day: d = o.modifiers.new('phong', 'DISPLACE'); d.strength = day; d.mid_level = 0
    if nep: nep_vai(s, o, nep, sum(map(ord, s.ma + key)))
    if getattr(s, 'day_quan', False):   # đáy quần theo hai đùi khi ngồi, không thõng xuống giữa hai chân
        z0 = s.rig.data.bones['root'].head_local.z; P = G.hinh_goc(s, o); L, R_ = o.vertex_groups['upperleg01.L'], o.vertex_groups['upperleg01.R']; h = o.vertex_groups.new(name='day_quan')
        for v, p in zip(o.data.vertices, P):
            d = max(0, min(1, (z0 - .03 - p[2]) / .06)) * max(0, 1 - max(0, abs(p[0]) - .02) / .05); k = .8 * d
            if d <= 0 or p[2] < z0 - .25: continue
            for q in list(v.groups):
                if q.group != h.index: o.vertex_groups[q.group].add([v.index], q.weight * (1 - k), 'REPLACE')
            L.add([v.index], k * .5, 'ADD'); R_.add([v.index], k * .5, 'ADD'); h.add([v.index], d, 'REPLACE')
        q = o.modifiers.new('day_quan', 'CORRECTIVE_SMOOTH'); q.factor = .5; q.iterations = 15; q.use_only_smooth = True; q.vertex_group = 'day_quan'; o.modifiers.move(len(o.modifiers) - 1, [w.type for w in o.modifiers].index('ARMATURE') + 1)
    s.mon = getattr(s, 'mon', []) + [o]; return o
def lot_nguc(s, o, mt, rong=.075):
    """Áo casualsuit05 hở giữa ngực và ẩn thân bên dưới: hiện lại dải thân giữa ngực, phủ vải áo trong làm áo lót."""
    P = G.hinh_goc(s); me = s.body.data; z1, z0 = z_(s, .90), z_(s, .30); C = {i for i in range(13380) if abs(P[i][0]) < rong and z0 < P[i][2] < z1 and P[i][1] < .02}; ten = [m.vertex_group for m in s.body.modifiers if m.type == 'MASK']; n = 0
    for g in [s.body.vertex_groups[t] for t in ten if t in s.body.vertex_groups]:
        if g.name == 'body' or 'helper' in g.name.lower(): continue
        g.remove(sorted(C)); n += 1
    zc = z1 - .026; lop(s, 'ao_lot', s.body, lambda p, w: abs(p.x) < rong + .012 and p.y < .03 and z0 - .02 < p.z < zc + .030 * (p.x / rong) ** 2, mt, phong=.0022, day=.0012)   # áo lót là lớp riêng, cổ tròn đã nắn mép; phía trên cổ áo là da
    print('LOT_NGUC', s.ma, len(C), ten, n, flush=True)
def vai_moi(s, ten, mau, **kw): m = G.vai(G.vl(s, ten, mau, .85), mau=mau, bo_anh=True, **kw); m.use_fake_user = True; return m   # MPFB dọn vật liệu chưa gán, phải giữ tới lúc mặc
def _nguon(s, ao=True, tay=True):
    """Đỉnh dáng gốc, mặt và trọng số của thân cùng áo; tay=False bỏ cánh tay."""
    V, F, W = [], [], []
    for o in ([s.body] + (do_dang_mac(s) if ao else [])):
        P = G.hinh_goc(s, o); ten = {g.index: g.name for g in o.vertex_groups}; b = len(V); w = [{ten[g.group]: g.weight for g in v.groups if ten.get(g.group) in s.rig.data.bones and g.weight > .01} for v in o.data.vertices]; V += [Vector(p) for p in P]; W += w; lim = 13380 if o is s.body else 10 ** 9
        for q in o.data.polygons:
            if max(q.vertices) >= lim: continue
            if not tay and sum(sum(x for k, x in w[i].items() if k.startswith(XT[:5])) for i in q.vertices) / len(q.vertices) > .45: continue
            F.append(tuple(b + i for i in q.vertices))
    return V, F, W
def cay(s, ao=True, tay=False): V, F, W = _nguon(s, ao, tay); return BVHTree.FromPolygons(V, F)
def trong_so(s, o, ao=True, tay=True, sua=None, k=5):
    """Chép trọng số xương từ mặt gần nhất rồi gắn bộ xương; sua(p, w) cho phép đổi trọng số theo vị trí."""
    V, F, W = _nguon(s, ao, tay); dung = sorted({i for f in F for i in f}); kd = KDTree(len(dung)); [kd.insert(V[i], i) for i in dung]; kd.balance(); nh = {}
    for v in o.data.vertices:
        t = {}
        for co, i, d in kd.find_n(v.co, k):
            q = 1 / (d + 1e-3) ** 2
            for b, w in W[i].items(): t[b] = t.get(b, 0) + w * q
        S = sum(t.values()) or 1; t = {b: w / S for b, w in t.items() if w / S > .01}; t = sua(v.co, t) if sua else t
        for b, w in t.items(): nh.setdefault(b, []).append((v.index, w))
    for b, L in nh.items():
        g = o.vertex_groups.new(name=b)
        for i, w in L: g.add([i], w, 'REPLACE')
    o.parent = s.rig; a = o.modifiers.new('xuong', 'ARMATURE'); a.object = s.rig; o.modifiers.move(len(o.modifiers) - 1, 0); return o
def theo_ao(s, o):
    """Lớp áo ngoài (ghi lê) nhận đúng trọng số xương của lớp áo ngay dưới nó, nên không vểnh khi hạ tay."""
    x = {b.name for b in s.rig.data.bones}; [o.vertex_groups.remove(g) for g in list(o.vertex_groups) if g.name in x]; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type == 'ARMATURE']; h = o.hide_render, o.parent; o.hide_render = True; o.parent = None; trong_so(s, o, True, True); o.hide_render = h[0]; return o
def vat(s, ten, V, F, mt, k=None, min_=0, day=0., tron=True):
    me = bpy.data.meshes.new(f'{s.ma}_{ten}'); me.from_pydata([tuple(v) for v in V], [], F); [me.materials.append(m) for m in (mt if isinstance(mt, (list, tuple)) else [mt])]; [setattr(p, 'use_smooth', tron) for p in me.polygons]
    if k is not None: me.polygons.foreach_set('material_index', k)
    me.validate(); me.update(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if False else None; bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(me.name, me); s.sc.collection.objects.link(o)
    if min_: q = o.modifiers.new('min', 'SUBSURF'); q.levels = q.render_levels = min_
    if day: q = o.modifiers.new('day', 'SOLIDIFY'); q.thickness = day; q.offset = 1
    return o
def lop(s, ten, nguon, chon, mt, phong=.006, day=.003, lang=0, vien=14, ngoai=False):
    """Lớp đắp từ mặt có sẵn của nguon: chon(tâm mặt, trọng số trung bình) → giữ. Dùng cho áo ghi lê, giáp, mũ trùm, tạp dề ôm."""
    P = G.hinh_goc(s, nguon); tn = {g.index: g.name for g in nguon.vertex_groups}; W = [{tn[g.group]: g.weight for g in v.groups if tn.get(g.group) in s.rig.data.bones} for v in nguon.data.vertices]; F = []
    for q in nguon.data.polygons:
        if nguon is s.body and max(q.vertices) >= 13380: continue
        w = {}
        for i in q.vertices:
            for b, x in W[i].items(): w[b] = w.get(b, 0) + x / len(q.vertices)
        if chon(Vector(P[list(q.vertices)].mean(0)), w): F.append(tuple(q.vertices))
    dung = sorted({i for f in F for i in f}); m = {v: i for i, v in enumerate(dung)}; canh = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): canh[frozenset((a, b))] = canh.get(frozenset((a, b)), 0) + 1
    ke = {}
    for e, c in canh.items():
        if c == 1: a, b = tuple(e); ke.setdefault(a, []).append(b); ke.setdefault(b, []).append(a)
    bv = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(q.vertices) for q in nguon.data.polygons]); X = {i: Vector(P[i]) for i in dung}   # nắn mép cắt cho liền nét, vẫn nằm trên mặt áo
    for _ in range(vien):
        Y = {i: (X[i] * 2 + sum((X[k] for k in ks), Vector())) / (2 + len(ks)) for i, ks in ke.items() if len(ks) == 2}
        for i, p in Y.items(): X[i] = bv.find_nearest(p)[0]
    if ngoai:   # đẩy ra khỏi lớp áo đang mặc: khoảng cách đo bằng tia, làm mượt rồi mới dời
        ao = cay(s, True, True); no = {i: Vector() for i in dung}
        for f in F:
            a, b, c = X[f[0]], X[f[1]], X[f[2]]; nn = (b - a).cross(c - a)
            for i in f: no[i] += nn
        no = {i: n.normalized() for i, n in no.items()}; K = {i: set() for i in dung}; [K[a].update((b,)) or K[b].update((a,)) for e in canh for a, b in [tuple(e)]]; D = {}
        for i in dung: h = ao.ray_cast(X[i] + no[i] * .07, -no[i], .08)[0]; D[i] = max(0., (h - X[i]).dot(no[i])) if h else 0.
        for _ in range(3): D = {i: max([D[i]] + [D[k] for k in K[i]]) for i in dung}
        for _ in range(4): D = {i: sum((D[k] for k in K[i]), D[i]) / (len(K[i]) + 1) for i in dung}
        for i in dung: X[i] = X[i] + no[i] * (D[i] + phong + day)
        phong = 0.
        for _ in range(3): X = {i: X[i].lerp(sum((X[k] for k in K[i]), Vector()) / len(K[i]), .5) if len(ke.get(i, ())) != 2 and K[i] else X[i] for i in dung}
    o = vat(s, ten, [X[i] for i in dung], [tuple(m[i] for i in f) for f in F], mt)
    for b in {b for i in dung for b in W[i]}: o.vertex_groups.new(name=b)
    for i in dung:
        for b, x in W[i].items(): o.vertex_groups[b].add([m[i]], x, 'REPLACE')
    if lang: q = o.modifiers.new('lang', 'SMOOTH'); q.iterations = lang; q.factor = .5
    q = o.modifiers.new('phong', 'DISPLACE'); q.strength = phong; q.mid_level = 0; q = o.modifiers.new('day', 'SOLIDIFY'); q.thickness = day; q.offset = 1; o.parent = s.rig; a = o.modifiers.new('xuong', 'ARMATURE'); a.object = s.rig; o.modifiers.move(len(o.modifiers) - 1, 0); return o
def muot_ts(o, vong=10):
    """Làm mượt trọng số xương theo lưới để tấm vải cong đều giữa hai chân."""
    g = [q.name for q in o.vertex_groups]; n = len(o.data.vertices); W = np.zeros((n, len(g)))
    for v in o.data.vertices:
        for q in v.groups: W[v.index, q.group] = q.weight
    E = np.array([tuple(e.vertices) for e in o.data.edges]); D = np.bincount(E.ravel(), minlength=n)[:, None]
    for _ in range(vong): A = np.zeros_like(W); np.add.at(A, E[:, 0], W[E[:, 1]]); np.add.at(A, E[:, 1], W[E[:, 0]]); W = .4 * W + .6 * A / np.maximum(D, 1)
    W /= W.sum(1)[:, None] + 1e-9
    for k, t in enumerate(g): vg = o.vertex_groups[k]; [vg.add([i], float(W[i, k]), 'REPLACE') if W[i, k] > .004 else vg.remove([i]) for i in range(n)]
def ngoai_ao(s, o, cach=.005, chi=None):
    """Giữ lớp phủ luôn nằm ngoài quần áo bên trong ở mọi dáng (Shrinkwrap mặt ngoài, đặt sau bộ xương)."""
    for q in (chi or [q for q in do_dang_mac(s) if q is not o]):
        m = o.modifiers.new('ngoai_ao', 'SHRINKWRAP'); m.target = q; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE'; m.offset = cach / s.rig.scale.x; k = next(i for i, x in enumerate(o.modifiers) if x.type == 'ARMATURE'); o.modifiers.move(len(o.modifiers) - 1, k + 1)
    return o
def _nh(x, y, z, seed=0):
    """Nhiễu giá trị mượt 0..1 trên mảng tọa độ (numpy)."""
    T = np.random.default_rng(seed + 4001).random((32, 32, 32)); C = [np.asarray(q, float) + 977.0 for q in np.broadcast_arrays(x, y, z)]; I = [np.floor(q).astype(int) for q in C]; U = [(q - i) for q, i in zip(C, I)]; U = [u * u * (3 - 2 * u) for u in U]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + T[(I[0] + a) % 32, (I[1] + b) % 32, (I[2] + c) % 32] * (U[0] if a else 1 - U[0]) * (U[1] if b else 1 - U[1]) * (U[2] if c else 1 - U[2])
    return r
def _gap(x, y, z, seed):
    """Sống nếp: đỉnh gọn, lòng rộng như vải dồn; nhiễu dị hướng nên không thành sóng đều."""
    a = 1 - np.abs(2 * _nh(x, y, z, seed) - 1); b = 1 - np.abs(2 * _nh(x * 1.9 + 7, y * 1.6, z * 1.9, seed + 1) - 1); return np.clip(a, 0, 1) ** 3.2 * .75 + np.clip(b, 0, 1) ** 3.0 * .35 - .22
def phong_ao(s, o, rong, chon=None, nhieu=.010):
    """Áo rộng quá khổ: nướng thẳng độ phồng vào lưới, tay áo tỏa tròn quanh xương, thân theo pháp tuyến đã làm mượt nên vải không tự cắt; gọi trước nep_vai. rong = hàm(P) trả độ phồng (m) từng đỉnh."""
    P = G.hinh_goc(s, o); n = len(P); me = o.data; E = np.array([tuple(e.vertices) for e in me.edges]); C = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]; B = s.rig.data.bones; gn = {x.index: x.name for x in o.vertex_groups}
    def lang(D, k):
        for _ in range(k): A = np.zeros_like(D); np.add.at(A, E[:, 0], D[E[:, 1]]); np.add.at(A, E[:, 1], D[E[:, 0]]); D = D + (A / C - D) * .6
        return D
    xa = np.full(n, 9.); R_ = np.zeros((n, 3))
    for sd in 'LR':
        for b in ('upperarm01.', 'upperarm02.', 'lowerarm01.', 'lowerarm02.'): a_, b_ = np.array(B[b + sd].head_local), np.array(B[b + sd].tail_local); u = b_ - a_; t = np.clip((P - a_) @ u / (u @ u), 0, 1)[:, None]; r = P - a_ - t * u; d = np.linalg.norm(r, axis=1); k = d < xa; xa[k] = d[k]; R_[k] = r[k] / (d[k][:, None] + 1e-9)
    ta = lang(np.array([[min(1., sum(x.weight for x in v.groups if gn[x.group].startswith(('upperarm', 'lowerarm', 'wrist'))))] for v in me.vertices]), 10); nr = np.array([tuple(v.normal) for v in me.vertices]); kh = {}; [kh.setdefault(tuple(np.round(p, 4)), []).append(i) for i, p in enumerate(P)]
    for L in kh.values():
        if len(L) > 1: nr[L] = nr[L].mean(0)
    D = lang(R_ * ta + lang(nr, 40) * (1 - ta), 8); D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9; q = np.array([NOI_.noise(Vector(p) * 9) for p in P]); w = np.asarray(rong(P)); X = (D * (w * (1 + nhieu / max(1e-6, w.max()) * q))[:, None]).astype(np.float64)
    for L in kh.values():
        if len(L) > 1: X[L] = X[L].mean(0)
    for kb in ([me] if not me.shape_keys else [me] + list(me.shape_keys.key_blocks)):
        V = kb.vertices if kb is me else kb.data; a = np.empty(n * 3); V.foreach_get('co', a); V.foreach_set('co', a + X.ravel())
    me.update(); return o
def nep_vai(s, o, muc=1., seed=0):
    """Nếp vải thật trên lưới: dồn ở khuỷu, gối, cổ chân, eo, kéo chéo từ nách và đáy quần, cộng độ chùng nhẹ toàn thân. Dựng ở dáng gốc nên không trôi."""
    B = s.rig.data.bones; bm = bmesh.new(); bm.from_mesh(o.data)
    while len(bm.verts) < 15000: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.35)
    bm.to_mesh(o.data); bm.free(); P = G.hinh_goc(s, o); n = len(P); E = np.array([tuple(e.vertices) for e in o.data.edges]); C = np.maximum(np.bincount(E.ravel(), minlength=n), 1)[:, None]
    def lang(D, vong, w=1.):
        for _ in range(vong): A = np.zeros_like(D); np.add.at(A, E[:, 0], D[E[:, 1]]); np.add.at(A, E[:, 1], D[E[:, 0]]); D = D + (A / C - D) * .6 * w
        return D
    if s.thong_so['gioi'] < .5:   # vải căng phẳng qua ngực thay vì ôm từng khối; làm trước khi đặt nếp để nếp còn nguyên
        a, b = z_(s, .42), z_(s, .93); w = np.clip(1.6 - np.abs((P[:, 2] - (a + b) / 2) / (b - a)) * 2.6, 0, 1) * (P[:, 1] < .03) * (P[:, 2] > a) * (P[:, 2] < b); P = lang(P, 26, w[:, None]); o.data.vertices.foreach_set('co', P.ravel()); o.data.update()
    nr = np.array([tuple(v.normal) for v in o.data.vertices]); kh = {}; [kh.setdefault(tuple(np.round(p, 4)), []).append(i) for i, p in enumerate(P)]
    for L in kh.values():
        if len(L) > 1: nr[L] = nr[L].mean(0)
    nr = lang(nr, 3); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-9; d = np.zeros(n); x, y, z = P.T
    def chi_(a, b, tam, rong, buoc, cao, xoan, k):
        """Nếp vòng chéo quanh chi a→b, dồn tại vị trí tam (m tính từ a); buoc: khoảng cách nếp, xoan: độ chéo."""
        a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); v = P - a; t = v @ u; r = v - t[:, None] * u; R1 = np.linalg.norm(r, axis=1); e = np.cross(u, (0, 1, 0)); e /= np.linalg.norm(e); f = np.cross(u, e); ca, sa = (r @ e) / (R1 + 1e-6), (r @ f) / (R1 + 1e-6); m = np.exp(-((t - tam) / rong) ** 2) * (R1 < .135); q = t / buoc + xoan * ca + .5 * xoan * sa; return m * cao * _gap(q, ca * 1.15 + 3, sa * 1.15 + q * .12, seed + k)
    for i, sd in enumerate('LR'):
        h, k, c = (B[g + sd].head_local for g in ('upperleg01.', 'lowerleg01.', 'foot.')); q = (k - h).length; w = (c - k).length; d += chi_(h, k, q * .99, .085, .034, .0125, .55, 11 + i) + chi_(h, k, .03, .075, .042, .0095, 1.3, 21 + i) + chi_(h, k, q * .55, .16, .075, .0050, 1.5, 31 + i) + chi_(k, c, w - .035, .075, .030, .0140, .35, 41 + i) + chi_(k, c, w * .45, .15, .070, .0060, 1.2, 51 + i)
        h, k, c = (B[g + sd].head_local for g in ('upperarm01.', 'lowerarm01.', 'wrist.')); q = (k - h).length; w = (c - k).length; d += chi_(h, k, q * .98, .070, .027, .0105, .50, 61 + i) + chi_(k, c, w - .035, .060, .024, .0085, .35, 71 + i) + chi_(h, k, q * .40, .10, .050, .0060, 1.2, 81 + i) + chi_(k, c, w * .5, .08, .045, .0045, 1.0, 91 + i)
    zc, ze = z_(s, .02), z_(s, .72); ax = np.abs(x); than = (ax < .21) & (z > zc - .05) & (z < ze + .07); d += than * np.exp(-((z - zc - .06) / .085) ** 2) * .0105 * _gap(z / .036 + ax * 2.2, x * 7, y * 7, seed + 101)
    d += than * np.exp(-((z - ze + .05) / .12) ** 2) * np.clip((ax - .04) / .07, 0, 1) * .0085 * _gap((z * .75 - ax * 1.1) / .042, ax * 5 + np.sign(x) * 3, y * 4, seed + 111); d += than * .0050 * _gap((z * .5 + x * .9) / .10, (x * .5 - z) * 3.0, y * 5, seed + 121)
    d += .0050 * (_nh(x * 11, y * 11, z * 7, seed + 131) - .5)
    vien = np.zeros(n); dem = {}
    for f in o.data.polygons:
        for k in f.edge_keys: dem[k] = dem.get(k, 0) + 1
    for (a, b), c in dem.items():
        if c == 1: vien[a] = vien[b] = 1
    vien = np.clip(lang(vien[:, None], 2)[:, 0] * 1.6, 0, 1); Q = P + nr * (np.clip(d * muc * 1.25, -.0024, .0140) * (1 - .75 * vien))[:, None]; o.data.vertices.foreach_set('co', Q.ravel()); o.data.update(); gap_mep(s, o); return o
def gap_mep(s, o, toi_da=.016, ho=.0022):
    """Gấu tay, gấu áo, ống quần: gập mép vào trong tới sát da nên không còn viền đen của lòng áo."""
    bv = cay(s, False, True); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); E = [e for e in bm.edges if e.is_boundary]; nh = {v: v.normal.copy() for e in E for v in e.verts}; r = bmesh.ops.extrude_edge_only(bm, edges=E); moi = [q for q in r['geom'] if isinstance(q, bmesh.types.BMVert)]
    for v in moi:
        h, nn, _, d = bv.find_nearest(v.co)
        if h: q = (h + nn * ho) - v.co; v.co += q * min(1, toi_da / max(1e-6, q.length))
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o
def B_goc(s):
    """Góc nghỉ giữa xương gốc và hai xương đùi, để bộ điều khiển chỉ đo phần gập thêm."""
    B = s.rig.data.bones; r = B['root'].matrix_local.to_quaternion(); G2 = [r.rotation_difference(B['upperleg01.' + k].matrix_local.to_quaternion()).angle for k in 'LR']; return [min(a, math.tau - a) for a in G2]   # góc luôn lấy phần nhỏ hơn 180 độ
def bao(s, ten, mt, g0, g1, z0, z1, off=.012, loe=.10, nep=.012, so_nep=9, hang=34, cot=72, day=.003, ho=0., seed=1, chan=True, bo_tay=True, dau=None, ngoi=0., vo_cung=False):
    """Tấm vải rủ quanh thân từ góc g0 tới g1 (độ, 0 = trước mặt, 90 = bên trái nhân vật), từ cao z0 xuống z1. Bán kính chỉ tăng khi đi xuống như vải treo."""
    bv = cay(s, True, not bo_tay); G_ = random.Random(seed); kin = abs(g1 - g0) >= 359.9; n = cot if kin else cot + 1; yc = -.01; R_ = np.zeros((hang + 1, n)); ph = [G_.uniform(0, 6.28) for _ in range(4)]
    for j in range(hang + 1):
        z = z0 + (z1 - z0) * j / hang
        for i in range(n):
            a = R(g0 + (g1 - g0) * i / cot); q = Vector((math.sin(a), -math.cos(a), 0)); h = bv.ray_cast(Vector((0, yc, z)) + q * .9, -q)[0]; R_[j, i] = (h - Vector((0, yc, z))).length + off if h else (R_[j - 1, i] if j else .10)
    for _ in range(3):   # vải căng qua chỗ lõm quanh thân
        L_, R2 = (np.roll(R_, 1, 1), np.roll(R_, -1, 1)) if kin else (np.pad(R_, ((0, 0), (1, 0)), 'edge')[:, :-1], np.pad(R_, ((0, 0), (0, 1)), 'edge')[:, 1:]); R_ = np.maximum(R_, (L_ + R2) / 2)
    for j in range(1, hang + 1): R_[j] = np.maximum(R_[j], R_[j - 1] - (.0 if j > hang * .25 else .012))
    if vo_cung and kin:   # vỏ kim loại gò: mỗi vòng là một bầu dục trơn đối xứng bao ngoài thân, không in khối ngực
        th = np.array([R(g0 + (g1 - g0) * i / cot) for i in range(n)]); C_ = np.stack([np.cos(k * th) for k in range(5)], 1); M_ = np.stack([np.linalg.lstsq(C_, r, rcond=None)[0] for r in (R_ + R_[:, (-np.arange(n)) % n]) / 2]); M_ = np.stack([np.convolve(np.pad(M_[:, k], 3, 'edge'), np.array([1, 3, 5, 6, 5, 3, 1]) / 24, 'valid') for k in range(5)], 1); Rt = M_ @ C_.T
        ti = (R_ / Rt).max(1); ti = np.maximum(ti, np.convolve(np.pad(ti, 3, 'edge'), np.ones(7) / 7, 'valid')); ti = np.convolve(np.pad(ti, 2, 'edge'), np.ones(5) / 5, 'valid'); R_ = Rt * np.maximum(ti, .985)[:, None]
        for _ in range(3):   # mặt cắt lồi: dây cung giữa hai điểm bất kỳ không được nằm ngoài vỏ
            for k in range(1, n // 4 - 1): A_, B2 = np.roll(R_, k, 1), np.roll(R_, -k, 1); R_ = np.maximum(R_, 2 * A_ * B2 * math.cos(k * math.tau / n) / (A_ + B2))
        for _ in range(4): R_ = (np.roll(R_, 1, 1) + 2 * R_ + np.roll(R_, -1, 1)) / 4
    V, F = [], []
    for j in range(hang + 1):
        t = j / hang; z = z0 + (z1 - z0) * t
        for i in range(n): a = R(g0 + (g1 - g0) * i / cot); r = R_[j, i] + loe * t ** 1.25 + nep * t ** .7 * (math.sin(a * so_nep + ph[0] + .8 * math.sin(3 * t + ph[1])) * .6 + math.sin(a * so_nep * 1.9 + ph[2] - 1.3 * t) * .4); V.append(Vector((math.sin(a) * r, yc - math.cos(a) * r, z + .010 * t * math.sin(a * 3 + ph[3]))))
    for j in range(hang):
        for i in range(n if kin else n - 1): k = (i + 1) % n; F.append((j * n + i, (j + 1) * n + i, (j + 1) * n + k, j * n + k))
    zh = s.rig.data.bones['upperleg01.L'].head_local.z + .03
    def sua(p, w):
        if not chan or p.z > zh: return w if p.z > zh + .10 or not chan else w
        u = min(1, (zh - p.z) / .45); e = .5 + .5 * math.tanh(p.x / (.09 if ngoi else .05)); k_ = .93 if ngoi else .62; u = min(1, u * 1.5) if ngoi else u; return {'root': 1 - k_ * u, 'upperleg01.L': k_ * u * e, 'upperleg01.R': k_ * u * (1 - e)}
    o = vat(s, ten, V, F, mt, min_=1, day=day); trong_so(s, o, True, False); chan and muot_ts(o, 10)
    if ngoi:   # ngồi xuống: vải võng giữa hai đùi, hai mép rủ theo sườn đùi; mức võng chạy theo góc gập háng
        o.shape_key_add(name='goc'); kb = o.shape_key_add(name='ngoi_ru'); q_ = max(abs(v.co.x) for v in o.data.vertices if v.co.z < zh)
        for v in o.data.vertices:
            u = max(0, min(1, (zh - v.co.z) / .16)); t = abs(v.co.x) / q_; kb.data[v.index].co = v.co + Vector((v.co.x * .10 * u * max(0, t - .6) * 2.5, ngoi * u * (math.exp(-(v.co.x / .045) ** 2) * .60 + 1.9 * max(0, t - .62) ** 1.3 / .38 ** 1.3), 0))
        d_ = kb.driver_add('value').driver; d_.type = 'SCRIPTED'
        for i, b in enumerate('LR'): w_ = d_.variables.new(); w_.name = 'g' + b; w_.type = 'ROTATION_DIFF'; w_.targets[0].id = w_.targets[1].id = s.rig; w_.targets[0].bone_target = 'root'; w_.targets[1].bone_target = 'upperleg01.' + b
        g0_ = B_goc(s); d_.expression = f'min(1,max(0,(min(abs(min(gL,6.28319-gL)-{g0_[0]:.4f}),abs(min(gR,6.28319-gR)-{g0_[1]:.4f}))-.5)/.5))'
    dai_ = chan and not ngoi and z1 < zh - .18 and g1 - g0 > 200
    if dai_:   # vạt dài ôm sau lưng: ngồi xuống thì phần sau dồn về trước và nằm trên mặt ghế, không đâm xuyên ghế
        o['vat_dai'] = 1; o.shape_key_add(name='goc'); kb = o.shape_key_add(name='ngoi_ghe'); hz = s.rig.data.bones['upperleg01.L'].head_local
        for v in o.data.vertices:
            u = max(0, min(1, (zh - v.co.z) / .45)); w = .62 * u; y = v.co.y - hz.y; b_ = max(0, min(1, (y + .01) / .07)); b_ = b_ * b_ * (3 - 2 * b_); can = max(0, (1 - w) * (hz.z - v.co.z) + w * y - .040) * b_ * min(1, u * 6); m2 = (1 - w) ** 2 + w * w; kb.data[v.index].co = v.co + Vector((0, -w * can / m2, (1 - w) * can / m2))
        d_ = kb.driver_add('value').driver; d_.type = 'SCRIPTED'
        for b in 'LR': w_ = d_.variables.new(); w_.name = 'g' + b; w_.type = 'ROTATION_DIFF'; w_.targets[0].id = w_.targets[1].id = s.rig; w_.targets[0].bone_target = 'root'; w_.targets[1].bone_target = 'upperleg01.' + b
        g0_ = B_goc(s); d_.expression = f'min(1,max(0,((abs(min(gL,6.28319-gL)-{g0_[0]:.4f})+abs(min(gR,6.28319-gR)-{g0_[1]:.4f}))/2-.62)/.75))'
    return ngoai_ao(s, o, max(.004, off * .7))
def mieng(s, ten, mt, tam, w, h, truoc=True, day=.004, nx=8, nz=8, off=.002, bo=0., goc=0., ben=None, bv=None):
    """Miếng phẳng ôm theo mặt áo: túi, bảng tên, miếng vá, dây phản quang. tam = (x, z); ben='L'/'R' chiếu từ bên hông."""
    bv = bv or cay(s, True, True); V = []; hg = Vector((0, 1, 0)) if truoc else Vector((0, -1, 0))
    if ben: hg = Vector((-1 if ben == 'L' else 1, 0, 0))
    for j in range(nz + 1):
        for i in range(nx + 1):
            u, v = (i / nx - .5) * w, (j / nz - .5) * h; k = 1 - bo * (abs(i / nx - .5) * 2) ** 6 * (abs(j / nz - .5) * 2) ** 6; a, b = u * k * math.cos(goc) - v * k * math.sin(goc), u * k * math.sin(goc) + v * k * math.cos(goc); p = Vector((tam[0] + a, 0, tam[1] + b)) if not ben else Vector((0, tam[0] + a, tam[1] + b)); q = bv.ray_cast(p - hg * .7, hg); V.append((q[0] if q[0] else p) - hg * off)
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]
    if not truoc or ben == 'R': F = [f[::-1] for f in F]
    return trong_so(s, vat(s, ten, V, F, mt, day=day))
def tui(s, ten, mt, tam, w, h, sau=.018, nap=True, off=.001, **kw):
    """Túi hộp có nắp trên mặt áo."""
    a = mieng(s, ten, mt, tam, w, h, day=sau, off=off, bo=.12, **kw); b = a.modifiers.new('vat', 'BEVEL'); b.width = min(.005, sau * .4); b.segments = 2
    if nap: c = mieng(s, ten + '_nap', mt, (tam[0], tam[1] + h * .36), w * 1.05, h * .34, day=.004, off=sau + off, bo=.12, **kw)
    return a
def day_deo(s, ten, mt, diem, r=.012, det=.0035, n=60, ao=True, neo=0):
    """Dây đeo dẹt nối các điểm và nằm sát mặt áo (quai túi, đai chéo, dây ba lô)."""
    bv = cay(s, ao, True); D = [Vector(p) for p in diem]; P = []; tg = [0]
    for a, b in zip(D, D[1:]): tg.append(tg[-1] + (b - a).length)
    for i in range(n + 1):
        t = tg[-1] * i / n; k = max(q for q in range(len(D) - 1) if tg[q] <= t + 1e-9); p = D[k].lerp(D[k + 1], (t - tg[k]) / max(1e-6, tg[k + 1] - tg[k])); h, nn, _, d = bv.find_nearest(p); P.append((h + nn * .003 if d < .09 else p, nn)); m_ = min(i, n - i)
        if m_ < neo: w_ = m_ / neo; P[-1] = (p.lerp(P[-1][0], w_ * w_ * (3 - 2 * w_)), nn)   # neo: hai đầu dây giữ đúng chỗ khâu vào túi
    muot_ = lambda P, k: [P[0]] + [((P[i - 1][0] * k + P[i][0] * 2 + P[i + 1][0] * k) / (2 + 2 * k), (P[i - 1][1] + P[i][1] + P[i + 1][1]).normalized()) for i in range(1, n)] + [P[-1]]
    for vong in range(7):   # dây căng: kéo thẳng qua chỗ lõm rồi chỉ đẩy ra ở chỗ chạm áo
        for _ in range(8 if vong < 6 else 2): P = muot_(P, 1.0)
        if vong == 6: break
        for i, (p, nn) in enumerate(P):
            h, n2, _, d = bv.find_nearest(p); cao_ = .0045 + .10 * r
            if h and d < .05 and min(i, n - i) >= neo // 3:
                n2 = (n2 + nn).normalized() if n2.dot(nn) > 0 else n2; q = bv.ray_cast(p + n2 * .05, -n2, .09)[0] or h
                if (p - q).dot(n2) < cao_: P[i] = (q + n2 * cao_, n2)
    BB = [(P[min(n, i + 1)][0] - P[max(0, i - 1)][0]).normalized().cross(P[i][1]).normalized() for i in range(n + 1)]
    for i in range(1, n + 1): BB[i] = -BB[i] if BB[i].dot(BB[i - 1]) < 0 else BB[i]
    for _ in range(6): BB = [BB[0]] + [(BB[i - 1] + BB[i] + BB[i + 1]).normalized() for i in range(1, n)] + [BB[-1]]
    na = [0.] * (n + 1)   # cả bề ngang dây phải nằm trên mặt áo, kể cả chỗ ve áo gồ lên
    for i, ((p, nn), B) in enumerate(zip(P, BB)):
        for e in (-1.15, -.6, 0, .6, 1.15):
            q = p + B * r * e; h = bv.ray_cast(q + nn * .05, -nn, .075)[0]
            if h: na[i] = max(na[i], min(.022, .0035 + (h - q).dot(nn)))
    for _ in range(10): na = [max(na[i], (na[max(0, i - 1)] + na[min(n, i + 1)]) / 2 * .985) for i in range(n + 1)]
    P = [(p + nn * k, nn) for (p, nn), k in zip(P, na)]
    V = []
    for (p, nn), B in zip(P, BB): V += [p - B * r, p + B * r]
    return trong_so(s, vat(s, ten, V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], mt, day=det))
def bo_xuong(s, o, ten): return G.gan_xuong(s, o, ten)
# ---------- đầu ----------
def _dau(s, toc=True):
    """Cây tia của đầu gồm tóc nền, tâm đầu và khoảng cách hai mắt."""
    V, F = [], []; L = G.moc_mat(s)
    for o in [s.body] + [q for k, q in s.phu.items() if toc and getattr(s, 'key_toc', None) == k]:
        P = G.hinh_goc(s, o); b = len(V); V += [Vector(p) for p in P]; F += [tuple(b + i for i in q.vertices) for q in o.data.polygons if (o is not s.body or max(q.vertices) < 13380) and P[q.vertices[0]][2] > L[0].z - .14]
    c = (L[0] + L[1]) / 2; return BVHTree.FromPolygons(V, F), Vector((0, c.y + .088, c.z + .012)), (L[0] - L[1]).length
def mu(s, ten, mt, truoc=.052, sau=-.02, off=.010, cao=.0, vanh=None, mt_vanh=None, day=.003, tron_=2, no=0., hang=16, cot=64, nui=None, mep=None, cung=False):
    """Mũ ôm sọ: mép trước cao hơn mắt `truoc`, mép sau `sau`; vanh=('luoi', dài) hoặc ('tron', rộng, cụp). no: phồng phần trên (mũ nồi, mũ len dày)."""
    if getattr(s, 'toc', None) and not getattr(s, 'mu_nho', 0) and truoc < .09:   # bỏ sợi tóc rủ trước mặt, dưới mép mũ
        Lm, Rm = G.moc_mat(s); cd = s.toc.data; Q = np.empty(len(cd.points) * 3, np.float32); cd.position_data.foreach_get('vector', Q); Q = Q.reshape(len(cd.curves), -1, 3); x_ = ((Q[:, :, 1] < Lm.y + .038) & (Q[:, :, 2] < Lm.z + truoc + .012) & (np.abs(Q[:, :, 0]) < .066)).any(1); cd.remove_curves(indices=[int(i) for i in np.flatnonzero(x_)]) if x_.any() and hasattr(cd, 'remove_curves') else None; print('TOC_DUOI_MU', s.ma, int(x_.sum()), hasattr(cd, 'remove_curves'), flush=True)
    bv, c, d = _dau(s); zt = max(v.z for v in [Vector(p) for p in G.hinh_goc(s)[:13380]]); n = cot; RR = np.zeros((hang + 1, n)); lat = np.zeros((hang + 1, n))
    for i in range(n):
        a = i / n * math.tau; q0 = (1 - math.cos(a)) / 2; z0 = c.z - .012 + truoc + (sau - truoc) * (.5 - .5 * math.cos(a)); q = Vector((math.sin(a), -math.cos(a), 0)); e0 = math.atan2(z0 - c.z, .098)
        for j in range(hang + 1): e = e0 + (math.pi / 2 - e0) * j / hang; dr = q * math.cos(e) + Vector((0, 0, math.sin(e))); h = bv.ray_cast(c + dr * .5, -dr)[0]; RR[j, i] = (h - c).length if h else .11; lat[j, i] = e
    for _ in range(tron_): RR = np.maximum(RR, (np.roll(RR, 1, 1) + np.roll(RR, -1, 1)) / 2)
    if cung:   # mũ cứng: chỏm là một mặt bầu dục trơn bao ngoài sọ và tóc, không gợn theo mặt sọ
        th = np.arange(n) / n * math.tau; A_ = np.stack([(np.sin(th)[None] * np.cos(lat)) ** 2, ((np.cos(th)[None] * np.cos(lat)) * (np.cos(th)[None] > 0)) ** 2, ((np.cos(th)[None] * np.cos(lat)) * (np.cos(th)[None] <= 0)) ** 2, np.sin(lat) ** 2], -1); k_ = np.linalg.lstsq(A_.reshape(-1, 4), (1 / RR ** 2).ravel(), rcond=None)[0]; re_ = 1 / np.sqrt(A_ @ k_); RR = re_ * np.quantile(RR / re_, .985)
    RR = (np.roll(RR, 1, 1) + np.roll(RR, -1, 1) + 2 * RR) / 4 + off; V, F, K = [], [], []
    for j in range(hang + 1):
        t = j / hang
        for i in range(n): a = i / n * math.tau; e = lat[j, i]; r = RR[j, i] + no * math.sin(math.pi * min(1, t * 1.15)) + (nui(t, a) if nui else 0); p = c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * r; p.z += cao * t; V.append(p)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(hang) for i in range(n)]; o = vat(s, ten, V, F, mt, min_=1, day=day); bo_xuong(s, o, 'head'); ra = [o]
    if mep:   # gấu gập (mũ len) hoặc đai quanh mũ: (cao, dày, vật liệu)
        W = []; m = 6
        for k in range(m + 1):
            u = k / m
            for i in range(n): p, q = V[i], V[n * 2 + i]; g = (p - c); g.z = 0; g.normalize(); W.append(p + (q - p).normalized() * mep[0] * u + g * (.0015 + mep[1] * math.sin(math.pi * u) ** .5))
        o2 = vat(s, ten + '_gau', W, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m) for i in range(n)], mep[2], min_=1, day=.002); bo_xuong(s, o2, 'head'); ra.append(o2)
    if vanh:
        W, FF = [], []; m = 7
        if vanh[0] == 'luoi':
            idx = [i for i in range(-n // 5, n // 5 + 1)]
            for k in range(m + 1):
                t = k / m
                for i in idx: a = i / n * math.tau; p = V[n + i % n] - Vector((math.sin(a), -math.cos(a), 0)) * .006 + (V[i % n] + Vector((0, 0, .003)) - V[n + i % n]) * min(1, t * 2.2); r = vanh[1] * max(0, math.cos(a / (n // 5 / n * math.tau) * math.pi / 2)) ** .55; W.append(p + Vector((math.sin(a) * .35, -1, 0)).normalized() * r * t + Vector((0, 0, -.004 - .020 * t * t * (1 - .6 * abs(i) / (n / 5)) - .010 * (abs(i) / (n / 5)) ** 2 * t)))
            u = len(idx); FF = [(k * u + i, k * u + i + 1, (k + 1) * u + i + 1, (k + 1) * u + i) for k in range(m) for i in range(u - 1)]
        else:
            for k in range(m + 1):
                t = k / m
                for i in range(n): a = i / n * math.tau; q = Vector((math.sin(a), -math.cos(a), 0)); p = V[n + i] - q * .006 + (V[i] + Vector((0, 0, .003)) - V[n + i]) * min(1, t * 2.2); W.append(p + q * vanh[1] * t * (1 + .06 * math.sin(3 * a + 1)) + Vector((0, 0, -vanh[2] * t ** 1.3 + .006 * t * math.sin(2 * a + .7))))
            FF = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m) for i in range(n)]
        o3 = vat(s, ten + '_vanh', W, FF, mt_vanh or mt, min_=1, day=.0035); bo_xuong(s, o3, 'head'); ra.append(o3)
    if getattr(s, 'toc', None):   # sợi tóc nằm dưới mũ: ép vào trong, không lòi qua vải
        bm_ = BVHTree.FromPolygons(V, F); cd = s.toc.data; X = np.empty(len(cd.points) * 3, np.float32); cd.position_data.foreach_get('vector', X); X = X.reshape(-1, 3); k = 0
        for i, x in enumerate(X):
            d = Vector(x) - c; r = d.length; h = bm_.ray_cast(c, d.normalized())
            if h[0] and r > h[3] - .0045: X[i] = c + d.normalized() * (h[3] - .0045); k += 1
        cd.position_data.foreach_set('vector', X.ravel()); print('TOC_DUOI_MU', k, flush=True)
    return ra
def rang_toi(s, k):
    """Giảm sáng răng cho người có vành nón, mũ rộng che mặt."""
    for sl in s.phu['teeth_base'].material_slots:
        for d in sl.material.node_tree.animation_data.drivers: d.driver.expression = f'{k}*({d.driver.expression})'
def theo_vai(s, o, vai, cung=False):
    """Đồ gắn trên tạp dề, áo choàng: lấy trọng số xương từ đỉnh vải gần nhất; cung=True thì mỗi mảnh rời dùng chung một bộ trọng số nên không bị bẻ cong."""
    X, P = G.hinh_goc(s, o), G.hinh_goc(s, vai); kd = KDTree(len(P)); [kd.insert(Vector(p), i) for i, p in enumerate(P)]; kd.balance(); ten = [g.name for g in vai.vertex_groups]; g = G.phan(o) if cung else None; W = [{ten[e.group]: e.weight for e in vai.data.vertices[kd.find(Vector(X[g == g[i]].mean(0)) if cung else Vector(p))[1]].groups} for i, p in enumerate(X)]; o.vertex_groups.clear(); nh = {}
    for i, w in enumerate(W):
        for k, x in w.items(): nh[k] = nh.get(k) or o.vertex_groups.new(name=k); nh[k].add([i], x, 'REPLACE')
    if o.parent_type == 'BONE': o.parent_type = 'OBJECT'; o.parent = s.rig; o.matrix_parent_inverse = Matrix.Identity(4)   # đang gắn cứng một xương: chuyển sang bám theo trọng số
    if not any(m.type == 'ARMATURE' for m in o.modifiers): m = o.modifiers.new('xuong', 'ARMATURE'); m.object = s.rig; o.modifiers.move(len(o.modifiers) - 1, 0)
    return o
def kinh_can(s, gong, mat_kinh, day=1.0, vuong=.5, to=1.0):
    """Kính cận: hai tròng, cầu mũi, gọng ôm tới tai."""
    A, B = G.moc_mat(s); d = (A - B).length; bv, c, _ = _dau(s, False); L = Luoi(); t = (A + B) / 2; y = bv.ray_cast(Vector((0, -.6, t.z - .012)), Vector((0, 1, 0)))[0].y - .011; n = 32; r = d * .37 * to   # chừa 8 mm cho da mày dồn ra khi cau mày
    for e in (-1, 1):
        cx, cz = e * d * .52, t.z - .004; ov = lambda a: (lambda q: (r * 1.10 * math.copysign(abs(math.cos(a)) ** q, math.cos(a)), r * .86 * math.copysign(abs(math.sin(a)) ** q, math.sin(a))))(1 - vuong * .45); V = []
        for a in range(n): x, z = ov(a / n * math.tau); V.append(Vector((cx + x, y + .10 * (abs(cx + x) - .01) ** 2 * 10 + .004, cz + z)))
        L.tube(V, .0017 * day, 8, 0, closed=True); L.raw([v + Vector((0, .0006, 0)) for v in V] + [Vector((cx, y + .001, cz))], [(i, (i + 1) % n, n) for i in range(n)], 1); g = Vector((cx + e * r * 1.10, V[0].y, cz + .004)); tai = Vector((e * .078, c.y + .022, t.z + .012)); h = bv.ray_cast(Vector((e * .3, c.y, t.z + .010)), Vector((-e, 0, 0)))[0]; tx = abs(h.x) + .003 if h else .078; yt = g.y + .55 * (c.y - g.y); h = bv.ray_cast(Vector((e * .3, yt, t.z + .008)), Vector((-e, 0, 0)))[0]; tr = max(abs(g.x) + .001, min(tx, abs(h.x) + .0035 if h else tx)); L.tube([g, Vector((e * (abs(g.x) * .6 + tr * .4 + .0015), g.y + .010, g.z + .004)), Vector((e * tr, yt, t.z + .010)), Vector((e * tx, c.y + .004, t.z + .012)), Vector((e * tx, c.y + .030, t.z - .012))], .0015 * day, 6, 0)
    bx = d * .52 - r * 1.06; L.tube([Vector((bx * k / 4, y + .003 - .003 * (1 - (k / 4) ** 2), t.z + .004 + .0055 * (1 - (k / 4) ** 2))) for k in range(-4, 5)], .0015 * day, 6, 0); return bo_xuong(s, luoi(s, 'kinh_can', L, gong, mat_kinh, goc=60), 'head')
def _soi(s, ten, Q, mau, ban_kinh, nham=.42):
    n, pt, _ = Q.shape; cd = bpy.data.hair_curves.new(f'{s.ma}_{ten}'); cd.add_curves([pt] * n); cd.position_data.foreach_set('vector', Q.astype(np.float32).ravel()); ra = cd.attributes.get('radius') or cd.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(ban_kinh, ban_kinh * .4, pt), n).astype(np.float32)); q = bpy.data.objects.new(cd.name, cd); s.sc.collection.objects.link(q); cd.materials.append(G.vl_toc(f'{s.ma}_{ten}', mau, nham)); return bo_xuong(s, q, 'head')
def moc_mieng(s):
    """Cao độ (theo khoảng cách hai mắt, tính từ mắt xuống): chân mũi, môi trên, khe miệng, môi dưới, rãnh cằm. Đo bằng mặt nghiêng giữa mặt."""
    P = G.hinh_goc(s); L, Rr = G.moc_mat(s); d = (L - Rr).length; c = (L + Rr) / 2; bv = BVHTree.FromPolygons([Vector(p) for p in P[:13380]], [tuple(q.vertices) for q in s.body.data.polygons if max(q.vertices) < 13380]); H = np.arange(.35, 2.1, .012); Y = np.array([(lambda r: r[0].y if r[0] else 9)(bv.ray_cast(Vector((.0004, c.y - .3, c.z - h * d)), Vector((0, 1, 0)))) for h in H]); Y = np.convolve(np.pad(Y, 1, 'edge'), [.25, .5, .25], 'valid'); i = int(np.argmin(Y[:60])); ra = []; dau = 1
    for _ in range(5):
        while i + 1 < len(Y) and (Y[i + 1] - Y[i]) * dau >= -1e-6: i += 1
        ra.append(float(H[i])); dau = -dau
    return ra
def theo_mieng(s, q, Q, il):
    """Râu đi theo miệng: mỗi sợi dời cùng chỗ da mọc ra nó theo từng đơn vị biểu cảm; đoạn nằm trên môi được môi đẩy ra trước nên môi không chọc qua ria."""
    n, pt, _ = Q.shape; P = G.hinh_goc(s); FF = [tuple(f.vertices) for f in s.body.data.polygons if max(f.vertices) < 13380]; FD = [tuple(f.vertices) for f in s.body.data.polygons if max(f.vertices) < 13380 and f.material_index not in il]; V = [Vector(p) for p in P[:13380]]
    def bam(X, F):
        bv = BVHTree.FromPolygons(V, F); I = np.zeros((len(X), 4), int); W = np.zeros((len(X), 4))
        for i, p in enumerate(X):
            h, _, k, _ = bv.find_nearest(Vector(p)); f = F[k]; w = np.array([1 / ((h - V[v]).length + 1e-5) ** 2 for v in f]); m = min(4, len(f)); I[i, :m] = f[:m]; W[i, :m] = w[:m] / w[:m].sum()
        return I, W
    Ir, Wr = bam(Q[:, 0], FD); Ip, Wp = bam(Q.reshape(-1, 3), FF); cd = q.data; nt = bpy.data.node_groups.new(f'{s.ma}_theo_mieng', 'GeometryNodeTree'); it = nt.interface; it.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); it.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N, K = nt.nodes, nt.links; vao, ra = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); tong = None; day = []
    for u in G.DON_VI:
        if not u.startswith(('mouth', 'nose', 'neck')): continue
        D = s.delta[u]; R_ = (D[Ir] * Wr[:, :, None]).sum(1); Y = (D[Ip][:, :, 1] * Wp).sum(1).reshape(n, pt); O = np.repeat(R_[:, None], pt, 1); O[:, :, 1] = np.minimum(O[:, :, 1], Y)
        if np.abs(O).max() < 2e-4: continue
        a = cd.attributes.new('bc_' + u, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', O.astype(np.float32).ravel()); sk = it.new_socket('bc_' + u, in_out='INPUT', socket_type='NodeSocketFloat'); day.append((u, sk.identifier)); at = N.new('GeometryNodeInputNamedAttribute'); at.data_type = 'FLOAT_VECTOR'; at.inputs['Name'].default_value = 'bc_' + u; m = N.new('ShaderNodeVectorMath'); m.operation = 'SCALE'; K.new(at.outputs[0], m.inputs[0]); K.new(vao.outputs['bc_' + u], m.inputs['Scale'])
        if tong is None: tong = m.outputs[0]
        else: c = N.new('ShaderNodeVectorMath'); c.operation = 'ADD'; K.new(tong, c.inputs[0]); K.new(m.outputs[0], c.inputs[1]); tong = c.outputs[0]
    sp = N.new('GeometryNodeSetPosition'); K.new(vao.outputs[0], sp.inputs['Geometry']); K.new(tong, sp.inputs['Offset']); K.new(sp.outputs[0], ra.inputs[0]); md = q.modifiers.new('theo_mieng', 'NODES'); md.node_group = nt
    for u, k in day: md[k] = 0.0; dr = q.driver_add(f'modifiers["theo_mieng"]["{k}"]').driver; dr.type = 'SUM'; v = dr.variables.new(); v.targets[0].id_type = 'KEY'; v.targets[0].id = s.body.data.shape_keys; v.targets[0].data_path = f'key_blocks["bc_{u}"].value'
    print('RAU', s.ma, n, 'đơn vị theo miệng', len(day), flush=True); return q
def rau_soi(s, n=7000, dai=(.010, .030), mau=(.42, .40, .37), ria=1., cam=1., ma=.6, seed=3, xuong='head'):
    """Râu từng sợi: ria mép, cằm, quai hàm; dai = (ria, cằm)."""
    G_ = np.random.default_rng(seed); P = G.hinh_goc(s); L, Rr = G.moc_mat(s); d = (L - Rr).length; c = (L + Rr) / 2; y = c.y - .02; F = [q for q in s.body.data.polygons if max(q.vertices) < 13380 and c.z - 2.3 * d < P[q.vertices[0]][2] < c.z - .5 * d and P[q.vertices[0]][1] < c.y + .075]; moi = {sl.name: i for i, sl in enumerate(s.body.material_slots)}; il = {i for k, i in moi.items() if 'lips' in k or 'mouth' in k}; F = [q for q in F if q.material_index not in il]; T = np.array([(q.vertices[0], q.vertices[i], q.vertices[i + 1]) for q in F for i in range(1, len(q.vertices) - 1)]); A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; nr = np.cross(B - A, C - A); ar = np.linalg.norm(nr, axis=1); nr /= ar[:, None] + 1e-12; m = n * 14; k = G_.choice(len(T), m, p=ar / ar.sum()); u, v = np.sqrt(G_.random(m)), G_.random(m); X = (1 - u)[:, None] * A[k] + (u * (1 - v))[:, None] * B[k] + (u * v)[:, None] * C[k]; Z = nr[k]
    x_, h = np.abs(X[:, 0]) / d, (c.z - X[:, 2]) / d; h_mui, h_mt, h_m, h_md, h_c = moc_mieng(s); print('MIENG', [round(q, 2) for q in (h_mui, h_mt, h_m, h_md, h_c)], flush=True); mep = np.interp(x_, [0, .28, .44, .56, .74, .98, 1.14, 1.30], [h_c + .02, h_c, h_c - .06, h_m - .04, h_m - .18, .72, .30, -.2]); mem = lambda t: np.clip(t, 0, 1); a = ria * mem((h - h_mui - .005) / .03) * mem((h_mt - .015 + (h_m - h_mt + .10) * mem((x_ - .22) / .28) - h) / .04) * mem((.58 - x_) / .08) * mem((x_ - .015) / .03 + .4); b = cam * mem((h - mep) / .12) * mem((.62 - x_) / .12); e = ma * mem((h - mep) / .14) * mem((x_ - .40) / .14) * mem((c.y + .070 - X[:, 1]) / .012); w = np.maximum(np.maximum(a, b), e); ok = G_.random(m) < mem(w * (.75 + .5 * G_.random(m))); X, Z, a, b, e, x_, h = (q[ok][:n] for q in (X, Z, a, b, e, x_, h)); n = len(X); lc = dai[1] * (.30 + .70 * np.exp(-(x_ / .42) ** 2)) * (.55 + .45 * mem((h - 1.3) / .45)); l = np.where(a > np.maximum(b, e) * .99, dai[0], lc) * G_.uniform(.45, 1.12, n); cum = np.stack([np.sin(X[:, 0] * 210 + 1.3) * .22, np.sin(X[:, 0] * 160 + X[:, 2] * 120) * .16, np.zeros(n)], 1); D = Z * .55 + np.stack([np.sign(X[:, 0]) * np.where(a > np.maximum(b, e), .60, .10) - X[:, 0] * 6 * (b > .3), np.full(n, -.06), np.full(n, -1.0)], 1) + cum + G_.normal(0, .15, (n, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; pt = 7; Q = np.zeros((n, pt, 3)); p = X - Z * .0008
    for j in range(pt): Q[:, j] = p; D[:, 2] -= .16; D[:, 1] += .035; D /= np.linalg.norm(D, axis=1)[:, None]; p = p + D * (l / (pt - 1))[:, None]
    bv = BVHTree.FromPolygons([Vector(p) for p in P[:13380]], [tuple(q.vertices) for q in F])   # sợi luôn nằm ngoài da, không chui qua môi hay cằm
    for i in range(n):
        for j in range(1, pt):
            p = Vector(Q[i, j]); h_, nn, _, dd = bv.find_nearest(p); nn = nn if h_ else None; cao_ = .0005 + .0004 * j
            if nn is not None and dd < .02 and (p - h_).dot(nn) < cao_: Q[i, j:] += np.array(nn) * (cao_ - (p - h_).dot(nn))
    q = _soi(s, 'rau_soi', Q, mau, .00015); theo_mieng(s, q, Q, il); return bo_xuong(s, q, xuong)
def toc_dai(s, key, n=15000, lon=0., so_lon=420, bay=.075, mau=(.020, .013, .010), dai=(.10, .19), seed=5, pt=12, phan_ngoi=0., ban_kinh=.00011, buoc_toc=None, goc_buoc=None):
    """Tóc dài từng sợi chạy trên bề mặt kiểu tóc CC0: rẽ ngôi, xuôi theo trọng lực; goc_buoc = điểm buộc thì sợi phần sọ hướng về đó."""
    G_ = np.random.default_rng(seed); o = s.phu[key]; H = G.hinh_goc(s, o); FF = [tuple(q.vertices) for q in o.data.polygons]; bv = BVHTree.FromPolygons([Vector(p) for p in H], FF); al = G.anh_alpha(o); T = np.array([(q[0], q[i], q[i + 1]) for q in FF for i in range(1, len(q) - 1)]); tf = np.array([k for k, q in enumerate(FF) for _ in range(1, len(q) - 1)]); A, B, C = H[T[:, 0]], H[T[:, 1]], H[T[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1); L, Rr = G.moc_mat(s); c = Vector((0, (L.y + Rr.y) / 2 + .088, L.z + .012)); k = G_.choice(len(T), n, p=ar / ar.sum()); u, v = np.sqrt(G_.random(n)), G_.random(n); X = (1 - u)[:, None] * A[k] + (u * (1 - v))[:, None] * B[k] + (u * v)[:, None] * C[k]; Q = np.zeros((n, pt, 3)); giu = np.zeros(n, bool); buoc = np.array(goc_buoc) if goc_buoc is not None else None; ng = G_.uniform(.0004, .0052, n) * G_.uniform(.4, 1, n); bay_ = G_.random(n) < bay; ng[bay_] += G_.uniform(.002, .011, int(bay_.sum()))
    for i in range(n):
        p = Vector(X[i]); h, nn, fi, _ = bv.find_nearest(p)
        if al(p, fi) < .35: continue
        ra = (p - c); nn = nn if nn.dot(Vector((ra.x, ra.y, max(0, ra.z)))) > 0 else -nn; l = G_.uniform(*dai) / (pt - 1); lech = Vector(G_.normal(0, .10, 3)); D = None; giu[i] = True
        for j in range(pt):
            Q[i, j] = p + nn * ng[i]; tr = max(0, min(1, (nn.z - .25) / .5)); g = Vector((0, .05, -1)) * (1 - tr) + Vector((math.copysign(1, p.x - phan_ngoi + 1e-6), .25, -.1)) * tr
            if buoc is not None and p.y < buoc[1] - .012 and p.z > buoc[2] - .12: g = (Vector(buoc) - p).normalized() * 1.4 + Vector((0, 0, .15 * tr))
            g = g + lech; g -= nn * g.dot(nn); g = g.normalized() if g.length > 1e-5 else Vector((0, 0, -1)); D = g if D is None else (D * .55 + g * .45).normalized(); q = p + D * l; h, n2, _, dd = bv.find_nearest(q)
            if dd < .02: n2 = n2 if n2.dot(nn) > 0 else -n2; p, nn = h.lerp(q, .15), n2
            else: p = q
    Q = Q[giu]
    if key.startswith('ponytail'):   # chân tóc trước trán: mép lượn, hai góc bo tròn, thưa dần ra ngoài
        X0_ = Q[:, 0]; tr_ = (X0_[:, 1] < L.y + .085) & (X0_[:, 2] > L.z + .030); xm = np.percentile(np.abs(X0_[tr_, 0]), 98); bx = np.linspace(-xm, xm, 25); zb = np.array([np.percentile(X0_[tr_ & (np.abs(X0_[:, 0] - x) < xm / 14), 2], 2) for x in bx]); hh = X0_[:, 2] - np.interp(X0_[:, 0], bx, zb); x = X0_[:, 0]; ngu = .0035 + .0022 * np.sin(x * 210 + 1.1) + .0018 * np.sin(x * 470 + 2.3) + .0012 * np.sin(x * 990) + .013 * np.clip((np.abs(x) / xm - .66) / .34, 0, 1) ** 1.6; Q = Q[~(tr_ & (hh < ngu + G_.exponential(.0022, len(Q))))]
    if lon:   # gom thành lọn: càng về ngọn càng chụm vào sợi đầu lọn, lọn dài ngắn khác nhau
        from mathutils.kdtree import KDTree
        dl = G_.choice(len(Q), min(so_lon, len(Q)), replace=False); kd = KDTree(len(dl)); [kd.insert(Vector(Q[i, 0]), j) for j, i in enumerate(dl)]; kd.balance(); gan = np.array([kd.find(Vector(q[0]))[1] for q in Q]); w = (np.linspace(0, 1, pt) ** 1.3 * lon)[None, :, None] * G_.uniform(.6, 1.1, len(Q))[:, None, None]; cat = G_.uniform(.80, 1.0, len(dl))[gan] * G_.uniform(.90, 1.0, len(Q)); Q = Q + (Q[dl][gan] - Q) * np.clip(w, 0, .92); tt = np.linspace(0, 1, pt); Q = np.stack([[np.interp(tt * cat[i], tt, Q[i, :, k]) for k in range(3)] for i in range(len(Q))]).transpose(0, 2, 1)
    con = np.ones(len(Q), bool)
    if getattr(s, 'xau_toc', None):   # tỉa ngọn tóc ở mép mặt, mỗi sợi dài ngắn khác nhau
        for i in range(len(Q)):
            e = G_.normal(0, .0045); b = next((j for j in range(pt) if s.xau_toc(Q[i, j], e)), None)
            if b is not None:
                if b < 2: con[i] = False
                else: Q[i, b:] = Q[i, b - 1] + (Q[i, b - 1] - Q[i, b - 2]) * np.linspace(.02, .3, pt - b)[:, None]
    Q = Q[con]
    s.toc = _soi(s, 'toc_soi', Q, mau, ban_kinh); s.key_toc = key
    for sl in o.material_slots:
        N, K, b = G._nut(sl.material); [K.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (*[x * (.8 if lon else .55) for x in mau], 1); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .15
    return len(Q)
def tai_nghe(s, nhua, dem, kl):
    """Tai nghe radio chụp tai có cần mic."""
    bv, c, d = _dau(s); L = Luoi(); z = c.z - .035; yt = c.y - .012; ex = [bv.ray_cast(Vector((e * .4, yt, z)), Vector((-e, 0, 0)))[0] for e in (-1, 1)]
    for e, p in zip((-1, 1), ex): L.cyl((p.x + e * .012, p.y, p.z), .034, .022, 'X', 28, .005, 1); L.cyl((p.x + e * .028, p.y, p.z), .031, .020, 'X', 28, .006, 0); L.cyl((p.x + e * .040, p.y, p.z), .016, .006, 'X', 20, .002, 2)
    zt = bv.ray_cast(Vector((0, yt, c.z + .5)), Vector((0, 0, -1)))[0].z + .010; V = []
    for i in range(33): a = math.pi * i / 32; x = (ex[1].x + .030) * math.cos(a); V.append(Vector((x, yt, z + (zt - z) * math.sin(a) ** .62)))
    L.tube(V, .0065, 8, 0); L.tube([V[0], Vector((ex[1].x + .034, c.y - .020, z - .030)), Vector((.055, c.y - .098, z - .062)), Vector((.022, c.y - .118, z - .060))], .0022, 6, 2); L.ell((.018, c.y - .120, z - .060), (.018, .012, .012), None, 1); return bo_xuong(s, luoi(s, 'tai_nghe', L, nhua, dem, kl), 'head')
def theo_da(s, o, ra=.95, r_=.035, g_=.010):
    """Vải áp mặt đi theo cơ mặt: mỗi đỉnh lấy độ dời trung bình của da quanh nó, riêng chiều ra trước lấy chỗ da chòi nhất nên môi không chọc qua vải."""
    P = G.hinh_goc(s)[:13380]; X = G.hinh_goc(s, o); kd = KDTree(len(P)); [kd.insert(Vector(p), i) for i, p in enumerate(P)]; kd.balance(); B = [[(i, math.exp(-(d / g_) ** 2 / 2), d) for _, i, d in kd.find_range(Vector(p), r_)] or [(kd.find(Vector(p))[1], 1., 0.)] for p in X]; a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); n = 0
    if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
    for u in G.DON_VI:
        if not u.startswith(('mouth', 'nose', 'neck')): continue
        D = s.delta[u]; O = np.array([sum(D[i] * w for i, w, _ in b) / sum(w for _, w, _ in b) for b in B]); O[:, 1] = np.minimum(O[:, 1], [min([D[i][1] * ra for i, _, d in b if d < .016] or [0]) for b in B])
        if np.abs(O).max() < 2e-4: continue
        k = o.shape_key_add(name='bc_' + u, from_mix=False); k.data.foreach_set('co', (a + O).ravel()); k.slider_max = 1.5; dr = k.driver_add('value').driver; dr.type = 'SUM'; v = dr.variables.new(); v.targets[0].id_type = 'KEY'; v.targets[0].id = s.body.data.shape_keys; v.targets[0].data_path = f'key_blocks["bc_{u}"].value'; n += 1
    print('VAI_MAT', s.ma, o.name, 'cơ', n, flush=True); return o
def bo_toc_mai(s, truoc=.060, tren=.050):
    """Bỏ tóc mai trước tai dưới vành mũ (tóc sợi và phần da đầu nhuộm), khỏi thành vệt đen thẳng ở thái dương."""
    L, _ = G.moc_mat(s); cd = s.toc.data; n = len(cd.curves); a = np.empty(len(cd.points) * 3, np.float32); cd.position_data.foreach_get('vector', a); g = a.reshape(n, -1, 3)[:, 0]; I = np.nonzero((g[:, 1] < L.y + truoc) & (g[:, 2] < L.z + tren))[0]; len(I) and cd.remove_curves(indices=[int(i) for i in I]); P = G.hinh_goc(s); at = s.body.data.attributes.get('da_dau')
    if at: [setattr(at.data[i], 'value', 0.) for i in np.nonzero((P[:, 1] < L.y + truoc + .006) & (P[:, 2] < L.z + tren + .006))[0]]
    print('TOC_MAI', s.ma, len(I), flush=True)
def khan_mat(s, mt, ten='khan_mat', tren=.022, duoi=.13, off=.006, nep=.0042, mep=None):
    """Khăn hoặc mặt nạ vải che từ sống mũi xuống cổ, gắn hàm để động theo miệng."""
    bv, c, d = _dau(s, False); L, Rr = G.moc_mat(s); z0 = L.z - tren; n, m = 72, 16; V = []
    for j in range(m + 1):
        t = j / m; z = z0 - duoi * t
        for i in range(n + 1):
            do = -178 + 356 * i / n; a = R(do); x_ = max(0, min(1, (abs(do) - 74) / 52)); q = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((0, c.y - .012, z - .052 * x_ * x_ * (3 - 2 * x_) * (1 - t) ** 1.2));   # mép trên hạ dần dưới tai, vòng ra buộc sau gáy
            h = bv.ray_cast(o + q * .4, -q)[0]; r = (h - o).length if h else .07; V.append([o, q, r])
    Rm = np.array([v[2] for v in V]).reshape(m + 1, n + 1)
    for _ in range(4): Rm = np.maximum(Rm, (np.pad(Rm, ((0, 0), (1, 0)), 'edge')[:, :-1] + np.pad(Rm, ((0, 0), (0, 1)), 'edge')[:, 1:]) / 2)
    for j in range(1, m + 1): Rm[j] = np.maximum(Rm[j], Rm[j - 1] * .965)
    P = [o + q * (Rm[k // (n + 1), k % (n + 1)] + (off if mep is None else mep + (off - mep) * min(1, k // (n + 1) / 4)) + nep * math.sin((k % (n + 1)) * .9 + (k // (n + 1)) * .7)) for k, (o, q, _) in enumerate(V)]; b = vat(s, ten, P, [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(m) for i in range(n)], mt, min_=1, day=.0022)
    zc = c.z - 2.1 * d
    def sua(p, w): t = max(0, min(1, (zc + .03 - p.z) / .06)); h = max(0, min(1, (p.z - (L.z - 1.2 * d)) / .04)); return {'head': (1 - t) * (.55 + .45 * h), 'jaw': (1 - t) * .45 * (1 - h), 'neck02': t * .5, 'neck01': t * .5}
    return theo_da(s, trong_so(s, b, False, True, sua) or b)
