"""Làm nhẹ vật liệu trước khi quay (đo trên góc 14e, 960×540: 53,5 giây còn khoảng 15 giây, mắt gần như không thấy khác).
Bỏ các nút Bump có chuỗi chiều cao trên 3 texture, giảm tầng chi tiết noise, không lấy mẫu trực tiếp từ vật liệu phát sáng."""
import bpy


def _dem(t, sock, seen):
    n = 0
    for l in sock.links:
        k = l.from_node
        if k.name in seen: continue
        seen.add(k.name); n += k.type.startswith('TEX_') and k.type != 'TEX_COORD'
        for i in k.inputs: n += _dem(t, i, seen)
    return n


def nhe(giu_noi=False, tang=2.):
    cat = 0
    for g in list(bpy.data.materials) + list(bpy.data.node_groups):
        t = g.node_tree if isinstance(g, bpy.types.Material) else g
        if isinstance(g, bpy.types.Material): g.cycles.emission_sampling = 'NONE'
        if not t or t.bl_idname != 'ShaderNodeTree': continue
        for n in list(t.nodes):
            if giu_noi: continue
            if n.type == 'TEX_NOISE': n.inputs['Detail'].default_value = min(n.inputs['Detail'].default_value, tang)
            if n.type == 'BUMP' and _dem(t, n.inputs['Height'], set()) > 3:
                nguon = n.inputs['Normal'].links[0].from_socket if n.inputs['Normal'].links else None
                for q in [l.to_socket for l in n.outputs[0].links]:
                    if nguon: t.links.new(nguon, q)
                    else: [t.links.remove(l) for l in list(q.links)]
                cat += 1
    print('NHE', cat, 'giữ nổi khối' if giu_noi else '')
