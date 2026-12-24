"""Dựng V2 cho vật liệu: blender -b --factory-startup -P cong-cu/v2/vl/chay_vl.py -- VL-001 VL-002 [--nhanh]
Mở bản V1, giữ object/tên/vị trí, thay ruột shader cùng tên, thêm bảng thử V2, lưu vào <thư mục>/v2/."""
import bpy, sys, json, time, resource, math, importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import nut, bang_mau
from cau_hinh import CFG
from mathutils import Vector

KHONG_GI = set('017 018 019 021 023 025 031 032 035 036 037 039 040 041 048 049 050 051 052 053 054 056 057 058'.split())  # vật liệu không gỉ được
def params(c):
    P = [('Do_ban', .1, 0, 1), ('Do_xuoc', .25, 0, 1), ('Do_gi', .1, 0, 1), ('Ti_le', 1, .1, 10), ('Hat_giong', 0, 0, 100)]
    return P + [q for q in c.get('them', [])]

def run(code, fast=False):
    t0 = time.monotonic(); c = CFG[code]; d = next((ROOT / 'tai-san/VL').glob(code + '-*')); out = d / 'v2'; out.mkdir(exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=str(d / (code + '.blend')), load_ui=False); sc = bpy.context.scene
    before = {o.name: [tuple(r) for r in o.matrix_basis] for o in sc.objects}; names = [m.name for m in bpy.data.materials]
    mats = [m for m in bpy.data.materials if m.name.endswith(('_vat_lieu', '_ban', '_mau_sach', '_mau_ban'))]
    clean = next(m for m in mats if m.name.endswith(('_vat_lieu', '_mau_sach'))); dirty = next(m for m in mats if m.name.endswith('_ban'))
    # V1 giữ nguyên trong tập hợp riêng, không tham gia ảnh V2
    keep = bpy.data.collections.new(code + '_V1_giu_nguyen'); sc.collection.children.link(keep)
    for o in list(sc.objects):
        for q in list(o.users_collection): q.objects.unlink(o)
        keep.objects.link(o)
    keep.hide_render = True; keep.hide_viewport = False
    mod = importlib.import_module(c['nhom']); sh = nut.Shader(code, params(c)); grp = getattr(mod, 'v' + code[-3:])(sh); sh.bu(); chet = [n for n, *_ in params(c) if not sh.p[n].links]
    nut.attach(clean, grp, c['sach']); nut.attach(dirty, grp, c['ban'])
    for m in (clean, dirty):
        m.use_fake_user = True
        if c.get('disp'): m.displacement_method = 'BUMP'
    sweep = []
    for i in range(5):
        m = bpy.data.materials.new(f'{code}_quet_{i}'); nut.attach(m, grp, {**c['sach'], c['quet']: i / 4 * c.get('quet_k', 1)}); sweep.append(m)
    S = c.get('S', .5); B, cam = bang_mau.stage(code, S, c.get('toi', False)); sc.camera = cam
    bang_mau.board(B, clean, dirty, sweep)
    app = c.get('ung_dung', 'panel'); getattr(bang_mau, app, None) and getattr(bang_mau, app)(B, clean, dirty)
    if not hasattr(bang_mau, app): getattr(importlib.import_module('mau_ung_dung'), app)(B, clean, dirty)
    # mặt rộng để soi vết lặp: đặt xa bảng, máy quay thẳng góc
    xa = 60 if S <= 2 else 60 * S; W = c.get('rong', 6.0); me = B.grid(2, 2, lambda u, v: ((u - .5) * W / S, (v - .5) * W * 9 / 16 / S, 0)); far = B.link('mat_rong', me, dirty if c.get('lap_ban', True) else clean, (0, xa / S, 0))
    if c.get('lap_troi'):   # mặt gương cần trời để phản chiếu: vòm trời giả sáng dần, có mây
        tm = bpy.data.materials.new(code + '_v2_troi_gia'); tm.use_nodes = True; tn_ = tm.node_tree; tn_.nodes.clear(); e_ = tn_.nodes.new('ShaderNodeEmission'); ot = tn_.nodes.new('ShaderNodeOutputMaterial'); nz = tn_.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 7; rp = tn_.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .40; rp.color_ramp.elements[0].color = (.16, .25, .36, 1); rp.color_ramp.elements[1].position = .66; rp.color_ramp.elements[1].color = (.80, .84, .88, 1); tc = tn_.nodes.new('ShaderNodeTexCoord'); tn_.links.new(tc.outputs['Generated'], nz.inputs['Vector']); nz.inputs['Scale'].default_value = 5; tn_.links.new(nz.outputs[0], rp.inputs[0]); tn_.links.new(rp.outputs[0], e_.inputs[0]); e_.inputs[1].default_value = 1.6; tn_.links.new(e_.outputs[0], ot.inputs[0]); B.link('troi_gia', B.grid(2, 2, lambda u, v: ((.5 - u) * 6 * W / S, (v - .5) * 6 * W / S, 0)), tm, (0, xa / S, 60 / S))
    def mk(name, loc, to, lens=50, ortho=None):
        q = bpy.data.objects.new(f'{code}_v2_{name}', bpy.data.cameras.new(name)); B.col.objects.link(q); q.location = loc; q.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); q.data.lens = lens; q.data.clip_start = .005; q.data.clip_end = 500
        if ortho: q.data.type = 'ORTHO'; q.data.ortho_scale = ortho
        return q
    c1 = mk('camera_lap', (0, xa, 30), (0, xa, 0), ortho=W * .985); c1.rotation_euler = (0, 0, 0)
    sun = bpy.data.lights.new(code + '_v2_nang', 'SUN'); sun.energy = 2.6; sun.angle = .03; so = bpy.data.objects.new(code + '_v2_nang', sun); B.col.objects.link(so); so.rotation_euler = (math.radians(58), 0, math.radians(215 if code == 'VL-048' else 35))
    c2 = mk('camera_can', (-.47 * S, -1.62 * S, .92 * S), (-.47 * S, -.40 * S, .18 * S), c.get('can', 85))
    if c.get('chinh'):
        sh_after = c['chinh']; [setattr(sc.view_settings, a, b) for a, b in sh_after.items()]
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .05; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.transparent_max_bounces = 12; cy.sample_clamp_indirect = 6; cy.seed = 11; cy.caustics_refractive = False; cy.caustics_reflective = False
    sc.render.use_persistent_data = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.resolution_percentage = 50 if fast else 100; sc.render.film_transparent = False
    bpy.context.preferences.filepaths.save_version = 0; times = {}
    if fast == 'kiem': print('V2_KIEM', code, 'nút', len(grp.nodes), 'cảnh báo', [n.name for n in grp.nodes if n.bl_idname == 'NodeUndefined'], flush=True); return
    def shot(cam, name, w, h, spp, sunny):
        t = time.monotonic(); so.hide_render = not sunny; so.rotation_euler = (math.radians(76), 0, math.radians(-68)) if name == 'can-canh.png' else so.rotation_euler; sun.energy = 1.5 if name == 'can-canh.png' else sun.energy; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = w, h; cy.samples = spp if not fast else max(8, spp // 3); sc.render.filepath = str(out / name); bpy.ops.render.render(write_still=True); times[name] = round(time.monotonic() - t, 2)
    shot(cam, 'preview.png', 960, 540, min(20, c.get('spp', 20)), False); shot(c1, 'kiem-lap.png', 800, 450, 9, True); shot(c2, 'can-canh.png', 800, 450, 15, code == 'VL-035')
    sc.camera = cam; so.hide_render = True; sc.render.resolution_x, sc.render.resolution_y = 1120, 630; sc.render.filepath = '//preview.png'
    assert all([tuple(r) for r in sc.objects[n].matrix_basis] == v for n, v in before.items()), 'V1 bị xê dịch'
    bpy.ops.wm.save_as_mainfile(filepath=str(out / (code + '.blend')), compress=True)
    j = dict(ma=code, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, seed=11, nguon='Shader thủ tục tự viết (cong-cu/v2/vl), nâng từ bản V1; không dùng ảnh hoặc tài nguyên tải về', giay_phep='Thuộc chủ dự án',
             phien_ban_cong_cu='Blender ' + bpy.app.version_string + ' / Cycles CPU + OIDN', vat_lieu=[clean.name, dirty.name], tham_so={n: [lo, hi] for n, d_, lo, hi in params(c)}, gia_tri_sach=c['sach'], gia_tri_ban=c['ban'], dai_quet=c['quet'],
             mat_rong_m=W, ti_le_bang=S, giay_render=times, tong_giay=round(time.monotonic() - t0, 2), thong_so_khong_tac_dung=chet, ram_dinh_mib=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), giu_nguyen='Tên vật liệu, object V1, vị trí, gốc và tỉ lệ V1', cap_nhat='2026-12-23', loi_con_lai=[])
    if not fast: (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n')
    print('V2_VL', code, times, j['ram_dinh_mib'], flush=True)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; fast = 'kiem' if '--kiem' in a else '--nhanh' in a
    for code in [x for x in a if x.startswith('VL-')]:
        try: run(code, fast)
        except Exception as e:
            import traceback; traceback.print_exc(); print('V2_LOI', code, e, flush=True)
