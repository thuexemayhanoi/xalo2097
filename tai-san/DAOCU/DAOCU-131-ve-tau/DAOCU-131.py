"""DAOCU-131 vé tàu, bản V1 dựng lại: blender -b --factory-startup -P tai-san/DAOCU/DAOCU-131-ve-tau/DAOCU-131.py
Vé giấy nằm hẳn trên mặt sàn (đáy z = 0), dùng cùng bàn chụp V1 của nhóm đạo cụ."""
import bpy, math, sys, time, resource, json
from pathlib import Path
from mathutils import Vector
D = Path(__file__).resolve().parent; t0 = time.monotonic(); bpy.ops.wm.open_mainfile(filepath=str(next(D.parent.glob('DAOCU-118-*/DAOCU-118.blend'))), load_ui=False); sc = bpy.context.scene
font = next(o.data.font for o in sc.objects if o.type == 'FONT'); col = next(o for o in sc.objects if o.name.startswith('DAOCU-118_vo_khoa')).users_collection[0]
cu = [o for o in sc.objects if o.name.startswith('DAOCU-118_') and o.type in ('MESH', 'CURVE', 'FONT') and not any(k in o.name for k in ('san_preview', 'root'))]
for o in cu: bpy.data.objects.remove(o)
def mat(ten, c, r=.9):
    m = bpy.data.materials.new(f'DAOCU-131_{ten}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
giay, muc, do = mat('giay_ve', (.60, .48, .28)), mat('muc_xanh', (.025, .085, .10)), mat('muc_do', (.36, .05, .03))
def luoi(ten, v, f, m): me = bpy.data.meshes.new(f'DAOCU-131_{ten}'); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(f'DAOCU-131_{ten}', me); col.objects.link(o); return o
def tam(ten, x0, x1, y0, y1, h, m):
    n = 24; z = lambda x, y: .0006 + .006 * max(0, (x - .055) / .035) ** 2 * (1 + .5 * y / .04); V = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / 6, max(0, z(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / 6) + e)) for e in (0, h) for j in range(7) for i in range(n + 1)]; w = n + 1; k = 7 * w
    F = [(j * w + i, (j + 1) * w + i, (j + 1) * w + i + 1, j * w + i + 1) for j in range(6) for i in range(n)]; F += [tuple(k + q for q in f[::-1]) for f in F]; F += [(i, i + 1, k + i + 1, k + i) for i in range(n)] + [(6 * w + i + 1, 6 * w + i, k + 6 * w + i, k + 6 * w + i + 1) for i in range(n)] + [((j + 1) * w, j * w, k + j * w, k + (j + 1) * w) for j in range(6)] + [(j * w + n, (j + 1) * w + n, k + (j + 1) * w + n, k + j * w + n) for j in range(6)]; return luoi(ten, V, F, m)
o = tam('ve_giay', -.052, .090, -.040, .040, .0010, giay); 
for v in o.data.vertices: v.co.z -= 0
c = tam('cuong_ve', -.090, -.0535, -.040, .040, .0010, giay)
for i, (x0, y0, x1, y1) in enumerate(((-.046, .0335, .050, .0350), (-.046, -.0350, .050, -.0335))): luoi(f'vach_ve_{i}', [(x0, y0, .0021), (x1, y0, .0021), (x1, y1, .0021), (x0, y1, .0021)], [(0, 1, 2, 3)], do)
def chu(ten, t, s, x, y, m, rot=0):
    d = bpy.data.curves.new(f'DAOCU-131_{ten}', 'FONT'); d.body = t; d.size = s; d.font = font; d.align_x = 'CENTER'; d.align_y = 'CENTER'; d.materials.append(m); q = bpy.data.objects.new(f'DAOCU-131_{ten}', d); q.location = (x, y, .0022); q.rotation_euler = (0, 0, rot); col.objects.link(q)
chu('ten_ve', 'VÉ TÀU', .0200, .000, .0200, muc); chu('tuyen', 'GA HẦM 9 – GA CUỐI', .0085, .002, .0035, muc); chu('ghe', 'TOA 9 · GHẾ 27', .0085, .000, -.0105, muc); chu('so_ve', 'SỐ 2097', .0085, .000, -.0245, do); chu('cuong_chu', 'CUỐNG', .0100, -.0720, 0, muc, math.pi / 2)
for bo in (bpy.data.objects, bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights, bpy.data.collections, bpy.data.worlds):
    for q in bo: q.name = q.name.replace('DAOCU-118', 'DAOCU-131')
sc.name = sc.name.replace('DAOCU-118', 'DAOCU-131'); bpy.context.view_layer.update(); M = [q for q in sc.objects if q.name.startswith('DAOCU-131_') and q.type in ('MESH', 'FONT') and 'san_preview' not in q.name]
P = [q.matrix_world @ Vector(b) for q in M for b in q.bound_box]; lo = Vector(map(min, zip(*P))); hi = Vector(map(max, zip(*P))); cam = sc.camera; tg = (lo + hi) / 2; cam.data.clip_start = .001; d = Vector((.45, -.85, .95)).normalized(); s = (hi - lo).x
if cam.data.type == 'ORTHO': cam.data.ortho_scale = s * 1.45; cam.location = tg + d * 2
else: cam.location = tg + d * s * 1.35 * cam.data.lens / cam.data.sensor_width * 1.0
cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100; sc.render.engine = 'CYCLES'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1
bpy.ops.wm.save_as_mainfile(filepath=str(D / 'DAOCU-131.blend'), compress=True); sc.render.filepath = str(D / 'preview.png'); bpy.ops.render.render(write_still=True)
tri = sum(len(p.vertices) - 2 for q in M if q.type == 'MESH' for p in q.data.polygons); print('V1_131', dict(giay=round(time.monotonic() - t0, 1), ram_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), tam_giac=tri, kich_thuoc=[round(x, 4) for x in hi - lo], day=round(lo.z, 4)))
