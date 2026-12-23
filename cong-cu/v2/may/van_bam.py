"""Vân gỉ, bẩn, xước bám theo xe: vị trí lúc đứng yên (mét) ghi vào từng đỉnh lưới, vật liệu đọc thuộc tính đó thay cho vị trí trong thế giới.
Chạy lẻ để sửa tệp đã đạt mà không đổi hình khối: blender -b -P van_bam.py -- MAY-001 MAY-002 (ghi đè v2/<mã>.blend)."""
import bpy, sys, glob, json
import numpy as np
from mathutils import Matrix
TEN = 'vt_goc'

def can(m): return bool(m and m.use_nodes and any(l.from_node.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Position' for l in m.node_tree.links))
def ghi(d, M):
    """Ghi M @ v.co của lưới d vào thuộc tính điểm vt_goc."""
    n = len(d.vertices)
    if not n: return
    P = np.empty(n * 3, 'f'); d.vertices.foreach_get('co', P); A = np.array(M, 'f'); Q = P.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3]; a = d.attributes.get(TEN) or d.attributes.new(TEN, 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', Q.ravel().astype('f')); TEN_MOI[d.name] = 1
def noi(m, M=None):
    """Nối lại mọi dây Position: M rỗng thì đọc thuộc tính (lưới), có M thì lấy tọa độ riêng của vật rồi đưa về chỗ gốc (đường cong, chữ)."""
    N, K = m.node_tree.nodes, m.node_tree.links; L = [l for l in K if l.from_node.type == 'NEW_GEOMETRY' and l.from_socket.name == 'Position']
    if not L: return
    if M is None: g = N.new('ShaderNodeAttribute'); g.attribute_type = 'GEOMETRY'; g.attribute_name = TEN; ra = g.outputs['Vector']
    else: t = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeMapping'); K.new(t.outputs['Object'], g.inputs['Vector']); p, r, c = M.decompose(); g.inputs['Location'].default_value = p; g.inputs['Rotation'].default_value = r.to_euler(); g.inputs['Scale'].default_value = c; ra = g.outputs['Vector']
    g.label = 'Vị trí gốc bám theo xe'
    for d in [l.to_socket for l in L]: K.new(ra, d)
def mat(o, dg):
    """True nếu lưới đã tính xong không còn mang đúng vị trí gốc (phép cắt khối làm rơi thuộc tính)."""
    e = o.evaluated_get(dg); d = e.to_mesh(); a = d.attributes.get(TEN) if d else None; r = True
    if a and a.domain == 'POINT' and len(a.data) == len(d.vertices) and d.vertices:
        n = len(d.vertices); P, Q = np.empty(n * 3, 'f'), np.empty(n * 3, 'f'); d.vertices.foreach_get('co', P); a.data.foreach_get('vector', Q); A = np.array(o.matrix_world, 'f'); l = np.abs(P.reshape(-1, 3) @ A[:3, :3].T + A[:3, 3] - Q.reshape(-1, 3)).max(1) if TEN_MOI.get(o.data.name) else np.zeros(n); r = np.mean(l > .03) > .02
    e.to_mesh_clear(); return bool(r)
TEN_MOI = {}
def tra_ve(m):
    """Vật liệu bản riêng của một vật → bản đọc thuộc tính, dùng khi lưới được nướng lại."""
    if not m or not m.use_nodes: return m
    N, K = m.node_tree.nodes, m.node_tree.links; g = next((x for x in N if x.type == 'MAPPING' and x.label == 'Vị trí gốc bám theo xe'), None)
    if not g: return m
    t = bpy.data.materials.get(m.name.split('_day')[0]) if '_day' in m.name else None
    if t: return t
    m = m.copy(); N, K = m.node_tree.nodes, m.node_tree.links; g = next(x for x in N if x.type == 'MAPPING' and x.label == 'Vị trí gốc bám theo xe'); q = N.new('ShaderNodeAttribute'); q.attribute_type = 'GEOMETRY'; q.attribute_name = TEN; q.label = g.label; [K.new(q.outputs['Vector'], d) for d in [l.to_socket for l in g.outputs['Vector'].links]]; N.remove(g); m.name = m.name.split('_day')[0]; return m
def bam(obs, tach=False):
    """Gắn vân cho mọi object trong obs theo chỗ đứng hiện tại. Lưới đã có vt_goc thì giữ nguyên."""
    bpy.context.view_layer.update(); n = 0; BAN = {}
    for o in obs:   # ghi trước cho mọi lưới (kể cả khối cắt) rồi mới đo xem phép tính hình có giữ được thuộc tính không
        if o.type == 'MESH' and o.data.vertices and ((tach and TEN not in o.data.attributes) or (TEN not in o.data.attributes and any(can(x.material) for x in o.material_slots))):
            if tach and o.data.users > 1: o.data = o.data.copy()
            ghi(o.data, o.matrix_world); n += 1
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hong = {o.name for o in obs if o.type == 'MESH' and o.modifiers and any(can(x.material) for x in o.material_slots) and mat(o, dg)}
    for o in obs:
        V = [s for s in o.material_slots if can(s.material)] if hasattr(o, 'material_slots') else []
        if o.type == 'MESH' and o.name not in hong: continue
        if V:
            for s in V:
                k = (s.material.name, tuple(round(x, 4) for r in o.matrix_world for x in r))
                if k not in BAN: c = s.material.copy(); c.name = s.material.name + '_day'; noi(c, o.matrix_world.copy()); BAN[k] = c
                s.material = BAN[k]
    [noi(m) for m in list(bpy.data.materials) if can(m)]; print('VAN_RIENG', len(BAN), sorted(hong)[:12], flush=True); return n

if __name__ == '__main__':
    for ma in [x for x in sys.argv[sys.argv.index('--') + 1:] if x.startswith('MAY-')]:
        f = glob.glob(f'tai-san/MAY/{ma}-*/v2/{ma}.blend')[0]; bpy.ops.wm.open_mainfile(filepath=f, load_ui=False); sc = bpy.context.scene; sc.frame_set(sc.frame_start); n = bam([o for o in sc.objects if o.name.startswith(ma)], tach=ma in ('MAY-001', 'MAY-002')); con = [m.name for m in bpy.data.materials if can(m)]
        ra = sys.argv[sys.argv.index('--ra') + 1] + f'/{ma}.blend' if '--ra' in sys.argv else f; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ra, compress=True, copy='--ra' in sys.argv); print('VAN_BAM', ma, 'gắn', n, 'còn dây cũ', con, flush=True)
