"""Nước thật bằng Mantaflow (có sẵn trong Blender): nướng ở thư mục tạm, đổi thành trường khoảng cách 8 bit rồi ghi .npz gọn.
blender -b --factory-startup -P nuoc_mf.py -- KX-020 a <ra.npz>"""
import bpy, sys, math, json, time, tempfile, shutil
import numpy as np
import pyopenvdb as vdb
from mathutils import Vector

def hop(ten, c, k, rot=(0, 0, 0)): bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.name = ten; o.scale = k; return o
def long_(o, kieu, vai, **k):
    m = o.modifiers.new('f', 'FLUID'); m.fluid_type = kieu; q = m.domain_settings if kieu == 'DOMAIN' else m.flow_settings if kieu == 'FLOW' else m.effector_settings
    for a, b in k.items(): setattr(q, a, b)
    return q
def san_khau(c, k, res, tam, F=120):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = F; d = hop('mien', c, k); q = long_(d, 'DOMAIN', 0, domain_type='LIQUID', resolution_max=res, cache_directory=tam, cache_type='ALL', cache_frame_start=1, cache_frame_end=F, use_mesh=True, mesh_scale=1, use_adaptive_timesteps=True, cfl_condition=3.0, use_viscosity=False); q.time_scale = 1.0; [setattr(q, f'use_collision_border_{a}', a == 'bottom') for a in ('front', 'back', 'right', 'left', 'top', 'bottom')]; q.mesh_concave_upper = 3.0; q.mesh_concave_lower = .4; q.mesh_smoothen_pos = 1; q.mesh_smoothen_neg = 1; return sc, d, q

def kx020(bt, tam):
    if bt == 'a':  # quả tạ rơi vào vũng nước sâu 9 cm: vành nước dựng lên, tia văng, sóng tròn
        sc, d, q = san_khau((0, 0, .36), (1.9, 1.9, .74), 116, tam); w = hop('nuoc', (0, 0, .045), (1.88, 1.88, .10)); long_(w, 'FLOW', 0, flow_type='LIQUID', flow_behavior='GEOMETRY'); bpy.ops.mesh.primitive_uv_sphere_add(radius=.135, location=(0, 0, 1.2)); b = bpy.context.object; long_(b, 'EFFECTOR', 0, effector_type='COLLISION')
        for f in range(1, 121): t = (f - 12) / 24; z = .82 - 4.905 * max(0, t) ** 2 if t > 0 else .82; b.location.z = max(.118, z); b.keyframe_insert('location', frame=f)
    else:  # thùng đầy tràn miệng: vòi rót vào, nước trào qua mép, chảy lan trên sàn
        sc, d, q = san_khau((0, 0, .50), (1.7, 1.7, 1.04), 110, tam); bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.255, depth=.50, location=(0, 0, .25)); c = bpy.context.object; bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.215, depth=.46, location=(0, 0, .31)); e = bpy.context.object; m = c.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = e; bpy.context.view_layer.objects.active = c; bpy.ops.object.modifier_apply(modifier='b'); long_(c, 'EFFECTOR', 0, effector_type='COLLISION'); bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=.205, depth=.36, location=(0, 0, .275)); long_(bpy.context.object, 'FLOW', 0, flow_type='LIQUID', flow_behavior='GEOMETRY'); bpy.data.objects.remove(e); v = hop('voi', (0, .02, .90), (.085, .085, .05)); k = long_(v, 'FLOW', 0, flow_type='LIQUID', flow_behavior='INFLOW'); k.use_initial_velocity = True; k.velocity_coord = (0, 0, -1.6)
    return sc, d

if __name__ == '__main__':
    ma, bt, ra = sys.argv[sys.argv.index('--') + 1:][:3]; t0 = time.time(); tam = tempfile.mkdtemp(prefix='mf_'); sc, d = globals()['kx' + ma[-3:]](bt, tam); bpy.context.view_layer.objects.active = d; d.select_set(True); r = bpy.ops.fluid.bake_all(); lo = np.array(d.location) - np.array(d.scale) / 2; k = np.array(d.scale); dx = float(k.max() / d.modifiers[0].domain_settings.resolution_max); n = np.ceil(k / dx).astype(int) + 2; D = np.zeros((120, *n), np.uint8); so = []
    for f in range(1, 121):
        sc.frame_set(f); o = d.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = o.data; V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T.astype(np.float32) + np.array(o.matrix_world.translation, np.float32); so.append(len(V)); me.calc_loop_triangles(); T = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
        if len(V) < 20: continue
        g = vdb.FloatGrid.createLevelSetFromPolygons((V - lo.astype(np.float32)) / dx, triangles=T.astype(np.uint32), transform=vdb.createLinearTransform(1.0), halfWidth=3.0); A = np.full(tuple(n), 3.0, np.float32); g.copyToArray(A, ijk=(0, 0, 0)); D[f - 1] = np.round(np.clip(.5 - A / 6, 0, 1) * 63)
    np.savez_compressed(ra, d=D, h=np.zeros(0, np.uint8), dx=dx, goc=lo - dx / 2, dmax=1.0, hmax=1.0, meta=json.dumps(dict(ma=ma, bien_the=bt, giai='Mantaflow FLIP'))); shutil.rmtree(tam, ignore_errors=True); print('MF', ma, bt, r, tuple(n), 'đỉnh', so[0], so[30], so[60], so[-1], round(time.time() - t0, 1), 's', flush=True)
