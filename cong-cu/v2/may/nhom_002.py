"""MAY-002 và các dạng Trâu Sắt dựng trên thân gốc đã duyệt: chép nguyên lưới, vật liệu V2 của MAY-001 sang đúng object cùng tên."""
import math, random, bpy, van_bam
from pathlib import Path
from mathutils.bvhtree import BVHTree
from nen import Luoi, R, Vector, Matrix, ROOT
from lo_001 import arc, smooth
from lo_081 import X90
from nen_may import MX
from bo_phan import *

def goc_trau_sat(D, bo_qua=(), khop=True, dz=0.0, dat=None, moi=None):
    """Chép thân gốc MAY-001 V2. Object V1 của D trùng tên và trùng vị trí nhận lưới V2; chi tiết V2 thêm được chép kèm. Trả về danh sách object chưa có lưới mới.
    dat(object V1) → ma trận từ chỗ của nó trên xe tới chỗ hiện tại (robot); moi(chi tiết V2, là bánh nào) → ma trận tương ứng."""
    f = next((ROOT / 'tai-san/MAY').glob('MAY-001-*')) / 'v2/MAY-001.blend'; cu = set(bpy.data.objects)
    with bpy.data.libraries.load(str(f)) as (a, b): b.objects = [n for n in a.objects if n.startswith('MAY-001_')]
    N = [o for o in b.objects if o]; tam = bpy.data.collections.new('tam_goc'); D.sc.collection.children.link(tam); [tam.objects.link(o) for o in N]; D.sc.frame_set(1); bpy.context.view_layer.update(); T = {o.name[8:]: o for o in N}; dai = lambda o: [o.matrix_world @ v.co for v in o.data.vertices] if o.type == 'MESH' and o.data.vertices else [o.matrix_world @ Vector(c) for c in o.bound_box]; con = []; dg_g = bpy.context.evaluated_depsgraph_get(); TD = (lambda o: dat(o)) if dat else (lambda o: Matrix())
    def khac(o, q): I_ = TD(o).inverted(); A, B = [I_ @ p for p in dai(o)], [p + Vector((0, 0, dz if dat else 0)) for p in dai(q)]; return max((min(p[i] for p in A) - min(p[i] for p in B)).__abs__() + (max(p[i] for p in A) - max(p[i] for p in B)).__abs__() for i in range(3))
    for o in D.v1:
        if o.type == 'EMPTY': continue
        q = T.get(o.name[8:]); v = q is not None and q.type == o.type and khac(o, q) < .12 and o.name[8:] not in bo_qua
        if not v: con.append(o.name[8:]); continue
        nuong = q.type == 'MESH' and len(q.modifiers) > 0   # lấy hình đã tính xong của MAY-001: giảm lưới chạy lại trên xe khác sẽ méo mâm, chóa đèn
        d = bpy.data.meshes.new_from_object(q.evaluated_get(dg_g), depsgraph=dg_g) if nuong else q.data; M = o.matrix_world.inverted() @ TD(o) @ Matrix.Translation((0, 0, dz)) @ q.matrix_world
        if q.type == 'MESH': [d.materials.__setitem__(i, van_bam.tra_ve(x)) for i, x in enumerate(d.materials)]; van_bam.ghi(d, q.matrix_world)   # vân gỉ theo chỗ của mảnh trên xe gốc, mọi dạng Trâu Sắt giống nhau
        if any(abs(M[i][j] - (i == j)) > 1e-5 for i in range(4) for j in range(4)): d = d.copy(); d.transform(M)
        o.data = d; d.name = o.name; [o.modifiers.remove(m) for m in list(o.modifiers)]; o.hide_render = q.hide_render
        for m in (() if nuong else q.modifiers):
            m2 = o.modifiers.new(m.name, m.type)
            for p in m.bl_rna.properties:
                if not p.is_readonly and p.identifier not in ('name', 'type'):
                    g_ = getattr(m, p.identifier); g_ = bpy.data.objects.get(D.ma + g_.name[7:]) if isinstance(g_, bpy.types.Object) else g_  # khối cắt cửa kính trỏ về object cùng tên của món này
                    try: setattr(m2, p.identifier, g_)
                    except Exception: pass
        D.done.add(o.name)
    B4 = {}
    for n, q in T.items():
        if n.startswith('v2_quay_banh'): B4[n] = (q.matrix_world.translation + Vector((0, 0, dz)), [c.name[8:] for c in q.children_recursive])
    for n, q in T.items():
        if n.startswith('v2_') and q.type not in ('EMPTY', 'CAMERA', 'LIGHT') and not q.hide_render:
            W = Matrix.Translation((0, 0, dz)) @ q.matrix_world; W = moi(q, W, next((k for k, (_, c_) in B4.items() if n in c_), None)) @ W if moi else W; q.parent = None; q.animation_data_clear(); q.matrix_world = W; q.name = f'{D.ma}_{n}'; tam.objects.unlink(q); D.col.objects.link(q); D.new.append(q); T[n] = None
    [bpy.data.objects.remove(q) for q in list(tam.objects)]; bpy.data.collections.remove(tam)
    for m in bpy.data.materials:
        if m.name.startswith('MAY-001_'): m.name = D.ma + m.name[7:]
    if khop:
        for i, (n, (p, L)) in enumerate(sorted(B4.items())): obs = [q for q in (bpy.data.objects.get(f'{D.ma}_{x}') for x in L) if q]; obs and D.xoay(f'banh_{n[13:]}', p, 'X', [o for o in obs if o.type != 'EMPTY'], lambda t: 1080 * t)
    bpy.context.view_layer.update(); return con
def mat_xe(D, ten='cabin'):
    """Tia dò bề mặt cabin: ap(gốc, hướng) → điểm, pháp tuyến hướng ra ngoài."""
    o = D.o(ten); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); W = o.matrix_world; t = BVHTree.FromPolygons([W @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    def ap(g, h):
        p, n, _, _ = t.ray_cast(Vector(g), Vector(h).normalized())
        if p is None: return None, None
        return p, (n if n.dot(Vector(h)) < 0 else -n)
    return ap
def tam_on(L, f, nx=6, ny=6, day=.007, k=0, ho=.004):
    """Tấm thép ôm bề mặt: f(u, v) → (điểm, pháp tuyến)."""
    G = [[f(i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]; V = [p + n * ho for r in G for p, n in r] + [p + n * (ho + day) for r in G for p, n in r]; m = (nx + 1) * (ny + 1); I = lambda i, j: j * (nx + 1) + i; F = []
    for j in range(ny):
        for i in range(nx): q = (I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)); F += [tuple(m + x for x in q), q[::-1]]
    b = [I(i, 0) for i in range(nx)] + [I(nx, j) for j in range(ny)] + [I(i, ny) for i in range(nx, 0, -1)] + [I(0, j) for j in range(ny, 0, -1)]; F += [(b[i], b[(i + 1) % len(b)], m + b[(i + 1) % len(b)], m + b[i]) for i in range(len(b))]; L.raw(V, F, k); return [V[m + x] for x in b], [V[x] for x in b]
def moi_han(L, P, r=.0075, k=0, kin=True, buoc=.011, rnd=random):
    """Đường hàn tay: gợn vảy cá, chỗ dày chỗ mỏng."""
    from lo_101 import deu
    P = [Vector(p) for p in P]; Q = deu(P + ([P[0]] if kin else []), buoc); n = len(Q); a = [rnd.uniform(.75, 1.25) for _ in range(n + 1)]; return L.tube(Q, r, 6, k, closed=False, rf=lambda t: a[int(t * (n - 1))] * (.86 + .22 * math.sin(t * n * 2.1)))

def m002(D):  # Trâu Sắt giáp đợt 1: tám tấm giáp hông nhặt nhạnh hàn tay, lưới thép cửa kính, cản cày chữ V, vẫn rõ cabin gốc
    con = goc_trau_sat(D, bo_qua=[f'box.{i}' for i in range(228, 248)]); ap = mat_xe(D); rnd = random.Random(2); thep = D.vl('001', .5, .6, .35, .8, 2); va = D.vl('002', .5, .55, .45, .8, 3); han = D.vl('013', .45, .5, .2, 1.0, 4); den = D.paint((.022, .023, .025), (.055, .054, .052), ban=.6, xuoc=.55, gi=.35, rough=.6, tl=.6, ten='gam_den'); MAU = [va, D.paint((.045, .13, .14), (.12, .22, .21), ban=.6, xuoc=.75, gi=.42, tl=.5, seed=5, ten='tam_xanh'), D.paint((.42, .25, .03), (.52, .37, .13), ban=.6, xuoc=.75, gi=.40, tl=.5, seed=6, ten='tam_vang'), D.paint((.40, .37, .30), (.52, .49, .41), ban=.65, xuoc=.7, gi=.40, tl=.5, seed=7, ten='tam_kem'), D.paint((.22, .035, .022), (.32, .10, .07), ban=.6, xuoc=.75, gi=.45, tl=.5, seed=8, ten='tam_do')]; toi = D.tron('khe_toi', (.006, .006, .007), .95)
    HINH = [[(-.5, -.5), (.38, -.5), (.5, -.30), (.5, .5), (-.36, .5), (-.5, .34)], [(-.5, -.42), (.5, -.5), (.5, .42), (.30, .5), (-.5, .5)], [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)], [(-.40, -.5), (.5, -.5), (.5, .28), (.34, .5), (-.5, .46), (-.5, -.30)]]; thu_tu = [(0, 1), (2, 0), (3, 3), (1, 2)], [(3, 0), (1, 4), (2, 0), (0, 3)]
    for ib, b0 in enumerate((228, 237)):
        for j in range(4):
            o = D.o(f'box.{b0 + j}'); c, lo, hi = D.bb(o); s = 1 if c.x > 0 else -1; h_, m_ = thu_tu[ib][j]; w, h = (hi.y - lo.y) * 1.03, (hi.z - lo.z) * 1.08; g = R(rnd.uniform(-3.5, 3.5)); xf = s * 1.2145; L = Luoi(); q = lambda a, b, of=0: Vector((xf + s * of, c.y + s * (a * math.cos(g) - b * math.sin(g)), c.z + a * math.sin(g) + b * math.cos(g)))
            if h_ == 2:  # tôn sóng
                nx = 44; hs = lambda u: .016 * math.sin(u * math.tau * 7); [L.grid(nx, 6, lambda u, v, of=of: q((u - .5) * w, (v - .5) * h, .010 + of + hs(u) + .012 * math.exp(-((u - .3) / .1) ** 2 - ((v - .4) / .2) ** 2)), 0) for of in (0, .003)]; E = [q((u - .5) * w, -h / 2, .012 + hs(u)) for u in [i / 60 for i in range(61)]]
                for e in (-1, 1): L.box(q(0, e * h * .36, .032), (.007, w * .98, .055), .002, 1, (math.degrees(g) * s, 0, 0), 1)
                for e in (-1, 1): [L.hexb(q((u - .5) * w * .92, e * h * .36, .036), .010, .008, (s, 0, 0), 1) for u in (0, .33, .67, 1)]; [moi_han(L, [q(-.12 + x * w, e * h * .5, .010), q(.02 + x * w, e * h * .5, .010)], .009, 2, False, rnd=rnd) for x in (-.3, .05, .35)]
            else:
                P = [(a * w, b * h) for a, b in HINH[h_]]; P = P if s > 0 else P; V0 = [q(a, b, .006) for a, b in P]; V1_ = [q(a, b, .015) for a, b in P]; n = len(P); L.raw(V0 + V1_, [tuple(range(n, 2 * n)), tuple(range(n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 0)
                for i in range(n):  # hàn từng đoạn quanh mép
                    a, b_ = V1_[i], V1_[(i + 1) % n]; l = (b_ - a).length; m = max(1, int(l / .17))
                    for t in range(m):
                        if rnd.random() < .82: moi_han(L, [a.lerp(b_, (t + .08) / m), a.lerp(b_, (t + .86) / m)], .0085, 2, False, rnd=rnd)
                [L.lathe([(0, .008), (.010, .006), (.014, 0)], q(a * w * .80, b * h * .74, .015), (s, 0, 0), 10, 1) for a in (-.5, 0, .5) for b in (-.5, .5)]
                if m_ == 2: [L.raw([q(-w * .30 + .17 * i + a, b, .0156) for a, b in ((-.02, -h * .30), (.06, -h * .30), (.16, h * .30), (.08, h * .30))], [(0, 1, 2, 3)], 3) for i in range(4)]
                if m_ == 1: L.box(q(w * .18, .02, .020), (.012, .16, .03), .004, 1, None, 1); L.vanh(q(-w * .22, .03, .017), lambda a: .055, lambda a: .070, .004, .001, 26, 'X', 1)
            [L.box(q(e * w * .30, -h * .1, -.004), (.026, .05, h * .7), .004, 1, None, 1) for e in (-1, 1)]; D.thay(o.name, L, MAU[m_], thep, han, toi, goc=30)
    KH, TH = Luoi(), Luoi()
    for b0, s in ((232, -1), (241, 1)):
        P = {}
        def mat(y, z, of=.040): p, n = ap((s * 3, y, z), (-s, 0, 0)); p = p or Vector((s * 1.05, y, z)); n = n or Vector((s, 0, 0)); return Vector((max(abs(p.x), 1.02) * s + s * of, y, z))
        zt, zd = 2.40, 1.755; ys = []
        for j in range(5): o = D.o(f'box.{b0 + j}'); c, lo, hi = D.bb(o); ys.append(c.y); a, b = mat(c.y, zd), mat(c.y, zt); L = Luoi().tube([a.lerp(b, t / 26) for t in range(27)], .0095, 8, 0, rf=lambda t: 1 + .16 * math.sin(t * 150)); [moi_han(L, [p + Vector((s * .004, -.018, 0)), p + Vector((s * .010, 0, 0)), p + Vector((s * .004, .018, 0))], .008, 1, False, rnd=rnd) for p in (a, b)]; D.thay(o.name, L, thep, han)
        y0, y1 = min(ys) - .10, max(ys) + .12; E = [mat(y0, zd, .030), mat(y1, zd, .030), mat(y1, zt, .030), mat(y0, zt, .030)]
        for i in range(4): a, b = E[i], E[(i + 1) % 4]; dan(KH, a, b, .040, .010, 0, .05, .001)
        [KH.tube([mat(y0 + (y1 - y0) * t / 10, z, .052) for t in range(11)], .0075, 7, 0) for z in (1.885, 2.015, 2.145, 2.275)]; [KH.box(p + Vector((s * -.004, 0, 0)), (.05, .05, .03), .005, 1, None, 1) for p in E]; [moi_han(KH, [mat(y, z, .058) + Vector((0, -.008, 0)), mat(y, z, .060) + Vector((0, .008, 0))], .006, 2, False, rnd=rnd) for y in ys for z in (1.885, 2.015, 2.145, 2.275)]
    D.them('luoi_cua_hong', KH, thep, den, han); yk = lambda z: -2.843 + (z - 1.706) * .288 / .708 - .075; G = Luoi()
    for s in (-1, 1):  # lưới kính trước mở lên được, ô lớn để vẫn thấy kính
        x0, x1, z0, z1 = .035, .90, 1.70, 2.43; K = lambda x, z, of=0: Vector((s * x * (1 - .06 * (z - z0) / (z1 - z0)), yk(z) + of, z)); E = [K(x0, z0), K(x1, z0), K(x1, z1), K(x0, z1)]; [dan(G, E[i], E[(i + 1) % 4], .034, .012, 0, .05, .001) for i in range(4)]; w, h = x1 - x0, z1 - z0; bs = .118
        for sg in (-1, 1):
            for i in range(-8, 16):
                a = i * bs; T = [t / 40 for t in range(41)]; Q = [(a + sg * (t * h) * .8 + (0 if sg > 0 else h * .8), t * h) for t in T]; Q = [q for q in Q if 0 <= q[0] <= w]
                if len(Q) > 2: G.tube([K(x0 + q[0], z0 + q[1], .004 * sg) for q in (Q[0], Q[len(Q) // 2], Q[-1])], .0048, 5, 0)
        [G.cyl(K(x, z1 + .018), .013, .10, 'X', 12, .002, 1) for x in (.20, .72)]; [G.box(K(x, z1 + .035, .035), (.09, .07, .012), .003, 1, (22, 0, 0), 1) for x in (.20, .72)]; [G.box(K(x, z0 - .012, .03), (.05, .07, .02), .004, 1, None, 1) for x in (.12, .80)]
    D.them('luoi_kinh_truoc', G, thep, den); L2 = Luoi()
    for i, b in enumerate((246, 247)):  # cản cày: lưỡi cong hai nửa ghép sống giữa
        s = -1 if i == 0 else 1; A, C_ = Vector((0, -3.54, 0)), Vector((s * 1.20, -3.24, 0)); d = (C_ - A).normalized(); nf = Vector((d.y * s, -d.x * s, 0)); nf = nf if nf.y < 0 else -nf; z0, z1 = .20, .80; f = lambda u, v, of=0: A.lerp(C_, u) + nf * (.105 * (2 * v - .90) ** 2 - .035 + of) + Vector((0, 0, z0 + (z1 - z0 - .10 * u) * v)); L = Luoi(); nx, ny = 24, 14
        for of, k0 in ((0, 0), (-.014, 1)):
            V = [f(min(1, max(0, x / nx)), y / ny, of) for y in range(ny + 1) for x in range(nx + 1)]; F = [(y * (nx + 1) + x, y * (nx + 1) + x + 1, (y + 1) * (nx + 1) + x + 1, (y + 1) * (nx + 1) + x) for y in range(ny) for x in range(nx)]; F = F if (s > 0) == (of == 0) else [q[::-1] for q in F]; L.raw(V, F, k0)
        [L.raw([f(min(1, max(0, .06 + .155 * n + a + .05 * v)), .46 + .40 * v, .0016) for v in (0, .25, .5, .75, 1) for a in (0, .07)], [((2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2) if s > 0 else (2 * q + 2, 2 * q + 3, 2 * q + 1, 2 * q)) for q in range(4)], 3) for n in range(6)]; L.tube([f(u / 14, 1, -.007) for u in range(15)], .021, 9, 1); L.tube([f(1, v / 10, -.007) for v in range(11)], .014, 8, 1); [L.box(f(u, .10, .004) , (.17, .016, .135), .004, 1, (0, 0, math.degrees(math.atan2(d.y, d.x))), 2) for u in (.09, .245, .40, .555, .71, .865)]; [L.hexb(f(u + e, .12, .013), .013, .010, tuple(nf), 2) for u in (.09, .245, .40, .555, .71, .865) for e in (-.04, .04)]
        for u in (.18, .45, .72, .95): P = [f(u, v / 8, -.016) for v in range(9)]; Qb = [p - nf * (.085 * math.sin(math.pi * (j / 8) ** .8) + .03) for j, p in enumerate(P)]; L.raw([p + d * e for e in (-.006, .006) for p in P + Qb[::-1]], [tuple(range(18)), tuple(range(18, 36))[::-1]] + [(j, 18 + j, 18 + (j + 1) % 18, (j + 1) % 18) for j in range(18)], 1)
        moi_han(L, [f(0, v / 12, .006) for v in range(13)], .011, 4, False, rnd=rnd); D.thay(f'box.{b}', L, D.paint((.19, .10, .055), (.30, .18, .11), ban=.55, xuoc=.75, gi=.55, rough=.62, tl=.5, seed=9, ten='luoi_cay'), den, thep, MAU[2], han, goc=40); L2.tube([(s * .62, -3.34, .38), (s * .62, -2.95, .40), (s * .60, -2.35, .50)], .038, 12, 0); L2.tube([(s * .62, -3.33, .64), (s * .62, -3.2, .64), (s * .62, -3.05, .64)], .030, 10, 0); L2.box((s * .62, -3.075, .64), (.16, .02, .14), .004, 1, None, 0); L2.box((s * .60, -2.34, .57), (.14, .06, .20), .012, 1, None, 0); [L2.hexb((s * .60 + a, -2.372, .57 + b), .014, .011, '-Y', 1) for a in (-.045, .045) for b in (-.065, .065)]; L2.ring((s * .86, -3.10, .52), .045, .012, 'X', 18, 8, 1)
    D.them('tay_day_cay', L2, den, thep); DR = Luoi()
    for s in (-1, 1):  # tấm giáp cửa ôm theo vỏ
        for y0, y1, z0, z1, k in ((-2.27, -1.80, 1.16, 1.56, 0), (-1.74, -1.42, 1.23, 1.66, 1)):
            f = lambda u, v: (lambda r: (r[0] or Vector((s * 1.1, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v)), r[1] or Vector((s, 0, 0))))(ap((s * 3, y0 + (y1 - y0) * u, z0 + (z1 - z0) * v), (-s, 0, 0))); b_, _ = tam_on(DR, f, 6, 6, .009, k, .012)
            for i in range(0, len(b_) - 2, 3): moi_han(DR, b_[i:i + 3], .008, 3, False, rnd=rnd)
            for u in (.1, .9):
                for v in (.12, .88): p, n = f(u, v); DR.lathe([(0, .009), (.010, .007), (.015, 0)], p + n * .021, tuple(n), 10, 2)
    D.them('giap_cua', DR, va, MAU[1], thep, han, goc=40); H = Luoi()
    for s in (-1, 1): p = Vector((s * .80, -2.86, 1.10)); [H.tube(smooth([(p.x + a, p.y + .03, p.z - .20), (p.x + a, p.y - .06, p.z - .14), (p.x + a, p.y - .075, p.z), (p.x + a, p.y - .06, p.z + .14), (p.x + a, p.y + .03, p.z + .20)], 2), .0085, 7, 0) for a in (-.075, .075)]; H.tube(smooth([(p.x - .20, p.y + .03, p.z), (p.x - .14, p.y - .065, p.z), (p.x, p.y - .08, p.z), (p.x + .14, p.y - .065, p.z), (p.x + .20, p.y + .03, p.z)], 2), .0085, 7, 0)
    D.them('khung_den', H, thep); return dict(goc=((-32, 12), (38, 12), (150, 16), (-90, 5)), can=((.55, -2.95, 1.35), .27, -34, 10), nguon='Thân gốc MAY-001 V2 của dự án, giáp dựng mới bằng mã')
