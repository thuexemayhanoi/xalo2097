"""Đổi tên bản nhẹ của gói người thêm theo số người thật, để đưa chung cảnh với bản gốc không trùng tên.
blender -b --factory-startup -P doi_ten_goi.py -- <tệp .blend> <mã> <chữ gói> <số người đầu>"""
import bpy, sys
f, ma, goi, dau = sys.argv[sys.argv.index('--') + 1:]; dau = int(dau)
if not bpy.data.filepath: bpy.ops.wm.open_mainfile(filepath=f, load_ui=False)
import re
for D in (bpy.data.collections, bpy.data.objects, bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
    for x in sorted(D, key=lambda x: x.name, reverse=True):
        if x.library: continue
        m = re.match(rf'({ma}_nhe_)(\d+)(.*)$', x.name)
        if x.name == f'{ma}_ban_nhe': x.name = f'{ma}_ban_nhe_{goi}'
        elif m and int(m[2]) < dau: x.name = f'{m[1]}{int(m[2]) + dau - 1}{m[3]}'
bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, check_existing=False)
print('TEN', [c.name for c in bpy.data.collections], [o.name for o in bpy.data.objects if '_nhe_' in o.name], [m.name for m in bpy.data.materials if 'nhe' in m.name][:8], [m.name for m in bpy.data.meshes if 'nhe' in m.name])
