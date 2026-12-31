"""Lớp vật động: người, xe chạy, có bóng đổ xuống nền. blender -b canh.blend -P lop.py -- thu_muc W H spp a b buoc"""
import bpy, sys, os, time, json
from bpy_extras.object_utils import world_to_camera_view as wc
from mathutils import Vector
D, W, H, spp, a, b, st = sys.argv[sys.argv.index('--') + 1:][:7]; W, H, spp, a, b, st = map(int, (W, H, spp, a, b, st)); os.makedirs(D, exist_ok=True)
sc = bpy.context.scene; r = sc.render; c = sc.cycles; dg0 = bpy.context.evaluated_depsgraph_get()
r.engine = 'CYCLES'; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True
c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 2; r.use_persistent_data = True; r.film_transparent = True; r.use_compositing = False
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'
dong = [o for o in sc.objects if o.get('dong') and o.type in ('MESH', 'CURVES', 'CURVE')]
giu = {o.name for o in dong}; che = []
for o in bpy.data.objects:  # gồm cả vật trong bộ sưu tập nhân bản
    if o.name in giu or o.get('dong') or o.type in ('LIGHT', 'CAMERA', 'ARMATURE'): continue
    M = [x.material for x in o.material_slots if x.material and x.material.node_tree]
    if M and all(any(k.type == 'BSDF_TRANSPARENT' for k in x.node_tree.nodes) for x in M): o.hide_render = True; continue
    o.is_holdout = True; che.append(o)
r.use_border = True; r.use_crop_to_border = False; T = []; V = {}; XA = {}
for f in range(a, b + 1, st):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); X, Y, Z = [], [], []
    for o in dong:
        if o.hide_render: continue
        e = o.evaluated_get(dg)
        for k in e.bound_box:
            p = e.matrix_world @ Vector(k)
            for q in (p, Vector((p.x, p.y, max(p.z - .1, 0)))):
                v = wc(sc, sc.camera, q)
                if v.z > .05: X.append(v.x); Y.append(v.y); Z.append(v.z)
    if not X: continue
    XA[f] = round(sum(Z) / len(Z), 2)
    lx = (max(X) - min(X)) * .22; ly = (max(Y) - min(Y)) * .06
    r.border_min_x = max(0, min(min(X) - lx, .99)); r.border_max_x = min(1, max(max(X) + lx, .01)); r.border_min_y = max(0, min(Y) - ly); r.border_max_y = min(1, max(Y) + ly)
    if r.border_max_x <= r.border_min_x or r.border_max_y <= r.border_min_y: continue
    V[f] = (r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y)
    if os.path.exists(f'{D}/lop_{f:04d}.png'): continue
    r.filepath = f'{D}/lop_{f:04d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); T.append(round(time.time() - t, 1)); print('LOP', f, T[-1], round((r.border_max_x - r.border_min_x) * (r.border_max_y - r.border_min_y), 3), flush=True)
json.dump(XA, open(f'{D}/xa.json', 'w'))
# bóng: tỉ lệ giữa nền có vật động (máy quay không thấy vật) và nền không có, ảnh nhỏ cùng hạt ngẫu nhiên
for o in che: o.is_holdout = False
r.film_transparent = False; r.resolution_percentage = 25; c.samples = 12; c.use_adaptive_sampling = False; c.max_bounces = 2; c.sample_clamp_indirect = 1; r.image_settings.color_mode = 'RGB'; B = []
def dung_yen():
    """Máy quay và ánh sáng đứng yên: nền không có vật động chỉ cần render một lần rồi cắt ra cho từng khung."""
    F = list(V)[::2]; M = []
    for f in (F[0], F[len(F) // 2], F[-1]): sc.frame_set(f); M.append([x for h in sc.camera.matrix_world for x in h] + [sc.camera.data.lens])
    if max(abs(x - y) for m in M for x, y in zip(m, M[0])) > 1e-6: return False
    import numpy as np
    def doc(p): i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; A = np.array(i.pixels[:], np.float32).reshape(h, w, 4); bpy.data.images.remove(i); return A
    r.border_min_x = r.border_min_y = 0; r.border_max_x = r.border_max_y = 1; A = []
    for f in (F[0], F[len(F) // 2], F[-1]): sc.frame_set(f); r.filepath = f'{D}/nen_{f:04d}.png'; bpy.ops.render.render(write_still=True); A.append(doc(r.filepath))
    if max(np.abs(x - A[0]).mean() for x in A) > .003: return False   # ánh sáng có đổi
    h, w = A[0].shape[:2]
    for f in F:
        x0, x1, y0, y1 = V[f]; q = x1 - x0; X0, X1 = max(0, x0 - q * .5), min(1, x1 + q * .5); Y0, Y1 = max(0, y0 - .34), min(1, y1 + .04)
        I = np.zeros_like(A[0]); I[..., 3] = 1; s_ = np.s_[int(Y0 * h):int(Y1 * h), int(X0 * w):int(X1 * w)]; I[s_] = A[0][s_]
        i = bpy.data.images.new('b', w, h); i.colorspace_settings.name = 'Non-Color'; i.pixels[:] = I.ravel(); i.filepath_raw = f'{D}/bongb_{f:04d}.png'; i.file_format = 'PNG'; i.save(); bpy.data.images.remove(i)
    print('BONG nền đứng yên, dùng chung', len(F), flush=True); return True
for ten in 'ab':
    for o in dong:
        if ten == 'a': o.visible_camera = False
        else: o.driver_remove('hide_render'); o.hide_render = True
    if ten == 'b' and len(V) > 6 and dung_yen(): continue
    for f, (x0, x1, y0, y1) in list(V.items())[::2]:
        p = f'{D}/bong{ten}_{f:04d}.png'
        if os.path.exists(p): continue
        w = x1 - x0; r.border_min_x = max(0, x0 - w * .5); r.border_max_x = min(1, x1 + w * .5); r.border_min_y = max(0, y0 - .34); r.border_max_y = min(1, y1 + .04)
        sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); B.append(round(time.time() - t, 1))
print('BONG', B[:12], flush=True)
json.dump(T, open(f'{D}/lop.json', 'w'))
