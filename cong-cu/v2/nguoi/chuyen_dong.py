"""Đi, đứng, ngồi bằng khóa bàn chân (IK) và diễn mặt theo thời gian. Bàn chân đặt đâu đứng yên đó nên không trượt."""
import os
from nen_ng import *
from bieu_cam import BIEU_CAM, KHAU_HINH, doc
def muot(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
def _luoi_the_gioi(N, bo=(), mat=False):
    """Lưới đã tạo dáng của mọi món đang hiện, toạ độ thế giới: (đỉnh, mặt)."""
    dg = bpy.context.evaluated_depsgraph_get(); V, F, b = [], [], 0
    for o in N.rig.children_recursive:
        if o.type != 'MESH' or o.hide_render or o in bo or 'cam_tay' in o.constraints or o.get('cam_cung'): continue
        e = o.evaluated_get(dg).data; a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', a); mw = np.array(o.matrix_world); V.append(a.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]); mat and F.extend(tuple(b + i for i in p.vertices) for p in e.polygons); b += len(e.vertices)
    return np.concatenate(V), F
def chan_phang(N):
    """Xoay cổ chân tới khi đế giày nằm phẳng rồi hạ cả người cho đế chạm sàn (z = 0)."""
    x0 = N.rig.location.x; ra = {}
    for v in range(4):
        bpy.context.view_layer.update(); P, _ = _luoi_the_gioi(N); P = P[P[:, 2] < P[:, 2].min() + .14]
        for sd, sg in (('L', 1), ('R', -1)):
            Q = P[(P[:, 0] - x0) * sg > .015]; a = N.diem('foot.' + sd); Q = Q[(Q[:, 1] < a.y + .11) & (Q[:, 1] > a.y - .26)]; y0, y1 = Q[:, 1].min(), Q[:, 1].max(); m = Q[(Q[:, 1] > y0 + .18 * (y1 - y0)) & (Q[:, 1] < y0 + .48 * (y1 - y0))]; g = Q[Q[:, 1] > y1 - .24 * (y1 - y0)]; m, g = m[m[:, 2].argmin()], g[g[:, 2].argmin()]; d = math.degrees(math.atan2(g[2] - m[2], g[1] - m[1])); ra[sd] = round(float(g[2] - m[2]) * 1000, 1)
            if abs(d) > .1: N.xoay('foot.' + sd, (1, 0, 0), -d, None, True)
    bpy.context.view_layer.update(); N.rig.location.z -= float(_luoi_the_gioi(N)[0][:, 2].min()); bpy.context.view_layer.update()
    for o in N.rig.children_recursive:   # gậy chống: co giãn nhẹ cho đầu gậy vừa chạm sàn
        if o.type == 'MESH' and 'cam_tay' in o.constraints and o.dimensions.z > .6 and not o.get('dau_gay'):
            mw = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world; z0 = min((mw @ v.co).z for v in o.data.vertices); g = mw.translation.z
            if -.15 < z0 < .06 and g > .3:
                f = g / (g - z0)
                for v in o.data.vertices:
                    if v.co.z < 0: v.co.z *= f
                o.data.update()
    print('CHAN', N.ma, 'gót - mũi (mm)', ra, 'z', round(N.rig.location.z, 4), flush=True); return N
def ho_tay(N, sd, bv):
    """Khe hở (m) giữa các đốt ngón, lòng bàn tay và mặt đùi; âm = lún."""
    R_ = []
    for b in ['wrist'] + [f'finger{i}-{j}' for i in range(1, 6) for j in (1, 2, 3)]:
        for p, r in ((N.diem(f'{b}.{sd}', True), .0085 if b[0] == 'f' else .015),): h = bv.ray_cast(p + Vector((0, 0, .5)), Vector((0, 0, -1)))[0]; h and R_.append(p.z - r - h.z)
    for p in goc_vat(N, sd): h = bv.ray_cast(p + Vector((0, 0, .5)), Vector((0, 0, -1)))[0]; h and p.z - h.z < .12 and R_.append(p.z - .002 - h.z)
    return R_
class ChanIK:
    def __init__(s, N):
        s.N = N; s.rig = N.rig; s.E = {}; bpy.context.view_layer.update(); s.goc = {}
        for sd in 'LR':
            f = s.rig.pose.bones['foot.' + sd]; W = s.rig.matrix_world @ f.matrix; e = bpy.data.objects.new(f'{N.ma}_ik_chan_{sd}', None); N.sc.collection.objects.link(e); e.empty_display_size = .08; e.rotation_mode = 'QUATERNION'; e.matrix_world = Matrix.LocRotScale(W.translation, W.to_quaternion(), None); s.goc[sd] = e.matrix_world.copy()
            k = bpy.data.objects.new(f'{N.ma}_goi_{sd}', None); N.sc.collection.objects.link(k); k.empty_display_size = .05; K = s.rig.matrix_world @ s.rig.pose.bones['lowerleg01.' + sd].head; k.location = K + Vector((0, -.6, 0)); s.E[sd] = (e, k)
            b = s.rig.pose.bones['lowerleg02.' + sd]; c = b.constraints.new('IK'); c.name = 'khoa_chan'; c.target = e; c.pole_target = k; c.chain_count = 4; c.iterations = 60
            for q in ('upperleg02.' + sd, 'lowerleg02.' + sd): z = s.rig.pose.bones[q]; z.lock_ik_x = z.lock_ik_y = z.lock_ik_z = True
            r = f.constraints.new('COPY_ROTATION'); r.name = 'khoa_ban_chan'; r.target = e; h0 = s.rig.matrix_world @ s.rig.pose.bones['upperleg01.' + sd].head; tot = None
            for g in range(-180, 180, 15):
                c.pole_angle = R(g); e.location = s.goc[sd].translation + Vector((0, 0, .12)); bpy.context.view_layer.update(); q = s.rig.matrix_world @ s.rig.pose.bones['lowerleg01.' + sd].head; v = q.y + abs(q.x - (h0.x + e.location.x) / 2) * 2
                if tot is None or v < tot[0]: tot = (v, g)
            c.pole_angle = R(tot[1]); e.location = s.goc[sd].translation; s.cs = getattr(s, 'cs', []) + [c, r]
        s.bat(0)
    def bat(s, v, khung=None):
        for c in s.cs:
            c.influence = v
            if khung is not None: c.keyframe_insert('influence', frame=khung)
    def dat(s, sd, p, doc_=0., khung=None, cheo=0.):
        """Đặt cổ chân: p là độ dời so với dáng gốc; doc_ > 0 nhón gót quanh mũi bàn chân, < 0 chạm gót."""
        e, k = s.E[sd]; G = s.goc[sd]; a = G.translation; z = a.z; tam = Vector((a.x, a.y - .125, .004)) if doc_ > 0 else Vector((a.x, a.y + .045, .004)); Q = Quaternion((1, 0, 0), R(doc_)); e.location = tam + Q @ (a - tam) + Vector(p); e.rotation_quaternion = Q @ G.to_quaternion(); k.location = Vector((a.x * 1.12 + p[0], a.y - .75 + p[1], .62))
        if khung is not None: e.keyframe_insert('location', frame=khung); e.keyframe_insert('rotation_quaternion', frame=khung); k.keyframe_insert('location', frame=khung)
    def ngon(s, sd, do, khung):
        for i in range(1, 6): s.N.xoay(f'toe{i}-1.{sd}', (1, 0, 0), -do, khung)
def hong(N, d, khung):
    """Dời chậu (mét, hệ thế giới lúc nhân vật quay mặt về -Y)."""
    b = N.rig.pose.bones['root']; q = b.bone.matrix_local.to_quaternion().inverted() @ (Vector(d) / N.rig.scale.x); b.location = q; b.keyframe_insert('location', frame=khung)
def nhieu_(t, sd): return math.sin(t * 1.7 + sd) * .5 + math.sin(t * 2.9 + sd * 2.3) * .3 + math.sin(t * .61 + sd * .7) * .4
def tay_goc(N): return {'upperarm01': 37, 'lowerarm01': 8}
THAN_ = ('spine', 'breast')
def _mat_than(o, e):
    ten = [g.name for g in o.vertex_groups]; than = [False] * len(e.vertices)
    for v in e.vertices:
        g = max(v.groups, key=lambda g: g.weight, default=None); than[v.index] = g is not None and g.weight > .05 and ten[g.group].startswith(THAN_)
    return [tuple(p.vertices) for p in e.polygons if all(than[i] for i in p.vertices)]
def than_ao(N):
    """Các mặt thuộc thân áo, thân người (bỏ ống tay, quần, đầu) của những món đang hiện: [(vật, mặt)]."""
    dg = bpy.context.evaluated_depsgraph_get(); R_ = []
    for o in N.rig.children_recursive:
        if o.type != 'MESH' or o.hide_render or 'cam_tay' in o.constraints or o.get('cam_cung') or o.get('ao_choang') or not o.vertex_groups: continue
        e = o.evaluated_get(dg).data; F = _mat_than(o, e); o['so_dinh'] = len(e.vertices); F and R_.append((o, F))
    return R_
def tranh_than(N, TA, them=0.):
    """Trả hàm đo độ chìm (m) của khuỷu và cẳng tay vào thân áo ở khung hiện tại, cùng hệ bộ xương."""
    dg = bpy.context.evaluated_depsgraph_get(); W = np.array(N.rig.matrix_world.inverted()); V, F, b = [], [], 0
    for o, f in TA:
        e = o.evaluated_get(dg).data; f = f if len(e.vertices) == o.get('so_dinh', -1) else _mat_than(o, e)   # số đỉnh đổi theo tư thế thì lấy lại mặt
        a = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get('co', a); M = W @ np.array(o.matrix_world); V.append(a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); F += [tuple(b + i for i in q) for q in f]; b += len(e.vertices)
    bv = BVHTree.FromPolygons([tuple(v) for v in np.concatenate(V)], F); PB = N.rig.pose.bones; T = [PB[f'spine0{i}'].head.copy() for i in (5, 4, 3, 2, 1)]
    def lun(p, r):
        i = min(range(4), key=lambda i: abs(p.z - (T[i].z + T[i + 1].z) / 2)); d = T[i + 1] - T[i]; k = max(-1.2, min(1.6, (p - T[i]).dot(d) / d.length_squared)); h = p - (T[i] + d * k)
        if h.length < 1e-4: return .3
        h.normalize(); q = bv.ray_cast(p + h * .5, -h, 1.0); return max(0., r + .5 - q[3]) if q[0] else 0.
    def do_(vai, e, co):
        """vai, khuỷu, cổ tay → tổng độ chìm có trọng số."""
        X = [lun(vai.lerp(e, .80), .026 + them), lun(e, .030 + them), lun(e.lerp(co, .22), .036 + them), lun(e.lerp(co, .45), .036 + them), lun(e.lerp(co, .70), .030 + them)]; return max(X) * .9 + sum(X) * .15, max(X)
    return do_
def voi(N, sd, D, dich, khuyu, c_=range(20, 64, 2), a_=range(-60, 34, 3), b_=range(-105, 34, 4), tranh=None, xo=0., diem=False):
    """Tìm (dạng, vai, khuỷu) để cổ tay tới điểm dich, khuỷu gần điểm khuyu (cùng hệ bộ xương). D = biến đổi của xương mẹ."""
    sg = 1 if sd == 'L' else -1; t = tay_truc(N, sd); B = N.rig.data.bones; v0 = B['upperarm01.' + sd].head_local; u = B['lowerarm01.' + sd].head_local - v0; w = B['wrist.' + sd].head_local - B['lowerarm01.' + sd].head_local; vai = D @ v0; Dr = D.to_quaternion(); bo = None; Qx = Quaternion(u.normalized(), R(sg * xo))   # xo = cánh tay xoay trong quanh trục của nó
    for vong in range(2):
        for c in c_:
            Qc = Quaternion((0, 1, 0), R(sg * c))
            for a in a_:
                Qa = Dr @ Quaternion((1, 0, 0), R(a)) @ Qc; e = vai + Qa @ u; k = .5 * (e - khuyu).length
                for b in b_:
                    co = e + Qa @ (Qx @ (Quaternion(t, R(b)) @ w)); q = 3.2 * (co - dich).length + k + .004 * max(0, b - 14)
                    if tranh and (bo is None or q < bo[0]): q += tranh(vai, e, co)[0]
                    if bo is None or q < bo[0]: bo = (q, c, a, b)
        _, c, a, b = bo; c_, a_, b_ = [c + i * .5 for i in range(-4, 5)], [a + i * .75 for i in range(-4, 5)], [b + i for i in range(-4, 5)]
    return bo if diem else bo[1:]
def up_tay(N, sd, goc, huong, D=None, xo=0.):
    """Góc xoay cẳng tay để lòng bàn tay quay về hướng cho trước."""
    c, a, b = goc; sg = 1 if sd == 'L' else -1; B = N.rig.data.bones; w = (B['wrist.' + sd].head_local - B['lowerarm01.' + sd].head_local).normalized(); d = (B['finger3-1.' + sd].tail_local - B['finger3-1.' + sd].head_local).normalized(); p = ngon_truc(N, 3, sd).cross(d); p = (p - w * p.dot(w)).normalized(); Q = (D.to_quaternion() if D else Quaternion()) @ Quaternion((1, 0, 0), R(a)) @ Quaternion((0, 1, 0), R(sg * c)) @ Quaternion((B['lowerarm01.' + sd].head_local - B['upperarm01.' + sd].head_local).normalized(), R(sg * xo)) @ Quaternion(tay_truc(N, sd), R(b)); h = Q.inverted() @ Vector(huong); h = (h - w * h.dot(w)).normalized(); return max(-85, min(85, math.degrees(math.atan2(p.cross(h).dot(w), p.dot(h)))))
def xoay_ban(N, sd, goc, khung, gap=0.):
    w = tuple((N.rig.data.bones['wrist.' + sd].head_local - N.rig.data.bones['lowerarm01.' + sd].head_local).normalized()); N.xoay('lowerarm02.' + sd, w, goc * .62, khung); N.xoay('wrist.' + sd, w, goc * .38, khung); gap and N.xoay('wrist.' + sd, tuple(tay_truc(N, sd)), gap, khung, True)
def _rong_vat(N, sg, z1, z0):
    """Bề ngang (m, hệ bộ xương) của vạt áo dài ở tầm bàn tay; 0 nếu không mặc áo dài."""
    from nen_ng import hinh_goc
    x = [float((P[k][:, 0] * sg).max()) for o in N.rig.children_recursive if o.type == 'MESH' and not o.hide_render and (o.get('vat_dai') or 'suit' in o.name) for P in [hinh_goc(N, o)] for k in [(P[:, 2] < z1) & (P[:, 2] > z0) & (np.abs(P[:, 1]) < .16)] if k.any()]; return max(x, default=0.) + (.010 if any('gang' in o.name for o in N.rig.children_recursive) else 0.)   # găng dày thêm
def tay_nghi(N):
    """Góc cho tay buông xuôi: cổ tay hơi trước hông, khuỷu gập nhẹ, lòng bàn tay hướng vào đùi."""
    if not hasattr(N, 'tay0'):
        N.tay0, N.ban0 = {}, {}; B = N.rig.data.bones
        for sd, sg in (('L', 1), ('R', -1)): v0 = B['upperarm01.' + sd].head_local; u = (B['lowerarm01.' + sd].head_local - v0).length; w = (B['wrist.' + sd].head_local - B['lowerarm01.' + sd].head_local).length; ra_ = 0 if N.ma == 'NGUOI-001' else max(.025, min(.095, _rong_vat(N, sg, v0.z - .90 * (u + w), v0.z - 1.25 * (u + w)) + .052 - abs(v0.x) - .062)) + getattr(N, 'tay_ra', 0.); N.tay0[sd] = voi(N, sd, Matrix(), v0 + Vector((sg * (.062 + ra_), -.050, -.985 * (u + w))), v0 + Vector((sg * (.066 + ra_ * .55), .020, -.98 * u))); N.ban0[sd] = up_tay(N, sd, N.tay0[sd], (-sg, .30, 0))
        print('TAY', N.tay0, N.ban0, flush=True)
    return N.tay0
def xoay_vai(N, sd, them, khung, mo=0., xo=0.):
    c, a, b = tay_nghi(N)[sd]; c += mo; sg = 1 if sd == 'L' else -1; Q = Quaternion((1, 0, 0), R(a + them)) @ Quaternion((0, 1, 0), R(sg * c)); B = N.rig.data.bones; u = (B['lowerarm01.' + sd].head_local - B['upperarm01.' + sd].head_local).normalized(); Q = Q @ Quaternion(u, R(sg * xo * .35)); ax, g = Q.to_axis_angle(); N.xoay('upperarm01.' + sd, tuple(ax), math.degrees(g), khung); (xo or getattr(N, 'co_xo', 0)) and N.xoay('upperarm02.' + sd, tuple(u), sg * xo * .65, khung)
def di(N, ik, f0, n, nhip=26, sai=.60, tay=1.0, dung=False):
    """Đi thẳng về -Y. nhip = số khung một chu kỳ hai bước, sai = chiều dài một bước (m)."""
    rig = N.rig; y0 = rig.location.y; v = 2 * sai / nhip; ST = .61; ha = [-.020 + .014 * math.cos(4 * math.pi * (f / nhip - .28)) for f in range(n + 1)]   # hông cao nhất khi chân trụ thẳng đứng, thấp nhất lúc hai chân doãng
    def chan(f, khung):   # đặt hai bàn chân ở khung f; trả vị trí cổ chân
        ph = f / nhip
        for sd, lech in (('L', 0.), ('R', .5)):
            q = ph + lech; c = math.floor(q); t = q - c; y1 = -(c - lech) * 2 * sai - sai * .56; vao = -.035 if sd == 'L' else .035
            if t < ST:
                d = -16 * max(0, 1 - t / .09) if t < .09 else (34 * muot((t - .36) / (ST - .36)) if t > .36 else 0); ik.dat(sd, (vao, y1, 0), d, khung); khung is not None and ik.ngon(sd, max(0, d) * .9, khung)
            else:
                u = (t - ST) / (1 - ST); w = muot(min(1, u * 1.08)); d = 34 * (1 - muot(u * 1.7)) - 16 * muot((u - .55) / .45); z = .075 * math.sin(math.pi * min(1, u * 1.08)) ** 1.2 * (1 - .35 * u); ik.dat(sd, (vao, y1 - 2 * sai * w, z), d, khung); khung is not None and ik.ngon(sd, 24 * (1 - muot(u * 2.5)), khung)
    H, L = {}, {}
    for sd in 'LR': B = rig.data.bones; H[sd] = rig.matrix_world @ B['upperleg01.' + sd].head_local; g_ = rig.matrix_world @ B['lowerleg01.' + sd].head_local; c_ = rig.matrix_world @ B['foot.' + sd].head_local; L[sd] = ((H[sd] - g_).length + (g_ - c_).length) * .994
    for f in range(n + 1):   # hạ hông đúng lúc hai chân doãng để gối không bị kéo thẳng quá tầm
        chan(f, None)
        for sd in 'LR': e = ik.E[sd][0].location; dx = e.x - H[sd].x; dy = e.y - (H[sd].y - v * f); ha[f] = min(ha[f], e.z + math.sqrt(max(.01, L[sd] ** 2 - dx * dx - dy * dy)) - H[sd].z)
    ha = [min(ha[max(0, f - 3): f + 4]) for f in range(n + 1)]; ha = [sum(ha[min(n, max(0, f + j))] * (4 - abs(j)) / 16 for j in range(-3, 4)) for f in range(n + 1)]   # lấy đáy ±3 khung rồi làm mượt ±3 khung: hông không giật mà vẫn trong tầm chân
    print('HONG', [round(q * 1000) for q in ha[:nhip]], flush=True)
    for f in range(n + 1):
        F = f0 + f; ph = f / nhip; Y = -v * f; rig.location.y = y0 + Y; rig.keyframe_insert('location', frame=F)
        chan(f, F)
        a = 2 * math.pi * ph; hong(N, (.020 * math.sin(a), 0, ha[f]), F); s1, c1 = math.sin(a), math.cos(a)
        N.xoay('root', (0, 0, 1), 5.0 * c1, F); N.xoay('spine04', (0, 1, 0), 2.0 * s1, F); N.xoay('spine02', (0, 0, 1), -7.5 * c1, F); N.xoay('spine01', (1, 0, 0), 3.0 + .8 * math.sin(2 * a), F); N.xoay('neck02', (0, 0, 1), 2.5 * c1, F); N.xoay('head', (1, 0, 0), -2.0 - .8 * math.sin(2 * a + .6), F)
        for sd, sg, cc in (('L', 1, c1), ('R', -1, -c1)):
            w = 20 * tay * cc + 1.5; xoay_vai(N, sd, w, F); N.xoay('lowerarm01.' + sd, tuple(tay_truc(N, sd)), tay_nghi(N)[sd][2] - 5 - 20 * max(0, -cc) * tay, F); N.xoay('clavicle.' + sd, (0, 0, 1), -2.2 * cc, F)
    if getattr(N, 'gay', None): chong_di(N, f0, n, nhip, sai)
def _nam(N, sd): return N.rig.matrix_world @ N.rig.pose.bones['finger3-1.' + sd].head
def _huong_gay(N, dau, khung):
    """Quay gậy quanh nắm tay cho đầu gậy chỉ về điểm dau (hệ thế giới)."""
    o, sd = N.gay; o.rotation_euler = Vector(o['dau_gay']).rotation_difference(Vector(dau) - _nam(N, sd)).to_euler(); [o.keyframe_insert('rotation_euler', frame=k) for k in khung]
def chong_dung(N):
    """Đứng chống gậy: đầu gậy chạm sàn, hơi chếch ra trước và ra ngoài."""
    bpy.context.view_layer.update(); o, sd = N.gay; h = _nam(N, sd); L = Vector(o['dau_gay']).length * N.rig.scale.x; dx = (-.02 if sd == 'R' else .02); d2 = L * L - h.z ** 2 - dx * dx; print('GAY đứng: nắm cao', round(h.z, 3), 'gậy dài', round(L, 3), flush=True)
    _huong_gay(N, (h.x + dx, h.y - math.sqrt(max(0, d2)), 0), (1, 240, 330)); [setattr(k, 'interpolation', 'LINEAR' if k.co.x == 240 else 'CONSTANT') for c in o.animation_data.action.fcurves for k in c.keyframe_points if c.data_path == 'rotation_euler']
def chong_di(N, f0, n, nhip, sai):
    """Đi có gậy: gậy chống cùng nhịp chân bên kia, đầu gậy đứng yên trên sàn suốt nửa chu kỳ rồi nhấc sang điểm sau; tay giải ngược theo nắm gậy."""
    o, sd = N.gay; sg = 1 if sd == 'L' else -1; rig = N.rig; sc = N.sc; L = Vector(o['dau_gay']).length * rig.scale.x; B = rig.data.bones; v = 2 * sai / nhip; sc.frame_set(240); h0 = _nam(N, sd) - rig.location; hw = None; nghi = dict(N.tay0); xa = 0.; pha = 0. if sd == 'R' else .5
    an = [q for q in rig.children_recursive if q.type == 'MESH' and not q.hide_viewport]; [setattr(q, 'hide_viewport', True) for q in an]; truoc = None
    for f in range(n + 1):
        F = f0 + f; sc.frame_set(F); u = f / nhip + pha; c = math.floor(u); t = u - c; Y = rig.location.y; tay = Vector((rig.location.x + h0.x + sg * .012, Y + h0.y - .02 - .075 * math.cos(2 * math.pi * t), 0)); goc = rig.location.y + v * f; dat_ = lambda c: goc - (c - pha) * 2 * sai + h0.y - .095 - .215
        if t < .52: p = Vector((tay.x + sg * .015, dat_(c), 0))
        else: w = muot((t - .52) / .48); p = Vector((tay.x + sg * .015, dat_(c) + (dat_(c + 1) - dat_(c)) * w, .032 * math.sin(math.pi * (t - .52) / .48)))
        tay.z = p.z + math.sqrt(max(.01, L * L - (p.x - tay.x) ** 2 - (p.y - tay.y) ** 2)); W = rig.matrix_world.inverted(); b = rig.pose.bones['clavicle.' + sd]; D = b.matrix @ B['clavicle.' + sd].matrix_local.inverted(); vai = D @ B['upperarm01.' + sd].head_local
        hw = rig.pose.bones['finger3-1.' + sd].head - rig.pose.bones['wrist.' + sd].head; bu = Vector(); hay = None; k = {} if truoc is None else dict(c_=[truoc[0] + i for i in range(-5, 6)], a_=[truoc[1] + 1.5 * i for i in range(-9, 10)], b_=[truoc[2] + 1.5 * i for i in range(-9, 10)])
        def dat_tay(g): N.tay0[sd] = g; xoay_vai(N, sd, 0, F); N.xoay('lowerarm01.' + sd, tuple(tay_truc(N, sd)), g[2], F); bpy.context.view_layer.update()
        for lan in range(6):   # bù dần phần lệch (cổ tay xoay theo cẳng tay, lời giải nhường chỗ cho khuỷu), giữ lần sát nhất
            dich = W @ tay - hw + bu; g = voi(N, sd, D, dich, (vai + dich) / 2 + Vector((sg * .05, .10, -.03)), **k); dat_tay(g); e = W @ tay - rig.pose.bones['finger3-1.' + sd].head; hay = min(hay or (9, g), (e.length, g)); bu += .7 * e
            if e.length < .002: break
        dat_tay(hay[1]); truoc = hay[1]
        xa = max(xa, (_nam(N, sd) - tay).length); _huong_gay(N, p, (F,))
    N.tay0.update(nghi); [setattr(q, 'hide_viewport', False) for q in an]; [setattr(k, 'interpolation', 'LINEAR' if 240 <= k.co.x < f0 + n else 'CONSTANT') for c in o.animation_data.action.fcurves for k in c.keyframe_points if c.data_path == 'rotation_euler']; bpy.context.view_layer.update(); print('GAY đi: tay lệch xa nhất (mm)', round(xa * 1000, 1), flush=True)
def tay_truc(N, sd):
    """Trục gập khuỷu quy về dáng gốc chữ A."""
    return Quaternion((0, 1, 0), R(-43 if sd == 'L' else 43)) @ Vector((1, 0, 0))
def ngon_truc(N, i, sd):
    """Trục gập ngón: vuông góc với ngón và pháp tuyến lòng bàn tay, dấu sao cho ngón cụp vào lòng."""
    B = N.rig.data.bones; d = (B[f'finger{i}-1.{sd}'].tail_local - B[f'finger{i}-1.{sd}'].head_local).normalized(); n = B[f'finger5-1.{sd}'].head_local - B[f'finger2-1.{sd}'].head_local; p = d.cross(n).normalized(); lo = B[f'finger1-3.{sd}'].tail_local - (B[f'finger2-1.{sd}'].head_local + B['wrist.' + sd].head_local) / 2; p = p if p.dot(lo) > 0 else -p; return d.cross(p).normalized()
def _vai_vao(N, sd, goc):
    """Cổ tay ở dáng gốc của bộ xương ứng với bộ góc (dạng, vai, khuỷu)."""
    c, a, b = goc; sg = 1 if sd == 'L' else -1; B = N.rig.data.bones; v0 = B['upperarm01.' + sd].head_local; u = B['lowerarm01.' + sd].head_local - v0; w = B['wrist.' + sd].head_local - B['lowerarm01.' + sd].head_local; Q = Quaternion((1, 0, 0), R(a)) @ Quaternion((0, 1, 0), R(sg * c)); return v0 + Q @ (u + Quaternion(tay_truc(N, sd), R(b)) @ w)
def goc_vat(N, sd):
    """Bốn góc và giữa các mép tờ giấy đang kẹp ở tay này (toạ độ thế giới)."""
    ra = []
    for o in N.rig.children_recursive:
        if o.get('cam_cung') and o.parent_bone.endswith('.' + sd): b = [Vector(c) for c in o.bound_box]; lo, hi = b[0], b[6]; ra += [o.matrix_world @ Vector((lo.x, y, z)) for y in (lo.y, (lo.y + hi.y) / 2, hi.y) for z in (lo.z, (lo.z + hi.z) / 2, hi.z)]
    return ra
def lun_tay(N, sd):
    """Độ lún lớn nhất (m) của các đốt ngón vào quần áo; âm = còn hở."""
    V_, F_ = _luoi_the_gioi(N, (N.body,), True); P = [N.diem(f'finger{i}-{j}.{sd}', t) for i in range(1, 6) for j in (1, 2, 3) for t in (False, True)] + goc_vat(N, sd); c = np.mean([tuple(p) for p in P], 0); g = np.linalg.norm(V_ - c, axis=1) < .24; bv = BVHTree.FromPolygons([tuple(v) for v in V_], [f for f in F_ if g[f[0]]]) if g.any() else None; tot = -1.
    for p in P if bv else []:
        q = bv.find_nearest(p, .09)
        if q[0]:
            d = (p - q[0]).dot(q[1])
            if d < 0 and bv.ray_cast(p, q[1], 1.5 * q[3] + .005)[0] is None: continue   # chỉ gần mép vạt áo, không có mặt vải phủ bên trên: không phải lún
            tot = max(tot, -d if abs(d) > .4 * q[3] else -q[3])
    return tot
def ngoi(N, ik, f0, n, cao=.45, lui=.36, den=.42, kieu=0):
    """Từ đứng xuống ghế cao `cao`: đưa mông ra sau, gập người lấy thăng bằng, hai tay lên mặt đùi rồi trượt theo đùi, dựng lưng."""
    den += (0, .05, -.03)[kieu % 3]; kL, kR = ((.74, .82), (.84, .70), (.70, .78))[kieu % 3]; tre = ((.00, .05), (.06, .01), (.02, .09))[kieu % 3]
    h = (N.rig.matrix_world @ N.rig.data.bones['upperleg01.L'].head_local).z; xuong = h - cao - .085; tay_nghi(N); N.ngoi0 = {}; PB = N.rig.pose.bones; B = N.rig.data.bones; ph = 1.9 * kieu
    mu_ = .3 if getattr(N, 'mu_kinh', False) else 1.   # đội mũ kín thì đầu ngửa ít để tóc không chạm vỏ mũ
    def than(f):
        F = f0 + f; t = f / n; g = math.sin(math.pi * min(1, t / (den * 1.45))) ** 1.3; sau = muot((t - den) / .3); x = .010 * nhieu_(t * 6, 1 + ph)
        hong(N, (x, lui * muot(t / den * 1.08), -xuong * muot((t - .05) / (den - .05)) - .008 * math.sin(math.pi * min(1, max(0, t - den) / .12))), F); N.xoay('root', (1, 0, 0), 9 * g - 6 * sau, F); N.xoay('spine04', (1, 0, 0), 17 * g + 7 * sau, F); N.xoay('spine02', (1, 0, 0), 14 * g + 5 * sau, F); N.xoay('spine01', (1, 0, 0), 7 * g + 2 * sau, F); N.xoay('neck02', (1, 0, 0), -10 * g * mu_, F); N.xoay('head', (1, 0, 0), -14 * g * mu_ + 3 * sau + 1.2 * nhieu_(t * 5, ph), F); N.xoay('neck03', (0, 0, 1), (10, -8, 5)[kieu % 3] * muot((t - .62) / .3), F)
        for sd, sg in (('L', 1), ('R', -1)): ik.dat(sd, (sg * .035, 0, 0), 0, F)
    N.co_xo = 1
    def tay(sd, goc, up, gap, F, xo=0.): c0, a0, b0 = tay_nghi(N)[sd]; c1, a1, b1 = goc; xoay_vai(N, sd, a1 - a0, F, c1 - c0, xo); N.xoay('lowerarm01.' + sd, tuple(tay_truc(N, sd)), b1, F); xoay_ban(N, sd, up, F, gap)
    def dung_(F): N.sc.frame_set(F); bpy.context.view_layer.update()
    TR = {}; rong = getattr(N, 'ao_rong', None); rong and rong(True); TA = than_ao(N)   # thân áo ở từng khung (bộ dày nhất) để khuỷu tay luôn nằm ngoài
    for f in range(n + 1): than(f); dung_(f0 + f); TR[f] = tranh_than(N, TA, getattr(N, 'tay_day', 0.))
    rong and rong(False); than(n); dung_(f0 + n)   # đo đùi ở dáng ngồi rồi mới đặt tay lên
    V_, F_ = _luoi_the_gioi(N, (N.body,), True); bv = BVHTree.FromPolygons([tuple(v) for v in V_], [f for f in F_ if V_[f[0]][2] < cao + .24]); KQ = {}; CU = {}
    for sd, sg in (('L', 1), ('R', -1)):
        m = PB['upperarm01.' + sd].parent; D = m.matrix @ m.bone.matrix_local.inverted(); h1 = PB['upperleg01.' + sd].head; g1 = PB['lowerleg01.' + sd].head; dich = h1.lerp(g1, kL if sd == 'L' else kR) + Vector((sg * .024, .015, .108)); vai = D @ B['upperarm01.' + sd].head_local; gap = -20
        kh_ = (vai + dich) / 2 + Vector((sg * .09, .08, -.05)); xo1 = min((voi(N, sd, D, dich, kh_, range(20, 64, 4), range(-60, 34, 6), range(-105, 34, 8), tranh=TR[n], xo=x_, diem=True)[0] + .0011 * x_, x_) for x_ in range(0, 61, 10))[1]; print('XOAY TRONG', sd, xo1, flush=True)
        cu_ = (0., 0.)
        for vong in range(7):   # nâng cổ tay và chỉnh độ gập tới khi ngón vừa chạm mặt đùi
            goc = voi(N, sd, D, dich, kh_, tranh=TR[n], xo=xo1); up = up_tay(N, sd, goc, (0, -.1, -1), D, xo1); thu = []
            for g_ in ([max(-42, min(28, gap + e)) for e in (-24, -12, 0, 12, 24)] if vong < 2 else [gap]):
                tay(sd, goc, up, g_, f0 + n, xo1); dung_(f0 + n); H_ = ho_tay(N, sd, bv) or [.25]; thu.append((np.mean([abs(h - np.median(H_)) for h in H_]) + .0004 * max(0, abs(g_ + 8) - 22), g_, min(H_)))
            _, gap, thap = min(thu); KQ[sd] = round(thap * 1000, 1)
            if os.environ.get('SOI'): co_ = D @ B['upperarm01.' + sd].head_local; print('SOI', sd, vong, 'góc', goc, 'khe', round(thap, 3), 'đích', [round(v, 3) for v in dich], 'vai', [round(v, 3) for v in vai], 'cổ tay', [round(v, 3) for v in PB['wrist.' + sd].head], 'chìm', TR[n](vai, PB['lowerarm01.' + sd].head, PB['wrist.' + sd].head), flush=True)
            doc_ = max(.8, min(3., (thap - cu_[1]) / (dich.z - cu_[0]))) if vong > 1 and abs(dich.z - cu_[0]) > 1e-4 else 1.9; cu_ = (dich.z, thap)   # nâng cổ tay 1 cm thì đầu ngón lên doc_ cm
            if vong < 6: dich = dich + Vector((0, 0, (.002 - thap) / doc_ / N.rig.scale.x))
        L_ = PB['upperleg01.' + sd].matrix.inverted(); CU[sd] = (goc, up, gap, L_ @ dich, L_.to_3x3() @ Vector((0, 0, 1)), (B['lowerleg01.' + sd].head_local - B['upperleg01.' + sd].head_local).length, xo1); N.ngoi0[sd] = (goc, up, gap)
    G_ = {sd: [] for sd in 'LR'}; S_ = {}; Q_ = {}
    for f in range(n + 1):   # đích của cổ tay: buông theo trọng lực -> mặt trước đùi -> trượt theo đùi xuống chỗ đặt cuối
        than(f); dung_(f0 + f); t = f / n
        for sd, sg, tr in (('L', 1, tre[0]), ('R', -1, tre[1])):
            goc1, up1, gap1, dl, nl, dai, xo1 = CU[sd]; s = muot((t - tr - .02) / (den * .74)); truot = muot((t - tr) / (den * 1.12)); m = PB['upperarm01.' + sd].parent; D = m.matrix @ m.bone.matrix_local.inverted(); M = PB['upperleg01.' + sd].matrix; vai = D @ B['upperarm01.' + sd].head_local; n_ = (M.to_3x3() @ nl).normalized()
            p0 = vai + (_vai_vao(N, sd, tay_nghi(N)[sd]) - B['upperarm01.' + sd].head_local); tr_ = (PB['lowerleg01.' + sd].head - PB['upperleg01.' + sd].head).normalized(); p1 = M @ dl - tr_ * dai * .30 * (1 - truot); vong_ = math.sin(math.pi * s); P = p0.lerp(p1, s) + n_ * (.050 * vong_ + .012 * (1 - truot)) + Vector((sg * .030 * vong_, 0, 0)); c, a, b = G_[sd][-1][:3] if f else tay_nghi(N)[sd]
            r = lambda x, k, d: [x + d * i for i in range(-k, k + 1)]
            goc = voi(N, sd, D, P, (vai + P) / 2 + Vector((sg * .09, .08, -.05)) * (.35 + .65 * s), r(c, 3, 3), r(a, 4, 3), r(b, 4, 4), tranh=TR[f], xo=xo1 * s) if 0 < s else tay_nghi(N)[sd]
            huong = Vector((-sg, .30, 0)).normalized().lerp(-n_ + Vector((0, -.1, 0)), s).normalized(); up = up_tay(N, sd, goc, huong, D, xo1 * s) if s > 0 else N.ban0[sd]; G_[sd].append([*goc, up, gap1 * s, xo1 * s])
    lam = lambda A, k=1.6: np.array([(lambda w: (w[:, None] * A).sum(0) / w.sum())(np.exp(-((np.arange(len(A)) - i) / k) ** 2 / 2)) for i in range(len(A))])
    for sd in 'LR': A = np.array(G_[sd]); c = np.array([*CU[sd][0], CU[sd][1], CU[sd][2], CU[sd][6]]); e = np.array([muot((f / n - den - .20) / .20) for f in range(n + 1)])[:, None]; A = A * (1 - e) + c * e; G_[sd] = np.concatenate([A[:1], lam(A)[1:-1], A[-1:]])
    for vong in range(3):   # còn lún vào quần thì nâng cẳng tay ở đúng khung đó, làm mượt lại
        x = 0.
        for f in range(n + 1): [tay(sd, G_[sd][f][:3], G_[sd][f][3], G_[sd][f][4], f0 + f, G_[sd][f][5]) for sd in 'LR']
        T_ = {sd: np.zeros(n + 1) for sd in 'LR'}
        for f in range(4, n - 6, 3):
            dung_(f0 + f)
            for sd in 'LR': d = lun_tay(N, sd) - .004; x = max(x, d); T_[sd][max(0, f - 1):f + 2] = max(0, d)
        print('LUN', vong, round(x * 1000, 1), {sd: [round(v * 1000) for v in T_[sd][4::6]] for sd in 'LR'}, flush=True)
        if x < .004 or vong == 2: break
        for sd in 'LR': w = lam(T_[sd][:, None], 2.2)[:, 0] * 1.5; G_[sd][:, 2] -= np.degrees(w / .30); G_[sd][:, 1] -= np.degrees(w / .55) * .5
    KH = {}
    for f in range(0, n + 1, 3):
        dung_(f0 + f)
        for sd in 'LR': KH[sd] = max(KH.get(sd, (0, 0)), (round(TR[f](PB['upperarm01.' + sd].head, PB['lowerarm01.' + sd].head, PB['wrist.' + sd].head)[1] * 1000), f))
    N.lun_khuyu = {k: v[0] for k, v in KH.items()}; print('KHUYU chìm vào thân áo (mm, khung)', KH, flush=True)
    print('NGOI', kieu, N.ngoi0, 'khe tay-đùi (mm)', KQ, 'lún lớn nhất (mm)', round(x * 1000, 1), flush=True); N.lun_ngoi = round(x * 1000, 1)
    for g in getattr(N, 'sau_ngoi', ()): g(f0, n, cao)   # áo choàng phủ lại theo dáng ngồi
def dang_dung(N, khung=None, lech=1.0):
    """Đứng nghỉ tự nhiên: dồn chân trái, vai hơi nghiêng, hai tay khác nhau."""
    for sd, sg in (('L', 1), ('R', -1)):
        T = tuple(tay_truc(N, sd)); xoay_vai(N, sd, -4 if sd == 'L' else 1, khung, -1.5 if sd == 'L' else 0); N.xoay('lowerarm01.' + sd, T, tay_nghi(N)[sd][2] - (9 if sd == 'L' else 2), khung); xoay_ban(N, sd, N.ban0[sd], khung)
        for i in range(2, 6): TT = tuple(ngon_truc(N, i, sd)); nm = getattr(N, 'nam', {}).get(sd, 0); N.xoay(f'finger{i}-1.{sd}', TT, 9 + 4.0 * i + 40 * nm, khung); N.xoay(f'finger{i}-2.{sd}', TT, 24 + 4 * i + 42 * nm, khung); N.xoay(f'finger{i}-3.{sd}', TT, 18 + 24 * nm, khung)
        N.xoay('finger1-2.' + sd, (0, 0, 1), sg * 8, khung)
        for ten, q in getattr(N, 'ngon_kep', {}).get(sd, {}).items():   # ngón cái đã giải để kẹp vật mỏng
            b = N.rig.pose.bones[ten]; b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = q; khung is not None and b.keyframe_insert('rotation_quaternion', frame=khung)
    [N.xoay(k, (1, 0, 0), 0, khung) for k in getattr(N, 'gu', {})]
    N.xoay('spine04', (0, 1, 0), 1.6 * lech, khung); N.xoay('spine01', (0, 1, 0), -2.2 * lech, khung); N.xoay('neck02', (0, 1, 0), 1.0 * lech, khung); N.xoay('head', (0, 0, 1), 5 * lech, khung)

def dien_mat(N, f0, giay, muc, thoai=(), fps=24, seed=1, chop=3.1, buoc=2):
    """muc: [(giây, tên biểu cảm, cường độ, giây chuyển)]. thoai: [(giây, câu)]. Mắt chớp lệch một khung, đầu và ánh nhìn trôi nhẹ."""
    G = random.Random(seed); n = int(giay * fps); chops = []; t = 1.1
    while t < giay - .3: chops.append(t); t += G.uniform(.6, 1.5) * chop
    kh = sorted(q for t0, c in thoai for q in doc(c, t0)); liec = [(0, 0, 0)]; t = .8
    while t < giay: liec.append((t, G.gauss(0, 3.2), G.gauss(0, 1.8))); t += G.uniform(.7, 2.1)
    for f in range(0, n + 1, buoc):
        F = f0 + f; t = f / fps; W = {}; bc0 = {}
        for i, (ti, ten, k, dl) in enumerate(muc):
            a = muot((t - ti) / dl)
            if a <= 0: break
            q = mo_rong(BIEU_CAM[ten]); bc0 = {u: bc0.get(u, 0) * (1 - a) + q.get(u, 0) * k * a for u in set(bc0) | set(q)}
        noi = any(t0 - .1 < t < doc(c, t0)[-1][0] for t0, c in thoai); W = {u: v * (.35 if noi and u.startswith('mouth') else 1) for u, v in bc0.items()}
        if noi:
            i = max([j for j, q in enumerate(kh) if q[0] <= t] or [0]); a = kh[i]; b = kh[min(i + 1, len(kh) - 1)]; u_ = muot((t - a[0]) / max(.04, b[0] - a[0]))
            for (nm, k) in ((a[1], 1 - u_), (b[1], u_)):
                for u, v in mo_rong(KHAU_HINH[nm]).items(): W[u] = W.get(u, 0) + v * k
        for c in chops:
            for u, tre in (('eye-left-closure', 0), ('eye-right-closure', 0)):
                d = t - c - tre; k = muot(d / .07 + 1) if d < 0 else 1 - muot(d / .14)
                if abs(d) < .15: W[u] = max(W.get(u, 0), k * 1.0)
        for i, u in enumerate(DON_VI):
            v = W.get(u, 0) + (.022 * nhieu_(t * 2.2, i) if 'eyebrows' in u or u == 'mouth-corner-puller' else 0); q = N.K[u]; q.value = max(0, min(1.4, v)); q.keyframe_insert('value', frame=F)
        l = [q for q in liec if q[0] <= t][-1]
        for sd in 'LR': N.xoay('eye.' + sd, (0, 0, 1), l[1], F); N.xoay('eye.' + sd, (1, 0, 0), l[2], F, True)
        dm = sum(abs(W.get(u, 0)) for u in ('eyebrows-left-up', 'eye-left-opened-up')) * 2.5; N.xoay('head', (0, 0, 1), 5 + 3.2 * nhieu_(t * .8, 2) + l[1] * .5, F); N.xoay('head', (1, 0, 0), 1.6 * nhieu_(t * 1.1, 5) - dm + (2.2 * math.sin(t * 9) if noi else 0) * .5, F, True); N.xoay('neck02', (0, 1, 0), 2.0 * nhieu_(t * .6, 3), F); N.xoay('spine02', (1, 0, 0), .9 * math.sin(t * 1.9), F)
