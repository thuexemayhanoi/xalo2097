"""Rà mảnh rời: đo khe hở nhỏ nhất từ từng vật tới các vật khác, lúc đứng yên và lúc khớp chạy. RA=1 kèm --kiem."""
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def ra(D, N=24, khung=(1, 7, 13, 19)):
    D.khoa(N); sc = D.sc; O = [o for o in D.v1 + D.new if o.type in ('MESH', 'CURVE') and not o.hide_render]; co = {}; K = {}
    khop = {e.name for e, _, _ in D.khop}
    for o in O:
        q = o.parent
        while q and q.name not in khop: q = q.parent
        co[o.name] = q.name[8:] if q else None
    for f in khung:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); T, V, B = {}, {}, {}
        for o in O:
            e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world; v = [mw @ p.co for p in me.vertices]; 
            if not v or not len(me.polygons): e.to_mesh_clear(); continue
            T[o.name] = BVHTree.FromPolygons(v, [tuple(p.vertices) for p in me.polygons]); V[o.name] = v; a = np.array(v); B[o.name] = (a.min(0), a.max(0)); e.to_mesh_clear()
        for n, v in V.items():
            m = 9.; ai = None; mau = v[::max(1, len(v) // 500)]
            for k in T:
                if k == n: continue
                d = np.maximum(0, np.maximum(B[n][0] - B[k][1], B[k][0] - B[n][1])); d = float(np.linalg.norm(d))
                if d >= m: continue
                g = min((T[k].find_nearest(p, m)[3] or 9.) if T[k].find_nearest(p, m)[0] else 9. for p in mau)
                if g > .004:   # vật to phẳng ít đỉnh: đo ngược lại
                    g = min(g, min((T[n].find_nearest(p, m)[3] if T[n].find_nearest(p, m)[0] else 9.) for p in V[k][::max(1, len(V[k]) // 500)]))
                if g < m: m, ai = g, k
                if m < .003: break
            K.setdefault(n, []).append((round(m * 100, 1), ai))
    s = max(D.size0[1] - D.size0[0]); ng = max(1.2, s * .9)   # cm
    for n, x in sorted(K.items(), key=lambda t: -max(q[0] for q in t[1])):
        if max(q[0] for q in x) > ng: print('V2_ROI', D.ma, n[8:], 'khe cm', [q[0] for q in x], 'gần', (x[0][1] or '')[8:], '| khớp', co[n], flush=True)
    print('V2_YEN', D.ma, [n[8:] for n, k in co.items() if not k][:40], '| khớp', [k[13:] for k in sorted(khop)][:24], flush=True)
