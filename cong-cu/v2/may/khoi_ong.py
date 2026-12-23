"""Khối thân tròn và chi ống cho robot, drone: mặt cắt siêu elip nội suy mượt, có tấm ốp vát mép, dải sáng, khe ghép, bàn tay, xương."""
from vo_trang import *

def lap(P, t):
    """Nội suy Catmull–Rom qua các hàng số."""
    n = len(P) - 1; x = max(0., min(1., t)) * n; i = min(int(x), n - 1); k = x - i; a, b, c, d = (P[max(0, min(n, i + j))] for j in (-1, 0, 1, 2)); return [.5 * (2 * q + (r - p) * k + (2 * p - 5 * q + 4 * r - s_) * k * k + (3 * q - p - 3 * r + s_) * k ** 3) for p, q, r, s_ in zip(a, b, c, d)]
def truc(A, B):
    """Hệ trục cho một chi đi từ A tới B: cột z dọc chi, cột y giữ gần trục Y thế giới (mặt trước là -Y)."""
    z = (Vector(B) - Vector(A)).normalized(); x = Vector((1, 0, 0)); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); y = -y if y.y < 0 else y; return Matrix((x, y, z)).transposed()
class Ong:
    """S: hàng (z, rx, ry[, cx, cy]). a là góc (độ): 0 = trước (-Y), 90 = +X. mu: độ vuông của mặt cắt."""
    def __init__(s, S, M=None, loc=(0, 0, 0), mu=2.3): s.S = [tuple(r) + (0,) * (5 - len(r)) for r in S]; s.M = M or Matrix.Identity(3); s.loc = Vector(loc); s.mu = mu
    def p0(s, t, a):
        z, rx, ry, cx, cy = lap(s.S, t); a = R(a); f = lambda c: math.copysign(abs(c) ** (2 / s.mu), c); return s.loc + s.M @ Vector((cx + max(0, rx) * f(math.sin(a)), cy - max(0, ry) * f(math.cos(a)), z))
    def phap(s, t, a):
        e = 1e-3; t = max(.004, min(.996, t)); u, v = s.p0(t + e, a) - s.p0(t - e, a), s.p0(t, a + .4) - s.p0(t, a - .4); n = u.cross(v); n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1)); z, _, _, cx, cy = lap(s.S, t); g = s.p0(t, a) - (s.loc + s.M @ Vector((cx, cy, z))); return n if n.dot(g) >= 0 else -n
    def p(s, t, a, o=0.): q = s.p0(t, a); return q + s.phap(t, a) * o if o else q
    def t_z(s, z): return min((abs(lap(s.S, i / 400)[0] - z), i / 400) for i in range(401))[1]
    def luoi(s, L, nt=24, na=36, k=0, t0=0., t1=1., o=0., kin=(True, True)):
        b = len(L.v); V = [s.p(t0 + (t1 - t0) * j / nt, 360 * i / na, o) for j in range(nt + 1) for i in range(na)]; F = [(j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i) for j in range(nt) for i in range(na)]
        if kin[0]: F.append(tuple(range(na)))
        if kin[1]: F.append(tuple(nt * na + i for i in range(na)))
        L.raw(V, F, k); return L
    def manh(s, L, t0, t1, a0, a1, o=.004, k=0, nt=8, na=10, day=.010, b=.004, bo=.10, k_v=None, thu=None):
        """Tấm ốp ôm mặt, bốn góc bo, mép vát; thu(u) kéo hai cạnh góc lại theo chiều cao (0..1)."""
        W = (s.p0((t0 + t1) / 2, a1) - s.p0((t0 + t1) / 2, a0)).length + 1e-6; H = (s.p0(t1, (a0 + a1) / 2) - s.p0(t0, (a0 + a1) / 2)).length + 1e-6
        def q(u, v, e, h):
            x, y = 2 * u - 1, 2 * v - 1; f = 1 - bo * (x * x * y * y) ** 3; x, y = x * f * (1 - 2 * e / W), y * f * (1 - 2 * e / H); vv = (y + 1) / 2; am, ah = (a0 + a1) / 2, (a1 - a0) / 2 * (thu(vv) if thu else 1); return s.p(t0 + (t1 - t0) * vv, am + ah * x, h)
        vong = [(i / na, 0) for i in range(na)] + [(1, j / nt) for j in range(nt)] + [(1 - i / na, 1) for i in range(na)] + [(0, 1 - j / nt) for j in range(nt)]; n = len(vong); V = [q(u, v, 0, -day) for u, v in vong] + [q(u, v, 0, o - b) for u, v in vong] + [q(u, v, b, o) for u, v in vong]
        L.raw(V, [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(2) for i in range(n)], k if k_v is None else k_v); L.raw([q(i / na, j / nt, b, o) for j in range(nt + 1) for i in range(na + 1)], [(j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i) for j in range(nt) for i in range(na)], k); return L
    def dai(s, L, P, h, o=.003, k=0, n=24, day=.006):
        """Dải dẹt bề rộng h chạy theo các mốc (t, a)."""
        Q = [lap(P, i / n) if len(P) > 2 else [P[0][j] + (P[1][j] - P[0][j]) * i / n for j in (0, 1)] for i in range(n + 1)]; X = [s.p(t, a) for t, a in Q]; N = [s.phap(t, a) for t, a in Q]; V = []
        for i in range(n + 1): d = (X[min(n, i + 1)] - X[max(0, i - 1)]).normalized(); c = d.cross(N[i]).normalized() * h / 2; V += [X[i] - c - N[i] * day, X[i] - c * .82 + N[i] * o, X[i] + c * .82 + N[i] * o, X[i] + c - N[i] * day]
        L.raw(V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(n) for j in range(3)] + [(0, 1, 2, 3), tuple(4 * n + j for j in range(4))], k); return L
    def khe(s, L, P, r=.0025, k=1, n=20, kin=False):
        """Khe ghép: sợi tối chìm một nửa trong mặt."""
        Q = [lap(P, i / n) if len(P) > 2 else [P[0][j] + (P[1][j] - P[0][j]) * i / n for j in (0, 1)] for i in range(n + (0 if kin else 1))]; L.tube([s.p(t, a) for t, a in Q], r, 5, k, closed=kin); return L
def khop_cau(L, c, r, k=1, k2=2, ax=(1, 0, 0), rong=1.0):
    """Khớp bi có hai vành và nắp trục."""
    c = Vector(c); M = Vector(ax).to_track_quat('Z', 'Y').to_matrix(); L.ell(c, (r * 2, r * 2, r * 2), None, k, 24, 14)
    for e in (-1, 1): q = Luoi(); q.lathe([(0, 0), (r * .58, 0), (r * .62, -r * .05), (r * .62, -r * .20), (r * .70, -r * .24), (r * .70, -r * .36)], (0, 0, r * .98 * rong), 'Z', 24, 0); L.nhap(q, k2, M=M @ Matrix.Diagonal((1, 1, e)), loc=c)
    return L
def ban_tay(L, g, M, d=1.0, k_vo=0, k_khop=1, ben=1, nam=18, ngon=4, k_mong=None):
    """Bàn tay máy: g cổ tay, M cột z chỉ theo ngón, y âm là mu trước; d cỡ (1 = tay dài 19 cm)."""
    T = lambda x, y, z: Vector(g) + M @ (Vector((x * ben, y, z)) * d); o = Ong([(0, .020, .017), (.012, .030, .019), (.045, .040, .020), (.078, .041, .018), (.092, .036, .014)], M @ Matrix.Diagonal((ben * d, d, d)), g, 3.2); o.luoi(L, 10, 22, k_khop); o.manh(L, .22, .92, -62, 62, .004 * d, k_vo, 6, 8, .004 * d, .002 * d)
    def dot(P, r):
        for (a, b), q in zip(zip(P, P[1:]), r): L.cap_(a, b, q, q * .90, k_khop, 10); m = (a + b) / 2; v = (b - a); X = truc(a, b); Ong([(-v.length * .34, q * 1.08, q * 1.10), (0, q * 1.18, q * 1.2), (v.length * .34, q * 1.05, q * 1.08)], X, m, 2.6).luoi(L, 5, 12, k_vo)
    for i in range(ngon):
        x = -.030 + .060 * i / (ngon - 1); a0 = R(nam * (.75 + .16 * i)); P = [T(x, 0, .088)]; a = R(6)
        for l in (.036, .027, .021): P.append(P[-1] + M @ (Vector((x * .10 * ben, math.sin(a) * l * 1.0, math.cos(a) * l)) * d)); a += a0
        dot(P, [.0088 * d, .0080 * d, .0070 * d])
    P = [T(.034, .004, .026), T(.054, .014, .050), T(.056, .026, .076), T(.050, .034, .096)]; dot(P, [.0105 * d, .0092 * d, .0078 * d]); return L
def xuong(D, rig, ten, fn, truc_=(1, 0, 0), tt=False):
    """Đăng ký một xương vào danh sách khớp của máy: quay quanh trục thế giới gần nhất với trục riêng của xương."""
    b = rig.pose.bones[ten]; b.rotation_mode = 'XYZ'; b['goc_khop'] = (0., 0., 0.); q = b.bone.matrix_local.to_3x3().inverted() @ Vector(truc_); i = max(range(3), key=lambda j: abs(q[j])); g = 1 if q[i] > 0 else -1; k = 'XYZ'[i]; D.khop.append((b, (k, 'T') if tt else k, lambda t: g * fn(t))); return b
def ve_goc(D):
    """Đưa bộ xương V1 về dáng gốc, giữ hành động V1 trong file (không gán)."""
    rig = next(o for o in D.sc.objects if o.type == 'ARMATURE'); a = rig.animation_data and rig.animation_data.action
    if a: a.name = D.ma + '_dien_V1'; a.use_fake_user = True; rig.animation_data.action = None
    for b in rig.pose.bones: b.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update(); return rig
def buoc_di(D, rig, A=26, goi=48, tay=20, nhun=.022, dau=0, gio=None):
    """Chu kỳ bước tại chỗ trong một vòng khung; khung 1 đúng dáng gốc. gio(t): góc giơ tay phải thêm vào."""
    s = lambda t, p=0.: math.sin(math.tau * t + p); e = lambda t: min(1, t * 9) * min(1, (1 - t) * 9)
    for sd, p in (('L', 0.), ('R', math.pi)):
        f = lambda t, p=p: s(t, p); nh = lambda t, p=p: max(0, math.cos(math.tau * t + p)) ** 1.4
        xuong(D, rig, 'thigh.' + sd, lambda t, f=f, nh=nh: -(A * f(t) + 8 * nh(t)) * e(t)); xuong(D, rig, 'shin.' + sd, lambda t, f=f, nh=nh: (goi * nh(t) + 6 * abs(f(t))) * e(t)); xuong(D, rig, 'foot.' + sd, lambda t, f=f, nh=nh: (A * .55 * f(t) - 12 * nh(t)) * e(t))
        xuong(D, rig, 'upper_arm.' + sd, lambda t, f=f, sd=sd: tay * f(t) * e(t) - (gio(t) if gio and sd == 'R' else 0)); xuong(D, rig, 'forearm.' + sd, lambda t, f=f, sd=sd: -(10 + 9 * max(0, -f(t))) * e(t) - (gio(t) * .35 if gio and sd == 'R' else 0))
    xuong(D, rig, 'hips', lambda t: (nhun * math.cos(math.tau * 2 * t) - nhun) * e(t), (0, 0, 1), True); xuong(D, rig, 'spine', lambda t: 5 * s(t) * e(t), (0, 0, 1))
    if dau: xuong(D, rig, 'head', lambda t: dau * math.sin(math.tau * t) * e(t), (0, 0, 1))
def ban_nhe(D, rig, dich=4000, ten='ban_nhe_nhan_ban', bo=('khop',)):
    """Gộp cả thân thành một lưới nhẹ có trọng số xương để nhân bản hàng trăm con; mặc định ẩn."""
    ob = [o for o in D.v1 + D.new if o.type == 'MESH' and o.parent is rig and not o.hide_render]; tong = sum(len(p.vertices) - 2 for o in ob for p in o.data.polygons); ti = dich / tong; V, F, K, W, mt = [], [], [], [], []
    for o in ob:
        q = o.copy(); q.data = o.data.copy(); D.sc.collection.objects.link(q); m = q.modifiers.new('giam', 'DECIMATE'); m.ratio = max(.02, ti); bpy.context.view_layer.update(); me = q.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); b = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; W += [o.parent_bone] * len(me.vertices)
        for p in me.polygons: F.append(tuple(b + i for i in p.vertices)); x = o.data.materials[p.material_index]; K.append(mt.index(x) if x in mt else (mt.append(x), len(mt) - 1)[1])
        q.to_mesh_clear(); bpy.data.meshes.remove(q.data)
    me = bpy.data.meshes.new(f'{D.ma}_{ten}'); me.from_pydata(V, [], F); [me.materials.append(x) for x in mt]; me.polygons.foreach_set('material_index', K); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.set_sharp_from_angle(angle=R(40)); o = bpy.data.objects.new(me.name, me); D.col.objects.link(o)
    for t in set(W): g = o.vertex_groups.new(name=t); g.add([i for i, w in enumerate(W) if w == t], 1.0, 'REPLACE')
    o.parent = rig; a = o.modifiers.new('xuong', 'ARMATURE'); a.object = rig; o.hide_render = o.hide_viewport = True; o['tam_giac'] = sum(len(f) - 2 for f in F); print('BAN_NHE', D.ma, o['tam_giac'], flush=True); return o
