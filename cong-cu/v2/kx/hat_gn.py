"""Hạt và mảnh chạy bằng Geometry Nodes: dữ liệu từng khung nằm ngay trong tệp .blend, không cần bộ nhớ đệm ngoài, không cần chạy script khi mở."""
import math, bpy
import numpy as np

class Vet:
    def __init__(s, P, V, w, dai, sang):
        P, V = np.asarray(P, float).reshape(-1, 3), np.asarray(V, float).reshape(-1, 3); n = len(P); s.P = P; w = np.broadcast_to(np.asarray(w, float), (n,)); L = np.linalg.norm(V, axis=1) + 1e-9; s.H = V / L[:, None] * np.maximum(L * dai, w * 1.2)[:, None]; s.w = w; s.s = np.broadcast_to(np.asarray(sang, float), (n,))

class Nut:  # viết nút gọn: g(kiểu, đầu vào…) trả về ổ ra đầu tiên
    def __init__(s, ten):
        s.t = bpy.data.node_groups.new(ten, 'GeometryNodeTree'); s.N, s.K = s.t.nodes, s.t.links; s.vao_ = None
    def cua(s, ten, kieu, ra=False, md=None):
        q = s.t.interface.new_socket(ten, in_out='OUTPUT' if ra else 'INPUT', socket_type=kieu)
        if md is not None: q.default_value = md
        return q
    def i(s, ten):
        if s.vao_ is None: s.vao_ = s.N.new('NodeGroupInput')
        return s.vao_.outputs[ten]
    def g(s, kieu, *a, ra=0, **k):
        n = s.N.new(kieu); O = {x: k.pop(x) for x in list(k) if hasattr(n, x)}
        for x, v in O.items(): setattr(n, x, v)
        for j, v in list(enumerate(a)) + [(x.replace('_', ' '), v) for x, v in k.items()]:
            if v is None: continue
            q = n.inputs[j]
            if isinstance(v, bpy.types.NodeSocket): s.K.new(v, q)
            else: q.default_value = v
        n.location = (len(s.N) % 14 * 190, -(len(s.N) // 14) * 240); return n.outputs[ra] if ra is not None else n
    def at(s, ten, kieu='FLOAT'): return s.g('GeometryNodeInputNamedAttribute', data_type=kieu, Name=ten)
    def m(s, op, a, b=None, c=None): return s.g('ShaderNodeMath', a, b, c, operation=op)
    def v(s, op, a, b=None, c=None): return s.g('ShaderNodeVectorMath', a, b, c, operation=op)
    def nhan(s, a, k): n = s.g('ShaderNodeVectorMath', a, operation='SCALE', ra=None); s.noi(k, n.inputs['Scale']); return n.outputs[0]
    def noi(s, a, q):
        if isinstance(a, bpy.types.NodeSocket): s.K.new(a, q)
        else: q.default_value = a
    def xyz(s, x, y, z): return s.g('ShaderNodeCombineXYZ', x, y, z)
    def tach(s, v): n = s.g('ShaderNodeSeparateXYZ', v, ra=None); return n.outputs
    def khung(s):  # khung trong dãy: trừ khung bắt đầu, lặp hoặc giữ khung cuối
        f = s.m('SUBTRACT', s.g('GeometryNodeInputSceneTime', ra='Frame'), s.m('SUBTRACT', s.i('Khung bắt đầu'), 1)); n = s.i('Số khung'); lap = s.m('ADD', s.m('FLOORED_MODULO', s.m('SUBTRACT', f, 1), n), 1); giu = s.m('MAXIMUM', s.m('MINIMUM', f, n), 1); return s.g('FunctionNodeRound' if hasattr(bpy.types, 'FunctionNodeRound') else 'ShaderNodeMath', s.g('GeometryNodeSwitch', s.i('Lặp'), giu, lap, input_type='FLOAT'), **({} if hasattr(bpy.types, 'FunctionNodeRound') else dict(operation='ROUND')))
    def chung(s): s.cua('Geometry', 'NodeSocketGeometry'); s.cua('Khung bắt đầu', 'NodeSocketInt', md=1); s.cua('Số khung', 'NodeSocketInt', md=120); s.cua('Lặp', 'NodeSocketBool', md=False); s.cua('Vật liệu', 'NodeSocketMaterial')
    def xong(s, geo): s.cua('Geometry', 'NodeSocketGeometry', ra=True); o = s.N.new('NodeGroupOutput'); s.K.new(geo, o.inputs[0]); return s.t

def hat_mau():
    """Vệt mẫu dài 1 theo -z, bán kính 1; thuộc tính doc làm sáng đầu, tối đuôi."""
    me = bpy.data.meshes.get('XA_vet_mau')
    if me: return bpy.data.objects['XA_vet_mau']
    c = 4; V = []; D = []
    for r, z, d in ((.55, .06, 1), (1, -.02, 1), (.12, -1, .25)): V += [(r * math.cos(math.tau * i / c), r * math.sin(math.tau * i / c), z) for i in range(c)]; D += [d] * c
    F = [(j * c + i, j * c + (i + 1) % c, (j + 1) * c + (i + 1) % c, (j + 1) * c + i)[::-1] for j in range(2) for i in range(c)] + [tuple(range(c))]; me = bpy.data.meshes.new('XA_vet_mau'); me.from_pydata(V, [], F); a = me.attributes.new('doc', 'FLOAT', 'POINT'); a.data.foreach_set('value', D); return bpy.data.objects.new('XA_vet_mau', me)

def bong_mau():
    """Bông tuyết: cụm tinh thể tròn méo, dài 1 theo z, bán kính 1; không nhọn như vệt tia."""
    if bpy.data.meshes.get('XA_bong_mau'): return bpy.data.objects['XA_bong_mau']
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); g = np.random.default_rng(14)
    for v in bm.verts: q = v.co.normalized(); k = 1 + .20 * math.sin(q.x * 5.1 + 1) * math.sin(q.y * 4.3 + 2) + .16 * math.sin(q.z * 6.7 + q.x * 3) + float(g.uniform(-.07, .07)); v.co = (q.x * k, q.y * k * .88, q.z * k * .62)
    me = bpy.data.meshes.new('XA_bong_mau'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); a = me.attributes.new('doc', 'FLOAT', 'POINT'); a.data.foreach_set('value', [1.0] * len(me.vertices)); return bpy.data.objects.new('XA_bong_mau', me)

def dat_bong(n, pts, huong, co):  # bông xoay riêng từng hạt quanh trục bay, chỉ kéo dài khi bay nhanh
    mau = n.g('GeometryNodeObjectInfo', bong_mau(), ra='Geometry'); L = n.g('ShaderNodeVectorMath', huong, operation='LENGTH', ra='Value'); q = n.g('FunctionNodeAlignRotationToVector', Vector=huong, axis='Z'); r = n.g('FunctionNodeAxisAngleToRotation', Axis=(0, 0, 1), Angle=n.tach(n.at('pha', 'FLOAT_VECTOR'))['X']); q = n.g('FunctionNodeRotateRotation', q, r, rotation_space='LOCAL'); ins = n.g('GeometryNodeInstanceOnPoints', pts, Instance=mau, Rotation=q, Scale=n.xyz(co, co, n.m('MAXIMUM', co, n.m('MULTIPLY', L, .62)))); return n.g('GeometryNodeSetMaterial', ins, Material=n.i('Vật liệu'))

def dat_vet(n, pts, huong, co, sang):  # đặt vệt mẫu lên điểm, quay theo hướng, kéo dài theo tốc độ
    mau = n.g('GeometryNodeObjectInfo', hat_mau(), ra='Geometry'); L = n.g('ShaderNodeVectorMath', huong, operation='LENGTH', ra='Value'); q = n.g('FunctionNodeAlignRotationToVector', Vector=huong, axis='Z'); ins = n.g('GeometryNodeInstanceOnPoints', pts, Instance=mau, Rotation=q, Scale=n.xyz(co, co, L)); ins = n.g('GeometryNodeStoreNamedAttribute', ins, data_type='FLOAT', domain='INSTANCE', Name='sang', Value=sang) if False else ins; r = n.g('GeometryNodeRealizeInstances', ins); r = n.g('GeometryNodeStoreNamedAttribute', r, data_type='FLOAT', domain='POINT', Name='sang', Value=n.m('MULTIPLY', n.at('sang'), n.at('doc'))); return n.g('GeometryNodeSetMaterial', r, Material=n.i('Vật liệu'))

def nhom_vet():
    t = bpy.data.node_groups.get('XA_hat_vet')
    if t: return t
    n = Nut('XA_hat_vet'); n.chung(); f = n.khung(); c = n.g('FunctionNodeCompare', n.at('khung'), f, data_type='FLOAT', operation='EQUAL', Epsilon=.25); p = n.g('GeometryNodeSeparateGeometry', n.i('Geometry'), c, domain='POINT'); p = n.g('GeometryNodeMeshToPoints', p, Radius=.001); return n.xong(dat_vet(n, p, n.at('huong', 'FLOAT_VECTOR'), n.at('co'), n.at('sang')))

def nhom_roi(bong=False):
    """Hạt rơi tuần hoàn trong hộp: vị trí tính thẳng từ thời gian nên chạy bao lâu cũng được."""
    ten = 'XA_bong_roi' if bong else 'XA_hat_roi'; t = bpy.data.node_groups.get(ten)
    if t: return t
    n = Nut(ten); n.chung()
    for a, k, md in (('Góc thấp', 'NodeSocketVector', (0, 0, 0)), ('Kích thước', 'NodeSocketVector', (1, 1, 1)), ('Vận tốc', 'NodeSocketVector', (0, 0, -1)), ('Kéo đuôi', 'NodeSocketFloat', 0.0), ('Máy quay', 'NodeSocketVector', (0, 0, 0)), ('Bỏ hạt gần', 'NodeSocketFloat', 0.0)): n.cua(a, k, md=md)
    f = n.m('SUBTRACT', n.g('GeometryNodeInputSceneTime', ra='Frame'), n.i('Khung bắt đầu')); t = n.m('DIVIDE', f, 24.0); ts = n.at('ts'); A = n.at('lac'); w = n.at('nhip', 'FLOAT_VECTOR'); ph = n.at('pha', 'FLOAT_VECTOR'); vt = n.nhan(n.i('Vận tốc'), ts); goc_ = n.v('ADD', n.nhan(w, n.m('MULTIPLY', t, 2.0)), ph); la = n.v('MULTIPLY', n.nhan(n.v('SINE', goc_), A), (1, 1, 0)); q = n.v('ADD', n.v('ADD', n.g('GeometryNodeInputPosition'), n.nhan(vt, t)), la); q = n.v('ADD', n.v('WRAP', q, n.i('Kích thước'), (0, 0, 0)), n.i('Góc thấp'))
    vv = n.v('ADD', vt, n.v('MULTIPLY', n.nhan(n.v('MULTIPLY', n.v('COSINE', goc_), w), n.m('MULTIPLY', A, 2.0)), (1, 1, 0))); co = n.at('co'); L = n.g('ShaderNodeVectorMath', vv, operation='LENGTH', ra='Value'); d = n.nhan(n.v('NORMALIZE', vv), n.m('MAXIMUM', n.m('MULTIPLY', L, n.i('Kéo đuôi')), n.m('MULTIPLY', co, 1.2))); g = n.g('GeometryNodeSetPosition', n.i('Geometry'), Position=q); g = n.g('GeometryNodeStoreNamedAttribute', g, data_type='FLOAT_VECTOR', domain='POINT', Name='huong', Value=d); xa = n.g('ShaderNodeVectorMath', n.g('GeometryNodeInputPosition'), n.i('Máy quay'), operation='DISTANCE', ra='Value'); g = n.g('GeometryNodeSeparateGeometry', g, n.g('FunctionNodeCompare', xa, n.i('Bỏ hạt gần'), data_type='FLOAT', operation='GREATER_THAN'), domain='POINT'); g = n.g('GeometryNodeMeshToPoints', g, Radius=.001); return n.xong(dat_bong(n, g, n.at('huong', 'FLOAT_VECTOR'), n.at('co')) if bong else dat_vet(n, g, n.at('huong', 'FLOAT_VECTOR'), co, n.at('sang')))

def nhom_manh():
    """Mảnh cứng: mỗi đỉnh mang số thứ tự mảnh; vị trí, góc quay, cỡ từng khung đọc từ lưới dữ liệu."""
    t = bpy.data.node_groups.get('XA_manh')
    if t: return t
    n = Nut('XA_manh'); n.chung(); n.cua('Dữ liệu', 'NodeSocketObject'); n.cua('Số mảnh', 'NodeSocketInt', md=1); f = n.khung(); d = n.g('GeometryNodeObjectInfo', n.i('Dữ liệu'), ra='Geometry'); i = n.m('ADD', n.m('MULTIPLY', n.m('SUBTRACT', f, 1), n.i('Số mảnh')), n.at('manh')); P = n.g('GeometryNodeSampleIndex', d, n.g('GeometryNodeInputPosition'), i, data_type='FLOAT_VECTOR', domain='POINT'); q = n.g('GeometryNodeSampleIndex', d, n.at('quay', 'QUATERNION'), i, data_type='QUATERNION', domain='POINT'); s = n.g('GeometryNodeSampleIndex', d, n.at('co'), i, data_type='FLOAT', domain='POINT'); p = n.v('ADD', P, n.g('FunctionNodeRotateVector', n.nhan(n.g('GeometryNodeInputPosition'), s), q)); g = n.g('GeometryNodeSetPosition', n.i('Geometry'), Position=p); return n.xong(n.g('GeometryNodeSetMaterial', g, Material=n.i('Vật liệu')))

def thuoc_tinh(me, ten, kieu, d):
    a = me.attributes.new(ten, kieu, 'POINT'); a.data.foreach_set({'FLOAT': 'value', 'INT': 'value', 'FLOAT_VECTOR': 'vector', 'QUATERNION': 'value'}[kieu], np.asarray(d, np.int32 if kieu == 'INT' else np.float32).ravel())
def gan(o, nhom, **k):
    m = o.modifiers.new('hat', 'NODES'); m.node_group = nhom; id_ = {q.name: q.identifier for q in nhom.interface.items_tree if q.in_out == 'INPUT'}
    for a, v in k.items(): m[id_[a.replace('__', ' ')]] = v
    return m
def diem(ten, P): me = bpy.data.meshes.new(ten); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); return me

def tao_vet(ten, khung, F, vl):
    """Mỗi khung một nhóm điểm; nút chỉ giữ nhóm của khung hiện tại."""
    H = [khung(f) for f in range(1, F + 1)]; K = np.concatenate([np.full(len(h.P), f + 1.0) for f, h in enumerate(H)]); me = diem(ten, np.concatenate([h.P for h in H])); thuoc_tinh(me, 'huong', 'FLOAT_VECTOR', np.concatenate([h.H for h in H])); thuoc_tinh(me, 'co', 'FLOAT', np.concatenate([h.w for h in H])); thuoc_tinh(me, 'sang', 'FLOAT', np.concatenate([h.s for h in H])); thuoc_tinh(me, 'khung', 'FLOAT', K); o = bpy.data.objects.new(ten, me); gan(o, nhom_vet(), Khung__bắt__đầu=1, Số__khung=F, Lặp=False, Vật__liệu=vl); return o, len(K) * 36, [len(h.P) for h in H]

def tao_roi(ten, X, lo, kich, v, ts, A, w, ph, r, sang, dai, may, gan_, vl, bong=False):
    n = len(X); me = diem(ten, X); [thuoc_tinh(me, a, 'FLOAT', b) for a, b in (('ts', ts), ('lac', A), ('co', r), ('sang', sang))]; z = np.zeros((n, 1)); thuoc_tinh(me, 'nhip', 'FLOAT_VECTOR', np.hstack([w, z])); thuoc_tinh(me, 'pha', 'FLOAT_VECTOR', np.hstack([ph, z])); o = bpy.data.objects.new(ten, me); m = gan(o, nhom_roi(bong), Khung__bắt__đầu=0, Vật__liệu=vl); I = {q.name: q.identifier for q in nhom_roi(bong).interface.items_tree if q.in_out == 'INPUT'}
    for a, b in (('Góc thấp', lo), ('Kích thước', kich), ('Vận tốc', v), ('Máy quay', may)): m[I[a]] = [float(x) for x in b]
    m[I['Kéo đuôi']] = float(dai); m[I['Bỏ hạt gần']] = float(gan_); return o, n * 60

def tao_manh(ten, V, I, T, fn, F, vl):
    """V đỉnh theo tọa độ riêng của mảnh, I số thứ tự mảnh, T mặt; fn(f) → (tâm, quaternion w-x-y-z, cỡ)."""
    H = [fn(f) for f in range(1, F + 1)]; n = len(H[0][0]); dl = diem(ten + '_du_lieu', np.concatenate([h[0] for h in H])); thuoc_tinh(dl, 'quay', 'QUATERNION', np.concatenate([h[1] for h in H])); thuoc_tinh(dl, 'co', 'FLOAT', np.concatenate([np.broadcast_to(h[2], (n,)) for h in H])); d = bpy.data.objects.new(dl.name, dl); d.hide_render = True; d.display_type = 'BOUNDS'; me = bpy.data.meshes.new(ten); me.from_pydata(np.asarray(V, float).tolist(), [], [tuple(map(int, t)) for t in T]); thuoc_tinh(me, 'manh', 'FLOAT', I); uv = me.uv_layers.new(name='UVMap'); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); no = np.zeros(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', no); no = np.abs(no.reshape(-1, 3)); lt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); ax = np.repeat(no.argmax(1), lt); P = np.asarray(V, float)[vi] + np.asarray(I)[vi][:, None] * .37; uv.data.foreach_set('uv', np.stack([np.where(ax == 0, P[:, 1], P[:, 0]), np.where(ax == 2, P[:, 1], P[:, 2])], 1).ravel().astype(np.float32)); o = bpy.data.objects.new(ten, me); m = gan(o, nhom_manh(), Khung__bắt__đầu=1, Số__khung=F, Lặp=False, Vật__liệu=vl, Dữ__liệu=d, Số__mảnh=n); me.materials.append(vl); return o, d, n * F * 32

def q_truc(ax, th):
    s = np.sin(th / 2)[:, None]; return np.hstack([np.cos(th / 2)[:, None], ax * s])
def q_mat(M):
    """Ma trận quay (n,3,3) → quaternion."""
    from mathutils import Matrix
    return np.array([Matrix(m.tolist()).to_quaternion()[:] for m in M])

def nhom_luoi(diem_=False):
    """Lưới (hoặc đám điểm) biến dạng theo mốc: nội suy thẳng giữa hai mốc, vị trí và độ bọt đọc từ lưới dữ liệu."""
    ten = 'XA_diem_dong' if diem_ else 'XA_luoi_dong'; t = bpy.data.node_groups.get(ten)
    if t: return t
    n = Nut(ten); n.chung(); n.cua('Dữ liệu', 'NodeSocketObject'); n.cua('Số đỉnh', 'NodeSocketInt', md=1); n.cua('Bước', 'NodeSocketFloat', md=1.0); n.cua('Số mốc', 'NodeSocketInt', md=2)
    f = n.m('SUBTRACT', n.g('GeometryNodeInputSceneTime', ra='Frame'), n.i('Khung bắt đầu')); q = n.m('DIVIDE', f, n.i('Bước')); K = n.m('SUBTRACT', n.i('Số mốc'), 1); q = n.g('GeometryNodeSwitch', n.i('Lặp'), n.m('MAXIMUM', n.m('MINIMUM', q, n.m('SUBTRACT', K, .0001)), 0), n.m('FLOORED_MODULO', q, K), input_type='FLOAT'); a = n.m('FLOOR', q); w = n.m('SUBTRACT', q, a); d = n.g('GeometryNodeObjectInfo', n.i('Dữ liệu'), ra='Geometry'); i0 = n.m('ADD', n.m('MULTIPLY', a, n.i('Số đỉnh')), n.g('GeometryNodeInputIndex')); i1 = n.m('ADD', i0, n.i('Số đỉnh'))
    lay = lambda s, i, k: n.g('GeometryNodeSampleIndex', d, s, i, data_type=k, domain='POINT'); mx = lambda x, y: n.g('ShaderNodeVectorMath', n.nhan(x, n.m('SUBTRACT', 1, w)), n.nhan(y, w), operation='ADD'); p = n.g('GeometryNodeInputPosition'); P = mx(lay(p, i0, 'FLOAT_VECTOR'), lay(p, i1, 'FLOAT_VECTOR')); b = n.at('bot'); B = n.m('ADD', n.m('MULTIPLY', lay(b, i0, 'FLOAT'), n.m('SUBTRACT', 1, w)), n.m('MULTIPLY', lay(b, i1, 'FLOAT'), w)); g = n.g('GeometryNodeSetPosition', n.i('Geometry'), Position=P); g = n.g('GeometryNodeStoreNamedAttribute', g, data_type='FLOAT', domain='POINT', Name='sang' if diem_ else 'bot', Value=B)
    if diem_:
        g = n.g('GeometryNodeMeshToPoints', g, Radius=.001); c = n.m('MULTIPLY', n.at('co'), n.m('MINIMUM', 1.0, n.m('MULTIPLY', B, 25.0))); ico = n.g('GeometryNodeMeshIcoSphere', 1.0, 1); g = n.g('GeometryNodeInstanceOnPoints', g, Instance=ico, Scale=n.xyz(c, c, c)); g = n.g('GeometryNodeRealizeInstances', g)
    return n.xong(n.g('GeometryNodeSetMaterial', g, Material=n.i('Vật liệu')))

def tao_luoi(ten, fn, T, F, buoc, vl, co=None, uv=None):
    """fn(khung) → (đỉnh, bọt hoặc độ sáng). co: bán kính từng điểm nếu là đám điểm."""
    M = list(range(1, F + buoc, buoc)); H = [fn(f) for f in M]; n = len(H[0][0]); dl = diem(ten + '_du_lieu', np.concatenate([h[0] for h in H])); thuoc_tinh(dl, 'bot', 'FLOAT', np.concatenate([np.broadcast_to(np.asarray(h[1], float), (n,)) for h in H])); d = bpy.data.objects.new(dl.name, dl); d.hide_render = True; d.display_type = 'BOUNDS'
    if co is None:
        me = bpy.data.meshes.new(ten); me.from_pydata(np.asarray(H[0][0], float).tolist(), [], np.asarray(T, int).tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if uv is not None: u = me.uv_layers.new(name='UVMap'); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); u.data.foreach_set('uv', np.asarray(uv, np.float32)[vi].ravel())
    else: me = diem(ten, H[0][0]); thuoc_tinh(me, 'co', 'FLOAT', np.broadcast_to(co, (n,)))
    o = bpy.data.objects.new(ten, me); gan(o, nhom_luoi(co is not None), Khung__bắt__đầu=1, Số__khung=F, Lặp=False, Vật__liệu=vl, Dữ__liệu=d, Số__đỉnh=n, Bước=float(buoc), Số__mốc=len(M)); me.materials.append(vl); return o, d, n * len(M) * 16

def nhom_bien(song, nguong=.42, do=2.4):
    """Mặt biển Gerstner tính thẳng trong nút: song = [(góc hướng độ, bước sóng m, biên độ m, độ nhọn, pha)]. Tham số nằm trong tên nhóm nên hai biển khác nhau là hai nhóm."""
    n = Nut('XA_mat_bien'); n.chung(); n.cua('Cao', 'NodeSocketFloat', md=1.0); t = n.m('DIVIDE', n.m('SUBTRACT', n.g('GeometryNodeInputSceneTime', ra='Frame'), n.i('Khung bắt đầu')), 24.0); P = n.g('GeometryNodeInputPosition'); dx = dy = dz = J = None; ad = lambda a, b: b if a is None else n.m('ADD', a, b)
    for g, L, A, Q, p0 in song:
        k = math.tau / L; D = (math.cos(math.radians(g)), math.sin(math.radians(g)), 0); w = math.sqrt(9.81 * k); ph = n.m('ADD', n.m('SUBTRACT', n.g('ShaderNodeVectorMath', P, tuple(k * x for x in D), operation='DOT_PRODUCT', ra='Value'), n.m('MULTIPLY', t, w)), p0); c, s = n.m('COSINE', ph), n.m('SINE', ph); dx = ad(dx, n.m('MULTIPLY', c, Q * A * D[0])); dy = ad(dy, n.m('MULTIPLY', c, Q * A * D[1])); dz = ad(dz, n.m('MULTIPLY', s, A)); J = ad(J, n.m('MULTIPLY', s, Q * A * k))
    g = n.g('GeometryNodeSetPosition', n.i('Geometry'), Offset=n.nhan(n.xyz(dx, dy, dz), n.i('Cao'))); g = n.g('GeometryNodeStoreNamedAttribute', g, data_type='FLOAT', domain='POINT', Name='bot', Value=n.g('ShaderNodeClamp', n.m('MULTIPLY', n.m('SUBTRACT', n.m('MULTIPLY', J, n.i('Cao')), nguong), do))); return n.xong(n.g('GeometryNodeSetMaterial', g, Material=n.i('Vật liệu')))

def bien(song, x, y, t, cao=1.0):
    """Cùng công thức với nhom_bien, dùng cho phao nổi và bụi nước."""
    x, y = np.asarray(x, float), np.asarray(y, float); X, Y, Z, J = x.copy(), y.copy(), np.zeros_like(x), np.zeros_like(x)
    for g, L, A, Q, p0 in song: k = math.tau / L; a, b = math.cos(math.radians(g)), math.sin(math.radians(g)); ph = k * (a * x + b * y) - math.sqrt(9.81 * k) * t + p0; X += cao * Q * A * a * np.cos(ph); Y += cao * Q * A * b * np.cos(ph); Z += cao * A * np.sin(ph); J += cao * Q * A * k * np.sin(ph)
    return X, Y, Z, J

def nhom_long():
    """Khối VDB mức nước → mặt nước."""
    t = bpy.data.node_groups.get('XA_mat_nuoc')
    if t: return t
    n = Nut('XA_mat_nuoc'); n.cua('Geometry', 'NodeSocketGeometry'); n.cua('Khối nước', 'NodeSocketObject'); n.cua('Vật liệu', 'NodeSocketMaterial'); g = n.g('GeometryNodeVolumeToMesh', n.g('GeometryNodeObjectInfo', n.i('Khối nước'), ra='Geometry'), resolution_mode='GRID', Threshold=.5); g = n.g('GeometryNodeSetShadeSmooth', g); return n.xong(n.g('GeometryNodeSetMaterial', g, Material=n.i('Vật liệu')))
