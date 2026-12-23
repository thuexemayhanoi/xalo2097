"""Thử nhanh mặt, vai, mu tay và bản nhẹ: thu_sua.py -- 021  (XEM = thư mục ảnh)."""
import sys, importlib
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
k = sys.argv[sys.argv.index('--') + 1]; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); m = next(m for m in (importlib.import_module(f.stem) for f in sorted(HERE.glob('ng_*.py'))) if hasattr(m, 'n' + k)); N, kw = getattr(m, 'n' + k)(Path(tempfile.mkdtemp())); L = N if isinstance(N, list) else [N]; P = Phong(L[0], kw.get('cao', 1.74)); O = Path(os.environ['XEM']); j = 0; print('DUNG', round(time.time() - t0), flush=True)
for q in L:
    P.N = q; P.mat_(az=24, xa=1.25); P.chup(O / f'{k}-s{j:02d}.png', 440, 440, 8); j += 1
if len(L) == 1:
    q = L[0]; c = q.diem('finger2-1.L'); P.sang(c, .3); P.ngam(c, .62, 48, 12, 85); P.chup(O / f'{k}-s{j:02d}.png', 440, 440, 8); j += 1
else:
    NH = []
    for i, q in enumerate(L): q.rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); n, o = ban_nhe(q, f'nhe_{i}'); q.rig.data.pose_position = 'POSE'; NH.append(o); print('NHE', n, flush=True)
    for q in L:
        for o in q.rig.children_recursive: o.hide_render = o not in NH
    xg = sum(q.rig.location.x for q in L) / len(L); cao = P.cao; p = Vector((xg, 0, cao * .49)); P.sang(p, 1.25); P.ngam(p, cao * 3.25, -20, 4, 50); P.chup(O / f'{k}-s{j:02d}.png', 780, 440, 8)
print('XEM', k, round(time.time() - t0), flush=True)
