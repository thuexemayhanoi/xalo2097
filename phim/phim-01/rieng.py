"""Đồ dựng riêng cho phim 1, đều tự dựng: tường cờ lê, máy đo rung, giấy đo, đồng hồ ngày, mặt tiền gara, vết nứt, nhíp, quán nước, chim, mây.
xep.py nạp tệp này và gọi hàm theo mục "rieng" trong tờ khai. n, bay, an_hien, KHO, nap do xep.py gán vào."""
import bpy, bmesh, math, os, random, numpy as np
from mathutils import Vector, Matrix, Euler
R = math.radians; PH = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; VL = {}
def vl(ten, mau, nham=.6, kim=0., sang=0., ban=.35, co=6., bump=.12, mau2=None):
    if ten in VL: return VL[ten]
    m = bpy.data.materials.new('P1_' + ten); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Metallic'].default_value = kim
    tc = N.new('ShaderNodeTexCoord'); a = N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = co; a.inputs['Detail'].default_value = 7; a.inputs['Roughness'].default_value = .62; K.new(tc.outputs['Object'], a.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .38, .66; e[0].color = (*(mau2 or [c * (1 - ban) for c in mau]), 1); e[1].color = (*mau, 1); K.new(a.outputs['Fac'], r.inputs[0]); K.new(r.outputs[0], b.inputs['Base Color'])
    q = N.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = min(1, nham + .15); q.inputs['To Max'].default_value = max(.05, nham - .12); K.new(a.outputs['Fac'], q.inputs[0]); K.new(q.outputs[0], b.inputs['Roughness'])
    if bump: u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .02; K.new(a.outputs['Fac'], u.inputs['Height']); K.new(u.outputs[0], b.inputs['Normal'])
    if sang: b.inputs['Emission Color'].default_value = (*mau, 1); b.inputs['Emission Strength'].default_value = sang
    VL[ten] = m; return m
THEP = lambda: vl('thep', (.33, .33, .33), .42, .9, mau2=(.16, .13, .11)); GI = lambda: vl('gi', (.30, .12, .05), .8, .35, mau2=(.13, .07, .045), co=9); CAM = lambda: vl('cam', (.62, .16, .035), .5, .15, mau2=(.36, .11, .035)); GO = lambda: vl('go', (.28, .17, .09), .75, co=3); DEN = lambda: vl('den', (.025, .025, .028), .7); TRANG = lambda: vl('trang', (.78, .78, .76), .45); GIAY = lambda: vl('giay', (.76, .70, .56), .85, co=14, ban=.14, bump=.04); BT = lambda: vl('be_tong', (.32, .31, .29), .88, co=2.2, ban=.4, bump=.3); CAO = lambda: vl('cao_su', (.03, .03, .03), .8)
MT = lambda m: m if not isinstance(m, str) else {'go': GO, 'gi': GI, 'thep': THEP, 'cam': CAM, 'be_tong': BT, 'den': DEN, 'trang': TRANG, 'giay': GIAY, 'cao_su': CAO}[m]()
def luoi(ten, V, F, m, dong=0, cha=None, muot=False, ds=None):
    me = bpy.data.meshes.new(ten); me.from_pydata([tuple(v) for v in V], [], F); me.update(); o = bpy.data.objects.new('P1_' + ten, me); bpy.context.scene.collection.objects.link(o)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    if muot: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if ds: me.polygons.foreach_set('material_index', ds)
    o['dong'] = dong; o.parent = cha; return o
def hop(ten, co, vt, m, dong=0, cha=None, xoay=(0, 0, 0), vat=.006):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=co, verts=bm.verts); vat = min(vat, min(co) * .3)
    if vat > .0008: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=vat, segments=2, affect='EDGES', profile=.7)
    me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('P1_' + ten, me); bpy.context.scene.collection.objects.link(o); me.materials.append(MT(m)); o.location = vt; o.rotation_euler = [R(a) for a in xoay]; o['dong'] = dong; o.parent = cha; return o
def tru(ten, r, d, vt, m, dong=0, cha=None, xoay=(0, 0, 0), r2=None, k=32, vat=.004, day=True):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=day, segments=k, radius1=r, radius2=r if r2 is None else r2, depth=d)
    if vat and day and r2 is None: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6], offset=min(vat, r * .3, d * .3), segments=2, affect='EDGES')
    me = bpy.data.meshes.new(ten); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [len(p.vertices) == 4 for p in me.polygons]); o = bpy.data.objects.new('P1_' + ten, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); o.location = vt; o.rotation_euler = [R(a) for a in xoay]; o['dong'] = dong; o.parent = cha; return o
def ong(ten, P, r, m, dong=0, cha=None, k=8, kin=False):
    c = bpy.data.curves.new(ten, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = max(1, k // 4); s = c.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = kin
    for q, p in zip(s.points, P): q.co = (*p, 1)
    o = bpy.data.objects.new('P1_' + ten, c); c.materials.append(m); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new('P1_' + ten, me); bpy.context.scene.collection.objects.link(o); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o['dong'] = dong; o.parent = cha; return o
def goc(ten, vt=(0, 0, 0), xoay=(0, 0, 0), cha=None): e = bpy.data.objects.new('P1_' + ten, None); bpy.context.scene.collection.objects.link(e); e.location = vt; e.rotation_euler = [R(a) for a in xoay]; e.parent = cha; return e
def chu(noi_dung, vt, xoay, co, m, dong=0, cha=None, day=.004, can='CENTER', ngang=1.):
    c = bpy.data.curves.new('chu', 'FONT'); c.body = noi_dung; c.size = co; c.extrude = day; c.align_x = can; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(PH, check_existing=True); c.materials.append(m); o = bpy.data.objects.new('P1_chu_' + noi_dung[:12], c); bpy.context.scene.collection.objects.link(o); o.location = vt; o.rotation_euler = [R(a) for a in xoay]; o.scale.x = ngang; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new(o.name, me); q.matrix_world = o.matrix_world; q.location, q.rotation_euler, q.scale = o.location, o.rotation_euler, o.scale; bpy.data.objects.remove(o); bpy.context.scene.collection.objects.link(q); q['dong'] = dong; q.parent = cha; return q
def anh_vl(ten, nham=.85, sang=0.):
    """Vật liệu từ ảnh phim/phim-01/anh/<ten>.png."""
    im = bpy.data.images.load(os.getcwd() + f'/phim/phim-01/anh/{ten}.png', check_existing=True); m = bpy.data.materials.new('P1_' + ten); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexImage'); t.image = im; t.extension = 'EXTEND'; b = N['Principled BSDF']; K.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = nham
    if sang: K.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = sang
    return m
def to(ten, w, h, m, vt, xoay=(0, 0, 0), dong=0, cha=None, cong=.0, k=24, seed=1):
    """Tờ phẳng có UV, hơi cong; nằm trong mặt XY, tâm ở giữa."""
    g = random.Random(seed); p = [g.random() * 6 for _ in range(4)]; V = [((i / k - .5) * w, (j / k - .5) * h, cong * (math.sin(i / k * 5 + p[0]) * .5 + math.sin(j / k * 4 + p[1]) * .5 + ((i / k - .5) ** 2 + (j / k - .5) ** 2) * 1.6)) for j in range(k + 1) for i in range(k + 1)]; F = [(j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i + 1, (j + 1) * (k + 1) + i) for j in range(k) for i in range(k)]
    o = luoi(ten, V, F, m, dong, cha, True); u = o.data.uv_layers.new()
    for l in o.data.loops: v = l.vertex_index; u.data[l.index].uv = ((v % (k + 1)) / k, (v // (k + 1)) / k)
    o.location = vt; o.rotation_euler = [R(a) for a in xoay]; return o
# ---------- giấy đo rung (ảnh do giay.py vẽ sẵn) ----------
def to_giay(vt, xoay=(90, 0, 90), w=.62, h=.27, cuoi=False, dong=0, cha=None): e = goc('to_giay', vt, xoay, cha); to('giay_do', w, h, anh_vl('giay_do_cuoi' if cuoi else 'giay_do'), (0, 0, .004), cong=.012, dong=dong, cha=e); [hop('bang', (.07, .028, .002), (sx * w * .46, sy * h * .47, .012), vl('bang_keo', (.55, .50, .36), .5), dong, e, (0, 0, 40 * sx * sy)) for sx in (-1, 1) for sy in (-1, 1)]; return e
# ---------- tường cờ lê ----------
def _co_le(L=.20):
    k, F, V = [], [], []; bm = bmesh.new()
    def tam(P, d=.0055): f = bm.faces.new([bm.verts.new((x, 0, z)) for x, z in P]); r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, -d, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    w = L * .042; tam([(-w, -L * .10), (w, -L * .10), (w * .8, -L * .84), (-w * .8, -L * .84)]); n_ = 14
    for i in range(n_):   # vòng tròn đầu treo
        a, b = 2 * math.pi * i / n_, 2 * math.pi * (i + 1) / n_; ro, ri = L * .10, L * .058; tam([(ro * math.sin(a), ro * math.cos(a) - L * .03), (ro * math.sin(b), ro * math.cos(b) - L * .03), (ri * math.sin(b), ri * math.cos(b) - L * .03), (ri * math.sin(a), ri * math.cos(a) - L * .03)], .007)
    c = -L * .90; tam([(-w * .9, -L * .82), (w * .9, -L * .82), (L * .115, c + L * .01), (L * .115, c - L * .09), (L * .055, c - L * .10), (L * .05, c - L * .02), (0, c + L * .015), (-L * .05, c - L * .02), (-L * .055, c - L * .10), (-L * .115, c - L * .09), (-L * .115, c + L * .01)], .007)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('co_le'); bm.to_mesh(me); bm.free(); me.materials.append(vl('co_le', (.52, .53, .55), .3, .95, mau2=(.22, .19, .17), co=22)); return me
def tuong_co_le(vt=(-5.72, -6.6, 1.0), xoay=(0, 0, 90), hang=10, cot=40, dong=0, nghieng=None, buoc=.098, cao=.205):
    """400 cờ lê treo đinh. nghieng = [[khung, độ], ...] góc nghiêng chung, mỗi cây trễ khác nhau một chút."""
    e = goc('tuong_co_le', vt, xoay); W, H = cot * buoc, hang * cao; hop('bang_go', (W + .16, .03, H + .14), (W / 2 - buoc / 2, .035, H / 2 - .03), vl('bang_xanh', (.055, .14, .115), .7, co=4), 0, e); [hop('nep', (W + .2, .045, .05), (W / 2 - buoc / 2, .03, z), GO(), 0, e) for z in (-.09, H + .03)]
    g = random.Random(9); C = [_co_le(.15 + .012 * i) for i in range(5)]; N = [[k[0], k[1]] for k in nghieng or []]
    for j in range(hang):
        for i in range(cot):
            o = bpy.data.objects.new('P1_co_le', C[(4 - (i * 5) // cot + g.randint(0, 1)) % 5]); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = (i * buoc, .006, j * cao + .16); o['dong'] = dong; lech = g.gauss(0, .5); o.rotation_euler.y = R(lech)
            if N:
                tre = g.uniform(0, 2.2) + i * .02; ph = g.random() * 6
                for f in range(1, n + 1): a = float(np.interp(f - tre, [k[0] for k in N], [k[1] for k in N])); o.rotation_euler.y = R(lech + a + (.35 * math.sin(f * .9 + ph) if abs(a) > .5 else 0)); o.keyframe_insert('rotation_euler', index=1, frame=f)
    m = vl('dinh', (.5, .5, .5), .4, .9); V, F = [], []
    for j in range(hang):
        for i in range(cot):
            k = len(V); x, z = i * buoc, j * cao + .163; V += [(x + a, y, z + b) for y in (.02, -.012) for a, b in ((-.003, -.003), (.003, -.003), (.003, .003), (-.003, .003))]; F += [(k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7), (k + 4, k + 5, k + 6, k + 7)]
    luoi('dinh', V, F, m, 0, e)
def thung_co_le(vt=(2.0, -5.2, 0), dung=None, dong=1, m_=400):
    """Thùng gỗ đầy cờ lê; dung = [[khung, 0..1]]: 0 nằm lộn xộn, 1 dựng đứng hết."""
    e = goc('thung_co_le', vt, (0, 0, 12)); w, d, h = 1.35, .85, .46; [hop('van', c, p, GO(), 0, e) for c, p in (((w, .03, h), (0, -d / 2, h / 2)), ((w, .03, h), (0, d / 2, h / 2)), ((.03, d, h), (-w / 2, 0, h / 2)), ((.03, d, h), (w / 2, 0, h / 2)), ((w, d, .03), (0, 0, .015)))]; [hop('goc_sat', (.05, .05, h + .02), (x * w / 2, y * d / 2, h / 2), GI(), 0, e) for x in (-1, 1) for y in (-1, 1)]; hop('day_thung', (w - .05, d - .05, .16), (0, 0, .12), DEN(), 0, e)
    g = random.Random(4); C = [_co_le(.19 + .018 * i) for i in range(5)]
    for i in range(m_):
        o = bpy.data.objects.new('P1_co_le_thung', C[i % 5]); bpy.context.scene.collection.objects.link(o); o.parent = e; o['dong'] = dong; x, y = g.uniform(-w / 2 + .08, w / 2 - .08), g.uniform(-d / 2 + .08, d / 2 - .08); z = .24 + .17 * (i / m_); A = Euler((R(90 + g.gauss(0, 14)), R(g.gauss(0, 12)), R(g.uniform(0, 360)))).to_quaternion(); B = Euler((R(g.gauss(180, 1.5)), R(g.gauss(0, 1.5)), R(g.uniform(0, 360)))).to_quaternion(); tre = g.uniform(0, 3.5) + (x + w / 2) * 2; o.rotation_mode = 'QUATERNION'
        for f in range(1, n + 1) if dung else [1]:
            t = float(np.interp(f - tre, [k[0] for k in dung], [k[1] for k in dung])) if dung else 0; t = t * t * (3 - 2 * t); q = A.slerp(B, t); rung = R(1.2) * math.sin(f * 1.9 + i) * t; o.rotation_quaternion = q @ Euler((rung, rung * .7, 0)).to_quaternion(); o.location = (x, y, z + (.02 + .02 * (i % 7) / 7) * t); (o.keyframe_insert('rotation_quaternion', frame=f), o.keyframe_insert('location', frame=f)) if dung else None
    return e
# ---------- máy đo rung ----------
DINH = [.45, 1.25, 1.75, 2.15, 2.42]
def may_do(vt=(0, 0, 0), xoay=0, chay=None, dong=0, dinh=None, dai=2.6):
    """Mâm bánh xe làm lô cuốn, quả nặng treo, bút vạch lên băng giấy. chay = [[khung, mét giấy đã chạy]]; dinh = vị trí đỉnh theo mét."""
    e = goc('may_do', vt, (0, 0, xoay)); dg = dong if chay else 0; hop('de', (1.5, .5, .05), (0, 0, .43), GO(), 0, e); [hop('chan', (.06, .06, .42), (x * .68, y * .19, .21), GI(), 0, e) for x in (-1, 1) for y in (-1, 1)]; hop('giang', (1.3, .04, .04), (0, .19, .14), GI(), 0, e)
    L = goc('lo', (-.56, 0, .70), (90, 0, 0), e); tru('vanh', .215, .24, (0, 0, 0), THEP(), dg, L, k=48); [tru('gan_vanh', .225, .018, (0, 0, z), GI(), dg, L, k=48) for z in (-.12, .12)]; tru('moay', .06, .29, (0, 0, 0), CAM(), dg, L); [tru('lo_mam', .022, .27, (.13 * math.cos(a * 1.0472), .13 * math.sin(a * 1.0472), 0), DEN(), dg, L, k=16) for a in range(6)]; [hop('gia_lo', (.05, .03, .34), (-.56, s * .17, .58), CAM(), 0, e) for s in (-1, 1)]
    hop('cot', (.045, .045, .92), (.12, .2, .90), GI(), 0, e); hop('can', (.045, .34, .04), (.12, .05, 1.34), GI(), 0, e); T = goc('con_lac', (.12, -.02, 1.32), (0, 0, 0), e); ong('day', [(0, 0, 0), (0, 0, -.36)], .004, THEP(), dg, T); tru('qua_nang', .062, .15, (0, 0, -.42), vl('chi', (.12, .12, .13), .5, .8), dg, T, r2=.045); tru('nap_nang', .02, .03, (0, 0, -.335), CAM(), dg, T); hop('kep_but', (.03, .03, .03), (0, 0, -.51), CAM(), dg, T); tru('but', .007, .16, (0, 0, -.565), vl('but', (.05, .12, .36), .35), dg, T, k=12); tru('ngoi', .006, .03, (0, 0, -.655), DEN(), dg, T, r2=.001, k=12)
    D = dinh or DINH; m = anh_vl('bang_giay'); m2 = anh_vl('giay_trang'); hop('ban_do', (1.0, .28, .02), (.28, 0, .63), THEP(), 0, e); [hop('chan_ban_do', (.03, .03, .16), (x, y, .54), THEP(), 0, e) for x in (-.15, .7) for y in (-.11, .11)]
    # băng giấy: phần đã vẽ nằm bên phải ngòi bút (x > .12), phần trắng bên trái
    def bang(ten, a, b, mt, uv): k = 60; V = [(a + (b - a) * i / k, s * .12, .643 + (.0 if a + (b - a) * i / k < .74 else -((a + (b - a) * i / k - .74) ** 1.3) * .55)) for i in range(k + 1) for s in (-1, 1)]; o = luoi(ten, V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)], mt, dg, e, True); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((uv(V[l.vertex_index][0])), l.vertex_index % 2)) for l in o.data.loops]; return o
    s0 = chay[0][1] if chay else dai * .93; P = bang('giay_ve', .12, 1.05, m, lambda x: (s0 - (x - .12)) / dai); bang('giay_trang', -.56, .12, m2, lambda x: x / 1.2 + .5)
    if chay:
        N, K = m.node_tree.nodes, m.node_tree.links; t = next(x for x in N if x.type == 'TEX_IMAGE'); c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); K.new(c.outputs['UV'], mp.inputs[0]); K.new(mp.outputs[0], t.inputs[0])
        for f in range(1, n + 1):
            s = float(np.interp(f, [k[0] for k in chay], [k[1] for k in chay])); mp.inputs['Location'].default_value[0] = (s - s0) / dai; mp.inputs['Location'].keyframe_insert('default_value', frame=f); L.rotation_euler[1] = 0; L.rotation_euler = (R(90), s / .215, 0); L.keyframe_insert('rotation_euler', frame=f)
            x = sum(.52 * h_ * .24 * math.exp(-abs((s - d) / (10 / 2400 * dai)) ** 1.2) * math.cos((s - d) / (10 / 2400 * dai) * 5.5) for d, h_ in ((q, .8 + .12 * i / len(D)) for i, q in enumerate(D))); T.rotation_euler = (math.atan2(x, .66), 0, 0); T.keyframe_insert('rotation_euler', frame=f)
    return e
def cuon_giay(vt=(0, -6, .012), xoay=90, dai=6., rong=.42):
    """Cuộn giấy trải trên sàn, các đỉnh sát dần, đường đỏ kẻ qua đỉnh chạm vạch không."""
    e = goc('cuon', vt, (0, 0, xoay)); k = 160; V = [(dai * (i / k - .5), s * rong / 2, .006 + .010 * math.sin(i * .21 + s) * (1 - .5 * (i / k)) + (.0 if i > 3 else (3 - i) * .012)) for i in range(k + 1) for s in (-1, 1)]; o = luoi('cuon_giay', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(k)], anh_vl('cuon_giay'), 0, e, True); u = o.data.uv_layers.new(); [setattr(u.data[l.index], 'uv', ((l.vertex_index // 2) / k, l.vertex_index % 2)) for l in o.data.loops]; tru('loi_cuon', .055, rong + .01, (-dai / 2 - .03, 0, .06), GIAY(), 0, e, (90, 0, 0)); return e
# ---------- đồng hồ ngày ----------
def dong_ho_ngay(vt=(-1.6, 8.66, 2.35), xoay=(90, 0, 0), r=.62, kim=None, dong=0, tam=0.):
    """Đồng hồ tự chế, mặt chia 7 tới 0; kim = [[khung, ngày còn lại]]."""
    e = goc('dong_ho', vt, xoay); tru('vanh_dh', r, .09, (0, 0, .0), CAM(), 0, e, k=64); tru('mat_dh', r * .93, .02, (0, 0, .045), vl('mat_dh', (.74, .70, .58), .6, co=5, ban=.22), 0, e, k=64); D = DEN(); DO = vl('do', (.66, .06, .03), .5)
    ong('vien_dh', [(r * .955 * math.cos(a / 64 * 6.2832), r * .955 * math.sin(a / 64 * 6.2832), .055) for a in range(64)], .018, THEP(), 0, e, kin=True); G = lambda v: R(90 + v / 8 * 360)
    for i in range(8): a = G(i); chu(str(i), (r * .70 * math.cos(a), r * .70 * math.sin(a), .058), (0, 0, 0), r * .24, DO if i == 0 else D, 0, e, .002); hop('vach', (.016, r * .09, .004), (r * .87 * math.cos(a), r * .87 * math.sin(a), .058), DO if i == 0 else D, 0, e, (0, 0, math.degrees(a) - 90))
    for i in range(48): a = G(i / 6); hop('vach_nho', (.005, r * .04, .003), (r * .89 * math.cos(a), r * .89 * math.sin(a), .057), D, 0, e, (0, 0, math.degrees(a) - 90))
    chu('NGÀY', (0, -r * .30, .058), (0, 0, 0), r * .13, D, 0, e, .002); K = goc('kim', (0, 0, .075), (0, 0, 0), e); hop('kim_dai', (.028, r * .80, .010), (0, r * .28, 0), DO, dong, K); tru('truc_kim', .045, .03, (0, 0, 0), THEP(), dong, K); v0 = kim[0][1] if kim else 7
    K.rotation_euler.z = R(v0 / 8 * 360)
    if kim:
        for f in range(1, n + 1): v = float(np.interp(f, [k[0] for k in kim], [k[1] for k in kim])); K.rotation_euler.z = R(v / 8 * 360); K.keyframe_insert('rotation_euler', frame=f)
    return e
# ---------- nhíp, tấm giáp, đường hàn ----------
def nhip(vt, xoay=0, la=6, L=1.1, cong=.13, b=.07, dong=0, cha=None, nen=None, ten='nhip'):
    """Bộ nhíp lá cong; nen = [[khung, 0..1]]: 1 là ép thẳng."""
    e = goc(ten, vt, (0, 0, xoay), cha); day = .013
    for i in range(la):
        l = L * (1 - i * .13); k = 28
        def dg(c): V = []; [V.extend([(l * (j / k - .5), s * b / 2, c * (1 - (2 * (j / k - .5) * l / L) ** 2) * -1 + c + z - i * (day + .001)) for s in (-1, 1) for z in (0, day)]) for j in range(k + 1)]; return V
        V = dg(cong); F = []; [F.extend([(4 * j, 4 * j + 4, 4 * j + 6, 4 * j + 2), (4 * j + 1, 4 * j + 3, 4 * j + 7, 4 * j + 5), (4 * j, 4 * j + 1, 4 * j + 5, 4 * j + 4), (4 * j + 2, 4 * j + 6, 4 * j + 7, 4 * j + 3)]) for j in range(k)]; F += [(0, 2, 3, 1), (4 * k, 4 * k + 1, 4 * k + 3, 4 * k + 2)]; o = luoi(ten, V, F, vl('nhip', (.25, .22, .20), .45, .85, mau2=(.20, .09, .045), co=14), dong, e)
        if nen:
            o.shape_key_add(name='Basis'); K = o.shape_key_add(name='nen')
            for j, v in enumerate(dg(cong * -.12)): K.data[j].co = v
            for f in range(1, n + 1): K.value = float(np.interp(f, [q[0] for q in nen], [q[1] for q in nen])); K.keyframe_insert('value', frame=f)
        if i == 0 and L > .5:
            for s_ in (-1, 1):
                for t in (-1, 0, 1):
                    q_ = ong('tai_nhip', [(s_ * L / 2 + .026 * math.cos(a * .5236), t * b / 2, cong + .024 + .026 * math.sin(a * .5236)) for a in range(12)], .007, THEP(), dong, e, kin=True)
                    if nen and q_:
                        for f in range(1, n + 1): q_.location.z = -1.12 * cong * float(np.interp(f, [q[0] for q in nen], [q[1] for q in nen])); q_.keyframe_insert('location', frame=f)
    [hop('kep_nhip', (.05, b + .03, .02), (0, 0, z - .0), THEP(), dong, e) for z in (.022, -la * day - .012)]; return e
def duong_han(P, r=.011, dong=0, cha=None, run=.0, seed=1, moi=False):
    """Đường hàn vảy cá dọc theo P; run là độ run tay."""
    g = random.Random(seed); P = [Vector(p) for p in P]; L = sum((b - a).length for a, b in zip(P, P[1:])); k = max(6, int(L / (r * .75))); V, F, d0 = [], [], 0
    def tai(s):
        for a, b in zip(P, P[1:]):
            l = (b - a).length
            if s <= l: return a.lerp(b, s / l), (b - a).normalized()
            s -= l
        return P[-1], (P[-1] - P[-2]).normalized()
    bm = bmesh.new(); lx = ly = 0.
    for i in range(k):
        p, t = tai(L * i / (k - 1)); lx = lx * .7 + g.gauss(0, run); u = t.orthogonal().normalized(); w = t.cross(u); q = r * (1 + g.gauss(0, .10) + (abs(g.gauss(0, .5)) if run else 0)); M = Matrix.Translation(p + u * lx * .0 + w * lx) @ Matrix((*[(*x, 0) for x in Matrix((t * .75, u, w)).transposed()], (0, 0, 0, 1))) @ Matrix.Scale(q, 4); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1, matrix=M)
    me = bpy.data.meshes.new('duong_han'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(vl('han_moi', (.46, .46, .48), .32, .95, mau2=(.24, .20, .22), co=30) if moi else vl('han_cu', (.24, .16, .11), .6, .7, mau2=(.13, .07, .04), co=26)); o = bpy.data.objects.new('P1_duong_han', me); bpy.context.scene.collection.objects.link(o); o['dong'] = dong; o.parent = cha; return o
def tam_giap(vt, xoay=(0, 0, 0), w=1.5, h=1.1, dong=0, gay=False, B=None, B2=None, cong=None, ke=True):
    """Tấm giáp nằm trên hai kệ. gay=True: hai nửa rời, vết gãy răng cưa thẳng. B, B2: chuyển động từng nửa (bay). cong = [[khung, mét lún giữa]]."""
    e = goc('tam_giap', vt, xoay); r = random.Random(6); k = 40; Y = [(r.gauss(0, .006) + .010 * math.sin(i * .9)) for i in range(k + 1)]; ra = []
    if ke: [(hop('ke', (.10, h + .1, .30), (s * w * .40, 0, -.17), GO(), 0, e), hop('ke_chan', (.34, h * .5, .05), (s * w * .40, 0, -.335), GI(), 0, e)) for s in (-1, 1)]
    for s, C in ((-1, B), (1, B2)):
        q = goc('nua', (0, 0, 0), (0, 0, 0), e); V = [];
        for i in range(k + 1):
            yy = h * (i / k - .5); xs = [Y[i] + s * .001 + (s * w / 2 - Y[i]) * j / 16 for j in range(17)]
            V += [(x, yy, z) for x in xs for z in (.018, -.018)]
        c = 34; F = []
        for i in range(k):
            for j in range(16): a = i * c + 2 * j; F += [(a, a + 2, a + c + 2, a + c), (a + 1, a + c + 1, a + c + 3, a + 3)]
            F += [(i * c, (i + 1) * c, (i + 1) * c + 1, i * c + 1), (i * c + 32, i * c + 33, (i + 1) * c + 33, (i + 1) * c + 32)]
        for i in (0, k): F += [(i * c + 2 * j, i * c + 2 * j + 1, i * c + 2 * j + 3, i * c + 2 * j + 2) for j in range(16)]
        sg = vl('mat_gay', (.62, .62, .64), .35, .95, ban=.5, co=60, bump=.6); ds = []
        for i in range(k): ds += [0] * 32 + [1, 0]
        ds += [0] * 32; o = luoi('nua_giap', V, F, [vl('giap', (.42, .40, .37), .55, .75, mau2=(.24, .13, .08), co=5), sg], dong, q, ds=ds); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); [tru('bulong', .022, .02, (s * w * x, y * h, .026), THEP(), dong, q, k=6) for x in (.20, .45) for y in (-.42, .42)]
        duong_han([(s * .026 + .004, -h / 2, .019), (s * .026 + .004, h / 2, .019)], .009, dong, q, seed=3 + s, moi=True) if s < 0 or gay else None
        if C: bay(q, C)
        if cong:
            o.shape_key_add(name='Basis'); K = o.shape_key_add(name='lun')
            for j, v in enumerate(V): K.data[j].co = (v[0], v[1], v[2] - .1 * math.cos(min(1, abs(v[0]) / (w * .40)) * math.pi / 2))
            K.slider_min, K.slider_max = -2, 4
            for f in range(1, n + 1): K.value = float(np.interp(f, [z[0] for z in cong], [z[1] for z in cong])) * 10; K.keyframe_insert('value', frame=f)
        ra.append(q)
    return e
def cua_xe(vt=(0, 0, 0), xoay=(0, 0, 0), B=None, dong=1, cha=None, gan=None):
    """Cánh cửa trái Trâu Sắt, gốc ở giữa mép dưới; mặt ngoài nhìn +X."""
    e = goc('cua_xe', vt, xoay, cha); C = CAM(); hop('than_cua', (.045, 1.10, .84), (0, 0, .42), C, dong, e, vat=.015); [hop('khung_kinh', c, p, C, dong, e, vat=.01) for c, p in (((.04, .06, .66), (0, -.52, 1.16)), ((.04, .06, .66), (0, .52, 1.16)), ((.04, 1.10, .06), (0, 0, 1.49)))]; KX_ = vl('kinh_trong', (.10, .14, .15), .08, .0, bump=0); KX_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .32; hop('kinh_cua', (.008, 1.0, .62), (0, 0, 1.15), KX_, dong, e); hop('tay_nam', (.03, .17, .035), (.035, .42, .70), THEP(), dong, e); hop('nep_cua', (.012, 1.06, .025), (.026, 0, .36), DEN(), dong, e); [tru('ban_le', .022, .10, (.02, -.55, z), GI(), dong, e, k=12) for z in (.12, .66)]; hop('va', (.012, .42, .30), (.028, -.12, .20), GI(), dong, e); duong_han([(.036, -.33, .05), (.036, -.33, .35), (.036, .09, .35), (.036, .09, .05)], .008, dong, e, run=.004); chu('98', (.026, .30, .20), (90, 0, 90), .13, vl('chu_nga', (.70, .64, .50), .7), dong, e, .002)
    if B: bay(e, B)
    KHO['cua'] = e; return e
def lo_cua(cha): return hop('lo_cua', (.02, 1.06, 1.50), (1.105, -1.84, 1.62), DEN(), 1, cha)
# ---------- mặt tiền gara ngoài phố ----------
def gara_pho(cong='du', x=-5.75, y=-13.1, giay=None, den=1., dong=0, sau=9., trong=True):
    """Gara của Khải nhìn từ phố, mặt quay +X. cong: du | mot_canh | khong | bon_cot (tường đã đắp hết lên xe)."""
    e = goc('gara_pho', (x, y, 0)); G = vl('gach', (.30, .12, .075), .9, co=3, ban=.45, bump=.4); T = vl('ton', (.21, .22, .22), .55, .5, mau2=(.20, .10, .06), co=2.5); w, h = 5.2, 4.2
    [hop('cot_gara', (.42, .42, h), (-.1 - a * sau, s * (w / 2), h / 2), BT(), 0, e, vat=.02) for s in (-1, 1) for a in (0, 1)]; hop('nen_gara', (sau, w, .10), (-sau / 2, 0, .06), BT(), 0, e); hop('doc_len', (1.5, 4.4, .06), (.75, 0, .14), BT(), 0, e, (0, 4.5, 0))
    if cong != 'bon_cot':
        hop('vach_trai', (sau, .2, h), (-sau / 2, -w / 2, h / 2), G, 0, e); hop('vach_phai', (sau, .2, h), (-sau / 2, w / 2, h / 2), G, 0, e); hop('vach_sau', (.2, w, h), (-sau, 0, h / 2), G, 0, e); hop('mai', (sau + .5, w + .5, .10), (-sau / 2 + .1, 0, h + .05), T, 0, e); hop('bien_gara', (.12, 3.4, .62), (.12, 0, h - .30), DEN(), 0, e); chu('GARA SỐ 9', (.19, 0, h - .30), (90, 0, 90), .42, vl('neon_cam', (1., .42, .10), .4, sang=5. * den), 0, e, .012); hop('xa_ngang', (.36, w, .30), (-.1, 0, h - .62 + .0), GI(), 0, e)
        if trong: [hop('ke_trong', (.5, 1.9, .05), (-sau + .5, -1.2, z), GO(), 0, e) for z in (.6, 1.2, 1.8)]; r = random.Random(2); [hop('do_ke', (.28, r.uniform(.15, .38), r.uniform(.12, .36)), (-sau + .5, -2. + i * .33, .8 + .6 * (i % 3) + .0), [CAM(), GI(), THEP(), GO()][i % 4], 0, e) for i in range(6)]; hop('ban_trong', (.8, 1.7, .08), (-sau + 1.2, 1.4, .9), GO(), 0, e)
        l = bpy.data.lights.new('den_gara', 'AREA'); l.energy = 170 * den; l.color = (1, .62, .30); l.size = 2.2; o = bpy.data.objects.new('den_gara', l); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = (-sau * .45, 0, h - .35); [hop('tuyp', (1.6, .10, .05), (-sau * (.3 + .3 * i), 0, h - .2), vl('tuyp', (1., .72, .42), .4, sang=9. * den), 0, e) for i in range(2)]
    V = {'du': (-1, 1), 'mot_canh': (1,), 'khong': (), 'bon_cot': ()}[cong]
    for s in V:
        c = goc('canh_cong', (-.02, s * 1.19, 1.72), (0, 0, 0), e); hop('tam_cong', (.05, 2.34, 3.2), (0, 0, 0), T, dong, c); [hop('gan_cong', (.03, 2.34, .05), (.035, 0, z), GI(), dong, c) for z in (-1.5, -.5, .5, 1.5)]; [hop('song', (.02, .03, 3.2), (.03, -1.05 + .3 * i, 0), T, dong, c) for i in range(8)]; hop('chot', (.05, .34, .05), (.07, -s * .95, -.1), THEP(), dong, c); KHO['cong' + str(s)] = c
    if giay is not None: to_giay((.06 if 1 in V else .125, 1.0 if 1 in V else 2.6, 1.62), (90, 0, 90), 1.02 if 1 in V else .35, .44 if 1 in V else .151, cuoi=giay == 'cuoi', cha=e)
    if cong == 'bon_cot': hop('mai_con', (.1, w, .16), (-.1, 0, h), GI(), 0, e)
    KHO['gara'] = e; return e
# ---------- vết nứt ----------
def _nut(y, s0=3): return .55 * math.sin(y * .52 + s0) + .28 * math.sin(y * 1.27 + 1.1) + .13 * math.sin(y * 3.1 + .4)
def vet_nut(y0=-24, y1=6, rong=1.3, xx=0., sau=7., mo=None, doc='y', nuot=(), bo_vach=True, dat=None):
    """Khoét mặt đường thành vực. doc: 'y' chạy dọc phố, 'x' cắt ngang phố. mo = [[khung, 0..1]] tiến độ toác: các mảng đường rơi dần. Trả về hàm tâm vết nứt."""
    tl = 90; ys = [y0 + (y1 - y0) * i / tl for i in range(tl + 1)]; r = random.Random(12); mep = lambda y: max(.0, min(1., (y - y0) / 1.6, (y1 - y) / 1.6)) ** .7; rg = [rong * (.75 + .25 * math.sin(y * 1.9) + r.uniform(-.12, .12)) * mep(y) / 2 + .004 for y in ys]; g2 = [r.uniform(-.05, .05) for _ in ys]
    L = [(xx + _nut(y) - w + a, y) for y, w, a in zip(ys, rg, g2)]; P = [(xx + _nut(y) + w - a, y) for y, w, a in zip(ys, rg, g2)]; dao = (lambda p: (p[1] - 13., p[0] - 13.1 * 0)) if False else None
    X = (lambda x, y, z: (y, x + (dat or 0), z)) if doc == 'x' else (lambda x, y, z: (x, y, z)); V = [X(*p, z) for p in L + P[::-1] for z in (.6, -.9)]; m = len(V); F = [tuple(range(0, m, 2)), tuple(range(1, m, 2))[::-1]] + [(i, (i + 1) % m, (i + 3) % m, (i + 2) % m) for i in range(0, m, 2)]; dao_ = luoi('dao_nut', V, F, DEN()); bm = bmesh.new(); bm.from_mesh(dao_.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(dao_.data); bm.free(); dao_.hide_render = True; bpy.context.view_layer.update(); sc = bpy.context.scene; dem = 0
    for o in list(sc.objects):
        if o.type != 'MESH' or o.name.startswith('P1_') or o.hide_render or o.get('dong'): continue
        if not any(q in o.name for q in ('nen_pho', 'via_he', 'vach_duong', 'vach_qua', 'vung', 'nap_cong', 'mat_duong')): continue
        b = o.modifiers.new('khoet', 'BOOLEAN'); b.object = dao_; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'; dem += 1
    D = vl('dat_nut', (.24, .15, .085), .95, co=1.6, ban=.6, bump=1.); A = vl('nhua_nut', (.075, .075, .08), .85, co=9, bump=.8)
    for ten, C, s in (('trai', L, -1), ('phai', P, 1)):   # hai vách: lớp nhựa, lớp đất lởm chởm, tối dần
        T = [0, -.10, -.22, -.6, -1.2, -2.2, -3.6, -5.2, -sau]; V, F, ds = [], [], []; k = len(T)
        for i, (x, y) in enumerate(C): V += [X(x + s * (0 if j == 0 else (.03 + r.uniform(-.05, .09) * min(1, j * .5) * (1 + j * .22) - (.05 * j if j > 3 else 0))), y + (r.uniform(-.05, .05) if j else 0), z) for j, z in enumerate(T)]
        for i in range(tl):
            for j in range(k - 1): F.append((i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1)); ds.append(0 if j < 1 else 1)
        luoi('vach_nut_' + ten, V, F, [A, D], ds=ds)
    V = [X(a[0] - 1.5, a[1], -sau) for a in L] + [X(b[0] + 1.5, b[1], -sau) for b in P]; luoi('day_nut', V, [(i, i + 1, tl + 2 + i, tl + 1 + i) for i in range(tl)], DEN())
    if mo:   # mảng mặt đường đậy kín, rơi theo tiến độ
        N = [k for k in mo]; k = 0; i = 0
        while i < tl:
            b = min(tl, i + r.randint(2, 4)); dg = [L[j] for j in range(i, b + 1)] + [P[j] for j in range(b, i - 1, -1)]; cat = r.uniform(.3, .7); G = [[L[j] for j in range(i, b + 1)] + [tuple(Vector(L[j]).lerp(Vector(P[j]), cat + .08 * math.sin(j * 2.1))) for j in range(b, i - 1, -1)], [tuple(Vector(L[j]).lerp(Vector(P[j]), cat + .08 * math.sin(j * 2.1))) for j in range(i, b + 1)] + [P[j] for j in range(b, i - 1, -1)]]
            for q in G:
                c = Vector((sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q), 0)); a = len(q); V = [X(p[0], p[1], z) for z in (.004, -.16) for p in q]; o = luoi('mang_duong', V, [tuple(range(a)), tuple(range(2 * a - 1, a - 1, -1))] + [(j, a + j, a + (j + 1) % a, (j + 1) % a) for j in range(a)], VL.get('nhua_uot') or vl('nhua_uot', (.045, .046, .05), .45, co=5, bump=.3), 1); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); tc = Vector(X(c.x, c.y, 0)); o.data.transform(Matrix.Translation(-tc)); t_ = i / tl; f0 = float(np.interp(t_, [z[1] for z in N], [z[0] for z in N])) + r.uniform(-1.5, 2.5); w1 = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.4, .4)))
                for f in range(1, n + 1): u = max(0., (f - f0) / 24); o.location = tc + Vector((0, 0, -4.9 * u * u - .03 * min(1, u * 8))); o.rotation_euler = w1 * min(u, 2.) * 1.3; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
            i = b
    print('VET_NUT khoét', dem, 'vật'); return _nut
def manh_vun(vt, rong=1.2, so=40, co=.10, seed=3, vl_ten='nhua_nut', B=None):
    r = random.Random(seed); m = VL.get(vl_ten) or BT(); e = goc('vun', vt)
    for i in range(so): s = co * r.uniform(.25, 1.) ** 1.5; o = hop('vun', (s, s * r.uniform(.6, 1.), s * r.uniform(.4, .8)), (r.gauss(0, rong / 2), r.gauss(0, rong / 2), s * .25), m, 0, e, (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 360)), vat=.002)
    return e
# ---------- đồ phố ----------
def tru_sac(vt, xoay=0, dong=0, B=None, rung=None):
    e = goc('tru_sac', vt, (0, 0, xoay)); hop('than_tru', (.34, .26, 1.55), (0, 0, .80), TRANG(), dong, e, vat=.05); hop('man_tru', (.24, .012, .34), (0, -.133, 1.18), vl('man_xanh', (.12, .55, .85), .3, sang=3.), dong, e); hop('dai_tru', (.35, .27, .03), (0, 0, .52), vl('vien_xanh', (.25, .75, 1.), .3, sang=4.), dong, e); ong('day_sac', [(.18, -.06, 1.0), (.27, -.10, .7), (.25, -.12, .36), (.19, -.10, .55), (.18, -.08, .92)], .014, CAO(), dong, e); hop('de_tru', (.5, .4, .06), (0, 0, .03), BT(), dong, e)
    if B: bay(e, B, vt)
    if rung:
        for f in range(1, n + 1): k = float(np.interp(f, [q[0] for q in rung], [q[1] for q in rung])); e.rotation_euler = (R(.9 * k * math.sin(f * 2.1)), R(1.1 * k * math.sin(f * 1.7 + 1)), R(xoay)); e.keyframe_insert('rotation_euler', frame=f)
    return e
def bang_dien_tu(chu_, vt, xoay=(90, 0, 0), w=3.4, h=1.0, mau=(1., .50, .10), phu=None, chan=0., sang=2.2):
    e = goc('bang_dt', vt, xoay); hop('vo_bang', (w, h, .14), (0, 0, -.08), DEN(), 0, e, vat=.02); hop('mat_bang', (w - .12, h - .12, .01), (0, 0, -.006), vl('mat_bang', (.012, .012, .016), .25), 0, e); m = vl('led' + str(mau), mau, .4, sang=sang); D = chu_.split('\n'); c = min((h - .25) / len(D) * .78, (w - .4) / max(len(d) for d in D) * 1.42); [chu(d, (0, ((len(D) - 1) / 2 - i) * c * 1.28 + .02, .004), (0, 0, 0), c, m, 0, e, .003) for i, d in enumerate(D)]
    if chan: [hop('chan_bang', (.10, chan, .10), (s * w * .38, -h / 2 - chan / 2, -.08), THEP(), 0, e) for s in (-1, 1)]
    return e
def ban_quan(vt, xoay=0, gon=None, day=.8, dong=1, ghe=True, seed=1, ly=1):
    """Bàn nhựa quán vỉa hè, ly nước; gon = biên độ gợn theo khung [[khung, 0..1]]; day: mực nước."""
    e = goc('ban_quan', vt, (0, 0, xoay)); X = vl('nhua_xanh', (.05, .20, .34), .45, co=8); hop('mat_ban', (.62, .62, .03), (0, 0, .52), X, 0, e, vat=.01); [hop('chan_ban', (.04, .04, .5), (a * .26, b * .26, .25), X, 0, e, (b * 4, -a * 4, 0)) for a in (-1, 1) for b in (-1, 1)]
    if ghe: [(hop('mat_ghe', (.28, .28, .025), (a * .60, b * .1, .30), vl('nhua_do', (.42, .07, .04), .45, co=8), 0, e, vat=.01), [hop('chan_ghe', (.03, .03, .3), (a * .60 + c * .11, b * .1 + d * .11, .15), VL['nhua_do'], 0, e) for c in (-1, 1) for d in (-1, 1)]) for a, b in ((-1, 1), (1, -1))]
    T = vl('kinh_ly', (.80, .90, .92), .04, bump=0); N = vl('nuoc', (.42, .58, .62), .03, bump=0)   # trong suốt kiểu alpha: lớp vật động không khúc xạ được nền
    for m_, al in ((T, .26), (N, .55)):
        b = m_.node_tree.nodes['Principled BSDF']; [m_.node_tree.links.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value = .04; b.inputs['Alpha'].default_value = al; b.inputs['Specular IOR Level'].default_value = .9
    for i in range(ly):
        o_ = goc('ly', (.08 - .22 * i, -.05 + .18 * i, .536), (0, 0, 0), e); k = 40; r0, r1, H_ = .030, .037, .125; pr = [(0, .0), (r0, 0), (r1, H_), (r1 - .0022, H_), (r0 - .002, .008), (0, .008)]; V = [(r * math.cos(6.2832 * a / k), r * math.sin(6.2832 * a / k), z) for r, z in pr for a in range(k)]; luoi('ly', V, [(j * k + a, j * k + (a + 1) % k, (j + 1) * k + (a + 1) % k, (j + 1) * k + a) for j in range(5) for a in range(k)], T, dong, o_, True)
        if day <= .05: continue
        zn = .01 + H_ * .88 * day; rn = (r0 + (r1 - r0) * zn / H_) - .0025; nr = 26; V = [(rn * j / nr * math.cos(6.2832 * a / k), rn * j / nr * math.sin(6.2832 * a / k), zn) for j in range(1, nr + 1) for a in range(k)] + [(0, 0, zn)]; F = [((j - 1) * k + a, (j - 1) * k + (a + 1) % k, j * k + (a + 1) % k, j * k + a) for j in range(1, nr) for a in range(k)] + [(a, nr * k, (a + 1) % k) for a in range(k)]; b0 = len(V); V += [(r0 * .92 * math.cos(6.2832 * a / k), r0 * .92 * math.sin(6.2832 * a / k), .0095) for a in range(k)]; F += [((nr - 1) * k + a, (nr - 1) * k + (a + 1) % k, b0 + (a + 1) % k, b0 + a) for a in range(k)] + [tuple(range(b0, b0 + k))[::-1]]; w = luoi('mat_nuoc', V, F, N, dong, o_, True)
        if gon:
            w.shape_key_add(name='Basis'); Ks = []
            for ph in range(2):
                K = w.shape_key_add(name=f'gon{ph}'); K.slider_min = -2; K.slider_max = 2; Ks.append(K)
                for j in range(1, nr + 1):
                    for a in range(k): p = V[(j - 1) * k + a]; q = j / nr; K.data[(j - 1) * k + a].co = (p[0], p[1], zn + .0016 * math.cos(q * 21 + ph * math.pi / 2) * (1 - .45 * q))
                K.data[nr * k].co = (0, 0, zn + .0016 * math.cos(ph * math.pi / 2))
            for f in range(1, n + 1): B = float(np.interp(f, [q[0] for q in gon], [q[1] for q in gon])); t = f / 24 * 2 * math.pi * 2.4; Ks[0].value = B * math.cos(t); Ks[1].value = B * math.sin(t); [q.keyframe_insert('value', frame=f) for q in Ks]
        elif gon is None: pass
    return e
def ly_gon_tinh(B): pass
def dan_chim(so=38, vt=(0, 0, 60), rong=(34, 10, 7), v=(-9, 0, 0), co=1.1, dong=1, seed=5):
    """Đàn chim nhỏ bay một hướng; mỗi con hai cánh đập."""
    r = random.Random(seed); m = vl('chim', (.05, .05, .055), .8); H_ = math.atan2(v[1], v[0]) - math.pi / 2
    for i in range(so):
        p = Vector((vt[0] + r.gauss(0, rong[0] / 2), vt[1] + r.gauss(0, rong[1] / 2), vt[2] + r.gauss(0, rong[2] / 2))); s = co * r.uniform(.8, 1.2); e = goc('chim', p, (0, 0, math.degrees(H_))); V = [(0, .22, 0), (.045, 0, .03), (0, -.26, .01), (-.045, 0, .03), (0, 0, -.045)]; luoi('than_chim', [(a * s, b * s, c * s) for a, b, c in V], [(0, 3, 1), (1, 3, 2), (0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m, dong, e); ph = r.random() * 6; tn = r.uniform(3.4, 4.4)
        C = [luoi('canh_chim', [(0, .09 * s, 0), (g * .28 * s, .13 * s, 0), (g * .55 * s, -.02 * s, 0), (g * .26 * s, -.06 * s, 0), (0, -.08 * s, 0)], [(0, 1, 3, 4), (1, 2, 3)], m, dong, e) for g in (-1, 1)]
        for f in range(1, n + 1):
            t = f / 24; e.location = p + Vector(v) * t + Vector((0, .3 * math.sin(t * 1.3 + ph), .25 * math.sin(t * .9 + ph))); e.keyframe_insert('location', frame=f); a = .15 + .75 * math.sin(t * 2 * math.pi * tn + ph)
            for c, g in zip(C, (-1, 1)): c.rotation_euler.y = -g * a; c.keyframe_insert('rotation_euler', index=1, frame=f)
def dam_may(vt=(0, -40, 150), co=520, ho=None, lom=None, dong=1, mau=(.10, .11, .14), sang=.55, hat=3, day=.93, lop=3):
    """Trần mây đêm nhiều lớp. ho = [[khung, bán kính lỗ tính bằng mét]]: mây tách ra từ tâm lỗ."""
    for q in range(lop):
        m = bpy.data.materials.new(f'P1_may{q}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tc = N.new('ShaderNodeTexCoord'); a = N.new('ShaderNodeTexNoise'); a.noise_dimensions = '4D'; a.inputs['Scale'].default_value = .011 * (1 + q * .7); a.inputs['Detail'].default_value = 9; a.inputs['Roughness'].default_value = .6; a.inputs['Distortion'].default_value = .6; K.new(tc.outputs['Object'], a.inputs['Vector']); a.inputs['W'].default_value = hat + q * 5
        for f in (1, n): a.inputs['W'].default_value = hat + q * 5 + f / 24 * .035; a.inputs['W'].keyframe_insert('default_value', frame=f)
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .30, .72; r.color_ramp.elements[0].color = (*[c * .35 for c in mau], 1); r.color_ramp.elements[1].color = (*[c * 1.5 for c in mau], 1); K.new(a.outputs['Fac'], r.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = sang * (1 + .3 * q); K.new(r.outputs[0], em.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; K.new(tc.outputs['Object'], ln.inputs[0]); su = N.new('ShaderNodeMath'); su.operation = 'MULTIPLY_ADD'; su.inputs[1].default_value = 130; su.inputs[2].default_value = -65; K.new(a.outputs['Fac'], su.inputs[0]); ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; K.new(ln.outputs['Value'], ad.inputs[0]); K.new(su.outputs[0], ad.inputs[1]); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; K.new(ad.outputs[0], mr.inputs[0]); v0 = N.new('ShaderNodeValue'); v1 = N.new('ShaderNodeMath'); v1.operation = 'ADD'; v1.inputs[1].default_value = 45 + 25 * q; K.new(v0.outputs[0], v1.inputs[0]); K.new(v0.outputs[0], mr.inputs[1]); K.new(v1.outputs[0], mr.inputs[2])
        ro = N.new('ShaderNodeMath'); ro.operation = 'MULTIPLY'; den = N.new('ShaderNodeMapRange'); den.inputs[1].default_value = .30 + .10 * q; den.inputs[2].default_value = .46 + .10 * q; K.new(a.outputs['Fac'], den.inputs[0]); K.new(mr.outputs[0], ro.inputs[0]); K.new(den.outputs[0], ro.inputs[1]) if q else setattr(ro.inputs[1], 'default_value', day); K.new(ro.outputs[0], mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(em.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0])
        for f, x in (ho or [[1, -400]]): v0.outputs[0].default_value = x; v0.outputs[0].keyframe_insert('default_value', frame=f)
        l = luoi('may', [(-co, -co, 0), (co, -co, 0), (co, co, 0), (-co, co, 0)], [(0, 1, 2, 3)], m, dong); l.location = (vt[0], vt[1], vt[2] - q * 9); l.visible_shadow = False
def ghe_thung(cha=None, vt=(0, 0, 0), xoay=0, den=1., cao=.42):
    """Hai hàng ghế dài trong thùng Trâu Sắt, đèn vàng nhỏ treo thành; gốc trùng gốc xe."""
    e = goc('ghe_thung', vt, (0, 0, xoay), cha); d = e.get('dong', 0)
    for s in (-1, 1): hop('mat_ghe_dai', (.34, 4.0, .045), (s * .93, 1.35, 1.11 + cao), GO(), 1 if cha else 0, e); [hop('chan_ghe_dai', (.30, .05, cao), (s * .93, y, 1.11 + cao / 2), GI(), 1 if cha else 0, e) for y in (-.5, .45, 1.35, 2.3, 3.2)]
    for i, y in enumerate((-.2, 1.4, 3.0)):
        for s in (-1, 1):
            tru('den_thung', .035, .06, (s * 1.06, y, 1.98), vl('den_vang', (1., .52, .14), .4, sang=4. * den), 1 if cha else 0, e, k=16)
            if den and s > 0: l = bpy.data.lights.new('den_thung', 'POINT'); l.energy = 9 * den; l.color = (1, .55, .2); l.shadow_soft_size = .06; o = bpy.data.objects.new('den_thung', l); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = (0, y, 2.25)
    return e
def theo_xe(ten_xe, ham, **ts):
    """Gọi hàm dựng rồi gắn kết quả vào xe đã nạp."""
    o = bpy.data.objects['dat_' + ten_xe]; return globals()[ham](cha=o, **ts)
def tua_vit(): pass
def dong_co_treo(vt=(0, -4, 2.6), B=None, tl=1.7, day=3.6, dong=1, tha=None):
    """Động cơ treo xích; B là chuyển động. Xích đứt nhịp thả ở khung tha."""
    e, g = nap({'ma': 'DAOCU-033', 'ten': 'dong_co', 'vt': vt, 'ti_le': tl, 'dong': dong, **({'bay': B} if B else {})}); z = goc('xich_treo', (vt[0], vt[1], 0)); T = THEP(); so = 0; h = vt[2] + .63 * tl
    while h < day + .4: ong('mat_xich', [(.022 * math.cos(a * .6283) * (1 if so % 2 else 0), .022 * math.cos(a * .6283) * (0 if so % 2 else 1), h + .035 * math.sin(a * .6283)) for a in range(10)], .007, T, dong if tha else 0, z, kin=True); h += .052; so += 1
    if tha: bay(z, [[1, vt[0], vt[1], 0], [tha, vt[0], vt[1], 0], [tha + 7, vt[0], vt[1], .32, 0, 0, 0, 'ham'], [tha + 16, vt[0] + .03, vt[1], .22, 3, 0, 0]])
    return e
def danh_sach(anh, vt, xoay, w=.21, h=.297, dong=0): return to('danh_sach', w, h, anh_vl(anh), vt, xoay, dong, None, .010)
def ba_gac(vt, xoay=0):
    """Xe ba gác mất một bánh, kê bằng gạch."""
    e = goc('ba_gac', vt, (0, 5, xoay)); hop('san_bg', (1.05, 1.7, .05), (0, .1, .62), GO(), 0, e); [hop('thanh_bg', c, p, CAM(), 0, e) for c, p in (((.04, 1.7, .28), (-.52, .1, .78)), ((.04, 1.7, .28), (.52, .1, .78)), ((1.05, .04, .28), (0, .94, .78)))]; [hop('khung_bg', (.05, 1.9, .06), (x, .1, .56), GI(), 0, e) for x in (-.36, .36)]
    ong('cang', [(-.36, -.8, .56), (-.2, -1.5, .74), (0, -1.75, .9)], .02, GI(), 0, e); ong('cang2', [(.36, -.8, .56), (.2, -1.5, .74), (0, -1.75, .9)], .02, GI(), 0, e); ong('tay_lai', [(-.34, -1.72, 1.08), (-.12, -1.78, 1.0), (.12, -1.78, 1.0), (.34, -1.72, 1.08)], .014, THEP(), 0, e)
    def banh(p, r): b = goc('banh_bg', p, (0, 90, 0), e); tru('lop_bg', r, .06, (0, 0, 0), CAO(), 0, b, k=40, vat=.02); [tru('nan', .005, r * 1.8, (0, 0, .032 * s), THEP(), 0, b, (90, 0, a * 30), k=6) for a in range(6) for s in (-1, 1)]; tru('moay_bg', .045, .12, (0, 0, 0), THEP(), 0, b)
    banh((-.62, .3, .34), .33); banh((0, -1.7, .30), .30); [hop('gach_ke', (.2, .1, .065), (.5, .3 + .03 * (i % 2), .035 + .067 * i), vl('gach_do', (.36, .13, .07), .9, co=12), 0, e, (0, 0, 8 * (i % 3))) for i in range(7)]; tru('truc_bg', .022, 1.2, (0, .3, .34), THEP(), 0, e, (0, 90, 0)); return e
def don_cho(hop_=((-16.6, -5.2), (-15.62, -10.58)), day=.13, ma='CANH-004'):
    """Dọn một ô nhà trong dãy phố để đặt gara: xóa mặt lưới có tâm nằm trong ô."""
    (x0, x1), (y0, y1) = hop_; sc = bpy.context.scene; bpy.context.view_layer.update(); dem = 0
    for o in list(sc.objects):
        if not o.name.startswith((ma, 'CANH')) or o.name.startswith('P1_'): continue
        M = o.matrix_world
        if o.type == 'EMPTY' or o.type == 'LIGHT':
            p = M.translation
            if x0 < p.x < x1 + .2 and y0 < p.y < y1 and 'nang' not in o.name and 'trang' not in o.name: bpy.data.objects.remove(o, do_unlink=True); dem += 1
            continue
        if o.type != 'MESH' or any(k in o.name for k in ('nen_pho', 'via_he')): continue
        B = [M @ Vector(c) for c in o.bound_box]
        if max(b.x for b in B) < x0 or min(b.x for b in B) > x1 or max(b.y for b in B) < y0 or min(b.y for b in B) > y1: continue
        me = o.data; k = len(me.polygons); C = np.empty(k * 3, np.float32); me.polygons.foreach_get('center', C); C = C.reshape(-1, 3); R_ = np.array(M.to_3x3()); W = C @ R_.T + np.array(M.translation); bad = (W[:, 0] > x0) & (W[:, 0] < x1) & (W[:, 1] > y0) & (W[:, 1] < y1) & (W[:, 2] > day)
        if not bad.any(): continue
        if me.users > 1: o.data = me = me.copy()
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.where(bad)[0]], context='FACES'); bm.to_mesh(me); bm.free(); dem += 1
    print('DON', dem)
def dich(ten, d):
    """Dời vật có sẵn: ten là danh sách mảnh tên."""
    for o in bpy.context.scene.objects:
        if any(t in o.name for t in ten) and o.parent is None: o.location += Vector(d)
def xoay_vat(ten, z=None, vt=None, tl=None):
    for o in bpy.context.scene.objects:
        if ten in o.name:
            if z is not None: o.rotation_euler = (0, 0, R(z))
            if vt: o.location = vt
            if tl: o.scale = (tl,) * 3
def ha_pho(tu, sau=.5, nua='phai'):
    """Từ khung tu, nửa dãy phố bên phải tụt xuống (đổi trạng thái tức thì, che bằng đèn chập và bụi)."""
    sc = bpy.context.scene; bpy.context.view_layer.update(); dem = 0; e = goc('nua_pho', (0, 0, 0)); L = []
    for o in list(sc.objects):
        if not o.name.startswith('CANH-004') or any(k in o.name for k in ('khu_quan', 'pho_cao', 'thap', 'nen_xa', 'suong', 'nang', 'trang', 'cam', 'goc', 'may_quay', 'ray', 'tau')): continue
        B = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type == 'MESH' else [o.matrix_world.translation]
        if min(b.x for b in B) > 1.9: L.append(o); continue
        if o.type != 'MESH' or max(b.x for b in B) < 1.9: continue
        q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q)
        for v, giu in ((o, -1), (q, 1)):
            bm = bmesh.new(); bm.from_mesh(v.data); M = v.matrix_world.inverted(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=M @ Vector((1.95, 0, 0)), plane_no=(M.to_3x3() @ Vector((1, 0, 0))), clear_outer=giu < 0, clear_inner=giu > 0); bm.to_mesh(v.data); bm.free()
        L.append(q); dem += 1
    for o in L: w = o.matrix_world.copy(); o.parent = e; o.matrix_world = w
    for f, z in ((1, 0), (tu, -sau)): e.location.z = z; e.rotation_euler.y = R(1.8 if z else 0); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
    for c in e.animation_data.action.fcurves:
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    D = vl('dat_nut', (.24, .15, .085), .95, co=1.6, ban=.6, bump=1.); r = random.Random(2); V = []; k = 160
    for i in range(k + 1): y = -30 + 78 * i / k; V += [(1.95 + r.uniform(-.05, .05), y, .004), (1.95 + r.uniform(-.02, .10), y, -.45), (1.97 + r.uniform(0, .1), y, -1.5)]
    luoi('vach_tut', V, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(k) for j in range(2)], D); print('HA_PHO', dem, len(L))
def khung_guong(cam_tu, nhin, lens=35, dong=0):
    """Gương chiếu hậu bao quanh khung hình: ngoài gương là hông xe tối."""
    d = (Vector(nhin) - Vector(cam_tu)).normalized(); e = goc('guong', Vector(cam_tu) + d * .62); e.rotation_mode = 'QUATERNION'; e.rotation_quaternion = d.to_track_quat('-Z', 'Y'); k = 48; a, b = .245, .150; P = []
    for i in range(k): t = 2 * math.pi * i / k; c, s = math.cos(t), math.sin(t); P.append((a * math.copysign(abs(c) ** .42, c), b * math.copysign(abs(s) ** .42, s)))
    V = [(x, y, 0) for x, y in P] + [(x * 1.10 , y * 1.13, .012) for x, y in P] + [(x * 1.16, y * 1.2, -.05) for x, y in P] + [(x * 6, y * 6, -.12) for x, y in P]; o = luoi('vo_guong', V, [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(3) for i in range(k)], [vl('vo_guong', (.05, .05, .055), .38, .5), vl('hong_xe', (.16, .055, .018), .6, .1)], 0, e, True, [0] * (2 * k) + [1] * k); m = vl('guong_ban', (.5, .55, .6), .2, bump=0); return e
def khung_anh(vt, xoay, tl=1., dong=0):
    e = goc('khung_anh', vt, xoay); w, h = .30 * tl, .20 * tl; to('anh_cha', w, h, anh_vl('anh_cha', .35), (0, 0, .004), cha=e, dong=dong); [hop('vien_anh', c, p, GO(), dong, e, vat=.003) for c, p in (((w + .04, .022, .018), (0, h / 2 + .01, .004)), ((w + .04, .022, .018), (0, -h / 2 - .01, .004)), ((.022, h, .018), (w / 2 + .01, 0, .004)), ((.022, h, .018), (-w / 2 - .01, 0, .004)))]; hop('lung_anh', (w + .03, h + .03, .006), (0, 0, -.006), DEN(), dong, e); return e
def hop_99(vt=(0, 0, 0), xoay=0, tat=None, sang=5.):
    """Hộp đen Trâu Sắt với hai chữ số 99; tat = [[khung, hệ số]]."""
    e, g = nap({'ma': 'DAOCU-048', 'ten': 'hop_den', 'vt': vt, 'xoay': xoay, 'bo': ['chu', '_den']}); m = vl('so_99', (1., .36, .07), .4, sang=sang); hop('nen_so', (.20, .008, .12), (0, -.152, .185), vl('nen_so', (.01, .01, .012), .3), 0, e); d = {'t': ((0, .046), 1), 'g': ((0, 0), 1), 'd': ((0, -.046), 1), 'tt': ((-.024, .023), 0), 'tp': ((.024, .023), 0), 'dt': ((-.024, -.023), 0), 'dp': ((.024, -.023), 0)}; mo = vl('so_tat', (.05, .025, .015), .5)
    for x0 in (-.045, .045):
        for ten, ((x, z), ng) in d.items(): hop('thanh_so', (.036, .004, .009) if ng else (.009, .004, .036), (x0 + x, -.158, .185 + z), mo if ten == 'dt' else m, 0, e, vat=.002)
    if tat:
        i = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for f, h in tat: i.default_value = sang * h; i.keyframe_insert('default_value', frame=f)
    return e
def giot_kinh(so=420, seed=3, y0=-1.02, dong=0):
    """Giọt mưa đọng trên kính trước cabin."""
    r = random.Random(seed); m = vl('giot', (.9, .95, 1.), .02, bump=0); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Transmission Weight'].default_value = .97; b.inputs['IOR'].default_value = 1.33; [m.node_tree.links.remove(l) for l in list(b.inputs['Roughness'].links)]; b.inputs['Roughness'].default_value = .02
    k = next(o for o in bpy.context.scene.objects if o.name.endswith('kinh_truoc') and o.type == 'MESH'); B = [k.matrix_world @ v.co for v in k.data.vertices]; z0, z1 = min(b.z for b in B), max(b.z for b in B); tren = [b for b in B if b.z > z1 - .03]; duoi = [b for b in B if b.z < z0 + .03]; yt = min(b.y for b in tren); yd = min(b.y for b in duoi); xt = max(b.x for b in tren); nx = Vector((0, -(z1 - z0), (yt - yd))).normalized() if yt - yd else Vector((0, -1, 0)); nx = nx if nx.y < 0 else -nx; bm = bmesh.new()
    for i in range(so):
        t = r.random(); s = .0016 + .0042 * r.random() ** 3; p = Vector((r.uniform(-xt, xt) * .97, yd + (yt - yd) * t, z0 + (z1 - z0) * t)) + nx * .003; M = Matrix.Translation(p) @ nx.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((s, s * r.uniform(1, 1.9), s * .55, 1)); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1, matrix=M)
    me = bpy.data.meshes.new('giot'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new('P1_giot', me); bpy.context.scene.collection.objects.link(o); o['dong'] = 0
def den_hau(ten_xe, V=None):
    """Đèn phanh đỏ phía sau xe; V = [[khung, 0..1]]."""
    e = bpy.data.objects['dat_' + ten_xe]; m = vl('den_phanh', (1., .03, .015), .4, sang=5.); [hop('den_phanh', (.17, .03, .09), (s * .92, 3.67, .92), m, 1, e) for s in (-1, 1)]; i = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; L = bpy.data.lights.new('den_phanh', 'AREA'); L.color = (1, .06, .03); L.size = 1.6; o = bpy.data.objects.new('den_phanh', L); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = (0, 3.8, .9); o.rotation_euler = (R(72), 0, 0)
    for f, h in V or [[1, 1]]: i.default_value = 5 * h + .05; i.keyframe_insert('default_value', frame=f); L.energy = 13 * h; L.keyframe_insert('energy', frame=f)
def den_pha(ten_xe, V=None, w=900, dong=1):
    """Đèn pha vàng chiếu ra trước và quầng ở mặt đèn; V = [[khung, 0..1]]."""
    e = bpy.data.objects['dat_' + ten_xe]; m = vl('mat_pha_sang', (1., .44, .09),   .4, sang=3.2); i = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; LL = []
    for s in (-1, 1): tru('mat_pha', .132, .012, (s * .80, -2.862, 1.10), m, dong, e, (90, 0, 0)); L = bpy.data.lights.new('den_pha', 'SPOT'); L.color = (1, .60, .24); L.spot_size = R(62); L.spot_blend = .7; L.shadow_soft_size = .1; o = bpy.data.objects.new('den_pha', L); bpy.context.scene.collection.objects.link(o); o.parent = e; o.location = (s * .80, -2.95, 1.10); o.rotation_euler = (R(-90 + 5) if False else R(84), 0, R(180)); LL.append(L)
    for f, h in V or [[1, 1]]:
        i.default_value = 3.2 * h + .1; i.keyframe_insert('default_value', frame=f)
        for L in LL: L.energy = w * h; L.keyframe_insert('energy', frame=f)
def tam_keo(D):
    """Tấm thép trên xe lăn hai bánh, dây kéo lên vai; D = đường đi [[khung, x, y, z, xoay]] của người kéo."""
    e = goc('tam_keo'); V = [(q[0], q[1], q[2], q[3], 0, 0, q[4], 'deu') for q in D]; bay(e, [list(v) for v in V]); hop('tam', (1.45, 2.3, .03), (0, 2.75, .62), vl('giap', (.42, .40, .37), .55, .75, mau2=(.24, .13, .08), co=5), 1, e, (13, 0, 0)); [hop('gan_tam', (.06, 2.2, .04), (x, 2.75, .65), GI(), 1, e, (13, 0, 0)) for x in (-.5, .5)]; hop('truc_lan', (1.2, .06, .06), (0, 3.3, .33), GI(), 1, e); hop('do_lan', (.9, .08, .42), (0, 3.25, .5), GI(), 1, e)
    for s in (-1, 1):
        b = goc('banh_lan', (s * .64, 3.3, .20), (0, 90, 0), e); tru('banh_lan', .20, .07, (0, 0, 0), CAO(), 1, b, vat=.02); tru('mam_lan', .10, .08, (0, 0, 0), CAM(), 1, b, k=5); q = sum(math.dist(a[1:3], c[1:3]) for a, c in zip(D, D[1:]))
        for f in (1, n): b.rotation_euler = (0, R(90), 0); b.rotation_mode = 'XYZ'; b.delta_rotation_euler = (q / .2 * (f - 1) / (n - 1), 0, 0); b.keyframe_insert('delta_rotation_euler', frame=f)
        for c in b.animation_data.action.fcurves:
            for kp in c.keyframe_points: kp.interpolation = 'LINEAR'
    ong('day_keo', [(-.18, -.10, 1.34), (-.14, .35, 1.28), (-.09, 1.0, .75), (0, 1.62, .36)], .012, GO(), 1, e); return e
def hang_bulong(so=9, vt=(0, 0, 0), xoay=(0, 0, 0), buoc=.16, siet=None):
    """Hàng bu lông trên tấm giáp dựng đứng; con siet[0] đang được vặn, siet[1] = [[khung, độ]]."""
    e = goc('hang_bulong', vt, xoay); hop('giap_dung', (so * buoc + .5, .04, 1.1), (0, .02, 0), vl('giap_son', (.46, .13, .035), .55, .2, mau2=(.28, .10, .04), co=4), 0, e); hop('nep_giap', (so * buoc + .5, .02, .16), (0, -.01, .10), GI(), 0, e)
    for i in range(so): x = (i - (so - 1) / 2) * buoc; dg = bool(siet) and i == siet[0]; tru('dem', .038, .008, (x, -.024, .10), THEP(), 0, e, (90, 0, 0)); b = goc('mu', (x, -.036, .10), (90, 0, 0), e); tru('mu_bulong', .026, .022, (0, 0, 0), THEP(), 1 if dg else 0, b, k=6, vat=.003); [hop('khia', (.004, .012, .002), (0, .008, .011), DEN(), 1 if dg else 0, b)]; 
    return e
def cabin_ngoai_cong(): e = goc('cong_ngoai', (0, -5.2, .6)); T = vl('ton', (.21, .22, .22), .55, .5, mau2=(.20, .10, .06), co=2.5); hop('cong_thep', (5.4, .08, 3.6), (0, 0, 0), T, 0, e); [hop('song_cong', (.05, .06, 3.6), (-2.6 + .4 * i, .05, 0), GI(), 0, e) for i in range(14)]; [hop('ngang_cong', (5.4, .08, .09), (0, .06, z), GI(), 0, e) for z in (-1.4, 0, 1.4)]; [hop('tuong_ben', (3, .3, 5), (s * 4.2, 0, .5), vl('gach', (.30, .12, .075), .9, co=3, ban=.45, bump=.4), 0, e) for s in (-1, 1)]; l = bpy.data.lights.new('den_cong', 'AREA'); l.energy = 60; l.color = (1, .62, .3); l.size = 1.5; o = bpy.data.objects.new('den_cong', l); bpy.context.scene.collection.objects.link(o); o.location = (0, -4.2, 2.6); o.rotation_euler = (R(-20), 0, 0)
def cong_do(B):
    """Cánh cổng còn lại bị cắt chân rồi đổ ra ngoài; B = [[khung, độ, kiểu]]."""
    c = KHO['cong1']; g = goc('ban_le_cong', (c.location.x + .03, c.location.y, .16), (0, 0, 0), c.parent); c.parent = g; c.location = (0, 0, c.location.z - .16); bay(g, [[b[0], 0, 0, 0, 0, b[1], 0, *(b[2:] or ['em'])] for b in B], g.location.copy())
def tam_op(vt, xoay): """Tấm thép đang được áp vào sườn xe."""; e = goc('tam_op', vt, xoay); hop('tam_op', (1.5, .03, .62), (0, 0, .31), vl('giap', (.42, .40, .37), .55, .75, mau2=(.24, .13, .08), co=5), 0, e); [tru('bl', .02, .02, (x, -.022, z), THEP(), 0, e, (90, 0, 0), k=6) for x in (-.65, 0, .65) for z in (.06, .56)]; duong_han([(-.75, -.016, .28), (-.05, -.016, .28)], .010, 0, e, moi=True); return e
def vet_son(vt, xoay=0, cha=None):
    """Mảng sơn cam mới quét cạnh màu cũ trên hông cabin."""
    e = goc('vet_son', vt, (0, 0, xoay), cha); r = random.Random(8); MS = [vl(f'son_moi{i}', c, .34, .0, mau2=(.20, .042, .010), co=9 + 4 * i, ban=.30, bump=.30) for i, c in enumerate(((.36, .080, .012), (.30, .062, .011), (.41, .096, .016)))]
    for i in range(7):
        y = r.uniform(-.1, .1); z = .04 + i * .062; L = .66 + r.uniform(-.10, .10); k = 26; V = []
        for j in range(k + 1): t = j / k; w = .034 * (1 if t < .8 else 1 - (t - .8) * 2.4) + r.uniform(-.002, .002); V += [(-.018 - .002 * math.sin(j * .9), y + (t - .5) * L, z + s * w + .004 * math.sin(j * .5 + i)) for s in (-1, 1)]
        luoi('net_son', V, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(k)], MS[i % 3], 0, e, True)
    return e
def hop_son(vt):
    e = goc('hop_son', vt); hop('ghe_dau', (.42, .42, .05), (0, 0, -.03), GO(), 0, e); [hop('chan_gd', (.04, .04, .86), (x * .17, y * .17, -.48), GO(), 0, e) for x in (-1, 1) for y in (-1, 1)]; tru('vo_son', .085, .17, (0, 0, .085), THEP(), 0, e, day=False, r2=.085); tru('day_son', .083, .01, (0, 0, .01), THEP(), 0, e); tru('mat_son', .082, .004, (0, 0, .125), vl('son_moi', (.62, .13, .012), .26, .0, ban=.12, bump=.04), 0, e); ong('vanh_son', [(.086 * math.cos(a / 40 * 6.2832), .086 * math.sin(a / 40 * 6.2832), .17) for a in range(40)], .004, THEP(), 0, e, kin=True); [hop('giot_son', (.012, .012, .03 + .02 * i), (.086 * math.cos(2.5 + i * .5), .086 * math.sin(2.5 + i * .5), .14 - .01 * i), VL['son_moi'], 0, e, vat=.004) for i in range(4)]; tru('nap_son', .088, .008, (.15, -.12, -.001), THEP(), 0, e); hop('can_choi', (.02, .20, .014), (.03, -.10, .185), GO(), 0, e, (24, 0, 10)); hop('long_choi', (.05, .06, .014), (.012, .005, .14), DEN(), 0, e, (24, 0, 10)); return e
def thung_tuong(tam=(5.2, -.5, 4.4), ban=(3.6, 4.6, 3.6)):
    """Tường phải và mái bị cắt lấy thép: xẻ lưới nhỏ rồi xóa mảng trong vùng, mép răng cưa, thấy trời sao."""
    from mathutils import noise
    sc = bpy.context.scene; bpy.context.view_layer.update(); so = 0
    for o in list(sc.objects):
        if o.type != 'MESH' or o.name.startswith('P1_') or o.hide_render or any(k in o.name for k in ('MAY-', 'san', 'nen', 'ham', 'ray')): continue
        B = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo, hi = [min(b[k] for b in B) for k in range(3)], [max(b[k] for b in B) for k in range(3)]
        if hi[2] < 1.2 or any(hi[k] < tam[k] - ban[k] * 1.25 or lo[k] > tam[k] + ban[k] * 1.25 for k in range(3)): continue
        o.data = o.data.copy(); M = o.matrix_world; MI = M.inverted(); T3 = M.to_3x3().transposed(); bm = bmesh.new(); bm.from_mesh(o.data)
        if len(bm.faces) < 40000:
            for k in range(3):
                c = max(lo[k], tam[k] - ban[k] * 1.3)
                while c < min(hi[k], tam[k] + ban[k] * 1.3): ax = Vector([float(k == q) for q in range(3)]); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=MI @ (ax * c), plane_no=T3 @ ax); c += .24
        L = []
        for f in bm.faces: p = M @ f.calc_center_median(); d = math.sqrt(sum(((p[k] - tam[k]) / ban[k]) ** 2 for k in range(3))) + .20 * noise.noise(p * .8) + .10 * noise.noise(p * 2.7); (L.append(f) if d < 1 else None)
        bmesh.ops.delete(bm, geom=L, context='FACES'); so += len(L); bm.to_mesh(o.data); bm.free()
    print('THUNG', so); troi_sao()
    w = sc.world
    if w and w.use_nodes: [setattr(x.inputs[1], 'default_value', max(x.inputs[1].default_value, .0)) for x in w.node_tree.nodes if x.type == 'BACKGROUND']
def va_cua_cha(cha):
    """Miếng vá cũ trên cửa trái, đường hàn của người cha run tay; gốc theo xe."""
    e = goc('va_cha', (0, 0, 0), (0, 0, 0), cha); x = 1.118; hop('mieng_va', (.012, .74, .44), (x, -1.84, 1.02), vl('va_cu', (.30, .24, .19), .7, .55, mau2=(.24, .11, .05), co=7), 0, e); P = [(-2.21, .80), (-2.21, 1.24), (-1.47, 1.24), (-1.47, .80), (-2.21, .80)]; duong_han([(x + .007, *p) for p in P], .0105, 0, e, run=.0050, seed=11); r = random.Random(3); [tru('giot_han', .004 + .004 * r.random(), .004, (x + .008, r.uniform(-2.2, -1.5), r.uniform(.8, 1.24)), THEP(), 0, e, (0, 90, 0), k=10) for _ in range(26)]
def vet_lap(y0=-24, y1=6, rong=1.5):
    """Vết nứt đã lấp nhựa mới, đen hơn mặt đường cũ."""
    m = vl('nhua_moi', (.018, .018, .02), .55, co=30, bump=.5); V = []; k = 90; r = random.Random(4)
    for i in range(k + 1): y = y0 + (y1 - y0) * i / k; w = rong / 2 * (1 + .12 * math.sin(y * 2.3)) + r.uniform(-.03, .03); V += [(_nut(y) - w, y, .006), (_nut(y), y, .022), (_nut(y) + w, y, .006)]
    luoi('vet_lap', V, [(3 * i + j, 3 * i + j + 1, 3 * i + 4 + j, 3 * i + 3 + j) for i in range(k) for j in range(2)], m, 0, None, True); [hop('soi_nhua', (.03 * r.uniform(.4, 1), .03, .02), (_nut(y) + r.choice((-1, 1)) * (rong / 2 + r.uniform(0, .25)), y, .01), m, 0, None, (0, 0, r.uniform(0, 90)), vat=.003) for y in [r.uniform(y0, y1) for _ in range(90)]]
def phu_tung(tu, buoc=26, dai=14):
    """Các bộ phận giáp lần lượt bay vào chỗ trên MAY-002 đã nạp: cản cày, lưới kính, tấm giáp hông, ống xả."""
    sc = bpy.context.scene; nhom = [(['box.246', 'box.247', 'tay_day_cay'], (0, -1.6, -.05), (0, 0, 0)), (['luoi_kinh_truoc'], (0, -1.3, .5), (18, 0, 0)), (['luoi_cua_hong', 'box.232', 'box.233', 'box.234', 'box.235', 'box.236', 'box.241', 'box.242', 'box.243', 'box.244', 'box.245', 'giap_cua'], (0, -.4, 1.2), (0, 0, 0)), (['box.228', 'box.229', 'box.230', 'box.231', 'box.237', 'box.238', 'box.239', 'box.240'], (0, .5, 1.1), (0, 0, 0))]; bpy.context.view_layer.update(); xe = bpy.data.objects['dat_xe']; W = xe.matrix_world.to_3x3(); so = 0
    for i, (T, d, q) in enumerate(nhom):
        f = tu + i * buoc; g = goc(f'gan_{i}')
        for o in list(sc.objects):
            if o.type == 'MESH' and any(o.name.endswith(t) for t in T) and o.name.startswith('MAY-002'): w = o.matrix_world.copy(); o.parent = g; o.matrix_parent_inverse = Matrix(); o.matrix_world = w; so += 1; o['dong'] = 1; an_hien([o], [[1, 0], [max(2, f), 1]])
        v = W @ Vector(d); bay(g, [[1, *v, *q], [f, *v, *q], [f + dai, v.x * .03, v.y * .03, v.z * .03, 0, 0, 0, 'em'], [f + dai + 3, 0, 0, 0, 0, 0, 0, 'roi']])
    print('PHU_TUNG', so)
def gan_xe(ten_xe, V):
    """Rung và nhún thân xe: V = [[khung, dời z, chúi, nghiêng], ...] cộng vào đường đi sẵn có."""
    e = bpy.data.objects['dat_' + ten_xe]; g = goc('nhun_' + ten_xe); L = [o for o in bpy.context.scene.objects if o.parent == e]; g.parent = e
    for o in L: o.parent = g
    bay(g, [[q[0], 0, 0, q[1], q[2], q[3], 0, *(q[4:] or ['em'])] for q in V])
def quay_banh(ten_xe, V):
    """Bánh xe quay theo quãng đường: V = [[khung, mét]]."""
    for o in bpy.context.scene.objects:
        if 'quay_banh' in o.name and o.type == 'EMPTY':
            r = o; 
            while r.parent: r = r.parent
            if r.name != 'dat_' + ten_xe: continue
            o.animation_data_clear(); o.rotation_mode = 'XYZ'; b = o.rotation_euler.copy()
            for f in range(1, n + 1): o.rotation_euler = (b.x + float(np.interp(f, [q[0] for q in V], [q[1] for q in V])) / .47, b.y, b.z); o.keyframe_insert('rotation_euler', frame=f)
def tran_may(**k): dam_may(**k)
def nguc_tau(vt=(0, 0, 0)): pass
def mep_sup(vt, tu=22, so=9):
    """Mép đường vỡ, các mảng trượt xuống vực."""
    r = random.Random(7); m = VL.get('nhua_uot') or vl('nhua_uot', (.045, .046, .05), .45, co=5, bump=.3)
    for i in range(so):
        s = r.uniform(.16, .42); p = Vector((vt[0] + r.uniform(-.25, .25), vt[1] + r.uniform(-.8, .8), -.06)); o = hop('mang_mep', (s, s * r.uniform(.6, 1.2), .13), p, m, 1, None, (0, 0, r.uniform(0, 90)), vat=.02); f0 = tu + r.uniform(0, 16); w = Vector((r.uniform(-1, 1), r.uniform(-2, -.6), r.uniform(-1, 1))); z0 = o.rotation_euler.z
        for f in range(1, n + 1): u = max(0., (f - f0) / 24); o.location = p + Vector((-.55 * min(u, 1.2), 0, -3.6 * u * u)); o.rotation_euler = (w.x * u, w.y * u, z0 + w.z * u); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def nhip_xe(ten_xe, nen):
    """Bộ nhíp phụ lộ ra sau bánh, ép thẳng dần dưới sức nặng."""
    e = bpy.data.objects['dat_' + ten_xe]
    for s in (-1, 1):
        for k in range(2): nhip((s * (.465 - .095 * k), 1.75, .50), 90, la=7, L=1.25, cong=.17, b=.075, dong=1, cha=e, nen=nen)
        hop('chan_nhip', (.24, .12, .10), (s * .42, 1.75, .45), THEP(), 1, e); hop('goi_nhip', (.22, 1.34, .03), (s * .42, 1.75, .672), GI(), 1, e)
def cua_thung(cha, B=None):
    """Cửa hậu thùng xe, bản lề ở mép sàn; B = [[khung, độ mở, kiểu]], 0 đóng, 100 hạ hết."""
    g = goc('cua_thung', (0, 3.50, 1.10), (0, 0, 0), cha); hop('cua_hau', (2.24, .05, .74), (0, 0, .38), vl('giap', (.42, .40, .37), .55, .75, mau2=(.24, .13, .08), co=5), 1, g); [hop('gan_hau', (.08, .04, .74), (x, .04, .38), CAM(), 1, g) for x in (-.8, 0, .8)]; hop('moc_hau', (.3, .05, .05), (0, .05, .68), THEP(), 1, g)
    if B: bay(g, [[b[0], 0, 0, 0, -b[1], 0, 0, *(b[2:] or ['em'])] for b in B], g.location.copy())
    return g
def bac_len(cha):
    """Bậc sắt sau thùng xe."""
    for i, z in enumerate((.36, .73)): hop('bac', (1.1, .34, .05), (0, 4.45 - .38 * i, z), GI(), 0, cha); [hop('thanh_bac', (.05, .30, z), (x, 4.45 - .38 * i, z / 2), GI(), 0, cha) for x in (-.5, .5)]
def co_le_siet(tam, B, truc=(0, -1, 0), dai=.34):
    """Cờ lê siết bu lông ở tam, quay quanh trục mặt giáp; B = [[khung, độ]]."""
    e = goc('co_le_siet', tam); o = bpy.data.objects.new('P1_co_le_siet', _co_le(dai)); bpy.context.scene.collection.objects.link(o); o['dong'] = 1; o.parent = e; o.rotation_euler = (R(0), R(0), 0); bay(e, [[f, 0, 0, 0, 0, a, 0, 'em'] for f, a in B], Vector(tam)); return e
def troi_sao(so=1500):
    V, F, g = [], [], random.Random(9)
    for i in range(so): a, h = g.uniform(0, 6.2832), math.asin(g.uniform(.05, 1)); D = 2400; p = Vector((D * math.cos(a) * math.cos(h), D * math.sin(a) * math.cos(h), D * math.sin(h))); s = D * .00045 * (1 + 2.2 * g.random() ** 5); q = p.to_track_quat('Z', 'Y'); c = len(V); V += [p + q @ Vector(v) for v in ((-s, 0, 0), (0, -s, 0), (s, 0, 0), (0, s, 0))]; F.append((c, c + 1, c + 2, c + 3))
    o = luoi('sao', V, F, vl('sao', (.85, .92, 1.), .5, sang=26.)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
def den_duoi_vang(cha):
    """Hai đèn vàng treo góc sau thùng, nhìn từ xa thành hai chấm."""
    m = vl('duoi_vang', (1., .46, .10), .4, sang=26.); [tru('den_duoi', .11, .08, (s * 1.02, 3.62, 2.0), m, 1, cha, (90, 0, 0), k=16) for s in (-1, 1)]
    for s in (-1, 1): l = bpy.data.lights.new('den_duoi', 'POINT'); l.energy = 60; l.color = (1, .5, .16); l.shadow_soft_size = .1; o = bpy.data.objects.new('den_duoi', l); bpy.context.scene.collection.objects.link(o); o.parent = cha; o.location = (s * 1.02, 3.85, 1.9)
def pho_nam():
    """Phố gốc chỉ có thành phố xa ở phía bắc: soi bốn khối đó sang phía nam (dùng chung dữ liệu lưới) và lót mặt đường nối ra xa."""
    for i, day in ((1, -124), (2, -124), (3, 420), (4, 420)):
        o = bpy.data.objects[f'CANH-004_khu_quan_{i}']; n = o.copy(); bpy.context.scene.collection.objects.link(n); n.parent = None
        n.matrix_world = Matrix.Translation((0, day, 0)) @ Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world
    hop('duong_nam', (900, 900, .05), (0, -476, -.06), vl('duong_nam', (.030, .032, .036), .32, co=.35, ban=.4, bump=.1), 0, None, vat=0)
    r = random.Random(5)
    for i in range(9):   # đèn đường xa dần
        for s_ in (-1, 1): hop('den_xa', (.5, .5, .25), (s_ * 5.4, -40 - 26 * i, 6.2), vl('den_xa', (1., .62, .28), .4, sang=9.), 0, None); hop('cot_xa', (.12, .12, 6.2), (s_ * 5.6, -40 - 26 * i, 3.1), GI(), 0, None)
def ghe_thap(vt, xoay=0, cao=.27):
    """Ghế thấp của thợ: mặt gỗ tròn, ba chân ống gỉ, vòng giằng."""
    e = goc('ghe_thap', vt, (0, 0, xoay)); tru('mat_ghe', .17, .035, (0, 0, cao - .0175), GO(), 0, e, vat=.008); tru('vanh_ghe', .145, .02, (0, 0, cao - .045), GI(), 0, e)
    for i in range(3): a = R(120 * i + 90); c, s = math.cos(a), math.sin(a); ong('chan_ghe', [(c * .10, s * .10, cao - .04), (c * .165, s * .165, .0)], .012, GI(), 0, e)
    V = [(math.cos(R(15 * i)) * .137, math.sin(R(15 * i)) * .137, .10) for i in range(25)]; ong('giang_ghe', V, .007, GI(), 0, e); return e
