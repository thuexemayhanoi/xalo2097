"""VL-048 đất Mặt Trăng, bản V1 dựng lại: blender -b --factory-startup -P tai-san/VL/VL-048-dat-mat-trang/VL-048.py
Dùng cùng bàn mẫu V1 của nhóm Tự nhiên (quả cầu, tấm phẳng, tấm 50 m), shader thủ tục trong cong-cu/v2/vl/tu_nhien.py."""
import bpy, sys, json, random, time, resource
from pathlib import Path
D = Path(__file__).resolve().parent; ROOT = D.parents[2]; sys.path.insert(0, str(ROOT / 'cong-cu/v2/vl')); sys.dont_write_bytecode = True
import nut, tu_nhien
t0 = time.monotonic(); bpy.ops.wm.open_mainfile(filepath=str(next(D.parent.glob('VL-047-*/VL-047.blend'))), load_ui=False); sc = bpy.context.scene
for o in [o for o in sc.objects if 'mieng_vo' in o.name]: bpy.data.objects.remove(o)
P = [('Do_ban', .1, 0, 1), ('Do_xuoc', .25, 0, 1), ('Do_gi', .1, 0, 1), ('Ti_le', 1, .1, 10), ('Hat_giong', 0, 0, 100)]
g = tu_nhien.v048(nut.Shader('VL-048', P))
for c in (bpy.data.objects, bpy.data.materials, bpy.data.meshes, bpy.data.cameras, bpy.data.lights, bpy.data.collections, bpy.data.worlds):
    for q in c: q.name = q.name.replace('VL-047', 'VL-048').replace('mat_bun_bien_reu', 'mat_phang')
m = {k: next(q for q in bpy.data.materials if q.name.endswith(k)) for k in ('mau_sach', 'mau_ban')}
nut.attach(m['mau_sach'], g, dict(Do_ban=.1, Do_xuoc=.1, Do_gi=.2, Ti_le=.16)); nut.attach(m['mau_ban'], g, dict(Do_ban=.4, Do_xuoc=.4, Do_gi=.65, Ti_le=.16))
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.render.resolution_percentage = 100; sc.render.filepath = str(D / 'preview.png'); bpy.ops.render.render(write_still=True); sc.render.filepath = '//preview.png'
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(D / 'VL-048.blend'), compress=True)
print('V1_VL048', round(time.monotonic() - t0, 1), round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), [q.name for q in bpy.data.materials], flush=True)
