"""Đo kỹ thuật cho người kiểm độc lập. Chỉ đọc, không sửa gì trong tai-san/.
blender -b --factory-startup -P cong-cu/v2/kiem_ky_thuat.py -- <thư mục nháp> DAOCU-001 VL-004 MAY-010 ...
In một dòng JSON mỗi mã và ghép một ảnh <mã>.jpg (V1 + mọi ảnh V2) vào thư mục nháp."""
import bpy, sys, json, subprocess, re
from pathlib import Path
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[2]; a = sys.argv[sys.argv.index('--') + 1:]; nhap = Path(a[0]); nhap.mkdir(parents=True, exist_ok=True)
def mo(f):
    bpy.ops.wm.open_mainfile(filepath=str(f), load_ui=False); bpy.context.view_layer.update(); return bpy.context.scene
for ma in a[1:]:
    d = next((ROOT / 'tai-san' / ma.split('-')[0]).glob(ma + '-*')); r = dict(ma=ma)
    try:
        sc = mo(d / f'{ma}.blend'); A = {o.name: ([round(x, 4) for q in o.matrix_world for x in q], o.type) for o in sc.objects if o.type not in ('CAMERA', 'LIGHT')}
        f = d / 'v2' / f'{ma}.blend'; r['mb'] = round(f.stat().st_size / 1e6, 2); sc = mo(f); dg = bpy.context.evaluated_depsgraph_get(); t = an = 0; lo = Vector((9e9,) * 3); hi = -lo; trong = []; ko_vl = []
        for o in sc.objects:
            if o.type not in ('MESH', 'CURVE', 'FONT') or re.search(r'_v2_|xemthu|san_thu|_nen$|san_preview', o.name): continue
            e = o.evaluated_get(dg); m = e.to_mesh()
            if not m: continue
            m.calc_loop_triangles(); n = len(m.loop_triangles)
            if o.hide_render: an += n
            else:
                t += n
                for v in m.vertices: p = o.matrix_world @ v.co; lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
                if n and not any(s.material for s in o.material_slots): ko_vl.append(o.name)
            if any(v.co.x != v.co.x for v in list(m.vertices)[:50]): trong.append(o.name)
            e.to_mesh_clear()
        thieu = [n for n in A if n not in sc.objects and not re.search(r'san_thu|_nen$|san_preview', n)]; lech = [n for n, (q, _) in A.items() if n in sc.objects and any(abs(x - y) > 1e-3 for x, y in zip(q, [x for w in sc.objects[n].matrix_world for x in w]))]
        anh = [i.name for i in bpy.data.images if i.source == 'FILE' and i.packed_file is None and not Path(bpy.path.abspath(i.filepath)).exists()]; hong = [f'{m.name}:{n.name}' for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.bl_idname == 'NodeUndefined']; day = [f'{m.name}' for m in bpy.data.materials if m.node_tree and any(not l.is_valid for l in m.node_tree.links)]
        r.update(tam_giac=t, tam_giac_an=an, kich_thuoc=[round(x, 3) for x in hi - lo], day_z=round(lo.z, 4), he_met=sc.unit_settings.system, ti_le=round(sc.unit_settings.scale_length, 3), object_v1=len(A), object_v1_mat=thieu[:5], object_v1_lech=lech[:5], khong_vat_lieu=ko_vl[:5], anh_thieu=anh, nut_loi=hong[:3], day_loi=day[:3], luoi_hong=trong, thu_vien_ngoai=[l.filepath for l in bpy.data.libraries], vat_lieu=len(bpy.data.materials), khop=[o.name.split('khop_')[-1] for o in sc.objects if 'khop_' in o.name][:12])
    except Exception as e: r['loi_mo'] = repr(e)[:200]
    v2 = d / 'v2'; F = [d / 'preview.png'] + [v2 / n for n in ('preview.png', 'goc-02.png', 'goc-2.png', 'goc-03.png', 'goc-04.png', 'can-canh.png', 'kiem-lap.png', 'khop-2.png', 'khop-3.png')]; F = [f for f in F if f.exists()]; r['tep'] = sorted(f.name for f in v2.iterdir()); s = v2 / 'status.json'; j = json.loads(s.read_text()) if s.exists() else {}; r['nguon'] = j.get('nguon'); r['giay_phep'] = j.get('giay_phep'); r['lenh'] = j.get('lenh')
    clip = next(iter(v2.glob('*.mp4')), None)
    if clip: r['clip'] = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_frames', '-show_entries', 'stream=width,height,nb_read_frames,duration,r_frame_rate', '-of', 'csv=p=0', str(clip)], capture_output=True, text=True).stdout.strip(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(clip), '-vf', "select='not(mod(n\\,9))',scale=480:-2,tile=4x2", '-frames:v', '1', str(nhap / f'{ma}-clip.jpg')])
    n = len(F); W, H = 960, 540; cot = 2; hang = (n + 1) // 2; fl = ''.join(f'[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2[v{i}];' for i in range(n)); lay = '|'.join(f'{(i % 2) * W}_{(i // 2) * H}' for i in range(n))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + [q for f in F for q in ('-i', str(f))] + ['-filter_complex', fl + (''.join(f'[v{i}]' for i in range(n)) + f'xstack=inputs={n}:layout={lay}:fill=black[o]' if n > 1 else '[v0]copy[o]'), '-map', '[o]', '-q:v', '3', str(nhap / f'{ma}.jpg')]); r['anh_ghep'] = [f.name if f.parent.name == 'v2' else 'V1' for f in F]
    print('DO', json.dumps(r, ensure_ascii=False), flush=True)
