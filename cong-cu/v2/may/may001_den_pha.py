"""Sửa lưới hai đèn pha MAY-001 V2: chóa, kính, viền bị phép giảm lưới V1 làm vỡ. Giữ tên, vị trí, cỡ, vật liệu và dáng đèn tròn.
blender -b --factory-startup -P may001_den_pha.py -- <thư mục ra> [--anh]   (--anh: chụp lại bốn ảnh kiểm cùng góc máy cũ)"""
import bpy, sys, math, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import nen_may, van_bam
from nen import Luoi, R, Vector
a = sys.argv[sys.argv.index('--') + 1:]; ra = Path(a[0]); goc = next((Path(__file__).resolve().parents[3] / 'tai-san/MAY').glob('MAY-001-*')) / 'v2'
bpy.ops.wm.open_mainfile(filepath=str(goc / 'MAY-001.blend')); sc = bpy.context.scene; sc.frame_set(1); bpy.context.view_layer.update()

def thay(o, L, goc_=40):
    c = o.matrix_world.translation.copy(); d = bpy.data.meshes.new(o.data.name); d.from_pydata([Vector(v) - c for v in L.v], [], L.f); [d.materials.append(m) for m in o.data.materials]
    d.polygons.foreach_set('use_smooth', [True] * len(d.polygons)); d.validate(); d.set_sharp_from_angle(angle=R(goc_)); d.update(); o.modifiers.clear(); o.data = d; van_bam.ghi(d, o.matrix_world)
for q in [o for o in sc.objects if o.name.startswith('MAY-001_chao_den')]:
    hau = q.name[len('MAY-001_chao_den'):]; c = Vector((q.matrix_world.translation.x, 0, 1.10)); y = lambda v: v   # tiện quanh trục Y, mặt trước nhìn về -Y
    P = lambda *ds: [(r, -yy) for r, yy in ds]
    thay(q, Luoi().lathe(P((0, -2.700), (.040, -2.7035), (.075, -2.715), (.105, -2.738), (.126, -2.765), (.138, -2.792), (.148, -2.794), (.148, -2.786), (.132, -2.758), (.108, -2.728), (.076, -2.704), (.040, -2.692), (0, -2.688)), c, '-Y', 34))
    thay(sc.objects['MAY-001_vien_den' + hau], Luoi().lathe(P((.176, -2.765), (.186, -2.772), (.186, -2.838), (.180, -2.850), (.168, -2.855), (.154, -2.850), (.146, -2.838), (.143, -2.815), (.143, -2.795), (.170, -2.780), (.176, -2.765)), c, '-Y', 42))
    f = lambda u, v, o=0: (lambda an, r: c + Vector((math.cos(an) * r, -2.812 - .013 * (1 - (r / .143) ** 2) + o - .0011 * math.cos(math.cos(an) * r * 420) * (1 if r < .132 else 0), math.sin(an) * r)))(math.tau * u, .143 * v)
    thay(sc.objects['MAY-001_mat_den' + hau], Luoi().grid(46, 11, lambda u, v: f(1 - u, v), closeu=True).grid(46, 1, lambda u, v: f(u, v, .010) if v < 1 else f(u, 1, .006), closeu=True), 60)
bpy.context.view_layer.update(); van_bam.bam([o for o in sc.objects if 'den' in o.name and o.type == 'MESH']); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ra / 'MAY-001.blend'), compress=True); print('DEN_PHA lưu', ra, flush=True)
if '--anh' in a:
    cam = sc.camera; sc.render.engine = 'CYCLES'; sc.cycles.samples = 22; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; cam.data.type = 'PERSP'; sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 640, 360, 100
    for nm, loc, at, lens in (('preview.png', (6.4, -8.5, 4.2), (0, .1, 1.35), 39), ('goc-02.png', (-6.4, -8.4, 3.55), (0, .35, 1.31), 39), ('goc-03.png', (-6.2, 6.1, 3.9), (0, .5, 1.34), 42), ('goc-04.png', (.35, -9.5, 2.9), (0, -1.1, 1.28), 48)):
        cam.location = loc; cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; sc.render.filepath = str(ra / nm); bpy.ops.render.render(write_still=True); print('DEN_PHA', nm, flush=True)
