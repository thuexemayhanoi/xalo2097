"""Diễn xuất theo cảnh cho mọi nhân vật MPFB trong kho. xep.py gọi khi vật có mục "dien".

"dien": {
  "goc":  [[khung, "dung"], [30, "di", 12], ...]   dáng nền; số thứ ba là số khung chuyển (mặc định 12). "di" lặp chu kỳ, bước theo quãng đường của "di" ngoài tờ khai.
  "than": [[khung, gập, xoay, nghiêng], ...]        độ; gập > 0 cúi ra trước, xoay > 0 sang trái nhân vật
  "dau":  [[khung, xoay, gật, nghiêng], ...]        gật > 0 cúi xuống
  "hong": [[khung, x, y, z], ...]                   mét; z âm là hạ người. Bàn chân khóa sàn nên gối tự gập
  "hong_xoay": [[khung, độ], ...]
  "chan_L": [[khung, x, y, z, xoay, nhón], ...]     dời bàn chân so với dáng nền
  "tay_L": [[khung, bám, x, y, z, (ngón x, y, z), (lòng x, y, z)], ...]  bám 0..1; điểm cổ tay trong hệ nhân vật (mặt nhìn -Y, trái là +X); [] để giữ cổ tay thuận
  "khuyu_L": [[khung, x, y, z], ...]                hướng khuỷu
  "nam_L": [[khung, 0..1], ...]                     nắm bàn tay
  "mat":  [[khung, biểu cảm, mức], ...]  "nhin": [[khung, ngang, dọc], ...]  "chop": [khung, ...]
  "noi":  [[khung, số khung, câu], ...]  "tho": 1, "nhip": 1, "hat": số ngẫu nhiên, "ten_rig": tên bộ xương khi tệp có nhiều người
}
Mọi kênh đi qua lò xo tắt dần nên có trễ, có đà; tay, đầu, thân không cùng dừng một khung."""
import bpy, math, sys, os, random
from mathutils import Vector, Quaternion, Matrix
sys.path.insert(0, os.getcwd() + '/cong-cu/v2/nguoi')
from bieu_cam import BIEU_CAM, KHAU_HINH, doc
R = math.radians; X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
muot = lambda t: (lambda t: t * t * t * (10 - 15 * t + 6 * t * t))(max(0., min(1., t)))
def kenh(K, n, m, tan=0., tat=.8):
    """Khóa [[khung, a, b, ...]] → danh sách n+1 khung; tan > 0 (Hz) thêm lò xo."""
    K = sorted([list(k) + [0] * (m + 1 - len(k)) for k in K], key=lambda k: k[0]) if K else [[1] + [0] * m]; ra = []
    for f in range(1, n + 1):
        a = [k for k in K if k[0] <= f]; b = [k for k in K if k[0] > f]
        if not a: v = K[0][1:m + 1]
        elif not b: v = a[-1][1:m + 1]
        else: t = muot((f - a[-1][0]) / (b[0][0] - a[-1][0])); v = [p + (q - p) * t for p, q in zip(a[-1][1:m + 1], b[0][1:m + 1])]
        ra.append(list(v))
    if tan:
        w = 2 * math.pi * tan / 24; x = list(ra[0]); u = [0.] * m; kq = []
        for v in ra:
            for _ in range(4):
                for i in range(m): u[i] += (w * w * (v[i] - x[i]) - 2 * tat * w * u[i]) / 4; x[i] += u[i] / 4
            kq.append(list(x))
        ra = kq
    return ra
def nhieu(t, s): return math.sin(t * 1.7 + s) * .5 + math.sin(t * 2.9 + s * 2.3) * .3 + math.sin(t * .61 + s * .7) * .4
def ngon_truc(B, i, sd):
    d = (B[f'finger{i}-1.{sd}'].tail_local - B[f'finger{i}-1.{sd}'].head_local).normalized(); n = B[f'finger5-1.{sd}'].head_local - B[f'finger2-1.{sd}'].head_local; p = d.cross(n).normalized(); lo = B[f'finger1-3.{sd}'].tail_local - (B[f'finger2-1.{sd}'].head_local + B['wrist.' + sd].head_local) / 2; p = p if p.dot(lo) > 0 else -p; return d.cross(p).normalized(), d, p
def khung_xoay(d, p):
    """Ma trận xoay có trục ngón d và lòng bàn tay p."""
    d = Vector(d).normalized(); p = Vector(p); p = (p - d * p.dot(d)).normalized(); return Matrix((d, p, d.cross(p))).transposed()
NGUON = {'dung': 236, 'di': None, 'ngoi': 391}
def dien_canh(giu, e, D, n, di=None):
    """giu: vật vừa nạp; e: gốc đặt nhân vật; D: tờ diễn; n: số khung; di: hàm quãng đường đi được (m) theo khung."""
    sc = bpy.context.scene; rig = next(o for o in giu if o.type == 'ARMATURE' and D.get('ten_rig', '') in o.name); T = [o for o in giu if o == rig or o.parent == rig]; PB = rig.pose.bones; B = rig.data.bones; ty = rig.scale.x; G = random.Random(D.get('hat', 1))
    truoc = lambda s: s.rsplit('.', 1)[0] if s[-4:-3] == '.' else s
    dau_ten = min((truoc(o.name) for o in giu if o.type == 'EMPTY' and '_ik_chan_' in o.name and any(c.target == o for b in PB for c in b.constraints if hasattr(c, 'target'))), key=len).split('_ik_chan_')[0]
    E = {s: next(o for o in giu if truoc(o.name) == f'{dau_ten}_ik_chan_{s}') for s in 'LR'}; GO = {s: next(o for o in giu if truoc(o.name) == f'{dau_ten}_goi_{s}') for s in 'LR'}
    A = rig.animation_data.action; C = {}
    for o in (rig, *E.values(), *GO.values()):
        for c in o.animation_data.action.fcurves: C.setdefault((o.name, c.data_path), {})[c.array_index] = c
    def lay(o, p, f, so, md): d = C.get((o.name, p), {}); return [d[i].evaluate(f) if i in d else md[i] for i in range(so)]
    xuong = [b.name for b in PB]; an = [o for o in giu if o.type in ('MESH', 'CURVES') and not o.hide_viewport]
    for o in an: o.hide_viewport = True
    def dang(f):
        ra = {b: Quaternion(lay(rig, f'pose.bones["{b}"].rotation_quaternion', f, 4, (1, 0, 0, 0))).normalized() for b in xuong}; g = Vector(lay(rig, 'location', f, 3, rig.location)); ra['@hong'] = Vector(lay(rig, 'pose.bones["root"].location', f, 3, (0, 0, 0)))
        if f == NGUON['dung']:   # khung đứng chưa bật khóa chân: đo bàn chân thật
            sc.frame_set(f); bpy.context.view_layer.update(); M = e.matrix_world.inverted() @ rig.matrix_world
            for s in 'LR': W = M @ PB['foot.' + s].matrix; K = M @ PB['lowerleg01.' + s].head; ra['@c' + s] = W.translation - Vector((g.x, g.y, 0)); ra['@q' + s] = W.to_quaternion(); ra['@g' + s] = Vector((K.x - g.x, K.y - g.y - .6, K.z))
        else:
          for s in 'LR': ra['@c' + s] = Vector(lay(E[s], 'location', f, 3, E[s].location)) - Vector((g.x, g.y, 0)); ra['@q' + s] = Quaternion(lay(E[s], 'rotation_quaternion', f, 4, (1, 0, 0, 0))).normalized(); ra['@g' + s] = Vector(lay(GO[s], 'location', f, 3, GO[s].location)) - Vector((g.x, g.y, 0))
        ra['@z'] = g.z; return ra
    m0 = D.get('khung_di', 274); TR = {k: dang(v) for k, v in NGUON.items() if v}; CK = 26   # một chu kỳ hai bước
    y = [lay(rig, 'location', f, 3, rig.location)[1] for f in (m0, m0 + CK)]; dai_ck = abs(y[1] - y[0]) or 1.2; DI = [dang(m0 + i * .5) for i in range(CK * 2 + 1)]
    def tron(a, b, t): return {k: (a[k].slerp(b[k], t) if isinstance(a[k], Quaternion) else a[k] * (1 - t) + b[k] * t) for k in a}
    def nen(ten, f):
        if ten != 'di': return TR[ten]
        p = ((di(f) if di else (f - 1) * dai_ck / CK) / dai_ck * CK * 2 + D.get('pha', 0) * CK * 2) % (CK * 2); i = int(p); return tron(DI[i], DI[min(i + 1, CK * 2)], p - i)
    goc = sorted([list(g) + [12] * (3 - len(g)) for g in D.get('goc', [[1, 'dung']])], key=lambda g: g[0])
    than = kenh(D.get('than'), n, 3, 2.2); dau = kenh(D.get('dau'), n, 3, 2.8); hong = kenh(D.get('hong'), n, 3, 3.2, .9); hx = kenh(D.get('hong_xoay'), n, 1, 2.4); nhin = kenh(D.get('nhin'), n, 2)
    chan = {s: kenh(D.get('chan_' + s), n, 5) for s in 'LR'}; nam = {s: kenh(D.get('nam_' + s), n, 1) for s in 'LR'}
    # tay: ràng buộc IK bốn đốt, hai đốt xoắn khóa lại
    TAY = {}
    for s, sg in (('L', 1), ('R', -1)):
        k = D.get('tay_' + s)
        if not k: continue
        t, u, d, lo = [], [], [], []; fa, fd0, fp0 = ngon_truc(B, 3, s); md = Vector((sg * .1, -.7, -.7)); ml = Vector((-sg, 0, -.2)); co = []
        for q in k:
            q = list(q) + [[]] * (7 - len(q)); co.append(bool(q[5])); t.append([q[0], q[1]]); u.append([q[0], *q[2:5]]); d.append([q[0], *(q[5] or md)]); lo.append([q[0], *(q[6] or ml)])
        TAY[s] = dict(bam=kenh(t, n, 1), vt=kenh(u, n, 3, 3.4, .85), d=kenh(d, n, 3), p=kenh(lo, n, 3), xoay=any(co), khuyu=kenh(D.get('khuyu_' + s) or [[1, sg * .55, .35, .75]], n, 3), rest=khung_xoay(fd0, fp0).inverted() @ B['wrist.' + s].matrix_local.to_3x3())
        for ten in ('dich', 'khuyu'): o = bpy.data.objects.new(f'{dau_ten}_{ten}_{s}', None); sc.collection.objects.link(o); o.parent = e; o.rotation_mode = 'QUATERNION'; o.empty_display_size = .05; TAY[s]['o_' + ten] = o
        for q in ('upperarm02.' + s, 'lowerarm02.' + s): z = PB[q]; z.lock_ik_x = z.lock_ik_y = z.lock_ik_z = True
        c = PB['lowerarm02.' + s].constraints.new('IK'); c.target = TAY[s]['o_dich']; c.pole_target = TAY[s]['o_khuyu']; c.chain_count = 4; c.iterations = 80; TAY[s]['ik'] = c
        r = PB['wrist.' + s].constraints.new('COPY_ROTATION'); r.target = TAY[s]['o_dich']; TAY[s]['cr'] = r
    # mặt
    MK = [(k, o) for o in T if o.type == 'MESH' and o.data.shape_keys for k in o.data.shape_keys.key_blocks if k.name.startswith('bc_')]
    for o in {o for _, o in MK}:
        ad = o.data.shape_keys.animation_data
        if ad: ad.action = None
    DR = {(o.name, d.data_path) for o in {o for _, o in MK} if o.data.shape_keys.animation_data for d in o.data.shape_keys.animation_data.drivers}
    MK = [(k, o) for k, o in MK if (o.name, f'key_blocks["{k.name}"].value') not in DR]
    dv = sorted({k.name[3:] for k, _ in MK})
    def mo(bc, h=1.):
        W = {}
        for u, w in bc.items():
            for q in dv:
                if q == u or q.replace('-left', '').replace('-right', '') == u: W[q] = W.get(q, 0) + w * h
        return W
    mat = sorted(D.get('mat', [[1, 'binh_thuong', 1]]), key=lambda k: k[0]); noi = [(f0, d, doc(c, 0, 1.)) for f0, d, c in D.get('noi', [])]
    chop = list(D.get('chop', []))
    if not chop and D.get('chop', 1) is not False:
        t = G.randint(14, 40)
        while t < n: chop.append(t); t += int(G.uniform(45, 105))
    for f0, d, k in noi: L = max(q[0] for q in k); k[:] = [(f0 + q[0] / max(L, .1) * d, q[1]) for q in k]
    # xóa hoạt hình cũ, ghi lại từng khung
    for o in (rig, *E.values(), *GO.values()): o.animation_data_clear()
    for b in PB:
        b.rotation_mode = 'QUATERNION'
        for c in b.constraints:
            if c.name in ('khoa_chan', 'khoa_ban_chan'): c.influence = 1
    x0 = Vector((0. if D.get('ten_rig') else rig.location.x, 0, 0)); rig.location = (x0.x, 0, TR['dung']['@z']); gx = D.get('tho', 1); gn = D.get('nhip', 1); hat = G.random() * 9; RE = {b: B[b].matrix_local.to_quaternion() for b in xuong}
    def xq(b, truc, do): return Quaternion(RE[b].inverted() @ Vector(truc), R(do))
    TH = (('spine05', .12), ('spine04', .2), ('spine03', .2), ('spine02', .24), ('spine01', .24)); DA = (('neck01', .15), ('neck02', .2), ('head', .65)); TAY_N = {(i, s): ngon_truc(B, i, s)[0] for i in range(2, 6) for s in 'LR'}
    KH = {k: [] for k in xuong}; KL = {}; KM = {id(k): [] for k, _ in MK}
    def ghi(o, p, f, v): KL.setdefault((o, p), []).append((f, tuple(v)))
    for f in range(1, n + 1):
        t = f / 24; i = max([j for j, g in enumerate(goc) if g[0] <= f] or [0]); P = nen(goc[i][1], f)
        if i and f - goc[i][0] < goc[i][2]: P = tron(nen(goc[i - 1][1], f), P, muot((f - goc[i][0]) / goc[i][2]))
        P = dict(P); dl = {b: Quaternion() for b in xuong}; j = f - 1; di_ = goc[i][1] == 'di'
        def cong(b, truc, do): dl[b] = xq(b, truc, do) @ dl[b]
        tho = math.sin(t * 2 * math.pi * .27 * (1 + .35 * (gx > 1.3)) + hat) * gx
        for b, h in TH: cong(b, X, than[j][0] * h + .22 * tho); cong(b, Z, than[j][1] * h); cong(b, Y, than[j][2] * h + .5 * gn * nhieu(t * .5, hat) * h)
        for s, sg in (('L', 1), ('R', -1)): cong('clavicle.' + s, Y, -sg * .9 * tho)
        for b, h in DA: cong(b, X, dau[j][1] * h + (.9 * gn * nhieu(t * .7, hat + 3) + 1.4 * sum(math.sin((f - a) * .42) * (a <= f <= a + d) for a, d, _ in noi)) * h - .2 * tho * h); cong(b, Z, dau[j][0] * h + 1.5 * gn * nhieu(t * .43, hat + 1) * h); cong(b, Y, dau[j][2] * h)
        cong('root', Z, hx[j][0]); h_ = Vector(hong[j]) + (Vector((.010 * nhieu(t * .33, hat), .006 * nhieu(t * .29, hat + 2), 0)) * gn if not di_ else Vector())
        for s in 'LR':
            for i_ in range(2, 6):
                for dg, do in ((1, 62), (2, 78), (3, 44)): cong(f'finger{i_}-{dg}.{s}', TAY_N[i_, s], do * nam[s][j][0])
            cong('eye.' + s, Z, nhin[j][0]); cong('eye.' + s, X, nhin[j][1])
        for b in xuong: KH[b].append(dl[b] @ P[b])
        ghi(PB['root'], 'location', f, P['@hong'] + RE['root'].inverted() @ (h_ / ty))
        for s in 'LR':
            cx, cy, cz, cg, nh = chan[s][j]; p = P['@c' + s] + Vector((cx, cy, cz)); q = P['@q' + s]
            if nh: tam = p + Vector((0, -.125, -p.z + cz + .004)); Q = Quaternion(X, R(nh)); p = tam + Q @ (p - tam); q = Q @ q
            q = Quaternion(Z, R(cg)) @ q; ghi(E[s], 'location', f, p + x0); ghi(E[s], 'rotation_quaternion', f, q); ghi(GO[s], 'location', f, x0 + P['@g' + s] + Vector((cx + math.sin(R(cg)) * .5, cy, max(hong[j][2] * .4, -.2))))
        for s, Tt in TAY.items():
            ghi(Tt['o_dich'], 'location', f, Tt['vt'][j]); ghi(Tt['o_khuyu'], 'location', f, Tt['khuyu'][j]); ghi(Tt['ik'], 'influence', f, Tt['bam'][j]); ghi(Tt['cr'], 'influence', f, [Tt['bam'][j][0] * Tt['xoay']])
            ghi(Tt['o_dich'], 'rotation_quaternion', f, (khung_xoay(Tt['d'][j], Tt['p'][j]) @ Tt['rest']).to_quaternion())
        W = {}
        for k in mat:
            a = muot((f - k[0]) / (k[3] if len(k) > 3 else 8)) if k is not mat[0] else 1.
            if a > 0: q = mo(BIEU_CAM[k[1]], k[2]); W = {u: W.get(u, 0) * (1 - a) + q.get(u, 0) * a for u in set(W) | set(q)}
        for f0, d, k in noi:
            if f0 - 2 <= f <= f0 + d + 4:
                i_ = max([q for q, z in enumerate(k) if z[0] <= f] or [0]); a, b = k[i_], k[min(i_ + 1, len(k) - 1)]; u_ = muot((f - a[0]) / max(1., b[0] - a[0])); W = {u: w * (.35 if u.startswith('mouth') else 1) for u, w in W.items()}
                for nm, h in ((a[1], 1 - u_), (b[1], u_)):
                    for u, w in mo(KHAU_HINH[nm], .85 * h).items(): W[u] = W.get(u, 0) + w
        for c in chop:
            d = f - c; a = {-2: .35, -1: .85, 0: 1., 1: .9, 2: .55, 3: .2}.get(d, 0)
            if a:
                for s in ('left', 'right'): W[f'eye-{s}-closure'] = max(W.get(f'eye-{s}-closure', 0), a); W[f'eye-{s}-opened-up'] = 0
        for i_, (k, o) in enumerate(MK): u = k.name[3:]; KM[id(k)].append(max(0, min(1.3, W.get(u, 0) + (.02 * nhieu(t * 2.2, dv.index(u)) if 'eyebrows' in u else 0))))
    def cong_vao(o, p, F, m, nhom=None):
        dd = o.id_data; ad = dd.animation_data or dd.animation_data_create(); ad.action = ad.action or bpy.data.actions.new('dien_' + dd.name); q = p if o == dd else o.path_from_id(p)
        for i in range(m):
            c = ad.action.fcurves.new(q, index=i) if m > 1 else ad.action.fcurves.new(q); c.keyframe_points.add(len(F)); c.keyframe_points.foreach_set('co', [z for f, v in F for z in (f, v[i])]); c.update()
    for b in xuong:
        V = KH[b]
        for i in range(1, len(V)):
            if V[i].dot(V[i - 1]) < 0: V[i] = -V[i]
        cong_vao(PB[b], 'rotation_quaternion', [(f + 1, v) for f, v in enumerate(V)], 4)
    for (o, p), F in KL.items():
        if p == 'rotation_quaternion':
            q0 = None; F2 = []
            for f, v in F: v = Quaternion(v); v = -v if q0 is not None and v.dot(q0) < 0 else v; q0 = v; F2.append((f, tuple(v)))
            F = F2
        cong_vao(o, p, F, len(F[0][1]))
    for k, o in MK: k.slider_max = max(k.slider_max, 1.4); cong_vao(k, 'value', [(f + 1, (v,)) for f, v in enumerate(KM[id(k)])], 1)
    # góc cực khuỷu: dò sao cho khuỷu về phía điểm khuyu, thử ở khung bám mạnh nhất
    for s, Tt in TAY.items():
        f = max(range(n), key=lambda i: Tt['bam'][i][0]) + 1; sc.frame_set(f); hay = None
        for g in range(-180, 180, 15):
            Tt['ik'].pole_angle = R(g); bpy.context.view_layer.update(); kh = rig.matrix_world @ PB['lowerarm01.' + s].head; k = (kh - Tt['o_khuyu'].matrix_world.translation).length
            if hay is None or k < hay[0]: hay = (k, g)
        Tt['ik'].pole_angle = R(hay[1]); xa = []
        for i in range(0, n, max(1, n // 8)):
            if Tt['bam'][i][0] > .98: sc.frame_set(i + 1); xa.append(round((rig.matrix_world @ PB['wrist.' + s].head - Tt['o_dich'].matrix_world.translation).length * 100, 1))
        print('TAY', dau_ten, s, 'góc khuỷu', hay[1], 'lệch cổ tay (cm)', xa)
    for o in an: o.hide_viewport = False
    sc.frame_set(1); return rig
