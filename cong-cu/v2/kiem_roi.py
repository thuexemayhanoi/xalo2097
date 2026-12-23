"""Dò bộ phận treo rời, đáy lơ lửng, chữ nổi khỏi mặt trong lưới đã dựng. Gọi từ bộ dựng (--kiem) hoặc:
blender -b --factory-startup -P cong-cu/v2/kiem_roi.py -- tệp.blend ..."""
import bpy, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def dao(objs, dg=None):
    """Tách từng mảnh lưới liền nhau: (tên object, đỉnh, mặt)."""
    dg = dg or bpy.context.evaluated_depsgraph_get(); R = []
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT') or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh()
        if me is None or not me.polygons: e.to_mesh_clear(); continue
        V = [o.matrix_world @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); cha = list(range(len(V)))
        def tim(i):
            while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
            return i
        for f in F:
            a = tim(f[0])
            for j in f[1:]: b = tim(j); cha[b] = a if b != a else cha[b]
        nh = {}
        for f in F: nh.setdefault(tim(f[0]), []).append(f)
        for r, G in nh.items(): ix = sorted({i for f in G for i in f}); mp = {v: k for k, v in enumerate(ix)}; R.append((o.name, [V[i] for i in ix], [tuple(mp[i] for i in f) for f in G]))
    return R

def ho(objs, tol=None, dat=0.0, dg=None):
    """Trả về (số cụm rời, [(tên, khoảng hở mm, cỡ mm, tâm)], đáy mm). Mảnh chạm nhau hoặc hở <= tol được coi là liền."""
    M = dao(objs, dg)
    if not M: return 0, [], 0
    lo = np.array([[min(v[i] for v in V) for i in range(3)] for _, V, _ in M]); hi = np.array([[max(v[i] for v in V) for i in range(3)] for _, V, _ in M]); D = float(np.linalg.norm(hi.max(0) - lo.min(0))); tol = tol or max(.0006, min(.004, D * .0011)); B = [BVHTree.FromPolygons(V, F, epsilon=0) for _, V, F in M]; n = len(M); cha = list(range(n))
    def tim(i):
        while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
        return i
    def kc(i, j, lim):
        a, b = (i, j) if len(M[i][1]) <= len(M[j][1]) else (j, i); best = lim
        if B[a].overlap(B[b]): return 0.0
        for x, y in ((a, b), (b, a)):
            V = M[x][1]; st = max(1, len(V) // 400)
            for v in V[::st]:
                if any(v[k] < lo[y][k] - best or v[k] > hi[y][k] + best for k in range(3)): continue
                q = B[y].find_nearest(v, best)
                if q[0] is not None and q[3] < best: best = q[3]
                if best <= tol: return best
            p = B[y].ray_cast(V[0], Vector((.013, .021, 1)).normalized())  # nằm lọt bên trong
            if p[0] is not None and p[1].dot(Vector((.013, .021, 1))) > 0 and all(lo[y][k] < V[0][k] < hi[y][k] for k in range(3)): return 0.0
        return best
    for i in range(n):
        ov = np.all((lo <= hi[i] + tol) & (hi >= lo[i] - tol), 1)
        for j in np.nonzero(ov)[0]:
            j = int(j)
            if j <= i or tim(i) == tim(j): continue
            if kc(i, j, tol * 1.01) <= tol: cha[tim(j)] = tim(i)
    C = {}
    for i in range(n): C.setdefault(tim(i), []).append(i)
    day = float(lo[:, 2].min()); K = sorted(C.values(), key=lambda c: -max(float(np.prod(hi[i] - lo[i] + 1e-4)) for i in c)); R = []
    for c in K if len(K) > 1 else []:
        zc = min(lo[i][2] for i in c)
        if zc <= dat + tol: continue  # tự đứng trên đất; cụm lớn nhất mà không chạm đất cũng phải báo
        best = 9e9; oth = [j for k in K if k is not c for j in k]
        for i in c[:6]:
            for j in oth:
                g = float(np.linalg.norm(np.maximum(0, np.maximum(lo[i] - hi[j], lo[j] - hi[i]))))
                if g < best: best = min(best, max(g, kc(i, j, min(best, 1.0)))) if g < 1 else best
        a, b = np.min([lo[i] for i in c], 0), np.max([hi[i] for i in c], 0); R.append((sorted({M[i][0] for i in c})[:3], round(best * 1000, 2), round(float(np.linalg.norm(b - a)) * 1000, 1), [round(float(q), 3) for q in (a + b) / 2]))
    return len(K), sorted(R, key=lambda r: -r[1]), round(day * 1000, 2)

ROI_XUONG = ('la_kho', 'rom', 'co_moc', 'de_san_khau', 'vo_bang', 'manh_vo')  # mảnh rời thật: rơi thẳng xuống mặt bên dưới
BAY = ('hat_sang',)  # hạt bay có chủ ý

def khep(objs, gioi_han=None, bo=(), thanh=None, ha=None):
    """Ép mảnh hở nhỏ sát vào mặt gần nhất và hạ đáy về mặt đất, chỉ sửa lưới, giữ nguyên gốc và vị trí object. Trả về danh sách đã khép."""
    da = []; O = [o for o in objs if o.type == 'MESH' and not o.hide_render and not o.modifiers and not any(k in o.name for k in tuple(bo) + BAY)]
    if not O: return da
    P = np.array([list(o.matrix_world @ Vector(c)) for o in O for c in o.bound_box]); D = float(np.linalg.norm(P.max(0) - P.min(0))); lim = gioi_han or min(.020, D * .035); tol = max(.0006, min(.004, D * .0011)); cu = 0
    zs = min((o.matrix_world @ v.co).z for o in objs if o.type == 'MESH' and not o.hide_render for v in o.data.vertices)
    if .0002 < zs < (ha or max(.008, D * .02)):
        for o in O:
            if o.data.users > 1: o.data = o.data.copy()
        for me in {o.data for o in O}:
            o = next(q for q in O if q.data is me); d = o.matrix_world.to_3x3().inverted() @ Vector((0, 0, -zs)); me.vertices.foreach_set('co', (np.array([v.co for v in me.vertices]) + np.array(d)).ravel()); me.update()
        da.append(('đáy', round(zs * 1000, 2)))
    bpy.context.view_layer.update()
    M = []  # (object, chỉ số đỉnh, đỉnh thế giới, mặt)
    for o in O:
        me = o.data; n = len(me.vertices)
        if not n or not me.polygons: continue
        cha = list(range(n))
        def tim(i):
            while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
            return i
        for q in me.polygons:
            f = q.vertices; a = tim(f[0])
            for j in f[1:]: b = tim(j); cha[b] = a if b != a else cha[b]
        nh = {}
        for q in me.polygons: nh.setdefault(tim(q.vertices[0]), []).append(tuple(q.vertices))
        for G in nh.values(): ix = sorted({i for f in G for i in f}); mp = {v: k for k, v in enumerate(ix)}; M.append([o, ix, [o.matrix_world @ me.vertices[i].co for i in ix], [tuple(mp[i] for i in f) for f in G]])
    for ten, V, F in dao([o for o in objs if o.type in ('CURVE', 'FONT') or (o.type == 'MESH' and o.modifiers)]): M.append([bpy.data.objects[ten], None, V, F])  # chỉ làm mốc
    lan = 0; cuoi = False
    while lan < 6:
        lan += 1
        lo = np.array([np.min([list(v) for v in m[2]], 0) for m in M]); hi = np.array([np.max([list(v) for v in m[2]], 0) for m in M]); B = [BVHTree.FromPolygons(m[2], m[3]) for m in M]; n = len(M); cha = list(range(n))
        def tim(i):
            while cha[i] != i: cha[i] = cha[cha[i]]; i = cha[i]
            return i
        def gan(i, j, best):
            """(khoảng cách, véc tơ đưa i tới j)"""
            r = (best, None)
            for x, y, dau in ((i, j, 1), (j, i, -1)):
                V = M[x][2]; st = max(1, len(V) // 400)
                for v in V[::st]:
                    if any(v[k] < lo[y][k] - r[0] or v[k] > hi[y][k] + r[0] for k in range(3)): continue
                    q = B[y].find_nearest(v, r[0])
                    if q[0] is not None and q[3] < r[0]: r = (q[3], (q[0] - v) * dau)
            return r
        hg = Vector((.013, .021, 1)).normalized()
        def cham(i, j):
            if B[i].overlap(B[j]): return True
            for x, y in ((i, j), (j, i)):
                v = M[x][2][0]
                if all(lo[y][k] < v[k] < hi[y][k] for k in range(3)):
                    q = B[y].ray_cast(v, hg)
                    if q[0] is not None and q[1].dot(hg) > 0: return True
            return gan(i, j, tol)[1] is not None
        for i in range(n):
            for j in np.nonzero(np.all((lo <= hi[i] + tol) & (hi >= lo[i] - tol), 1))[0]:
                j = int(j)
                if j > i and tim(i) != tim(j) and cham(i, j): cha[tim(j)] = tim(i)
        C = {}
        for i in range(n): C.setdefault(tim(i), []).append(i)
        K = sorted(C.values(), key=lambda c: -max(float(np.prod(hi[i] - lo[i] + 1e-4)) for i in c)); goc = set(K[0]); doi = 0
        for c in K[1:]:
            if min(lo[i][2] for i in c) <= tol: goc |= set(c)
        if cuoi:  # chỗ hở lớn: mảnh vụn thì rơi, bộ phận thì thêm chân nối
            for c in K[1:]:
                if min(lo[i][2] for i in c) <= tol: continue
                ten = M[c[0]][0].name; cs = set(c)
                if any(k in ten for k in ROI_XUONG) and not any(M[i][1] is None for i in c):
                    best = min(lo[i][2] for i in c)
                    for i in c:
                        V = M[i][2]
                        for v in V[::max(1, len(V) // 40)]:
                            for j in np.nonzero((lo[:, 0] <= v.x) & (hi[:, 0] >= v.x) & (lo[:, 1] <= v.y) & (hi[:, 1] >= v.y) & (lo[:, 2] <= v.z))[0]:
                                if int(j) in cs: continue
                                q = B[int(j)].ray_cast(v, Vector((0, 0, -1)), best)
                                if q[0] is not None: best = min(best, q[3])
                    d = Vector((0, 0, -best - tol * .2)); da.append((ten, round(best * 1000, 2)))
                    for i in c:
                        o = M[i][0]
                        if o.data.users > 1: o.data = o.data.copy()
                        dl = o.matrix_world.to_3x3().inverted() @ d
                        for k in M[i][1]: o.data.vertices[k].co += dl
                    continue
                r = (min(.6, D * .25), None, None, None)
                for i in c:
                    for j in range(n):
                        if j in cs or any(lo[j][k] > hi[i][k] + r[0] or hi[j][k] < lo[i][k] - r[0] for k in range(3)): continue
                        for x, y, dau in ((i, j, 1), (j, i, -1)):
                            V = M[x][2]
                            for v in V[::max(1, len(V) // 400)]:
                                if any(v[k] < lo[y][k] - r[0] or v[k] > hi[y][k] + r[0] for k in range(3)): continue
                                q = B[y].find_nearest(v, r[0])
                                if q[0] is not None and q[3] < r[0]: r = (q[3], v.copy(), q[0].copy(), M[i][0])
                if r[1] is not None and thanh is not None: co = float(np.linalg.norm(np.max([hi[i] for i in c], 0) - np.min([lo[i] for i in c], 0))); thanh.append((r[1], r[2], min(max(.0012, r[0] * .12), .012, co * .12), r[3])); da.append((ten + ' +chân nối', round(r[0] * 1000, 2)))
            break
        for c in K[1:]:
            if min(lo[i][2] for i in c) <= tol or any(M[i][1] is None for i in c): continue
            r = (lim, None); cs = set(c)
            for i in c:
                for j in np.nonzero(np.all((lo <= hi[i] + r[0]) & (hi >= lo[i] - r[0]), 1))[0]:
                    if int(j) not in cs: q = gan(i, int(j), r[0]); r = q if q[1] is not None else r
            if r[1] is None: continue
            d = r[1] * max(0, 1 - tol * .35 / r[1].length) if r[1].length > 1e-7 else Vector((0, 0, 0)); doi += 1; da.append((M[c[0]][0].name, round(r[0] * 1000, 2)))
            for i in c:
                o = M[i][0]
                if o.data.users > 1:
                    o.data = o.data.copy()
                dl = o.matrix_world.to_3x3().inverted() @ d
                for k in M[i][1]: o.data.vertices[k].co += dl
                M[i][2] = [v + d for v in M[i][2]]
        if not doi or lan >= 5: cuoi = True
    for o in O: o.data.update()
    bpy.context.view_layer.update(); return da

if __name__ == '__main__':
    for f in sys.argv[sys.argv.index('--') + 1:]:
        bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); O = [o for o in bpy.context.scene.objects if not any(k in o.name for k in ('phong_nen', '_v2_', 'san_'))]; k, r, d = ho(O); print('ROI', f.split('/')[-1], 'cụm', k, 'đáy', d, r[:8], flush=True)
