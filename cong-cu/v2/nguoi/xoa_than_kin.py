"""Nhân vật trẻ em: xóa hẳn các đỉnh lưới thân đã bị áo, quần, giày che (mặt nạ MASK), tệp giao không còn phần thân dưới quần áo.
blender -b --factory-startup -P xoa_than_kin.py -- <tệp .blend> [ảnh so sánh]"""
import bpy, bmesh, sys
a = sys.argv[sys.argv.index('--') + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0], load_ui=False); b = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_than')); sc = bpy.context.scene
def dem(): bpy.context.view_layer.update(); e = b.evaluated_get(bpy.context.evaluated_depsgraph_get()); return len(e.data.polygons), tuple(round(x, 5) for v in list(e.data.vertices)[::97] for x in v.co)
def tong(): n, V = dem(); return n, round(sum(V), 3)
t0 = tong(); M = [m for m in b.modifiers if m.type == 'MASK']; an = set()
for m in M:
    g = b.vertex_groups[m.vertex_group].index
    for v in b.data.vertices:
        co = any(x.group == g and x.weight > m.threshold for x in v.groups)
        if co == m.invert_vertex_group: an.add(v.index)
bm = bmesh.new(); bm.from_mesh(b.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in an], context='VERTS'); bm.to_mesh(b.data); bm.free()
for m in M: b.modifiers.remove(m)
t1 = tong(); print('XOA', b.name, 'xóa', len(an), 'còn', len(b.data.vertices), 'mặt trước/sau', t0, t1, 'khóa hình', len(b.data.shape_keys.key_blocks)); assert t0[0] == t1[0]
bpy.ops.wm.save_as_mainfile(filepath=a[0], compress=True, check_existing=False)
