"""Bộ dựng đạo cụ V2: mở bản V1, thay lưới trong đúng object cũ (giữ tên, gốc, vị trí), thêm chi tiết, gắn vật liệu VL V2.
blender -b --factory-startup -P cong-cu/v2/dc/nen.py -- DAOCU-001 ... [--nhanh]"""
import bpy, bmesh, sys, os, os as he, json, math, time, resource, importlib, random
from pathlib import Path
from mathutils import Vector, Matrix, Euler, noise
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
for q in (HERE, HERE.parent / 'vl'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nut, bang_mau, kiem_roi
MOD = {}
for a, b, m in ((1, 16, 'kim_loai'), (60, 60, 'kim_loai'), (17, 24, 'nhua_kinh'), (32, 32, 'nhua_kinh'), (25, 31, 'xay_dung'), (33, 34, 'xay_dung'), (46, 46, 'xay_dung'), (35, 45, 'tu_nhien'), (47, 48, 'tu_nhien'), (49, 56, 'vai_da'), (57, 59, 'phat_sang')):
    for i in range(a, b + 1): MOD[f'{i:03d}'] = m
THEM = {'034': [('Khe', 0, 0, 1)], '045': [('Thoi_gian', 0, 0, 1000)], '057': [('Cuong_do', 1, 0, 20)], '058': [('Cuong_do', 1, 0, 20)], '059': [('Cuong_do', 1, 0, 20), ('Thoi_gian', 0, 0, 1000)], '060': [('Do_nong', .55, 0, 1), ('Cuong_do', 1, 0, 10)]}
NHE = {'001': (.20, .21, .23), '002': (.22, .16, .13), '003': (.20, .09, .045), '004': (.42, .20, .10), '005': (.48, .29, .04), '006': (.62, .62, .60), '007': (.45, .46, .47), '008': (.42, .42, .42), '009': (.30, .21, .12), '010': (.50, .50, .51), '014': (.12, .10, .09), '015': (.38, .47, .53), '016': (.42, .30, .18), '017': (.03, .03, .03), '018': (.03, .03, .03), '019': (.03, .03, .03), '034': (.24, .15, .08), '042': (.10, .07, .045), '048': (.30, .30, .29), '051': (.22, .12, .06), '056': (.45, .44, .41)}  # màu trung bình cho tia phụ
R = math.radians
AX = {'X': Matrix.Rotation(R(90), 3, 'Y'), 'Y': Matrix.Rotation(R(90), 3, 'X'), 'Z': Matrix.Identity(3), '-Y': Matrix.Rotation(R(90), 3, 'X'), '-X': Matrix.Rotation(R(-90), 3, 'Y')}

def axis_mat(ax):
    if isinstance(ax, str): return AX[ax] if ax != 'Y' else Matrix.Rotation(R(-90), 3, 'X')
    return Vector(ax).to_track_quat('Z', 'Y').to_matrix()

def _trong(p, a, b, c):
    x, y, z = (b - a).cross(p - a), (c - b).cross(p - b), (a - c).cross(p - c); return min(x, y, z) > 1e-9 or max(x, y, z) < -1e-9
def _cong(P, it=2):
    """Cắt góc Chaikin, giữ hai đầu."""
    P = [Vector(p) for p in P]
    for _ in range(it): P = [P[0]] + [q for a, b in zip(P, P[1:]) for q in (a * .75 + b * .25, a * .25 + b * .75)] + [P[-1]]
    return P
class Luoi:
    """Gom nhiều khối vào một lưới. Mọi tọa độ là mét trong thế giới; k = chỉ số vật liệu."""
    ct = 1.0  # mức chi tiết; món nhiều bộ phận hạ xuống để giữ trần 20.000 tam giác
    def __init__(s): s.v, s.f, s.k = [], [], []; s.k0 = 0
    def raw(s, vs, fs, k=None, M=None, loc=(0, 0, 0)):
        b = len(s.v); L = Vector(loc)
        for q in vs: q = Vector(q); s.v.append(((M @ q) if M else q) + L)
        for f in fs: s.f.append([b + i for i in f]); s.k.append(s.k0 if k is None else k)
        return s
    def bm(s, bm, k=None, M=None, loc=(0, 0, 0)):
        bm.verts.index_update(); s.raw([v.co for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], k, M, loc); bm.free(); return s
    def rot(s, r): return Euler([R(a) for a in r]).to_matrix() if r is not None and not isinstance(r, Matrix) else r
    def box(s, c, d, bev=.002, seg=2, rot=None, k=None, taper=None, prof=.6):
        if s.ct < .8: seg = min(seg, 2 if min(d) > .05 else 1)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector(d), verts=bm.verts)
        if taper:
            for v in bm.verts:
                if v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, min(d) * .49), segments=seg, profile=prof, affect='EDGES', clamp_overlap=True)
        return s.bm(bm, k, s.rot(rot), c)
    def lathe(s, prof, loc=(0, 0, 0), ax='Z', n=28, k=None, arc=360, start=0):
        """Tiện tròn: prof = [(bán kính, cao)]. Bán kính 0 là tâm. arc < 360 thì để hở."""
        n = max(6, int(n * s.ct)) if n > 12 else n; M = axis_mat(ax); vs, fs, rows = [], [], []; full = arc >= 360; m = n if full else n + 1
        for r, z in prof:
            if r < 1e-6: rows.append([len(vs)]); vs.append((0, 0, z)); continue
            rows.append(list(range(len(vs), len(vs) + m)))
            for i in range(m): a = R(start) + R(arc) * i / n; vs.append((r * math.cos(a), r * math.sin(a), z))
        for A, B in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % m if full else i + 1
                q = [A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]; u = []; [u.append(x) for x in q if x not in u]
                if len(u) > 2: fs.append(u)
        return s.raw(vs, fs, k, M, loc)
    def cyl(s, loc, r, h, ax='Z', n=28, bev=.0015, k=None, r2=None, seg=2):
        r2 = r if r2 is None else r2; b = min(bev, r * .45, h * .45); P = [(0, -h / 2)]
        for i in range(seg + 1): a = R(90) * i / seg; P.append((r - b + b * math.sin(a), -h / 2 + b - b * math.cos(a)))
        for i in range(seg + 1): a = R(90) * i / seg; P.append((r2 - b + b * math.cos(a), h / 2 - b + b * math.sin(a)))
        return s.lathe(P + [(0, h / 2)], loc, ax, n, k)
    def ring(s, loc, R0, r, ax='Z', n=36, m=10, k=None, sq=None, arc=360, start=0):
        """Vành tròn; sq=(rộng, cao, bo) thì tiết diện chữ nhật bo góc."""
        m = max(5, int(m * s.ct)) if m > 6 else m
        if sq: w, h, b = sq; P = [(R0 - w / 2 + b, -h / 2), (R0 + w / 2 - b, -h / 2), (R0 + w / 2, -h / 2 + b), (R0 + w / 2, h / 2 - b), (R0 + w / 2 - b, h / 2), (R0 - w / 2 + b, h / 2), (R0 - w / 2, h / 2 - b), (R0 - w / 2, -h / 2 + b)]; P.append(P[0])
        else: P = [(R0 + r * math.cos(math.tau * i / m), r * math.sin(math.tau * i / m)) for i in range(m + 1)]
        return s.lathe(P, loc, ax, n, k, arc, start)
    def vanh(s, loc, ri, ro, h, b=.0008, n=48, ax='Z', k=None, rot=0):
        """Vành có mép trong/ngoài bất kỳ: ri(a), ro(a) là hàm góc; vát mép b."""
        M = axis_mat(ax) @ Matrix.Rotation(R(rot), 3, 'Z'); P = [(0, b, -h / 2), (0, 0, -h / 2 + b), (0, 0, h / 2 - b), (0, b, h / 2), (1, -b, h / 2), (1, 0, h / 2 - b), (1, 0, -h / 2 + b), (1, -b, -h / 2)]; vs, fs = [], []; m = len(P)
        for i in range(n):
            a = math.tau * i / n
            for t, d, z in P: r = (ro(a) if t else ri(a)) + d; vs.append((r * math.cos(a), r * math.sin(a), z))
        for i in range(n):
            for j in range(m): A, B = i * m, (i + 1) % n * m; fs.append((A + j, B + j, B + (j + 1) % m, A + (j + 1) % m))
        return s.raw(vs, fs, k, M, loc)
    def tube(s, pts, r, m=8, k=None, cap=True, closed=False, rf=None):
        m = max(5, int(m * s.ct)) if m > 6 else m; P = [Vector(p) for p in pts]; n = len(P); vs, fs = [], []; up = None
        for i, p in enumerate(P):
            t = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); t.normalize()
            if up is None: up = t.orthogonal().normalized()
            up = (up - t * up.dot(t)); up = up.normalized() if up.length > 1e-6 else t.orthogonal().normalized(); w = t.cross(up); q = r * (rf(i / (n - 1)) if rf else 1)
            vs += [p + (up * math.cos(math.tau * j / m) + w * math.sin(math.tau * j / m)) * q for j in range(m)]
        for i in range(n if closed else n - 1):
            for j in range(m): a, b = i * m, ((i + 1) % n) * m; fs.append((a + j, a + (j + 1) % m, b + (j + 1) % m, b + j))
        if cap and not closed: fs += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]
        return s.raw(vs, fs, k)
    def prism(s, poly, h, loc=(0, 0, 0), rot=None, bev=.0015, k=None, seg=2):
        """Đùn đa giác phẳng (x, y) theo z, bo cạnh."""
        bm = bmesh.new(); vs = [bm.verts.new((x, y, -h / 2)) for x, y in poly]; f = bm.faces.new(vs); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, h), verts=[g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > R(28)], offset=bev, segments=seg, profile=.6, affect='EDGES', clamp_overlap=True)
        return s.bm(bm, k, s.rot(rot), loc)
    def hexb(s, loc, r=.006, h=.004, ax='Z', k=None, washer=True):
        M = axis_mat(ax); L = Vector(loc); u = M @ Vector((0, 0, 1))
        if s.ct < .8:
            if washer: s.lathe([(r * 1.45, 0), (r * 1.45, h * .25), (r * .9, h * .25)], loc, ax, 10, k)
            return s.lathe([(r, 0), (r, h * 1.12), (r * .84, h * 1.24), (0, h * 1.24)], loc, ax, 6, k)
        if washer: s.cyl(L + u * h * .12, r * 1.45, h * .25, ax, 16, h * .05, k, seg=1)
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=r, radius2=r, depth=h); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r * .10, segments=1, affect='EDGES'); return s.bm(bm, k, M, L + u * h * .72)
    def screw(s, loc, r=.004, h=.0025, ax='Z', k=None, rot=0):
        M = axis_mat(ax); L = Vector(loc); s.lathe([(0, h * .55), (r * .16, h * .55), (r * .16, h), (r * .62, h * .92), (r, h * .35), (r, 0)], loc, ax, 12, k); return s
    def thread(s, a, b, r, pitch=.0015, k=None, n=14):
        A, B = Vector(a), Vector(b); L = (B - A).length; c = max(3, int(L / pitch)); P = [(0, 0)]
        for i in range(c): z = L * i / c; P += [(r * .84, z), (r, z + L / c * .5)]
        return s.lathe(P + [(r * .84, L), (0, L)], A, tuple(B - A), n, k)
    def spring(s, a, b, R0, r, turns, k=None, m=6, spt=12):
        A, B = Vector(a), Vector(b); M = axis_mat(tuple(B - A)); L = (B - A).length; return s.tube([A + M @ Vector((R0 * math.cos(math.tau * i / spt), R0 * math.sin(math.tau * i / spt), L * i / (turns * spt))) for i in range(turns * spt + 1)], r, m, k)
    def grid(s, nx, ny, fn, k=None, closeu=False):
        vs = [fn(i / nx, j / ny) for j in range(ny + 1) for i in range(nx + (0 if closeu else 1))]; w = nx + (0 if closeu else 1); return s.raw(vs, [(j * w + i, j * w + (i + 1) % w if closeu else j * w + i + 1, (j + 1) * w + ((i + 1) % w if closeu else i + 1), (j + 1) * w + i) for j in range(ny) for i in range(nx)], k)
    THAY_CHU = {'Đ': ('D', 1), 'đ': ('d', 2), **{a: (b, 3) for a, b in zip('ƠỜỚỞỠỢƯỪỨỬỮỰ', 'OÒÓỎÕỌUÙÚỦŨỤ')}, **{a: (b, 4) for a, b in zip('ơờớởỡợưừứửữự', 'oòóỏõọuùúủũụ')}}  # phông gốc chồng nét nên bị tô đặc ruột: dựng nét gạch và râu riêng
    def text(s, t, size, loc, rot=(90, 0, 0), k=None, depth=.0006, font=None, min_=3):
        c = bpy.data.curves.new('chu', 'FONT'); c.body = ''.join(s.THAY_CHU.get(q, (q,))[0] for q in t); c.size = 1; e = depth / size if depth >= .0005 else 0; c.extrude = e; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = max(4 if size >= .04 and len(t) <= 16 else 2, min_); dac = [i for i, q in enumerate(t) if q in s.THAY_CHU]; ruot = [i for i, q in enumerate(t) if q in 'ẻẽẹềếểễệ'] if c.resolution_u > 2 else []; tam = [bpy.data.materials.new('tam') for _ in range(len(dac) + 2)] if dac or ruot else []; [c.materials.append(m) for m in tam]
        for n, i in enumerate(dac): c.body_format[i].material_index = n + 1
        for i in ruot: c.body_format[i].material_index = len(dac) + 1
        o = bpy.data.objects.new('chu', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.to_mesh(); vs = [v.co.copy() for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; mi = [p.material_index for p in me.polygons]; o.to_mesh_clear()
        if ruot:   # nhóm e có dấu vỡ ruột khi chia mịn: lấy riêng các chữ này ở mức chia 2
            c.resolution_u = 2; bpy.context.view_layer.update(); me = o.to_mesh(); g = len(vs); k_ = len(dac) + 1; giu = [j for j, m in enumerate(mi) if m != k_]; fs, mi = [fs[j] for j in giu], [mi[j] for j in giu]; them = [p for p in me.polygons if p.material_index == k_]; vs += [v.co.copy() for v in me.vertices]; fs += [tuple(g + i for i in p.vertices) for p in them]; mi += [k_] * len(them); o.to_mesh_clear(); dung = sorted({i for f in fs for i in f}); doi = {i: n for n, i in enumerate(dung)}; vs = [vs[i] for i in dung]; fs = [tuple(doi[i] for i in f) for f in fs]
        bpy.data.objects.remove(o); bpy.data.curves.remove(c); [bpy.data.materials.remove(m) for m in tam]
        cha = list(range(len(vs)))   # nét của cùng một chữ chồng lên nhau (A, T, t, dấu) thì nhấc mỗi nét một chút, tránh hai mặt trùng nhau thành vệt đen
        def tim(i):
            while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
            return i
        for f in fs:
            for q in f[1:]: cha[tim(q)] = tim(f[0])
        nhom = {}; [nhom.setdefault(tim(i), []).append(i) for i in range(len(vs))]; hop = []; dl = max(.0004, .00006 / size)
        for I in nhom.values(): a = (min(vs[i].x for i in I), max(vs[i].x for i in I), min(vs[i].y for i in I), max(vs[i].y for i in I)); bac = 1 + max([h for h, b in hop if a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]], default=-1); hop.append((bac, a)); bac and [vs.__setitem__(i, vs[i] + Vector((0, 0, bac * dl))) for i in I if vs[i].z >= 0]
        lop = {}; [lop.setdefault(tim(f[0]), []).append(j) for j, f in enumerate(fs) if len(f) == 3 and all(vs[i].z >= 0 for i in f)]
        bo = set()
        for J in lop.values():   # mặt chồng ngay trong một nét: tách mặt sau ra, nhấc lên
            nhan = []
            for j in J:
                a, b, c_ = (vs[i].xy for i in fs[j]); dt = abs((b - a).cross(c_ - a))
                if dt < 4e-6: bo.add(j); continue
                diem = [a * u + b * v + c_ * (1 - u - v) for u, v in ((.34, .33), (.8, .1), (.1, .8), (.1, .1), (.45, .45), (.45, .1), (.1, .45))]; hop_ = (min(a.x, b.x, c_.x), max(a.x, b.x, c_.x), min(a.y, b.y, c_.y), max(a.y, b.y, c_.y)); bac = 0
                for t3, d3, h3, b3 in nhan:
                    if h3[0] < hop_[1] and hop_[0] < h3[1] and h3[2] < hop_[3] and hop_[2] < h3[3] and (any(_trong(p, *t3) for p in diem) or any(_trong(p, a, b, c_) for p in d3)): bac = max(bac, b3 + 1)
                nhan.append(((a.copy(), b.copy(), c_.copy()), diem, hop_, bac))
                if bac: g = len(vs); vs += [vs[i] + Vector((0, 0, bac * dl * .5)) for i in fs[j]]; fs[j] = (g, g + 1, g + 2)
        fs, mi = [f for j, f in enumerate(fs) if j not in bo], [m for j, m in enumerate(mi) if j not in bo]
        if dac: yb = min(v.y for v in vs) if not any(q in 'gpqyjQ,;ọạẹịụợựậệộặỵ' for q in t.lower()) else None
        for n, i in enumerate(dac):
            P = [vs[v] for f, m in zip(fs, mi) if m == n + 1 for v in f]
            if not P: continue
            x0, x1, y0, y1 = min(v.x for v in P), max(v.x for v in P), min(v.y for v in P), max(v.y for v in P); w = x1 - x0; kieu = s.THAY_CHU[t[i]][1]; H = .73 if kieu < 4 else .52; goc = (yb if yb is not None else y0)
            if t[i] in 'ỢợĐđỰự' and yb is None: goc = y0 if t[i] in 'Đđ' else y1 - H
            if kieu == 1: y = goc + H * .52; D = [(x0 - .085, y - .040), (x0 + w * .50, y - .040), (x0 + w * .50, y + .040), (x0 - .085, y + .040)]
            elif kieu == 2: y = y1 - .125; D = [(x1 - w * .52, y - .034), (x1 + .065, y - .034), (x1 + .065, y + .034), (x1 - w * .52, y + .034)]
            else:   # râu Ơ Ư: nét cong đều nối từ thân chữ
                y = goc + H; g_ = .76 if kieu == 4 else 1; C = [(-.038, -.10), (-.030, -.012), (.018, .030), (.060, .062), (.072, .125)] if s.THAY_CHU[t[i]][0] in 'UÙÚỦŨỤuùúủũụ' else [(-.150, -.130), (-.085, -.070), (-.020, -.015), (.035, .045), (.048, .120)]; C = _cong([Vector((x1 + a * g_, y + b_ * g_, 0)) for a, b_ in C], 2); m_ = len(C); W_ = [((C[min(m_ - 1, j + 1)] - C[max(0, j - 1)]).normalized(), (.037 - .007 * j / (m_ - 1)) * (g_ + .06)) for j in range(m_)]; D = [(c_.x + d_.y * r, c_.y - d_.x * r) for c_, (d_, r) in zip(C, W_)] + [(c_.x - d_.y * r, c_.y + d_.x * r) for c_, (d_, r) in reversed(list(zip(C, W_)))]
            if sum(D[q - 1][0] * D[q][1] - D[q][0] * D[q - 1][1] for q in range(len(D))) < 0: D = D[::-1]   # mặt chữ luôn hướng ra ngoài
            b = len(vs); m = len(D); nh = .0003 / size; z = (-e, e + nh) if e else (nh,); vs += [Vector((x, yy, q)) for q in z for x, yy in D]; fs += [tuple(range(b, b + m))] + ([tuple(range(b + m, b + 2 * m))] + [(b + q, b + (q + 1) % m, b + m + (q + 1) % m, b + m + q) for q in range(m)] if e else [])
        return s.raw([v * size for v in vs], fs, k, s.rot(rot), loc)
    def thit(s, voxel=.003, tron=6, ti_le=1.0, day=None, k=0):
        """Hòa các khối thành một da liền (remesh thể tích + làm mượt), dùng cho da, vải, đệm, tay cầm."""
        me = bpy.data.meshes.new('tam'); me.from_pydata(s.v, [], s.f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('tam', me); bpy.context.scene.collection.objects.link(o)
        a = o.modifiers.new('r', 'REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; b = o.modifiers.new('s', 'SMOOTH'); b.factor = .5; b.iterations = tron
        if ti_le < 1: c = o.modifiers.new('d', 'DECIMATE'); c.ratio = ti_le
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); r = Luoi(); r.k0 = k; r.raw([v.co.copy() for v in q.vertices], [tuple(p.vertices) for p in q.polygons]); e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r
    def nhap(s, L, k=None, M=None, loc=(0, 0, 0)):
        """Gộp một Luoi khác, giữ chỉ số vật liệu nếu k None."""
        b = len(s.v); q = Vector(loc); s.v += [((M @ v) if M else v) + q for v in L.v]; s.f += [[b + i for i in f] for f in L.f]; s.k += [(c if k is None else k) for c in L.k]; return s
    def ell(s, c, d, rot=None, k=None, u=16, v=10):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=.5); bmesh.ops.scale(bm, vec=Vector(d), verts=bm.verts); return s.bm(bm, k, s.rot(rot), c)
    def cap_(s, a, b, r0, r1=None, k=None, m=14):
        """Con nhộng nối hai điểm, bán kính r0 → r1."""
        A, B = Vector(a), Vector(b); r1 = r0 if r1 is None else r1; L = (B - A).length; P = [(r0 * math.sin(R(i * 18)), -r0 * math.cos(R(i * 18))) for i in range(6)] + [(r1 * math.cos(R(i * 18)), L + r1 * math.sin(R(i * 18))) for i in range(6)]; P[-1] = (0, L + r1); P[0] = (0, -r0); return s.lathe(P, A, tuple(B - A), m, k)
    def bend(s, fn):
        s.v = [Vector(fn(*v)) for v in s.v]; return s

def moi_tinh(ma):
    """Món chưa có tệp V1: mở cảnh trống với một gốc tên mã để dựng nền."""
    bpy.ops.wm.read_factory_settings(use_empty=True); c = bpy.data.collections.new(ma); bpy.context.scene.collection.children.link(c); me = bpy.data.meshes.new(ma + '_goc_v1'); me.from_pydata([(0, 0, 0), (1, 0, 0), (0, 0, 1)], [], [(0, 1, 2)]); c.objects.link(bpy.data.objects.new(ma + '_goc_v1', me))

class DaoCu:
    def __init__(s, ma):
        s.ma = ma; s.d = next((ROOT / 'tai-san' / ma.split('-')[0]).glob(ma + '-*')); s.co_v1 = (s.d / (ma + '.blend')).exists(); (bpy.ops.wm.open_mainfile(filepath=str(s.d / (ma + '.blend')), load_ui=False) if s.co_v1 else moi_tinh(ma)); s.sc = bpy.context.scene; bpy.context.view_layer.update()
        s.old = {o.name: [tuple(r) for r in o.matrix_world] for o in s.sc.objects}; s.v1 = [o for o in s.sc.objects if o.type not in ('CAMERA', 'LIGHT') and 'nen' not in o.name.lower().split('_')[-1] and not o.name.endswith(('_nen', '_san_preview', '_stage'))]; s.aux = [o for o in s.sc.objects if o not in s.v1]
        s.size0 = s.dims([o for o in s.v1 if not o.hide_render]); s.col = s.v1[0].users_collection[0]; s.done = set(); s.groups = {}; s.mats = {}; s.note = []; s.new = []; s.hid = []; s.xem = []; s.tl = max(.28, min(1.0, (s.size0[1] - s.size0[0]).length / 1.1))
    def dims(s, obs):
        P = [o.matrix_world @ c for o in obs for c in ([v.co for v in o.data.vertices] if o.type == 'MESH' and len(o.data.vertices) else [Vector(q) for q in o.bound_box])]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); return lo, hi
    def vl(s, code, ban=.3, xuoc=.3, gi=.15, tl=1.0, seed=0.0, ten=None, **kw):
        """Vật liệu dùng nhóm nút VL V2 cùng thông số riêng của đạo cụ."""
        if int(code) <= 16: tl = tl * s.tl  # vết sứt, xước, gỉ co theo cỡ món đồ
        key = (code, ban, xuoc, gi, tl, seed, tuple(sorted(kw.items())))
        if key in s.mats: return s.mats[key]
        if code not in s.groups: P = [('Do_ban', .1, 0, 1), ('Do_xuoc', .25, 0, 1), ('Do_gi', .1, 0, 1), ('Ti_le', 1, .1, 10), ('Hat_giong', 0, 0, 100)] + THEM.get(code, []); s.groups[code] = getattr(importlib.import_module(MOD[code]), 'v' + code)(nut.Shader('VL-' + code, P))
        m = bpy.data.materials.new(f'{s.ma}_VL-{code}' + (f'_{ten}' if ten else '')); nut.attach(m, s.groups[code], dict(Do_ban=ban, Do_xuoc=xuoc, Do_gi=gi, Ti_le=tl, Hat_giong=seed, **kw), None if code in ('021', '022', '023', '024', '037', '038', '057', '058', '059', '060') else NHE.get(code, (.22, .20, .17))); s.mats[key] = m; return m
    def paint(s, c0, c1=None, lot=(.33, .30, .27), rough=.42, ban=.3, xuoc=.3, gi=.15, tl=1.0, seed=0.0, ten='son', fade=.6, coat=.06, chip=0.0):
        """Sơn màu khác dựng từ cùng công thức sơn V2."""
        import kim_loai
        if ten.endswith('_moi') and gi <= .02 and not chip: chip = -.36   # đồ mới: không bong sơn, không lộ gỉ ở cạnh
        c1 = c1 or tuple(min(1, x * 1.35 + .05) for x in c0); tl = tl * s.tl; key = (c0, c1, rough, ban, xuoc, gi, tl, seed, chip)
        if key in s.mats: return s.mats[key]
        g = 'son' + ''.join(f'{int(x * 255):02x}' for x in c0) + f'{rough}{chip}'
        if g not in s.groups: P = [('Do_ban', .1, 0, 1), ('Do_xuoc', .25, 0, 1), ('Do_gi', .1, 0, 1), ('Ti_le', 1, .1, 10), ('Hat_giong', 0, 0, 100)]; s.groups[g] = kim_loai.paint(nut.Shader(f'{s.ma}_{ten}', P), c0, c1, lot, rough, chip, coat, 5.0, fade)
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); nut.attach(m, s.groups[g], dict(Do_ban=ban, Do_xuoc=xuoc, Do_gi=gi, Ti_le=tl, Hat_giong=seed), tuple(x * .6 + y * .4 for x, y in zip(c0, c1))); s.mats[key] = m; return m
    def tron(s, ten, col, rough=.6, metal=0, emit=0):
        return bang_mau.simple(f'{s.ma}_{ten}', col, rough, metal, emit)
    @staticmethod
    def _giu_mat_chu(bm, goc_0):
        """Mặt chữ là mảnh hở gần phẳng: Blender tính lại pháp tuyến hay lật ngẫu nhiên từng chữ, sinh đốm đen. Trả các mảnh đó về hướng lúc dựng."""
        bm.faces.ensure_lookup_table(); xong = set()
        for f0 in bm.faces:
            if f0.index in xong: continue
            M, ngan, ho = [f0], [f0], False; xong.add(f0.index)
            while ngan:
                f = ngan.pop()
                for e in f.edges:
                    if len(e.link_faces) == 1: ho = True
                    for g in e.link_faces:
                        if g.index not in xong: xong.add(g.index); M.append(g); ngan.append(g)
            if ho and all(goc_0[f.index].dot(goc_0[f0.index]) > .8 for f in M): [f.normal_flip() for f in M if f.normal.dot(goc_0[f.index]) < 0]
    def _mesh(s, name, L, mats, inv=None, goc=32):
        me = bpy.data.meshes.new(name); me.from_pydata([(inv @ v) if inv else v for v in L.v], [], L.f)
        for m in mats: me.materials.append(m)
        if len(mats) > 1: me.polygons.foreach_set('material_index', L.k)
        me.validate(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bm.normal_update(); goc_0 = [f.normal.copy() for f in bm.faces]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); goc >= 180 and s._giu_mat_chu(bm, goc_0); bm.to_mesh(me); bm.free()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(goc)); me.update(); return me
    def thay(s, ten, L, *mats, goc=32):
        """Thay lưới trong object V1 (tên đầy đủ hoặc phần sau mã), giữ nguyên biến đổi."""
        n = ten if ten in bpy.data.objects else f'{s.ma}_{ten}'; o = bpy.data.objects[n]; mods = list(o.modifiers); [o.modifiers.remove(q) for q in mods]
        if o.type != 'MESH': 
            h = o; o2 = bpy.data.objects.new(n + '_luoi_v2', s._mesh(n, L, mats, h.matrix_world.inverted(), goc)); s.col.objects.link(o2); o2.parent = h; o2.matrix_parent_inverse = Matrix.Identity(4); h.data = h.data.copy(); h.data.bevel_depth = 0; h.data.extrude = 0; setattr(h.data, 'fill_mode', 'NONE') if h.type == 'FONT' else None; s.done.add(h.name); s.new.append(o2); return o2
        o.data = s._mesh(n, L, mats, o.matrix_world.inverted(), goc); s.done.add(o.name); return o
    def them(s, ten, L, *mats, goc=32, cha=None):
        o = bpy.data.objects.new(f'{s.ma}_{ten}', s._mesh(ten, L, mats, None, goc)); s.col.objects.link(o); s.new.append(o)
        if cha: h = bpy.data.objects[f'{s.ma}_{cha}']; o.parent = h; o.matrix_parent_inverse = h.matrix_world.inverted()
        return o
    def xemthu(s, ten, L, *mats, goc=40):
        """Vật chỉ để soi tỷ lệ trong ảnh thử, nằm trong tập hợp sân chụp, không thuộc món."""
        o = bpy.data.objects.new(f'{s.ma}_xemthu_{ten}', s._mesh(ten, L, mats, None, goc)); s.xem.append(o); return o
    def mat_xich(s, o, mat, m=6, canh=5, day=.20):
        """Dựng lại một mắt xích hình ôvan đúng hộp bao, vị trí và hướng của mắt V1."""
        bb = [Vector(b) for b in o.bound_box]; lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)]); d = hi - lo; ax = sorted(range(3), key=lambda i: -d[i]); e = [Vector((0, 0, 0)) for _ in range(3)]; [e[i].__setitem__(ax[i], 1) for i in range(3)]; r = min(d[ax[2]] / 2, d[ax[1]] * day); a, b = d[ax[0]] / 2 - r, d[ax[1]] / 2 - r; st = max(0, a - b); c = (lo + hi) / 2
        P = [c + e[0] * (st + b * math.cos(R(90 - 180 * i / m))) + e[1] * b * math.sin(R(90 - 180 * i / m)) for i in range(m + 1)] + [c - e[0] * (st + b * math.cos(R(90 - 180 * i / m))) - e[1] * b * math.sin(R(90 - 180 * i / m)) for i in range(m + 1)]; return s.thay(o.name, Luoi().tube([o.matrix_world @ p for p in P], r * o.matrix_world.median_scale, canh, closed=True), mat, goc=60)
    def chung_goc(s, *mats):
        """Vết bẩn, gỉ tính theo gốc chung của cả món thay vì từng mảnh, để các mảnh giống nhau không lặp cùng một vết."""
        e = bpy.data.objects.get(f'{s.ma}_goc_vat_lieu') or bpy.data.objects.new(f'{s.ma}_goc_vat_lieu', None)
        if not e.users_collection: s.col.objects.link(e); e.empty_display_size = .05; e.hide_render = True
        for m in mats:
            for n in m.node_tree.nodes['THONG_SO'].node_tree.nodes:
                if n.type == 'TEX_COORD': n.object = e
    def tho_go(s):
        """Vân gỗ chạy dọc từng thanh: ghi VL_uv theo trục dài của mỗi mảnh dùng VL-034."""
        import numpy as np
        for o in s.v1 + s.new:
            if o.type != 'MESH' or 'VL_uv' in o.data.attributes: continue
            me = o.data; go = {i for i, m in enumerate(me.materials) if m and 'VL-034' in m.name}
            if not go or not me.polygons: continue
            C = np.array([v.co for v in me.vertices]); cha = list(range(len(C)))
            def tim(i):
                while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
                return i
            for q in me.polygons:
                a = tim(q.vertices[0])
                for j in list(q.vertices)[1:]: b = tim(j); cha[b] = a if b != a else cha[b]
            nh = {}
            for q in me.polygons:
                if q.material_index in go: nh.setdefault(tim(q.vertices[0]), []).append(q)
            at = me.attributes.new('VL_uv', 'FLOAT_VECTOR', 'CORNER'); rnd = random.Random(int(s.ma[-3:]) * 7 + len(C) + sum((i + 1) * ord(c) for i, c in enumerate(o.name)))   # mỗi tấm ván một chỗ vân khác nhau
            for r, Q in nh.items():
                ix = sorted({i for q in Q for i in q.vertices}); X = C[ix] - C[ix].mean(0); w, V = np.linalg.eigh(X.T @ X + np.eye(3) * 1e-12); e1, e2, e3 = V[:, 2], V[:, 1], V[:, 0]; du, dv, da = rnd.uniform(0, 9), rnd.uniform(0, 9), 1 + rnd.uniform(.05, .95)
                for q in Q:
                    n = np.array(q.normal); a1, a2, a3 = abs(n @ e1), abs(n @ e2), abs(n @ e3); u, v = (e2, e1) if a3 >= max(a1, a2) else (e3, e1) if a2 >= a1 else (e2, e3)
                    for li in q.loop_indices: p = C[me.loops[li].vertex_index]; at.data[li].vector = (float(p @ u) + du, float(p @ v) + dv, da)
    def kinh(s, ten, bui=.15, mau=(.42, .38, .30), nham=.10):
        """Tấm kính mỏng nhìn xuyên: phản chiếu theo góc cộng lớp bụi loang; vật phía sau vẫn đủ sáng."""
        m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*mau, 1); b.inputs['Roughness'].default_value = .75; g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = nham; t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeMixShader'); K.new(bang_mau.schlick(N, K), a.inputs[0]); K.new(t.outputs[0], a.inputs[1]); K.new(g.outputs[0], a.inputs[2])
        q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 6; q.inputs['Detail'].default_value = 8; q.inputs['Distortion'].default_value = 1.2; c = N.new('ShaderNodeTexCoord'); K.new(c.outputs['Object'], q.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .40; r.inputs['From Max'].default_value = .78; r.inputs['To Min'].default_value = bui * .12; r.inputs['To Max'].default_value = bui; K.new(q.outputs[0], r.inputs['Value']); x = N.new('ShaderNodeMixShader'); K.new(r.outputs[0], x.inputs[0]); K.new(a.outputs[0], x.inputs[1]); K.new(b.outputs[0], x.inputs[2]); K.new(x.outputs[0], N['Material Output'].inputs['Surface']); m.diffuse_color = (*mau, .3); return m
    def vet(s, ten, G, kieu='chay', col=(.016, .010, .005), rough=.14, dam=.92, hat=0):
        """Vết loang mép mềm nằm sát bề mặt: G = [(hàm(u, v) → điểm, nx, ny)]. kieu 'chay' dầu chảy dọc v, 'loang' vũng tròn, 'quang' quầng cháy mạnh ở giữa u."""
        V, F, A = [], [], []
        for q, (fn, nx, ny) in enumerate(G):
            b = len(V); V += [Vector(fn(i / nx, j / ny)) for j in range(ny + 1) for i in range(nx + 1)]; A += [(i / nx, j / ny, (q * 7.31 + hat) % 97) for j in range(ny + 1) for i in range(nx + 1)]; F += [(b + j * (nx + 1) + i, b + j * (nx + 1) + i + 1, b + (j + 1) * (nx + 1) + i + 1, b + (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        me = bpy.data.meshes.new(ten); me.from_pydata(V, [], F); a = me.attributes.new('vet', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', [c for q in A for c in q]); m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; m.diffuse_color = (*col, 1)
        def mt(op, x, y=None, clamp=False):
            n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
            for i, w in enumerate((x, y)):
                if w is None: continue
                if isinstance(w, (int, float)): n.inputs[i].default_value = w
                else: K.new(w, n.inputs[i])
            return n.outputs[0]
        def bac(x, lo, hi): n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; K.new(x, n.inputs['Value']); n.inputs['From Min'].default_value = lo; n.inputs['From Max'].default_value = hi; return n.outputs[0]
        at = N.new('ShaderNodeAttribute'); at.attribute_name = 'vet'; sp = N.new('ShaderNodeSeparateXYZ'); K.new(at.outputs['Vector'], sp.inputs[0]); u, v, w = sp.outputs
        def nhieu(x, y, k):
            c = N.new('ShaderNodeCombineXYZ'); K.new(x, c.inputs[0]) if not isinstance(x, (int, float)) else None; K.new(y, c.inputs[1]); K.new(w, c.inputs[2]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = k; n.inputs['Detail'].default_value = 4; K.new(c.outputs[0], n.inputs['Vector']); return n.outputs[0]
        uu = mt('SUBTRACT', mt('MULTIPLY', u, 2.0), 1.0)
        if kieu == 'chay':  # đầu trên rộng, thắt dần, cuối đọng giọt
            lech = mt('MULTIPLY', mt('SUBTRACT', nhieu(0, v, 3.0), .5), .55); rong = mt('ADD', mt('SUBTRACT', .62, mt('MULTIPLY', v, .34)), mt('MULTIPLY', mt('SUBTRACT', nhieu(0, v, 9.0), .5), .30)); d = mt('DIVIDE', mt('ABSOLUTE', mt('SUBTRACT', uu, lech)), mt('MAXIMUM', rong, .05)); che = mt('MULTIPLY', mt('SUBTRACT', 1.0, bac(d, .55, 1.05)), mt('SUBTRACT', 1.0, bac(v, .86, .99))); che = mt('MULTIPLY', che, mt('ADD', .55, mt('MULTIPLY', nhieu(u, v, 7.0), .8)), True)
        elif kieu == 'loang':
            vv = mt('SUBTRACT', mt('MULTIPLY', v, 2.0), 1.0); d = mt('SQRT', mt('ADD', mt('MULTIPLY', uu, uu), mt('MULTIPLY', vv, vv))); d = mt('ADD', d, mt('MULTIPLY', mt('SUBTRACT', nhieu(u, v, 4.0), .5), .75)); che = mt('MULTIPLY', mt('SUBTRACT', 1.0, bac(d, .52, .86)), mt('ADD', .6, mt('MULTIPLY', nhieu(u, v, 9.0), .7)), True)
        else:
            d = mt('ADD', mt('ABSOLUTE', uu), mt('MULTIPLY', mt('SUBTRACT', nhieu(u, v, 6.0), .5), .5)); dau = mt('MULTIPLY', bac(v, 0.0, .10), mt('SUBTRACT', 1.0, bac(v, .90, 1.0))); che = mt('MULTIPLY', mt('SUBTRACT', 1.0, bac(d, .05, .82)), dau)
        t = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); K.new(mt('MULTIPLY', che, dam, True), mx.inputs[0]); K.new(t.outputs[0], mx.inputs[1]); K.new(b.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], N['Material Output'].inputs['Surface']); me.materials.append(m); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new(f'{s.ma}_{ten}', me); s.col.objects.link(o); s.new.append(o); o.visible_shadow = False; return o
    def tri(s):
        dg = bpy.context.evaluated_depsgraph_get(); t = 0
        for o in s.v1 + s.new:
            if o.type in ('MESH', 'CURVE', 'FONT'):
                e = o.evaluated_get(dg); m = e.to_mesh()
                if m and not o.hide_render: m.calc_loop_triangles(); t += len(m.loop_triangles); e.to_mesh_clear()
        return t
    def xong(s, fast=False, goc=(-32, 26), can=None, nguon='', note=None, phong=1.0):
        """Kiểm, dựng sân chụp, render ba ảnh, lưu v2/."""
        out = s.d / 'v2'; out.mkdir(exist_ok=True); bpy.context.view_layer.update(); sc = s.sc
        bad = [n for n, m in s.old.items() if any(abs(a - b) > 1e-5 for r0, r1 in zip([tuple(r) for r in sc.objects[n].matrix_world], m) for a, b in zip(r0, r1))]; assert not bad, ('đổi vị trí', bad)
        if s.size0[0].z > -.03:  # đáy chạm đất, không chìm
            for o in s.v1 + s.new:
                if o.type != 'MESH': continue
                W = o.matrix_world; I = W.inverted()
                for v in o.data.vertices:
                    p = W @ v.co
                    if p.z < 0: p.z = 0; v.co = I @ p
            bpy.context.view_layer.update()
        s.tho_go(); th = []; s.da_khep = kiem_roi.khep(s.v1 + s.new, bo=getattr(s, 'khong_khep', ()), thanh=th, ha=getattr(s, 'ha_day', None)) if s.ma[-3:] not in ('001', '003', '004', '007') else []  # bốn mã đã đạt QA trước khi có bước khép: giữ đúng lưới đã chấm
        for i, (p, q, r, o) in enumerate(th): u = (q - p).normalized() * r; s.them(f'chan_noi_{i + 1}', Luoi().tube([p - u, q + u], r, 7), o.data.materials[0] if o.data.materials else s.tron('chan_noi', (.05, .05, .05)))
        bpy.context.view_layer.update(); s.roi = kiem_roi.ho([o for o in s.v1 + s.new if not o.hide_render])
        tr = s.tri(); vis = [o for o in s.v1 + s.new if not o.hide_render]; lo, hi = s.dims([o for o in vis if o.type == 'MESH']); lo0, hi0 = s.size0; sc.unit_settings.system = 'METRIC'
        if fast == 'kiem':  # chỉ dựng lưới, đếm, không render
            print('ROI', s.ma, 'cụm', s.roi[0], 'đáy', s.roi[2], 'đã khép', len(s.da_khep), max([q[1] for q in s.da_khep] or [0]), 'lớn nhất', sorted(s.da_khep, key=lambda q: -q[1])[:4] if he.environ.get('XEM_N') else '', 'còn', [(q[0][0][10:], q[1], q[2]) for q in s.roi[1] if q[1] > .8][:6], flush=True); print('V2_KIEM', s.ma, tr, 'ct', getattr(s, 'ct', 1), 'QUA' if tr > 20000 else '', 'v1', [round(q, 3) for q in hi0 - lo0], 'v2', [round(q, 3) for q in hi - lo], 'day', round(lo.z, 4), 'chưa', [o.name for o in s.v1 if o.name not in s.done and o.type != 'EMPTY'][:6], sorted(((len(o.data.polygons), o.name[10:]) for o in vis if o.type == 'MESH'), reverse=True)[:int(he.environ.get("XEM_N", 5))] if tr > 19000 else '', flush=True); return
        for o in s.aux: o.hide_render = True
        for o in vis:  # đường cong có bề dày cũng tính vào khung và mặt sàn
            if o.type == 'CURVE' and o.data.bevel_depth > 0:
                for q in o.bound_box: p = o.matrix_world @ Vector(q); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
        c = (lo + hi) / 2; rad = (hi - lo).length / 2; S = rad / .82; B, cam = bang_mau.stage(s.ma, S)
        [B.col.objects.link(o) for o in s.xem]
        for o in [q for q in B.col.objects if q not in s.xem]: o.location.z += lo.z if not o.name.endswith('camera') else 0
        for o in [q for q in B.col.objects if q not in s.xem]:
            if o.type == 'LIGHT': o.location += Vector((c.x, c.y, 0))
            elif 'phong_nen' in o.name: o.location += Vector((c.x, c.y, -.0002))
        def cams(name, az, el, tgt, r, lens=70):
            q = bpy.data.objects.new(f'{s.ma}_v2_{name}', bpy.data.cameras.new(name)); B.col.objects.link(q); q.data.lens = lens; hf = math.atan(18 / lens * 9 / 16); dist = r / math.sin(hf) * .98; a, e = R(az), R(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); q.location = Vector(tgt) + d * dist; q.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); q.data.clip_start = .002; q.data.clip_end = 200; return q
        pts = []
        for o in vis:
            if o.type != 'MESH':
                if o.type == 'CURVE' and o.data.bevel_depth > 0: pts += [o.matrix_world @ Vector(q) for q in o.bound_box]
                continue
            st = max(1, len(o.data.vertices) // 60); pts += [o.matrix_world @ o.data.vertices[i].co for i in range(0, len(o.data.vertices), st)] + [o.matrix_world @ Vector(q) for q in o.bound_box]
        def fit(q, margin=.86):  # khung vừa khít vật, có chừa lề
            hx = 18 / q.data.lens; hy = hx * 9 / 16; M = q.rotation_euler.to_matrix().transposed(); P = [M @ p for p in pts]; lo_, hi_ = 0, 0; x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), min(p.y for p in P), max(p.y for p in P); cx, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
            for _ in range(6):
                dist = max(max(abs(p.x - cx) / hx / margin + p.z, abs(p.y - cy_) / hy / margin + p.z) for p in P); u = [((p.x - cx) / (dist - p.z), (p.y - cy_) / (dist - p.z)) for p in P]; mx = (max(a for a, _ in u) + min(a for a, _ in u)) / 2; my = (max(b for _, b in u) + min(b for _, b in u)) / 2; zc = sum(p.z for p in P) / len(P); cx += mx * (dist - zc); cy_ += my * (dist - zc)
            q.location = M.transposed() @ Vector((cx, cy_, dist))
        c1 = cams('camera_1', goc[0], goc[1], c, rad); fit(c1, .86 * phong); 
        bpy.context.view_layer.update(); nen_ = {q.name for q in B.col.objects if 'phong_nen' in q.name}
        for le in (155, 130, -130, 110, -110, 90, -90):  # góc hai phải đứng trong phông: bắn tia từ vật tới máy quay
            c2 = cams('camera_2', goc[0] + le, goc[1] + 6, c, rad); fit(c2, .84); d = c2.location - c; hit = False; p0 = c.copy(); u = d.normalized()
            for _ in range(60):
                ok, vt, _, _, ob, _ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), p0, u, distance=(c2.location - p0).length)
                if not ok: break
                if ob.name in nen_: hit = True; break
                p0 = vt + u * 1e-4
            if not hit: break
            bpy.data.objects.remove(c2)
        else: c2 = cams('camera_2', goc[0] + 60, goc[1] + 6, c, rad); fit(c2, .84)
        bpy.data.objects.remove(cam); t = can or (c, .42); c3 = cams('camera_can', t[2] if len(t) > 2 else goc[0] + 18, t[3] if len(t) > 3 else 30, t[0], rad * t[1], 85)
        sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .09; cy.adaptive_min_samples = 4; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transparent_max_bounces = 10; cy.sample_clamp_indirect = 6; cy.seed = 11; cy.caustics_refractive = cy.caustics_reflective = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.film_transparent = False; sc.render.resolution_percentage = 50 if fast else 100; bpy.context.preferences.filepaths.save_version = 0; tm = {}
        if fast == 'xem':  # ảnh nháp nhỏ vào thư mục XEM, không đụng v2/
            import os; sc.camera = c3 if os.environ.get('XEM_CAN') else c1; to = int(os.environ.get('XEM_TO', 1)); sc.render.resolution_x, sc.render.resolution_y = 400 * to, 225 * to; cy.samples = 4 * to; sc.render.filepath = os.environ['XEM'] + f'/{s.ma}.png'; bpy.ops.render.render(write_still=True); print('V2_XEM', s.ma, tr, flush=True); return
        for q, n, w, h, spp in ((c1, 'preview.png', 800, 450, 10), (c2, 'goc-2.png', 480, 270, 8), (c3, 'can-canh.png', 800, 450, 10)):
            t0 = time.monotonic(); sc.camera = q; sc.render.resolution_x, sc.render.resolution_y = w, h; cy.samples = 8 if fast else spp; sc.render.filepath = str(out / n); bpy.ops.render.render(write_still=True); tm[n] = round(time.monotonic() - t0, 2)
        ten_vl = sorted({m.name for m in s.mats.values()}); sc.camera = c1; sc.render.resolution_percentage = 100; sc.render.resolution_x, sc.render.resolution_y = 960, 540; cy.samples = 16; sc.render.filepath = '//preview.png'; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(out / (s.ma + '.blend')), compress=True)
        chua = [o.name for o in s.v1 if o.name not in s.done and o.type != 'EMPTY']; ds = lambda a, b: [round(x, 4) for x in (b - a)]
        j = dict(ma=s.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac=tr, gioi_han_tam_giac=20000, kich_thuoc_v1_m=ds(lo0, hi0), kich_thuoc_v2_m=ds(lo, hi), object_v1_giu_ten=len(s.v1), object_v1_chua_thay_luoi=chua, object_them=len(s.new), vat_lieu=ten_vl, nguon='Tự dựng bằng code (cong-cu/v2/dc) trên nền bản V1' + (': ' + nguon if nguon else '') + '; vật liệu thủ tục VL V2 tự viết, không tài nguyên tải về', giay_phep='Thuộc chủ dự án', phien_ban_cong_cu='Blender ' + bpy.app.version_string + ' / Cycles CPU + OIDN', seed=11, giay_render=tm, ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), giu_nguyen='Tên object V1, vị trí, gốc tọa độ, tỉ lệ', cap_nhat='2026-12-23', loi_con_lai=[] if tr <= 20000 else [f'{tr} tam giác, vượt 20.000'])
        j['kiem_bo_phan_roi'] = dict(cong_cu='cong-cu/v2/kiem_roi.py', day_mm=s.roi[2], da_khep=len(s.da_khep), con_ho=[[q[0][0], q[1]] for q in s.roi[1] if q[1] > .8][:12])
        if note: j['ghi_chu'] = note
        if not fast: (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n')
        print('V2_DC', s.ma, tr, 'v1', j['kich_thuoc_v1_m'], 'v2', j['kich_thuoc_v2_m'], 'chưa thay', chua, sum(tm.values()), flush=True)

if __name__ == '__main__':
    import nen
    a = sys.argv[sys.argv.index('--') + 1:]; fast = 'kiem' if '--kiem' in a else 'xem' if '--xem' in a else '--nhanh' in a
    for ma in [x for x in a if x.startswith('DAOCU-')]:
        n = int(ma[-3:]); mod = importlib.import_module(f'lo_{(n - 1) // 10 * 10 + 1:03d}')
        try:
            for ct in ((1.0, .8, .66, .54, .44) if not he.environ.get("XEM_CT") else (float(he.environ["XEM_CT"]),)):  # tự hạ chi tiết tới khi lọt trần tam giác
                nen.Luoi.ct = ct; D = nen.DaoCu(ma); kw = getattr(mod, f'd{n:03d}')(D) or {}; bpy.context.view_layer.update()
                if D.tri() <= 19900: break
            D.ct = nen.Luoi.ct; D.xong(fast, **kw)
        except Exception as e:
            import traceback; traceback.print_exc(); print('V2_LOI', ma, repr(e)[:200], flush=True)
