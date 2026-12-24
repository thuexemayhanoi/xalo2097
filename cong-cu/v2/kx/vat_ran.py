"""Vật rắn va chạm thật (bộ giải Bullet có sẵn trong Blender) và phép cắt mảnh Voronoi; kết quả ghi thành một lưới chung."""
import math, random, bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector

def cat_kinh(w, h, tam, n, seed, day=.006):
    """Tấm kính w×h trong mặt xz bị cắt thành ô Voronoi dày quanh điểm va tam (tọa độ xz)."""
    g = random.Random(seed); P = []
    for i in range(n): r = .035 * (1.9 * max(w, h) / .035) ** (i / n); a = g.uniform(0, math.tau); P.append((tam[0] + r * math.cos(a) * g.uniform(.8, 1.2), tam[1] + r * math.sin(a) * g.uniform(.8, 1.2)))
    P = [p for p in P if -w / 2 < p[0] < w / 2 and -h / 2 < p[1] < h / 2]; M = []
    for i, p in enumerate(P):
        Q = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        for j in sorted(range(len(P)), key=lambda j: (P[j][0] - p[0]) ** 2 + (P[j][1] - p[1]) ** 2)[1:26]:
            q = P[j]; nx, ny = q[0] - p[0], q[1] - p[1]; c = (q[0] ** 2 - p[0] ** 2 + q[1] ** 2 - p[1] ** 2) / 2; K = []
            for a, b in zip(Q, Q[1:] + Q[:1]):
                da, db = a[0] * nx + a[1] * ny - c, b[0] * nx + b[1] * ny - c
                if da <= 0: K.append(a)
                if da * db < 0: t = da / (da - db); K.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            Q = K
            if len(Q) < 3: break
        if len(Q) < 3: continue
        A = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) / 2
        if abs(A) < 6e-6: continue
        cx, cz = np.mean(Q, 0); n_ = len(Q); V = [(x - cx, y, z - cz) for y in (-day / 2, day / 2) for x, z in Q]; F = [tuple(range(n_)), tuple(reversed(range(n_, 2 * n_)))] + [(k, k + n_, (k + 1) % n_ + n_, (k + 1) % n_) for k in range(n_)]; M.append(dict(V=np.array(V), F=F, c=np.array((cx, 0, cz)), m=abs(A) * day * 2500, r=math.hypot(cx - tam[0], cz - tam[1])))
    return M

def cat_khoi(lo, hi, n, seed, lech=.0):
    """Khối hộp bị cắt thành mảnh Voronoi ba chiều."""
    g = random.Random(seed); lo, hi = Vector(lo), Vector(hi); d = hi - lo; P = [Vector([lo[k] + d[k] * g.random() for k in range(3)]) for _ in range(n)]; M = []
    for p in P:
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*d, 1)))
        for q in sorted(P, key=lambda q: (q - p).length_squared)[1:16]:
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(p + q) / 2, plane_no=(q - p).normalized(), clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
            if e: bmesh.ops.edgeloop_fill(bm, edges=e)
            if not bm.verts: break
        if len(bm.verts) < 4: bm.free(); continue
        bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = [tuple(v.index for v in f.verts) for f in bm.faces]; m = abs(bm.calc_volume()); bm.free(); c = V.mean(0)
        if m < 1e-6: continue
        M.append(dict(V=V - c, F=F, c=c, m=m * 2300))
    return M

def chay(manh, tinh, F=120, day_=None, buoc=10):
    """manh: [{V, F, c, m, v, w, t}] mảnh rời: đứng yên tới khung t rồi mang vận tốc v (m/s), quay w (rad/s). tinh: [(tâm, kích thước, góc xoay)] hộp đứng yên. Trả về vị trí và ma trận quay mỗi khung."""
    cu = bpy.context.window.scene if bpy.context.window else bpy.context.scene; sc = bpy.data.scenes.new('tam_vat_ran'); bpy.context.window.scene = sc; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = F; bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; C = bpy.data.collections.new('tam_ran'); rw.collection = C; sc.collection.children.link(C); rw.substeps_per_frame = buoc; rw.solver_iterations = 12; rw.point_cache.frame_end = F; X = []; tam = []
    def them(V, Fc, loc, rot, kieu, m=1.0):
        me = bpy.data.meshes.new('tam'); me.from_pydata([tuple(map(float, v)) for v in V], [], Fc); o = bpy.data.objects.new('tam', me); C.objects.link(o); o.location = loc; o.rotation_euler = rot; tam.append(o); r = o.rigid_body
        if r is None: bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); r = o.rigid_body
        r.type = kieu; r.collision_shape = 'CONVEX_HULL'; r.mass = max(.002, m); r.friction = .62; r.restitution = .14; r.use_margin = True; r.collision_margin = .0006; r.linear_damping = .03; r.angular_damping = .12; return o
    hop = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); hF = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    for c, k, r in tinh: them(hop * np.array(k), hF, c, r, 'PASSIVE')
    for q in manh:
        o = them(q['V'] * .965, q['F'], q['c'], (0, 0, 0), 'ACTIVE', q['m']); X.append(o); t = int(q.get('t', 1)); v = np.array(q.get('v', (0, 0, 0))) / 24; w = np.array(q.get('w', (0, 0, 0))) / 24; r = o.rigid_body; o.keyframe_insert('location', frame=t); o.keyframe_insert('rotation_euler', frame=t); o.location = Vector(q['c']) + Vector(v * 2); o.rotation_euler = tuple(w * 2); o.keyframe_insert('location', frame=t + 2); o.keyframe_insert('rotation_euler', frame=t + 2)
        for fc in o.animation_data.action.fcurves:
            for kf in fc.keyframe_points: kf.interpolation = 'LINEAR'
        r.kinematic = True; r.keyframe_insert('kinematic', frame=t + 1); r.kinematic = False; r.keyframe_insert('kinematic', frame=t + 2)
    P = np.zeros((F, len(X), 3)); Q = np.zeros((F, len(X), 3, 3))
    for f in range(1, F + 1):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for i, o in enumerate(X): m = o.evaluated_get(dg).matrix_world; P[f - 1, i] = m.translation; Q[f - 1, i] = np.array(m.to_3x3())
    bpy.ops.rigidbody.world_remove(); [bpy.data.objects.remove(o) for o in tam]; bpy.context.window.scene = cu; bpy.data.scenes.remove(sc); bpy.data.collections.remove(C); return P, Q

def giu_xuong(manh, P, Q, nguong=.085):
    """Bộ giải đôi khi hất mảnh chồng nhau bay ngược lên. Mảnh nào vọt lên quá nhanh thì cho rơi tự do từ lúc đó tới mặt đống đổ nát."""
    P, Q = P.copy(), Q.copy(); n = 0; cuoi = P[-1].copy(); xau = [i for i in range(len(manh)) if (np.diff(P[:, i, 2]) > nguong).any() or P[:, i, 2].max() > manh[i]['c'][2] + .35]; tot = np.array([i for i in range(len(manh)) if i not in set(xau)])
    for i in xau:
        dz = np.diff(P[:, i, 2]); f0 = int(np.argmax(dz > nguong)) if (dz > nguong).any() else int(np.argmax(P[:, i, 2] > manh[i]['c'][2] + .35)); f0 = max(1, f0); v = P[f0, i] - P[f0 - 1, i]; v = np.clip(v, (-.10, -.12, -.25), (.10, .06, .02)); p = P[f0, i].copy(); p[2] = min(p[2], manh[i]['c'][2]); r = max(.05, float(np.abs(manh[i]['V']).max(0).min())); nam = False; n += 1; q0 = Q[f0, i].copy()
        for f in range(f0 + 1, len(P)):
            if not nam:
                v[2] -= 9.81 / 576; p = p + v; k = np.hypot(cuoi[tot, 0] - p[0], cuoi[tot, 1] - p[1]) < .45; day = max(r, float(cuoi[tot][k, 2].max()) + r * .8 if k.any() else r)
                if p[2] <= day: p[2] = day; nam = True
            P[f, i] = p; Q[f, i] = q0
    return P, Q, n

def va_cham(manh, P, toi_thieu=1.6):
    """Tìm lúc mảnh đang rơi bị hãm đột ngột: trả [khung, x, y, z, năng lượng J, 0], gộp các chỗ gần nhau."""
    V = np.diff(P[:, :, 2], axis=0) * 24; O = {}
    for i, q in enumerate(manh):
        z = V[:, i]
        for f in range(1, len(z)):
            if z[f - 1] < -toi_thieu and z[f] - z[f - 1] > .45 * -z[f - 1]:
                x, y, h = P[f, i]; k = (f // 3, round(x / 1.1), round(y / 1.1), round(h / 1.4)); e = .5 * q['m'] * z[f - 1] ** 2; O.setdefault(k, []).append((f + 1, x, y, h, e))
    return [[round(min(a[0] for a in L)), *[round(float(sum(a[j] * a[4] for a in L) / sum(a[4] for a in L)), 3) for j in (1, 2, 3)], round(float(sum(a[4] for a in L)), 1), 0] for L in O.values()]

def dat(D, k, ten, manh, P, Q, vl, hien=1):
    """Đưa kết quả va chạm vào cảnh thành một vật duy nhất."""
    import hat_gn as hg
    T = []; b = 0; V = np.concatenate([q['V'] for q in manh]); I = np.concatenate([np.full(len(q['V']), i) for i, q in enumerate(manh)]); QQ = [hg.q_mat(M) for M in Q]
    for q in manh: T += [tuple(b + i for i in f) for f in q['F']]; b += len(q['V'])
    if not isinstance(hien, int): H_ = np.array(hien, float); return D.manh(k, ten, V, I, T, lambda f: (P[f - 1], QQ[f - 1], np.where(f >= H_, 1.0, 1e-4)), vl)   # mỗi mảnh hiện ở khung riêng
    return D.manh(k, ten, V, I, T, lambda f: (P[f - 1], QQ[f - 1], 1.0 if f >= hien else 1e-4), vl)
