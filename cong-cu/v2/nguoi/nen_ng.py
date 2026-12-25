"""Bộ dựng nhân vật V2 trên nền MPFB2 (công cụ GPL, không đóng gói) và tài sản MakeHuman CC0.
Chạy qua cong-cu/v2/nguoi/chay.sh để có đúng phiên bản MPFB2 đã ghim. Bản này lo: dựng nền, cơ mặt, da, tóc sợi, vải, tư thế, đi, ngồi."""
import bpy, gzip, json, math, os, random, sys
import numpy as np
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
for q in (HERE, HERE.parent / 'dc', HERE.parent / 'vl', REPO / 'nguon-co-san/nguoi-va-giong'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
sys.dont_write_bytecode = True
import mpfblib as MH
R = math.radians
DON_VI = ['eye-left-closure', 'eye-right-closure', 'eye-left-opened-up', 'eye-right-opened-up', 'eye-left-slit', 'eye-right-slit', 'eyebrows-left-down', 'eyebrows-right-down', 'eyebrows-left-extern-up', 'eyebrows-right-extern-up', 'eyebrows-left-inner-up', 'eyebrows-right-inner-up', 'eyebrows-left-up', 'eyebrows-right-up',
          'mouth-compression', 'mouth-corner-puller', 'mouth-depression-retraction', 'mouth-depression', 'mouth-elevation', 'mouth-eversion', 'mouth-open', 'mouth-parling', 'mouth-part-later', 'mouth-protusion', 'mouth-pursing', 'mouth-retraction', 'mouth-upward-retraction', 'neck-platysma', 'nose-compression', 'nose-depression',
          'nose-left-dilatation', 'nose-right-dilatation', 'nose-left-elevation', 'nose-right-elevation']

def tim(sub, key, duoi='mhclo'):
    """Tìm tài sản đúng tên; hàm find cũ khớp chuỗi con nên male_* nhận nhầm female_*."""
    f = MH.find(sub, key, ext=duoi)
    if f and Path(f).stem == key: return f
    goc = Path(MH.find('teeth', 'teeth_base')).parents[2]; q = [x for x in (goc / sub).rglob('*.' + duoi) if x.stem == key]; assert q, (sub, key); return str(q[0])
class Nguoi:
    def __init__(s, ma): s.ma = ma; s.sc = bpy.context.scene; s.phu = {}
    # ---------- nền ----------
    def khai(s, tam):
        """Khải: chạy đúng script đã khóa ngoại hình, không sửa thông số gương mặt."""
        f = next(REPO.glob('tai-san/NGUOI/NGUOI-001-*/khai-v2/build.py')); av = sys.argv; sys.argv = ['build.py', '--', '--repo', str(REPO), '--out', str(tam)]; g = dict(__name__='__main__', __file__=str(f)); exec(compile(f.read_text(encoding='utf8'), str(f), 'exec'), g); sys.argv = av; s.body, s.rig = g['body'], g['rig']; s.g = g; s.doc_phu(); return s
    def dung(s, **kw):
        bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False); MH.enable(); kw.setdefault('rig', 'default'); h = MH.make_person(s.ma, **kw); s.body, s.rig = h['mesh'], h['rig']; s.rig.name = s.ma + '_rig'; s.doc_phu(); return s
    def tao(s, gioi, tuoi, nang, cao, co, chau_a=.92, mat=None, da='middleage_asian_male', cao_m=None, ten_rig=None, lech=.5):
        """Dựng người mới: thông số thân, gương mặt riêng (mat = {target: trọng số}, target hai bên viết không có l-/r-), da, xương, mắt, răng, lưỡi."""
        MH.enable(); HS, TS = MH.svc('HumanService'), MH.svc('TargetService'); m = TS.get_default_macro_info_dict(); m.update(gender=gioi, age=tuoi, weight=nang, height=cao, muscle=co); m['race'] = dict(african=0., asian=chau_a, caucasian=round(1 - chau_a, 3)); b = HS.create_human(macro_detail_dict=m); b.name = s.ma + '_than'; G = random.Random(int(s.ma[6:9]) * 97 + sum(map(ord, s.ma))); goc = Path(sys.modules[HS.__module__].__file__).parents[1] / 'data/targets'; tat = {f.name[:-10]: f for f in goc.rglob('*.target.gz')}; D = {}
        for k, w in (mat or {}).items():
            if k in tat: D[k] = w
            else: assert 'l-' + k in tat, k; D['l-' + k] = w * (1 + G.uniform(-.12, .12)); D['r-' + k] = w * (1 + G.uniform(-.12, .12))
        for k in ('asym-brown-1', 'asym-eye-4', 'asym-eye-7', 'asym-jaw-1', 'asym-mouth-1', 'asym-nose-1', 'asym-cheek-1'):   # lệch nhẹ hai nửa mặt
            for q in [x for x in tat if x.startswith(k)][:2]:
                if G.random() < .5: D[q] = lech * G.uniform(.25, .7) * (.45 if 'eye' in k else 1)   # mắt lệch ít để không híp một bên
        for k, w in D.items(): TS.load_target(b, str(tat[k]), weight=w, name=k)
        s.thong_so = dict(gioi=gioi, tuoi=tuoi, nang=nang, cao=cao, co=co, chau_a=chau_a, target={k: round(w, 3) for k, w in D.items()}, da=da); HS.set_character_skin(tim('skins', da, 'mhmat'), b, skin_type='MAKESKIN'); s.rig = HS.add_builtin_rig(b, 'default'); s.body = b; s.rig.name = ten_rig or s.ma + '_rig'
        for sub, k, l in (('eyes', 'high-poly', 'Eyes'), ('eyebrows', 'eyebrow001', 'Eyebrows'), ('eyelashes', 'eyelashes01', 'Eyelashes'), ('teeth', 'teeth_base', 'Teeth'), ('tongue', 'tongue01', 'Tongue')): s.them_do(sub, k, l)
        if cao_m: P = hinh_goc(s)[:13380]; k = (cao_m - .025) / (P[:, 2].max() - P[:, 2].min()); s.rig.scale = (k,) * 3; s.rig.location.z = -P[:, 2].min() * k + .025   # đế giày; chan_phang() sẽ hạ cho chạm sàn
        s.body.color = (.6, .4, .3, 1); return s
    def doc_phu(s):
        """Phụ kiện đang gắn: tên gốc (eyebrow001…) → object."""
        s.phu = {o.name.split('.')[-1] if not o.name.split('.')[-1].isdigit() else o.name.split('.')[-2]: o for o in s.rig.children if o.type == 'MESH' and o.name.startswith(s.body.name + '.')}
    def them_do(s, sub, key, loai):
        """Thêm phụ kiện mhclo vào người đang có; trả object mới."""
        truoc = set(bpy.data.objects); f = tim(sub, key); MH.svc('HumanService').add_mhclo_asset(f, s.body, asset_type=loai, material_type='MAKESKIN'); o = next(q for q in bpy.data.objects if q not in truoc and q.type == 'MESH'); s.phu[key] = o
        for p in o.data.polygons: p.use_smooth = True
        return o
    def bam(s, key, sub):
        """Đọc ánh xạ mhclo: mỗi đỉnh phụ kiện bám ba đỉnh thân."""
        f = Path(tim(sub, key)); I, W, on = [], [], False
        for l in f.read_text(encoding='utf8', errors='ignore').splitlines():
            t = l.split()
            if not t or t[0].startswith('#'): continue
            if t[0] == 'verts': on = True; continue
            if on:
                if not t[0].lstrip('-').isdigit(): on = False; continue
                if len(t) == 1: I.append((int(t[0]),) * 3); W.append((1., 0., 0.))
                else: I.append(tuple(int(q) for q in t[:3])); W.append(tuple(float(q) for q in t[3:6]))
        return np.array(I), np.array(W)
    # ---------- cơ mặt ----------
    def co_mat(s, toc='asian', nhan=1.0):
        d = Path(MH.svc('LocationService').get_mpfb_data('targets')) / 'expression/units' / toc; me = s.body.data; n = len(me.vertices); B = np.empty(n * 3); 
        me.shape_keys.reference_key.data.foreach_get('co', B); B = B.reshape(-1, 3); s.delta = {}
        for u in DON_VI:
            D = np.zeros((n, 3))
            for l in gzip.open(d / (u + '.target.gz'), 'rt'):
                t = l.split()
                if len(t) == 4 and t[0].isdigit() and int(t[0]) < n: D[int(t[0])] = (float(t[1]) * .1 * nhan, -float(t[3]) * .1 * nhan, float(t[2]) * .1 * nhan)
            k = s.body.shape_key_add(name='bc_' + u, from_mix=False); k.data.foreach_set('co', (B + D).ravel()); k.value = 0; k.slider_max = 1.5; s.delta[u] = D
        for key, sub in (('eyebrow001', 'eyebrows'), ('eyelashes01', 'eyelashes'), ('teeth_base', 'teeth'), ('tongue01', 'tongue'), *[(q, 'eyebrows') for q in s.phu if q.startswith('eyebrow') and q != 'eyebrow001']):
            o = s.phu.get(key)
            if not o: continue
            I, W = s.bam(key, sub); m = o.data; a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); a = a.reshape(-1, 3); assert len(I) == len(a), (key, len(I), len(a))
            if not m.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
            for u in DON_VI:
                D = (s.delta[u][I] * W[:, :, None]).sum(1)
                if np.abs(D).max() < 2e-5: continue
                k = o.shape_key_add(name='bc_' + u, from_mix=False); k.data.foreach_set('co', (a + D).ravel()); k.slider_max = 1.5; dr = k.driver_add('value').driver; dr.type = 'SUM'; v = dr.variables.new(); v.targets[0].id_type = 'KEY'; v.targets[0].id = me.shape_keys; v.targets[0].data_path = f'key_blocks["bc_{u}"].value'
        s.K = {u: me.shape_keys.key_blocks['bc_' + u] for u in DON_VI}; return s
    def mat(s, bc, k=1.0, khung=None):
        """Đặt biểu cảm {đơn vị rút gọn: trọng số}. Tên rút gọn không có left/right thì áp hai bên."""
        W = mo_rong(bc)
        for u, q in s.K.items():
            q.value = W.get(u, 0) * k * next((g for t, g in getattr(s, 'giam_mat', {}).items() if t in u), 1)   # giam_mat: bớt lực vài cơ mặt cho riêng nhân vật
            if khung is not None: q.keyframe_insert('value', frame=khung)
    # ---------- xương ----------
    def xoay(s, ten, truc, do, khung=None, cong=False):
        """Quay xương quanh trục thế giới (hệ dáng gốc)."""
        b = s.rig.pose.bones[ten]; b.rotation_mode = 'QUATERNION'; a = b.bone.matrix_local.to_quaternion().inverted() @ Vector(truc); q = Quaternion(a, R(do)); g_ = getattr(s, 'gu', {}).get(ten); q = Quaternion(b.bone.matrix_local.to_quaternion().inverted() @ Vector((1, 0, 0)), R(g_)) @ q if g_ and not cong else q; b.rotation_quaternion = (b.rotation_quaternion @ q) if cong else q   # gu: độ còng lưng cộng vào mọi tư thế
        if khung is not None: b.keyframe_insert('rotation_quaternion', frame=khung)
    def diem(s, ten, duoi=False): b = s.rig.pose.bones[ten]; return s.rig.matrix_world @ (b.tail if duoi else b.head)

def mo_rong(bc):
    W = {}
    for u, w in bc.items():
        hit = [q for q in DON_VI if q == u or q.replace('-left', '').replace('-right', '') == u]; assert hit, u
        for q in hit: W[q] = W.get(q, 0) + w
    return W

# ================== da, mắt, tóc, vải ==================
def _nut(m):
    nt = m.node_tree; N, K = nt.nodes, nt.links; b = next((n for n in N if n.type == 'BSDF_PRINCIPLED'), None); return N, K, b
def _mt(N, K, op, a, b=None, kep=False):
    n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = kep
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: K.new(x, n.inputs[i])
    return n.outputs[0]
def _map(N, K, v, a, b, c=0., d=1.):
    n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; K.new(v, n.inputs['Value'])
    for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d)): n.inputs[k].default_value = x
    return n.outputs[0]
def _nhieu(N, K, v, sc, de=3, ro=.55):
    n = N.new('ShaderNodeTexNoise'); K.new(v, n.inputs['Vector']); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = de; n.inputs['Roughness'].default_value = ro; return n.outputs['Fac']
def _tron(N, K, f, a, b, kieu='MIX'):
    n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = kieu; n.clamp_factor = True
    for i, x in ((0, f), (6, a), (7, b)):
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1) if len(x) == 3 else x
        else: K.new(x, n.inputs[i])
    return n.outputs[2]
def _mau(K, b):
    i = b.inputs['Base Color']; return i.links[0].from_socket if i.is_linked else tuple(i.default_value)
def _gop(N, K, b, cao, xa, manh=1.0):
    n = N.new('ShaderNodeBump'); n.inputs['Strength'].default_value = manh; n.inputs['Distance'].default_value = xa; i = b.inputs['Normal']
    if i.is_linked: K.new(i.links[0].from_socket, n.inputs['Normal'])
    K.new(cao, n.inputs['Height']); K.new(n.outputs[0], i)
def _toado(N, loai='Object'): return N.new('ShaderNodeTexCoord').outputs[loai]

def khoa_hoa_van(s):
    """Ghim hoa văn thủ tục vào dáng gốc (thuộc tính rest_position) để vết bẩn, vân da không trôi khi nhân vật cử động."""
    n = 0; xong = set()
    for o in s.rig.children_recursive:
        if o.type != 'MESH': continue
        o.add_rest_position_attribute = True
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.use_nodes or m.name in xong: continue
            xong.add(m.name); cay = [m.node_tree]
            while cay:
                nt = cay.pop(); cay += [q.node_tree for q in nt.nodes if q.type == 'GROUP' and q.node_tree]; L = [l for l in nt.links if l.from_node.type == 'TEX_COORD' and l.from_socket.name in ('Object', 'Generated')]
                if not L: continue
                a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rest_position'; a.label = 'dáng gốc'
                for l in L: nt.links.new(a.outputs['Vector'], l.to_socket); n += 1
    return n
def hinh_goc(s, o=None):
    """Toạ độ dáng gốc (đã trộn hình thể, chưa tính xương)."""
    me = (o or s.body).data; n = len(me.vertices)
    if not me.shape_keys: a = np.empty(n * 3); me.vertices.foreach_get('co', a); return a.reshape(-1, 3)
    kb = me.shape_keys.key_blocks; q = np.empty(n * 3); kb[0].data.foreach_get('co', q); B = q.reshape(-1, 3).copy(); P = B.copy()
    for k in kb[1:]:
        if k.value and not k.name.startswith('bc_'): k.data.foreach_get('co', q); P += k.value * (q.reshape(-1, 3) - B)
    return P
def moc_mat(s):
    e = hinh_goc(s, s.phu.get('high-poly') or s.phu.get('low-poly')); L, Rr = e[e[:, 0] > 0].mean(0), e[e[:, 0] < 0].mean(0); return Vector(L), Vector(Rr)
def thuoc_tinh(s, ten, v):
    a = s.body.data.attributes.get(ten) or s.body.data.attributes.new(ten, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(v, np.float32))
def dinh_tai():
    """Số hiệu các đỉnh thuộc vành tai (lấy từ target tai CC0 của MakeHuman): tóc không mọc ở đây."""
    import gzip
    if not hasattr(dinh_tai, 'kq'):
        MH.enable(); goc = Path(sys.modules[MH.svc('HumanService').__module__].__file__).parents[1] / 'data/targets/ears'; dinh_tai.kq = set()
        for f in goc.glob('?-ear-trans-up.target.gz'): D = {int(q[0]): sum(float(x) ** 2 for x in q[1:]) ** .5 for q in (l.split() for l in gzip.open(f, 'rt')) if len(q) == 4 and q[0].isdigit()}; m = max(D.values()); dinh_tai.kq |= {i for i, v in D.items() if v > .96 * m}
        print('TAI', len(dinh_tai.kq), flush=True)
    return dinh_tai.kq
def mat_na_tay(s):
    """Mặt nạ mu bàn tay, khớp ngón, quanh móng (0..1) để vết dầu bám đúng chỗ."""
    P = hinh_goc(s); W = np.zeros(len(P)); B = s.rig.data.bones; ten = {g.index: g.name for g in s.body.vertex_groups}
    for v in s.body.data.vertices:
        for g in v.groups:
            t = ten.get(g.group, '')
            if t.startswith(('wrist.', 'metacarpal', 'finger')): W[v.index] += g.weight * (.75 if t.startswith('wrist') else 1)
    nn = np.empty(len(P) * 3, np.float32); s.body.data.vertices.foreach_get('normal', nn); nn = nn.reshape(-1, 3)
    for sd, sg in (('L', 1), ('R', -1)):
        d = (B['finger3-1.' + sd].tail_local - B['finger3-1.' + sd].head_local).normalized(); n = B['finger5-1.' + sd].head_local - B['finger2-1.' + sd].head_local; p = d.cross(n).normalized(); lo = B['finger1-3.' + sd].tail_local - (B['finger2-1.' + sd].head_local + B['wrist.' + sd].head_local) / 2; p = -p if p.dot(lo) > 0 else p; ben = np.sign(P[:, 0]) == sg; W[ben] *= np.clip(.42 + .72 * (nn[ben] @ np.array(p)), .12, 1) * (1 if sg > 0 else .8)
    return np.clip(W, 0, 1)
def anh_nep(s, seed=0):
    """Ảnh nếp nhăn vẽ bằng nét thuôn, chiếu thẳng từ trước vào mặt (đơn vị = khoảng cách hai mắt): trán, giữa mày, đuôi mắt, bọng mắt, rãnh mũi má, khoé miệng, má."""
    n, rong = 1024, 3.8; rg = np.random.default_rng(seed + sum(map(ord, s.ma))); A = np.zeros((n, n), np.float32)
    def net(P_, w, a):
        P_ = np.array(P_, float); t = np.linspace(0, 1, 260); tt = np.linspace(0, 1, len(P_)); q = np.polyfit(tt, P_, min(3, len(P_) - 1)); X = sum(q[-1 - k][None, :] * t[:, None] ** k for k in range(len(q))); X[:, 1] += .010 * np.sin(t * rg.uniform(7, 12) + rg.uniform(0, 6)); g = np.sin(np.pi * np.clip(t, .02, .98)) ** .5 * (.75 + .25 * np.sin(t * rg.uniform(9, 17) + rg.uniform(0, 6)))
        for (x, z), k in zip(X, g):
            i, j = (x / rong + .5) * n, (z / rong + .5) * n; r = w * n / rong; m = int(r * 3 + 2); a0, a1, b0, b1 = max(0, int(j) - m), min(n, int(j) + m + 1), max(0, int(i) - m), min(n, int(i) + m + 1)
            if a0 < a1 and b0 < b1: Y, Z = np.mgrid[a0:a1, b0:b1]; A[a0:a1, b0:b1] = np.maximum(A[a0:a1, b0:b1], a * k * np.exp(-((Y - j) ** 2 + (Z - i) ** 2) / (2 * r * r)))
    for h, a, x in ((.60, .55, .60), (.74, .85, .72), (.89, .80, .66), (1.03, .50, .48)): net([(-x, h - .05), (-x * .4, h + .02), (x * .3, h + .015), (x, h - .06)], .013, a)
    for e in (-1, 1):
        net([(e * .11, .10), (e * .09, .28), (e * .12, .44)], .014, .75)
        for g, a, l in ((26, .60, .28), (6, .85, .33), (-15, .75, .30), (-34, .45, .24)): c, d = math.cos(R(g)), math.sin(R(g)); net([(e * .80, .00 + .10 * d), (e * (.80 + l * .5 * c), .00 + (.10 + l * .5) * d - .008), (e * (.80 + l * c), (.10 + l) * d - .03)], .010, a)
        net([(e * .24, -.17), (e * .48, -.27), (e * .76, -.17)], .013, .70); net([(e * .26, -.26), (e * .48, -.38), (e * .70, -.33)], .015, .55)
        net([(e * .27, -.55), (e * .42, -.76), (e * .52, -.98), (e * .55, -1.16)], .022, 1.); net([(e * .43, -1.20), (e * .47, -1.34), (e * .45, -1.52)], .016, .65)
        net([(e * .78, -.62), (e * .80, -.86), (e * .72, -1.10)], .019, .20); net([(e * .92, -.52), (e * .93, -.80), (e * .86, -1.05)], .018, .13)
    B = np.zeros_like(A)   # đốm tuổi, để ở kênh xanh lục
    for _ in range(26): x, z, r = rg.uniform(-1.1, 1.1), rg.choice([rg.uniform(.45, 1.35), rg.uniform(-1.0, -.35)]), rg.uniform(.016, .046); Y, Z = np.mgrid[0:n, 0:n]; B = np.maximum(B, rg.uniform(.3, .8) * np.clip(1.6 - np.sqrt(((Y - (z / rong + .5) * n) * rg.uniform(.8, 1.3)) ** 2 + (Z - (x / rong + .5) * n) ** 2) / (r * n / rong), 0, 1))
    im = bpy.data.images.new(s.ma + '_nep_nhan', n, n); im.colorspace_settings.name = 'Non-Color'; px = np.ones((n, n, 4), np.float32); px[:, :, 0] = np.clip(A, 0, 1); px[:, :, 1] = np.clip(B, 0, 1); px[:, :, 2] = 0; im.pixels.foreach_set(px.ravel()); f = str(Path(__import__('tempfile').mkdtemp()) / 'nep.png'); im.filepath_raw = f; im.file_format = 'PNG'; im.save(); im.source = 'FILE'; im.reload(); im.colorspace_settings.name = 'Non-Color'; im.pack(); return im, rong
def da(s, sss=.10, do_=.16, tan=.0, nham=.52, rau=None, ban=None, nhan=None, bao=1., dau=0., nep=0.):
    """Da: tán xạ dưới da nhẹ, lỗ chân lông mịn, vùng trán–mũi hơi bóng, má mũi tai hơi hồng. Không đổi khối mặt."""
    P = hinh_goc(s); L, Rr = moc_mat(s); d = (L - Rr).length; c = (L + Rr) / 2; f = lambda x, y, z, r: np.exp(-(((P - np.array([x, y, z])) / np.array(r)) ** 2).sum(1)); y = c.y - .02
    bong = np.clip(f(0, y - .02, c.z + .75 * d, (.8 * d, .06, .5 * d)) + f(0, y - .035, c.z - .55 * d, (.26 * d, .05, .6 * d)) + .5 * f(0, y - .01, c.z - 2.0 * d, (.4 * d, .05, .25 * d)), 0, 1); hong = np.clip(sum(f(e * .72 * d, y, c.z - .75 * d, (.42 * d, .06, .36 * d)) for e in (-1, 1)) + 1.1 * f(0, y - .035, c.z - .72 * d, (.24 * d, .05, .25 * d)), 0, 1)
    ria = f(0, y - .03, c.z - .98 * d, (.40 * d, .05, .10 * d)) + f(0, y - .02, c.z - 1.62 * d, (.50 * d, .06, .26 * d)) + .8 * sum(f(e * .82 * d, y + .03, c.z - 1.38 * d, (.30 * d, .06, .26 * d)) + .7 * f(e * 1.02 * d, y + .065, c.z - .75 * d, (.12 * d, .025, .5 * d)) for e in (-1, 1))
    thuoc_tinh(s, 'da_bong', bong); thuoc_tinh(s, 'da_hong', hong); thuoc_tinh(s, 'da_rau', np.clip(ria * 1.25 - .12, 0, 1))
    dau and thuoc_tinh(s, 'da_dau', mat_na_tay(s)); nep and thuoc_tinh(s, 'da_nep', np.clip((c.y + .062 - P[:, 1]) / .02, 0, 1) * (P[:, 2] > c.z - 1.75 * d)); IN = anh_nep(s) if nep else None
    if nep: g_ = s.body.data.attributes.get('da_goc') or s.body.data.attributes.new('da_goc', 'FLOAT_VECTOR', 'POINT'); g_.data.foreach_set('vector', np.asarray(P, np.float32).ravel())   # nếp nhăn chiếu theo dáng đã trộn, không theo rest_position (dáng chưa trộn) nên không lệch chỗ
    for sl in s.body.material_slots:
        m = sl.material
        if not m or not m.use_nodes: continue
        N, K, b = _nut(m)
        if not b: continue
        T = _toado(N); at = lambda t: (lambda n: (setattr(n, 'attribute_name', t), n.outputs['Fac'])[1])(N.new('ShaderNodeAttribute')); col = _mau(K, b)
        for n in [n for n in N if n.type == 'ATTRIBUTE' and n.attribute_name == 'Khai_stubble']:   # râu lún phún: chấm li ti thay cho mảng xám phẳng
            for l in list(n.outputs['Fac'].links): K.new(_mt(N, K, 'MULTIPLY', at('da_rau'), _mt(N, K, 'ADD', _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 1700, 1), .47, .60), .42), .10), True), l.to_socket)
        if nhan: col = _tron(N, K, .8, col, nhan, 'MULTIPLY')
        if bao != 1 and not isinstance(col, tuple): h_ = N.new('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value = bao; K.new(col, h_.inputs['Color']); col = h_.outputs[0]
        if not m.name.endswith(('.lips', 'nails')):
            col = _tron(N, K, _mt(N, K, 'MULTIPLY', at('da_hong'), do_ * 2.2), col, (.62, .20, .13), 'SOFT_LIGHT'); g = _map(N, K, _nhieu(N, K, T, 38, 5, .62), .32, .68, .90, 1.08); col = _tron(N, K, 1.0, col, (lambda c_: (K.new(g, c_.inputs[0]), K.new(g, c_.inputs[1]), K.new(g, c_.inputs[2]), c_.outputs[0])[3])(N.new('ShaderNodeCombineXYZ')), 'MULTIPLY')
            if tan: h = _map(N, K, _nhieu(N, K, T, 260, 2), .66, .74, 0, tan); col = _tron(N, K, h, col, (.20, .09, .045))
        if rau and not m.name.endswith(('.lips', 'nails')): col = _tron(N, K, _mt(N, K, 'MULTIPLY', at('da_rau'), _mt(N, K, 'ADD', _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 1700, 1), .47, .60), rau), rau * .28), True), col, (.045, .030, .021))
        if ban: h = _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 9, 6, .65), .50, .68), ban); col = _tron(N, K, h, col, (.07, .055, .042))
        if dau and not m.name.endswith('.lips'): h = _mt(N, K, 'MULTIPLY', at('da_dau'), _mt(N, K, 'ADD', _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 34, 7, .66), .44, .60), dau), _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 150, 4, .6), .46, .66), dau * .45)), True); col = _tron(N, K, h, col, (.030, .022, .017))
        cao_nep = None
        if nep and not m.name.endswith(('.lips', 'nails')):
            q = N.new('ShaderNodeSeparateXYZ'); g_ = N.new('ShaderNodeAttribute'); g_.attribute_name = 'da_goc'; K.new(g_.outputs['Vector'], q.inputs[0]); u_ = N.new('ShaderNodeCombineXYZ'); K.new(_mt(N, K, 'ADD', _mt(N, K, 'MULTIPLY', q.outputs[0], 1 / (IN[1] * d)), .5 - c.x / (IN[1] * d)), u_.inputs[0]); K.new(_mt(N, K, 'ADD', _mt(N, K, 'MULTIPLY', q.outputs[2], 1 / (IN[1] * d)), .5 - c.z / (IN[1] * d)), u_.inputs[1]); t_ = N.new('ShaderNodeTexImage'); t_.image = IN[0]; t_.extension = 'CLIP'; K.new(u_.outputs[0], t_.inputs[0]); w_ = N.new('ShaderNodeSeparateColor'); K.new(t_.outputs[0], w_.inputs[0]); cao_nep = _mt(N, K, 'MULTIPLY', w_.outputs[0], at('da_nep')); col = _tron(N, K, _mt(N, K, 'MULTIPLY', cao_nep, .62 * nep, True), col, (.50, .30, .24), 'MULTIPLY'); col = _tron(N, K, _mt(N, K, 'MULTIPLY', _mt(N, K, 'MULTIPLY', w_.outputs[1], at('da_nep')), .50 * nep, True), col, (.62, .44, .34), 'MULTIPLY')
        if not isinstance(col, tuple): K.new(col, b.inputs['Base Color'])
        r = _mt(N, K, 'ADD', _mt(N, K, 'MULTIPLY', _nhieu(N, K, T, 420, 3), .22), nham - .11); r = _mt(N, K, 'SUBTRACT', r, _mt(N, K, 'MULTIPLY', at('da_bong'), .09)); K.new(r, b.inputs['Roughness']); b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1., .32, .16); b.inputs['Subsurface Scale'].default_value = .010; b.inputs['Specular IOR Level'].default_value = .42
        v = N.new('ShaderNodeTexVoronoi'); v.feature = 'F1'; K.new(T, v.inputs['Vector']); v.inputs['Scale'].default_value = 1050; _gop(N, K, b, _map(N, K, v.outputs['Distance'], .0, .55), .00016, .55)
        if cao_nep is not None: _gop(N, K, b, _mt(N, K, 'MULTIPLY', cao_nep, -1.), .0016 * nep, .9)
    return s
def mat_uot(s, mau=(.10, .052, .028)):
    """Mắt: nâu sẫm, bớt đỏ, bề mặt ướt có điểm sáng."""
    o = s.phu.get('high-poly') or s.phu.get('low-poly')
    for sl in o.material_slots:
        m = sl.material; N, K, b = _nut(m)
        if not b: continue
        c = _mau(K, b)
        if not isinstance(c, tuple): h = N.new('ShaderNodeHueSaturation'); h.inputs['Hue'].default_value = .518; h.inputs['Saturation'].default_value = .80; h.inputs['Value'].default_value = .95; K.new(c, h.inputs['Color']); K.new(h.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .10; b.inputs['Coat Weight'].default_value = 1.0; b.inputs['Coat Roughness'].default_value = .02
    for k in ('teeth_base', 'tongue01'):
        for sl in (s.phu[k].material_slots if k in s.phu else ()): N, K, b = _nut(sl.material); c = _mau(K, b); K.new(_tron(N, K, 1.0, c, (1.0, .90, .76) if k == 'teeth_base' else (.85, .62, .58), 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .30; b.inputs['Emission Color'].default_value = (1., .90, .76, 1) if k == 'teeth_base' else (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = 0; k == 'teeth_base' and rang_loi(N, K, b, c)   # chỉ răng được bù sáng, lợi giữ hồng sẫm
    return s
def rang_loi(N, K, b, c):
    """Tách răng và lợi theo độ đậm màu của ảnh: răng sáng nhẹ bù khoang miệng tối, lợi hồng sẫm và không phát sáng."""
    if isinstance(c, tuple): b.inputs['Emission Strength'].default_value = .13; return
    q = N.new('ShaderNodeSeparateColor'); q.mode = 'HSV'; K.new(c, q.inputs[0]); r = _map(N, K, q.outputs[1], .24, .42, 1, 0); cu = b.inputs['Base Color'].links[0].from_socket; K.new(_tron(N, K, r, (.30, .085, .075), cu), b.inputs['Base Color']); K.new(_mt(N, K, 'MULTIPLY', r, .09), b.inputs['Emission Strength'])
def vl_toc(ten, mau=(.022, .014, .010), nham=.40):
    """Sợi tóc sẫm: Principled đủ giống và nhanh trên CPU; mỗi sợi lệch sáng nhẹ."""
    m = bpy.data.materials.new(ten); m.use_nodes = True; N, K, b = _nut(m); h = N.new('ShaderNodeHairInfo'); bac_ = max(mau) > .12; g = _map(N, K, h.outputs['Random'], 0, 1, .34 if bac_ else .45, 1.75 if bac_ else 2.5); g = _mt(N, K, 'MULTIPLY', g, _map(N, K, h.outputs['Intercept'], 0, .55, .62, 1.12)); c = N.new('ShaderNodeCombineXYZ'); K.new(g, c.inputs[0]); [K.new(_mt(N, K, 'POWER', g, e_), c.inputs[i + 1]) for i, e_ in enumerate((.92, .82))]; K.new(_tron(N, K, 1.0, mau, c.outputs[0], 'MULTIPLY'), b.inputs['Base Color']); b.inputs['Roughness'].default_value = nham; b.inputs['Specular IOR Level'].default_value = .45; b.inputs['Anisotropic'].default_value = .5; m.diffuse_color = (*mau, 1); return m
def anh_alpha(o):
    """Độ phủ của kiểu tóc CC0 theo ảnh: hàm(điểm, mặt) → 0..1."""
    im = next((n.image for sl in o.material_slots for n in sl.material.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.channels == 4), None)
    if im is None: return lambda p, f: 1.0
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[:, :, 3]; uv = o.data.uv_layers.active.data; H = [v.co.copy() for v in o.data.vertices]
    def f_(p, f):
        q = o.data.polygons[f]; W = [1 / ((Vector(p) - H[v]).length + 1e-5) ** 2 for v in q.vertices]; t = sum(W); u = sum(uv[l].uv[0] * k for l, k in zip(q.loop_indices, W)) / t; v = sum(uv[l].uv[1] * k for l, k in zip(q.loop_indices, W)) / t; return float(a[int(v % 1 * h) % h, int(u % 1 * w) % w])
    return f_
def lam_mem(Q, X, v, r):
    """Trung bình giá trị v của các điểm X trong bán kính r quanh từng điểm Q (đường chân tóc liền, không loang đốm)."""
    from mathutils.kdtree import KDTree
    k = np.arange(len(X)) if len(X) < 9000 else np.random.default_rng(3).choice(len(X), 9000, replace=False); t = KDTree(len(k)); [t.insert(Vector(X[i]), j) for j, i in enumerate(k)]; t.balance(); w = np.asarray(v)[k]; ra = np.zeros(len(Q))
    for i, q in enumerate(Q): h = [j for _, j, _ in t.find_range(Vector(q), r)]; ra[i] = w[h].mean() if h else 0.
    return ra
def toc_soi(s, key, kieu='vuot', n=40000, dai=(.046, .014, .010), nang=.013, lech=.32, mau=(.022, .014, .010), seed=7, pt=8, ban_kinh=.00023, giu=.46, xa=.011, an=('Swept lock',), the_an=True, ben=.0028, kin=False):
    """Tóc ngắn từng sợi: mọc trên da đầu nơi kiểu tóc CC0 phủ, chải theo hướng, chụm lọn ở ngọn. kieu: vuot (vuốt sau), re (rẽ ngôi), dung (húi cua)."""
    G = np.random.default_rng(seed); o = s.phu[key]; P = hinh_goc(s); H = hinh_goc(s, o); th = BVHTree.FromPolygons([Vector(p) for p in H], [tuple(q.vertices) for q in o.data.polygons]); L, Rr = moc_mat(s); c = Vector((0, (L.y + Rr.y) / 2 + .085, L.z + .02)); gi = s.body.vertex_groups['body'].index if 'body' in s.body.vertex_groups else None
    me = s.body.data; tai = dinh_tai(); F = [q for q in me.polygons if P[q.vertices[0]][2] > L.z - .10 and q.vertices[0] < 13380 and not all(v in tai for v in q.vertices)]; T = []
    for q in F:
        v = list(q.vertices); T += [(v[0], v[i], v[i + 1]) for i in range(1, len(v) - 1)]
    T = np.array(T); A, B_, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; nr = np.cross(B_ - A, C - A); ar = np.linalg.norm(nr, axis=1); nr /= ar[:, None] + 1e-12; g = (A + B_ + C) / 3; sau = lambda p: p[1] > c.y + .005 and p[2] > L.z - .015; ok = np.array([(lambda h: h[0] is not None and h[3] < (xa * 2.2 if sau(p) else xa))(th.find_nearest(Vector(p))) for p in g]) & ((g - np.array(c)) * nr).sum(1).__gt__(0)
    T, nr, ar = T[ok], nr[ok], ar[ok]; A, B_, C = A[ok], B_[ok], C[ok]; k = G.choice(len(T), n, p=ar / ar.sum()); u, v = np.sqrt(G.random(n)), G.random(n); X = (1 - u)[:, None] * A[k] + (u * (1 - v))[:, None] * B_[k] + (u * v)[:, None] * C[k]; Z = nr[k]
    tren = np.clip((Z[:, 2] - .30) / .42, 0, 1); tren = tren * tren * (3 - 2 * tren); gay = np.clip((X[:, 1] - c.y - .02) / .05, 0, 1) * (1 - tren)
    if kieu == 'vuot': d = np.stack([np.full(n, lech), np.ones(n), np.zeros(n)], 1)
    elif kieu == 're': d = np.stack([np.where(X[:, 0] < -.028, -1.0, 1.0), np.full(n, .35), np.zeros(n)], 1)
    else: d = np.stack([G.normal(0, .5, n), G.normal(.3, .5, n), np.zeros(n)], 1)
    d2 = np.stack([np.sign(X[:, 0]) * .05, np.full(n, .55), np.full(n, -1.0)], 1); d = d * tren[:, None] + d2 * (1 - tren)[:, None]; d += G.normal(0, .13, (n, 3)); d -= (d * Z).sum(1)[:, None] * Z; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    Ln = (dai[0] * tren + dai[1] * (1 - tren) * (1 - gay) + dai[2] * gay) * G.uniform(.62, 1.18, n); al = anh_alpha(o); mep = np.array([1.0 if sau(p) else (lambda h: al(h[0], h[2]))(th.find_nearest(Vector(p))) for p in X]); mep = np.clip((lam_mem(X, X, mep, .011) - .24) * 3.2, 0, 1) if kieu == 'dung' or kin else mep; giu_ = G.random(n) * .55 + .12 < mep; Up = nang * tren + ben * (1 - tren)
    da_ = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(q.vertices) for q in F]); Q = np.zeros((n, pt, 3)); Q[:, 0] = X - Z * .001; D = d.copy(); pos = X.copy(); st = Ln / (pt - 1)
    for j in range(1, pt):
        t = j / (pt - 1); pos = pos + D * st[:, None]; h_ = Up * np.sin(np.pi * min(1, t * .86 + .06)) ** .8 * G.uniform(.75, 1.2, n)
        for i in range(n):
            q, nn, _, _ = da_.find_nearest(Vector(pos[i])); nn = np.array(nn); D[i] -= nn * D[i].dot(nn); D[i] /= np.linalg.norm(D[i]) + 1e-9; pos[i] = np.array(q); Q[i, j] = pos[i] + nn * (h_[i] + .0006)
    m = max(40, n // 55); tm = G.choice(n, m, replace=False); w = np.argmin(((X[:, None, :] - X[tm][None]) ** 2).sum(2), 1) if n * m < 2e7 else np.concatenate([np.argmin(((X[i:i + 1000, None] - X[tm][None]) ** 2).sum(2), 1) for i in range(0, n, 1000)]); t = np.linspace(0, 1, pt)[None, :, None]; Q = Q + (Q[tm][w] + (X - X[tm][w])[:, None] * .55 - Q) * giu * t ** 1.4; Q = Q[giu_]; n = len(Q)
    cd = bpy.data.hair_curves.new(f'{s.ma}_toc_soi'); cd.add_curves([pt] * n); cd.position_data.foreach_set('vector', Q.astype(np.float32).ravel()); ra = cd.attributes.get('radius') or cd.attributes.new('radius', 'FLOAT', 'POINT'); ra.data.foreach_set('value', np.tile(np.linspace(ban_kinh, ban_kinh * .35, pt), n).astype(np.float32)); q = bpy.data.objects.new(cd.name, cd); s.sc.collection.objects.link(q); cd.materials.append(vl_toc(f'{s.ma}_toc', mau)); gan_xuong(s, q, 'head'); s.toc = q
    for sl in o.material_slots:
        N, K, b = _nut(sl.material); [K.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (*[x * .6 for x in mau], 1); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .1
    if the_an: o.hide_render = o.hide_viewport = True   # mảng thẻ tóc CC0 chỉ dùng làm khuôn mọc sợi
    for x in s.rig.children:
        if x.name.startswith(an): x.hide_render = x.hide_viewport = True
    return n
def gan_xuong(s, o, ten):
    """Gắn vật dựng ở toạ độ dáng gốc vào một xương."""
    b = s.rig.data.bones[ten]; o.parent = s.rig; o.parent_type = 'BONE'; o.parent_bone = ten; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); return o
def phan(o):
    """Tách các mảnh rời của một món đồ: trả mảng số hiệu theo đỉnh, xếp từ mảnh to."""
    n = len(o.data.vertices); p = list(range(n))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in o.data.edges: a, b = f(e.vertices[0]), f(e.vertices[1]); p[a] = b
    g = np.array([f(i) for i in range(n)]); u, c = np.unique(g, return_counts=True); th = {q: i for i, q in enumerate(u[np.argsort(-c)])}; return np.array([th[q] for q in g])
def vai(m, mau=None, nhan=None, bao=1.0, det=900, ban=.3, dau=0., bac=.35, nhau=.5, nham=.86, seed=0., bo_anh=False):
    """Vải: giữ ảnh gốc hoặc nhuộm lại, thêm sợi dệt, nếp nhàu, bạc màu ở gờ, bẩn và vết dầu loang."""
    N, K, b = _nut(m); T = N.new('ShaderNodeVectorMath'); T.operation = 'ADD'; K.new(_toado(N), T.inputs[0]); T.inputs[1].default_value = (seed * 3.1, seed * 1.7, seed * .9); T = T.outputs[0]; c = _mau(K, b)
    if bo_anh or isinstance(c, tuple): c = mau or c
    else:
        h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = bao; h.inputs['Value'].default_value = 1; K.new(c, h.inputs['Color']); c = h.outputs[0]
        if mau: bw = N.new('ShaderNodeRGBToBW'); K.new(c, bw.inputs[0]); g = _map(N, K, bw.outputs[0], .02, .55, .45, 1.35); q = N.new('ShaderNodeCombineXYZ'); [K.new(g, q.inputs[i]) for i in range(3)]; c = _tron(N, K, 1.0, q.outputs[0], mau, 'MULTIPLY')
        if nhan: c = _tron(N, K, 1.0, c, nhan, 'MULTIPLY')
    pn = N.new('ShaderNodeNewGeometry').outputs['Pointiness']; g = _mt(N, K, 'MULTIPLY', _map(N, K, pn, .515, .56), _map(N, K, _nhieu(N, K, T, 60, 5), .35, .65)); c = _tron(N, K, _mt(N, K, 'MULTIPLY', g, bac), c, (.62, .60, .55), 'SCREEN')
    if ban: h = _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 6.5, 7, .66), .46, .70), ban); c = _tron(N, K, h, c, (.075, .058, .042))
    if dau: h = _mt(N, K, 'MULTIPLY', _map(N, K, _nhieu(N, K, T, 11, 5, .5), .625, .68), dau); c = _tron(N, K, h, c, (.018, .014, .010))
    if isinstance(c, tuple): b.inputs['Base Color'].default_value = c if len(c) == 4 else (*c, 1)
    else: K.new(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = nham; b.inputs['Specular IOR Level'].default_value = .25; b.inputs['Sheen Weight'].default_value = .12
    w = N.new('ShaderNodeVectorMath'); w.operation = 'MULTIPLY'; K.new(T, w.inputs[0]); w.inputs[1].default_value = (1, 1, .42); q = _nhieu(N, K, w.outputs[0], 13, 3, .45); r = _mt(N, K, 'ABSOLUTE', _mt(N, K, 'SUBTRACT', q, .5)); _gop(N, K, b, _map(N, K, r, 0, .16), .0042 * nhau, .7); _gop(N, K, b, _nhieu(N, K, T, det, 2), .0005, .5); m.diffuse_color = (*((c if isinstance(c, tuple) else (mau or (.4, .4, .4)))[:3]), 1); return m
def vl(s, ten, mau, nham=.6, kim=0., **kw):
    m = bpy.data.materials.new(f'{s.ma}_{ten}'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*mau, 1); b.inputs['Roughness'].default_value = nham; b.inputs['Metallic'].default_value = kim; m.diffuse_color = (*mau, 1); [setattr(b.inputs[k.replace('_', ' ')], 'default_value', v) for k, v in kw.items()]; return m
def chia_vai(s, o, VL, luat):
    """Gán vật liệu theo mảnh rời: luat(số mảnh, tâm, cỡ) → chỉ số trong VL."""
    g = phan(o); P = hinh_goc(s, o); o.data.materials.clear(); [o.data.materials.append(m) for m in VL]; bang = {}
    for i in np.unique(g): q = P[g == i]; bang[i] = luat(i, q.mean(0), q.max(0) - q.min(0))
    for f in o.data.polygons: f.material_index = bang[g[f.vertices[0]]]
    return bang
