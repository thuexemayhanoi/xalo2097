"""Bước 1 của quay nhanh: render khung mốc đẹp + bản đồ vị trí bề mặt rẻ tiền cho từng khung.
blender -b canh.blend -P moc.py -- thu_muc W H spp khung_dau khung_cuoi so_moc [moc|vitri|ca]. Chạy vitri trước, chon_moc.py, rồi moc."""
import bpy, sys, os, time, json
D, W, H, spp, a, b, k = sys.argv[sys.argv.index('--') + 1:][:7]
che = (sys.argv[sys.argv.index('--') + 1:] + ['ca'])[7]
W, H, spp, a, b, k = map(int, (W, H, spp, a, b, k)); os.makedirs(D, exist_ok=True)
sc = bpy.context.scene; r = sc.render; c = sc.cycles; vl = bpy.context.view_layer
r.engine = 'CYCLES'; c.device = 'CPU'; c.use_adaptive_sampling = True; c.adaptive_threshold = .05
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2
r.use_persistent_data = True; r.resolution_percentage = 100; r.use_motion_blur = False; r.use_compositing = True
vl.use_pass_position = True; vl.use_pass_combined = True; sc.use_nodes = True
nt = sc.node_tree; rl = next((n for n in nt.nodes if n.type == 'R_LAYERS'), None) or nt.nodes.new('CompositorNodeRLayers')
fo = nt.nodes.new('CompositorNodeOutputFile'); fo.base_path = D; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.format.exr_codec = 'ZIPS'
nt.links.new(rl.outputs['Position'], fo.inputs[0]); r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'
for o in sc.objects:
    if o.get('dong'):
        o.driver_remove('hide_render'); o.hide_render = True  # quần áo có driver tự bật tắt
def cam(f):
    sc.frame_set(f); C = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
    return {'V': [[round(q, 6) for q in x] for x in C.matrix_world.inverted()], 'P': [[round(q, 6) for q in x] for x in C.calc_matrix_camera(dg, x=W, y=H)]}
moc = sorted({round(a + (b - a) * i / max(k - 1, 1)) for i in range(k)})
if os.path.exists(f'{D}/moc.json'): moc = json.load(open(f'{D}/moc.json'))  # do chon_moc.py chọn theo chỗ khuất
T = {'W': W, 'H': H, 'moc': moc, 'cam': {f: cam(f) for f in range(a, b + 1)}, 'giay_moc': [], 'giay_vitri': []}
if che in ('moc', 'ca'):
    r.resolution_x, r.resolution_y = W, H; c.samples = spp; c.use_denoising = True
    for f in moc:
        if os.path.exists(f'{D}/moc_{f:04d}.png') and os.path.exists(f'{D}/mocvt_{f:04d}.exr'): continue
        sc.frame_set(f); fo.file_slots[0].path = 'mocvt_'; r.filepath = f'{D}/moc_{f:04d}.png'; t = time.time(); bpy.ops.render.render(write_still=True); T['giay_moc'].append(round(time.time() - t, 1)); print('MOC', f, T['giay_moc'][-1], flush=True)
if che in ('vitri', 'ca'):
    m = bpy.data.materials.new('phang'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], o.inputs[0]); vl.material_override = m
    def trong(o):  # tấm trong suốt như tia nắng, kính mờ: bỏ khi tính vị trí
        M = [x.material for x in o.material_slots if x.material and x.material.node_tree]
        return bool(M) and all(any(n.type == 'BSDF_TRANSPARENT' or (n.type == 'BSDF_PRINCIPLED' and not n.inputs['Alpha'].is_linked and n.inputs['Alpha'].default_value < .5) for n in x.node_tree.nodes) for x in M)
    bo = [o for o in sc.objects if o.type == 'LIGHT' or trong(o)]; print('BO', len(bo), [o.name for o in bo if o.type != 'LIGHT'][:8])
    for o in bo: o.hide_render = True
    r.resolution_x, r.resolution_y = W * 2, H * 2; c.samples = 1; c.use_adaptive_sampling = False; c.use_denoising = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01
    nt.links.remove(fo.inputs[0].links[0]); vl.use_pass_z = True; fo.format.color_mode = 'BW'; nt.links.new(rl.outputs['Depth'], fo.inputs[0])   # chỉ lưu chiều sâu
    ck = None
    for f in range(a, b + 1):
        kh = json.dumps([[round(x, 6) for x in h] for h in T['cam'][f]['V'] + T['cam'][f]['P']])
        if ck and ck[0] == kh:   # máy đứng yên: nối cứng tệp cũ
            if not os.path.exists(f'{D}/vt_{f:04d}.exr'): os.link(f'{D}/vt_{ck[1]:04d}.exr', f'{D}/vt_{f:04d}.exr')
            continue
        ck = (kh, f)
        if os.path.exists(f'{D}/vt_{f:04d}.exr') and f != b: continue
        sc.frame_set(f); fo.file_slots[0].path = 'vt_'; r.filepath = f'{D}/bo.png'; t = time.time(); bpy.ops.render.render(write_still=False); T['giay_vitri'].append(round(time.time() - t, 2))
    print('VITRI tb', sum(T['giay_vitri']) / max(len(T['giay_vitri']), 1), flush=True)
p = f'{D}/tt.json'; old = json.load(open(p)) if os.path.exists(p) else {}
for q in ('giay_moc', 'giay_vitri'):
    if not T[q]: T[q] = old.get(q, [])
json.dump(T, open(p, 'w'))
