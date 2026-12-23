"""NGUOI-001 Khải, thợ máy 35 tuổi: nâng V2 trên nền đã khóa ngoại hình (khai-v2/build.py), không đổi thông số gương mặt.
chay.sh ng_001.py [--xem tĩnh|dong]"""
import sys, tempfile
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from xuat import *
import nen_ng as G, do_dung as DD, chuyen_dong as CD, do_them as T

def va_om_vai(N):
    """Hai miếng vá và đường chỉ: gắn mềm theo vải thay vì gắn cứng vào một xương, nên không hở khi cử động. Miếng ngực dời vào giữa thân yếm."""
    N.rig.data.pose_position = 'REST'; bpy.context.view_layer.update(); IM = N.rig.matrix_world.inverted(); ws = N.phu['male_worksuit01']; T.nep_vai(N, ws, .6, 1); bv = BVHTree.FromPolygons([Vector(p) for p in G.hinh_goc(N, ws)], [tuple(p.vertices) for p in ws.data.polygons]); dg = bpy.context.evaluated_depsgraph_get()
    for o in [q for q in N.rig.children if 'Patched chest pocket' in q.name or 'Second mending patch' in q.name]:
        ten = o.name; chi = 'stitches' in ten; dx = .046 if 'chest' in ten else 0.; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)) if chi else o.data; me.transform(IM @ o.matrix_world); V = [v.co + Vector((dx, 0, 0)) for v in me.vertices]; cao = [0.] * len(V)
        for i, p in enumerate(V):
            h, nn, _, _ = bv.ray_cast(Vector((p.x, -.7, p.z)), Vector((0, 1, 0))); h0 = bv.ray_cast(Vector((p.x - dx, -.7, p.z)), Vector((0, 1, 0)))[0]; day = max(.0012, min(.0026, h0.y - p.y)) if h0 else .0014
            if h: me.vertices[i].co = h + nn * day
        q = bpy.data.objects.new(ten, me); mats = [s.material for s in o.material_slots]; cd = list(o.users_collection); lop = [(m.type, m.name, getattr(m, 'thickness', 0)) for m in o.modifiers] if not chi else []; bpy.data.objects.remove(o); q.name = ten; [c.objects.link(q) for c in cd]
        if not me.materials: [me.materials.append(m) for m in mats]
        for t, n, d in lop:
            if t == 'SOLIDIFY': m = q.modifiers.new(n, t); m.thickness = d; m.offset = 1
        T.trong_so(N, q, True, True, k=4); T.ngoai_ao(N, q, .0022 if chi else .0012, [ws])
    N.rig.data.pose_position = 'POSE'; bpy.context.view_layer.update()

def bo_do(N):
    """Bốn bộ theo mùa. Thuộc tính trang_phuc (1..4) trên bộ xương đổi cả bộ, kể cả phần thân bị che."""
    ph = N.phu; mk = lambda: {m.name for m in N.body.modifiers if m.type == 'MASK'}; goc = mk(); BO = {1: [], 2: [], 3: [], 4: []}; MASK = {1: [m for m in goc if 'worksuit' in m.lower()], 2: [], 3: [], 4: []}; chung = [m for m in goc if m not in MASK[1]]
    ws = ph['male_worksuit01']; [G.vai(sl.material, ban=.34, dau=.42, bac=.45, nhau=.7) for sl in ws.material_slots]; BO[1] = [ws] + [o for o in N.rig.children if 'patch' in o.name.lower() or 'scarf' in o.name.lower()]
    for i, c in ((2, 'male_casualsuit05'), (3, 'male_casualsuit03'), (4, 'male_casualsuit06')):
        t = mk(); o = N.them_do('clothes', c, 'Clothes'); MASK[i] = list(mk() - t); BO[i].append(o); m0 = o.data.materials[0]; cp = lambda ten: (lambda m: (setattr(m, 'name', f'{N.ma}_{ten}'), m)[1])(m0.copy())
        if i == 2: VL = [G.vai(cp('ao_khoac_dong'), mau=(.23, .27, .30), bao=.2, ban=.30, dau=.25, bac=.35, nhau=.5, seed=1), G.vai(cp('quan_dong'), mau=(.085, .095, .115), bao=.2, ban=.35, dau=.2, nhau=.8, seed=2), G.vai(cp('ao_len_trong'), mau=(.42, .20, .075), bo_anh=True, ban=.15, nhau=.3, det=420, seed=3), G.vai(cp('ao_trong'), mau=(.30, .29, .27), bo_anh=True, ban=.1, seed=4)]; DD_ = lambda k, c_, s_: k if k < 4 else 0
        elif i == 3: VL = [G.vai(cp('so_mi_bui'), mau=(.47, .345, .205), bao=.0, ban=.40, dau=.15, bac=.5, nhau=.9, seed=5), G.vai(cp('quan_kaki'), mau=(.255, .165, .095), bao=.0, ban=.45, dau=.3, nhau=.9, seed=6)]; DD_ = lambda k, c_, s_: min(k, 1)
        else: VL = [G.vai(cp('ao_thun_reu'), mau=(.125, .165, .085), bo_anh=True, ban=.30, dau=.35, bac=.2, nhau=.45, seed=7), G.vai(cp('quan_tho'), mau=(.115, .115, .105), bao=.0, ban=.40, dau=.45, nhau=.9, seed=8)]; DD_ = lambda k, c_, s_: min(k, 1)
        G.chia_vai(N, o, VL, DD_); T.nep_vai(N, o, 1., i)
    da_ = G.vai(N_vl(N, 'da_nau', (.115, .058, .030), .55), bo_anh=True, mau=(.115, .058, .030), det=500, ban=.35, bac=.5, nhau=.4, nham=.55); thep = N_vl(N, 'thep_xuoc', (.52, .52, .50), .34, 1.0); den = G.vai(N_vl(N, 'vai_den', (.040, .042, .045), .8), bo_anh=True, mau=(.040, .042, .045), ban=.2); kinh_ = N_vl(N, 'kinh_khoi', (.045, .060, .062), .06); kinh_.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 1
    len_ = G.vai(N_vl(N, 'len_xam_xanh', (.20, .245, .29), .95), bo_anh=True, mau=(.20, .245, .29), det=330, ban=.12, bac=.2, nhau=.35); gach = G.vai(N_vl(N, 'khan_gach', (.30, .085, .038), .9), bo_anh=True, mau=(.30, .085, .038), det=620, ban=.35, bac=.3, nhau=.35)
    BO[2] += [DD.khan(N, len_, 1.25, 'khan_len'), DD.gang(N, da_, .0030, 'gang_da')]; BO[3] += [DD.khan(N, gach, .95, 'khan_bui'), DD.kinh(N, da_, kinh_, den)]; BO[4] += [DD.gang(N, G.vai(N_vl(N, 'gang_bat', (.20, .17, .12), .9), bo_anh=True, mau=(.20, .17, .12), ban=.4, dau=.7), .0020, 'gang_tho')]
    for o in [q for q in N.sc.objects if q.name.endswith('khan_co')]: BO[4].append(o)
    BO[4].append(DD.khan(N, gach, .80, 'khan_co_ngan')); [setattr(o, 'hide_render', False) for b in BO.values() for o in b]
    for i in BO:
        for o in BO[i]: o.hide_render = i != 4
    ws.hide_render = True; BO[4].append(DD.day_lung(N, da_, thep, den))
    N.rig['trang_phuc'] = 1; N.rig.id_properties_ui('trang_phuc').update(min=1, max=4, description='1 thu xám thép · 2 mùa băng · 3 sa mạc · 4 rêu biển')
    def lai(vat, thuoc, i, dao):
        d = vat.driver_add(thuoc).driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'b'; v.targets[0].id = N.rig; v.targets[0].data_path = '["trang_phuc"]'; d.expression = f'b {"!=" if dao else "=="} {i}'
    for i in BO:
        for o in BO[i]: lai(o, 'hide_render', i, True); lai(o, 'hide_viewport', i, True)
        for n in MASK[i]: m = N.body.modifiers[n]; lai(m, 'show_render', i, False); lai(m, 'show_viewport', i, False)
    N.BO = BO; return BO
def N_vl(N, ten, mau, nham, kim=0.): return G.vl(N, ten, mau, nham, kim)
def mac(N, i): N.rig['trang_phuc'] = i; N.rig.update_tag(); bpy.context.scene.frame_set(bpy.context.scene.frame_current); bpy.context.view_layer.update()

def dung(tam):
    N = Nguoi('NGUOI-001').khai(tam); N.them_do('tongue', 'tongue01', 'Tongue'); N.co_mat(); G.da(N, tan=.10, dau=.72); G.mat_uot(N); G.toc_soi(N, 'short04', n=24000, ban_kinh=.00010, giu=.58, the_an=False); T.ha_rang(N); va_om_vai(N); bo_do(N)
    for sl in N.phu['shoes04'].material_slots: G.vai(sl.material, ban=.45, dau=.2, bac=.5, nhau=.3, nham=.6)
    for b in N.rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0)
    N.ao_rong = lambda bat: mac(N, 2 if bat else 1); N.tay_day = .006; CD.dang_dung(N); return CD.chan_phang(N)

def n001(tam):
    N = dung(tam); return N, dict(mac=lambda i: mac(N, i), bo=(('Mùa 1: yếm thợ vá, khăn gạch', 1), ('Mùa băng: áo khoác, khăn len, găng da', 2), ('Sa mạc: sơ mi bụi, kính bảo hộ', 3), ('Rêu biển: áo thun, dây lưng đồ nghề, găng', 4)), cao=1.74, note='Gương mặt, tỉ lệ thân và bộ yếm giữ nguyên từ khai-v2/build.py. Đổi trang phục bằng thuộc tính trang_phuc (1..4) trên Khai_MPFBRig.',
        spec=dict(ten='Khải', vai='Vai chính, thợ máy 35 tuổi', nen='tai-san/NGUOI/NGUOI-001-khai-tho-may-35-tuoi/khai-v2/build.py', gioi=1.0, tuoi=.53, chau_a=.91, can=.56, cao=.58, co=.71, ti_le_xuong=1.055, da='middleage_asian_male', toc='short04 + sợi vuốt sau', mau_toc=[.022, .014, .010], mat='nâu sẫm', dau_hieu=['khăn cổ màu gạch', 'yếm xanh có hai mảng vá', 'vết dầu ở mu bàn tay', 'râu lún phún']))
