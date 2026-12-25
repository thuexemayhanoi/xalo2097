"""Kiểm vật xếp thêm có xuyên vào bối cảnh hoặc vào nhau: blender -b canh.blend -P va_cham.py -- [buoc_khung]. So hộp bao từng mảnh, sai số 6 cm."""
import bpy, sys
from mathutils import Vector
sc = bpy.context.scene; B = int(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 1 else 12
def goc(o):
    while o: 
        if o.name.startswith('dat_'): return o.name
        o = o.parent
kq = {}
F = range(sc.frame_start, sc.frame_end + 1, B) if any(o.get('dong') and o.type != 'EMPTY' for o in sc.objects) else [sc.frame_start]
for f in F:
    sc.frame_set(f); G = {}
    for i in bpy.context.evaluated_depsgraph_get().object_instances:
        o = i.object
        if o.type != 'MESH' or not len(o.data.vertices): continue
        P = [i.matrix_world @ Vector(c) for c in o.bound_box]; a = [min(p[k] for p in P) for k in range(3)]; b = [max(p[k] for p in P) for k in range(3)]
        if any(x in o.name for x in ('luong_nang', 'suong', 'khoi_mo')): continue  # vệt sáng, sương: không phải vật rắn
        if max(b[0] - a[0], b[1] - a[1]) > 12 or b[2] < .15: continue
        g = goc(i.parent.original if i.is_instance else o.original) or 'nen'; ten = o.name.split('.')[0]; G.setdefault(g, []).append((a, b, ten))
    for g in [g for g in G if g != 'nen']:
        for h in G:
            if h == g or (h != 'nen' and h < g): continue
            for a, b, m in G[g]:
                for c, d, n in G[h]:
                    s = [min(b[k], d[k]) - max(a[k], c[k]) for k in range(3)]
                    if min(s) > .06: x = kq.setdefault((g, n.split('_')[0] if h == 'nen' else h), [f, 0, m, n]); x[1] += 1
print('VA_CHAM', len(kq))
for (g, n), x in sorted(kq.items(), key=lambda t: -t[1][1])[:15]: print('VA', g, 'và', n, '| khung', x[0], '| số cặp mảnh', x[1], '|', x[2], '~', x[3])
