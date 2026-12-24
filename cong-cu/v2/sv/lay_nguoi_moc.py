"""Đóng băng Khải (NGUOI-001 V2) ở khung 1 thành lưới tĩnh nhẹ, chỉ làm mốc so cỡ cạnh sinh vật. Kết quả: nguoi_moc.npz"""
import bpy, numpy as np
from pathlib import Path
H = Path(__file__).resolve().parent; f = next((H.parents[2] / 'tai-san/NGUOI').glob('NGUOI-001-*')) / 'v2/NGUOI-001.blend'; bpy.ops.wm.open_mainfile(filepath=str(f)); bpy.context.scene.frame_set(1); dg = bpy.context.evaluated_depsgraph_get(); V, F, M = [], [], []; n = 0
for o in bpy.data.objects:
    t = o.name; k = 0 if t == 'NGUOI-001 Khải' else 1 if 'worksuit' in t else 2 if 'shoes' in t else 3 if 'short04' in t else 4 if 'scarf' in t and o.type == 'MESH' else 5 if t.endswith('high-poly') else None
    if k is None or o.type != 'MESH': continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); q = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(q)
    if len(me.polygons) > 3000: m = q.modifiers.new('d', 'DECIMATE'); m.ratio = .45; dg2 = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(q.evaluated_get(dg2))
    me.calc_loop_triangles(); V.append(np.array([o.matrix_world @ v.co for v in me.vertices], np.float32)); T = np.array([t.vertices[:] for t in me.loop_triangles], np.int32); F.append(T + n); M.append(np.full(len(T), k, np.int8)); n += len(me.vertices); dg = bpy.context.evaluated_depsgraph_get()
np.savez_compressed(H / 'nguoi_moc.npz', v=np.concatenate(V).astype(np.float16), f=np.concatenate(F), m=np.concatenate(M)); print('MOC', n, sum(map(len, F)))
