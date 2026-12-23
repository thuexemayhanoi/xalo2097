"""Bộ viết shader ngắn gọn cho vật liệu V2. Tọa độ tính bằng mét; không dùng ảnh, không tải tài nguyên."""
import bpy, math
Sock = bpy.types.NodeSocket

class G:
    def __init__(s, nt):
        s.nt, s.n, s.k, s.c = nt, nt.nodes, nt.links, 0

    def node(s, t, **kw):
        x = s.n.new(t); s.c += 1
        x.location = (-300 - 190 * (s.c // 9), 420 - 150 * (s.c % 9))
        for a, b in kw.items(): setattr(x, a, b)
        return x

    def w(s, i, v):
        if v is None: return
        if isinstance(v, Sock): s.k.new(v, i)
        elif isinstance(v, (tuple, list)) and i.type == 'RGBA': i.default_value = tuple(v[:3]) + (1,)
        else: i.default_value = v

    # --- toán ---
    def m(s, op, a, b=None, c=None, clamp=False):
        x = s.node('ShaderNodeMath', operation=op, use_clamp=clamp)
        s.w(x.inputs[0], a); s.w(x.inputs[1], b); s.w(x.inputs[2], c)
        return x.outputs[0]
    def add(s, *a):
        r = a[0]
        for b in a[1:]: r = s.m('ADD', r, b)
        return r
    def mul(s, *a):
        r = a[0]
        for b in a[1:]: r = s.m('MULTIPLY', r, b)
        return r
    def sub(s, a, b): return s.m('SUBTRACT', a, b)
    def inv(s, a): return s.m('SUBTRACT', 1.0, a)
    def mx(s, *a):
        r = a[0]
        for b in a[1:]: r = s.m('MAXIMUM', r, b)
        return r
    def mn(s, a, b): return s.m('MINIMUM', a, b)
    def pw(s, a, b): return s.m('POWER', a, b)
    def ab(s, a): return s.m('ABSOLUTE', a)
    def clamp(s, a): return s.m('ADD', a, 0.0, clamp=True)
    def rng(s, x, a, b, lo=0.0, hi=1.0, smooth=True):
        q = s.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR', clamp=True)
        for i, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (x, a, b, lo, hi)): s.w(q.inputs[i], v)
        return q.outputs[0]
    def band(s, x, c, w):
        """1 ở x=c, mất dần tới c±w."""
        return s.rng(s.ab(s.sub(x, c)), 0.0, w, 1.0, 0.0)

    # --- vector ---
    def v(s, op, a, b=None, out=0, scale=None):
        x = s.node('ShaderNodeVectorMath', operation=op)
        s.w(x.inputs[0], a)
        if b is not None: s.w(x.inputs[1], b)
        if scale is not None: s.w(x.inputs['Scale'], scale)
        return x.outputs[out]
    def vm(s, a, b): return s.v('MULTIPLY', a, b)
    def va(s, a, b): return s.v('ADD', a, b)
    def vs(s, a, k): return s.v('SCALE', a, scale=k)
    def dot(s, a, b): return s.v('DOT_PRODUCT', a, b, out=1)
    def sep(s, a):
        x = s.node('ShaderNodeSeparateXYZ'); s.w(x.inputs[0], a); return x.outputs
    def cmb(s, x=0.0, y=0.0, z=0.0):
        q = s.node('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): s.w(q.inputs[i], v)
        return q.outputs[0]
    def rot(s, a, deg, axis='Z_AXIS'):
        x = s.node('ShaderNodeVectorRotate', rotation_type=axis); s.w(x.inputs['Vector'], a)
        x.inputs['Angle'].default_value = math.radians(deg); return x.outputs[0]

    # --- hoa văn ---
    def noise(s, p, scale, detail=5.0, rough=.55, dist=0.0, kind='FBM', color=False, norm=True):
        x = s.node('ShaderNodeTexNoise', noise_type=kind)
        if hasattr(x, 'normalize') and kind == 'FBM': x.normalize = norm
        s.w(x.inputs['Vector'], p); s.w(x.inputs['Scale'], scale); s.w(x.inputs['Detail'], detail)
        s.w(x.inputs['Roughness'], rough); s.w(x.inputs['Distortion'], dist)
        return x.outputs[1 if color else 0]
    def vor(s, p, scale, feature='F1', out='Distance', rand=1.0, metric='EUCLIDEAN', dims='3D', smooth=.3):
        x = s.node('ShaderNodeTexVoronoi', feature=feature, voronoi_dimensions=dims)
        if feature != 'DISTANCE_TO_EDGE': x.distance = metric
        s.w(x.inputs['Vector'], p); s.w(x.inputs['Scale'], scale); s.w(x.inputs['Randomness'], rand)
        if feature == 'SMOOTH_F1': s.w(x.inputs['Smoothness'], smooth)
        return x.outputs[out]
    def white(s, p, color=False):
        x = s.node('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); s.w(x.inputs['Vector'], p)
        return x.outputs['Color' if color else 'Value']
    def warp(s, p, scale, amt, detail=3):
        c = s.noise(p, scale, detail, color=True)
        return s.va(p, s.vs(s.va(c, (-.5, -.5, -.5)), amt))

    # --- màu ---
    def mixc(s, f, a, b, mode='MIX'):
        x = s.node('ShaderNodeMix', data_type='RGBA', blend_type=mode, clamp_factor=True)
        s.w(x.inputs[0], f); s.w(x.inputs[6], a); s.w(x.inputs[7], b); return x.outputs[2]
    def mixf(s, f, a, b):
        x = s.node('ShaderNodeMix', data_type='FLOAT', clamp_factor=True)
        s.w(x.inputs[0], f); s.w(x.inputs[2], a); s.w(x.inputs[3], b); return x.outputs[0]
    def ramp(s, x, stops, interp='LINEAR'):
        q = s.node('ShaderNodeValToRGB'); r = q.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p; e.color = tuple(c) + (1,) if isinstance(c, (tuple, list)) else (c, c, c, 1)
        s.w(q.inputs[0], x); return q.outputs[0]
    def bright(s, c, k):
        """Nhân độ sáng của màu với hệ số."""
        return s.mixc(1.0, c, s.cmb(k, k, k), 'MULTIPLY')
    def hue(s, c, h=.5, sat=1.0, val=1.0):
        x = s.node('ShaderNodeHueSaturation'); s.w(x.inputs['Hue'], h); s.w(x.inputs['Saturation'], sat); s.w(x.inputs['Value'], val); s.w(x.inputs['Color'], c)
        return x.outputs[0]

    # --- bề mặt ---
    def bump(s, h, dist, prev=None, strength=1.0):
        if getattr(s, 'p', None) and 'Ti_le' in s.p: dist = s.mul(s.p['Ti_le'], dist)  # họa tiết co bao nhiêu thì độ lồi co bấy nhiêu
        x = s.node('ShaderNodeBump'); s.w(x.inputs['Height'], h); s.w(x.inputs['Distance'], dist); s.w(x.inputs['Strength'], strength)
        if prev is not None: s.w(x.inputs['Normal'], prev)
        return x.outputs[0]
    def edge(s, radius=.006):
        """Cạnh lồi và gờ: chỗ bị cọ nhiều nên mòn trước."""
        b = s.node('ShaderNodeBevel', samples=4); b.inputs['Radius'].default_value = radius
        n = s.node('ShaderNodeNewGeometry')
        return s.rng(s.dot(b.outputs[0], n.outputs['Normal']), .985, .80)
    def ao(s, dist=.05):
        a = s.node('ShaderNodeAmbientOcclusion', samples=4); a.inputs['Distance'].default_value = dist
        return s.rng(a.outputs['AO'], .25, .85, 1.0, 0.0)
    def scratch(s, uv, density=1.0, ln=1.0, amt=.5):
        """Xước tay: vệt mảnh theo ba hướng, mỗi vùng dày mỏng khác nhau."""
        out = None; w = s.va(uv, s.vs(s.va(s.noise(uv, 2.6 / ln, 2, .5, color=True), (-.5, -.5, -.5)), .16 * ln))
        for ang, sc, off in ((17, 1.0, 0.0), (-38, 1.35, 7.3), (71, .8, 3.1), (-12, 1.7, 11.9)):
            r = s.vm(s.rot(s.va(w, (off, off * 1.7, off)), ang), (3.2 / ln * sc, 210 * sc * density, 1.0))
            q = s.rng(s.noise(r, 1.0, 1.5, .4), .655, .70)
            q = s.mul(q, s.rng(s.noise(s.va(uv, (off, 2, off)), 5 / ln, 3), .50, .66))
            out = q if out is None else s.mx(out, q)
        return s.mul(out, amt)


class Shader(G):
    """Nhóm nút dùng chung một mã; đầu vào có tên tiếng Việt không dấu để chỉnh trong cảnh."""
    def __init__(s, code, params):
        nt = bpy.data.node_groups.new(code + '_shader', 'ShaderNodeTree'); super().__init__(nt)
        for n, d, lo, hi in params:
            k = nt.interface.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat'); k.default_value, k.min_value, k.max_value = d, lo, hi
        nt.interface.new_socket('BSDF', in_out='OUTPUT', socket_type='NodeSocketShader')
        gi = s.node('NodeGroupInput'); s.gi = gi; s.p = {n: gi.outputs[n] for n, *_ in params}
        s.go = s.node('NodeGroupOutput')
        tc = s.node('ShaderNodeTexCoord'); seed = s.p['Hat_giong']; k = s.m('DIVIDE', 1.0, s.p['Ti_le'])
        s.raw = tc.outputs['Object']
        s.P = s.va(s.vs(s.raw, k), s.vm(s.cmb(seed, seed, seed), (13.7, 7.9, 5.3)))
        geo = s.node('ShaderNodeNewGeometry'); s.geo = geo
        s.Nz = s.sep(geo.outputs['Normal'])[2]
        # UV mét: thuộc tính VL_uv = (u, v, 1) nếu lưới có; z = 1 là cờ báo có thuộc tính, không có thì chiếu hộp theo pháp tuyến vật thể.
        at = s.node('ShaderNodeAttribute', attribute_name='VL_uv')
        on = s.node('ShaderNodeVectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT'); s.w(on.inputs[0], geo.outputs['Normal'])
        nx, ny, nz = [s.ab(q) for q in s.sep(on.outputs[0])]
        x, y, z = s.sep(s.raw)
        fz = s.mul(s.m('GREATER_THAN', nz, nx), s.m('GREATER_THAN', nz, ny)); fx = s.mul(s.m('GREATER_THAN', nx, ny), s.inv(fz))
        u = s.mixf(fx, x, y); vv = s.mixf(fz, z, y)
        mv = s.node('ShaderNodeMix', data_type='VECTOR'); au, av, aw = s.sep(at.outputs['Vector']); s.aw = aw; s.w(mv.inputs[0], s.m('GREATER_THAN', aw, .5)); s.w(mv.inputs[4], s.cmb(u, vv, 0.0)); s.w(mv.inputs[5], s.cmb(au, av, 0.0))
        s.UV = s.va(s.vs(mv.outputs[1], k), s.cmb(s.mul(seed, 3.1), s.mul(seed, 1.7), 0.0))
        s.UV0 = s.vs(mv.outputs[1], k); s.seed = seed; s.mat_sau = geo.outputs['Backfacing']
        s.b = s.node('ShaderNodeBsdfPrincipled')
    def cam(s, i):
        """Đầu vào i của BSDF chính: dây đang nối hoặc giá trị đang đặt."""
        q = s.b.inputs[i]; v = q.default_value; return q.links[0].from_socket if q.links else (tuple(v)[:3] if hasattr(v, '__len__') else v)
    def bu(s):
        """Thông số bẩn, xước mà hàm vật liệu chưa dùng thì thêm lớp chung, để thanh chỉnh nào cũng có tác dụng."""
        them = []
        if not s.p['Do_ban'].links:
            n = s.noise(s.P, 3.1, 8, .70); g = s.clamp(s.mul(s.add(s.mul(s.ao(.06), .7), s.mul(s.rng(n, .42, .68), .8)), s.p['Do_ban'])); s.w(s.b.inputs['Base Color'], s.mixc(s.mul(g, .8), s.cam('Base Color'), (.105, .083, .058))); s.w(s.b.inputs['Roughness'], s.mixf(g, s.cam('Roughness'), .86)); them.append('Do_ban')
        if not s.p['Do_xuoc'].links:
            x = s.scratch(s.UV, 1, 1.2, s.p['Do_xuoc']); c = s.cam('Base Color'); s.w(s.b.inputs['Base Color'], s.mixc(s.mul(x, .42), c, s.mixc(.55, c, (.62, .60, .56)))); s.w(s.b.inputs['Roughness'], s.clamp(s.add(s.cam('Roughness'), s.mul(x, .16)))); t = s.b.inputs['Normal']; n = s.bump(s.mul(x, -1), .0006, t.links[0].from_socket if t.links else None); s.w(t, n); them.append('Do_xuoc')
        return them

    def out(s, color=None, rough=None, metal=None, normal=None, surface=None, **kw):
        b = s.b
        for n, v in (('Base Color', color), ('Roughness', rough), ('Metallic', metal), ('Normal', normal)): s.w(b.inputs[n], v)
        names = dict(coat='Coat Weight', coat_r='Coat Roughness', coat_n='Coat Normal', trans='Transmission Weight', ior='IOR', sss='Subsurface Weight', sss_r='Subsurface Radius', sss_s='Subsurface Scale',
                     sheen='Sheen Weight', sheen_r='Sheen Roughness', sheen_c='Sheen Tint', emit='Emission Color', emit_s='Emission Strength', alpha='Alpha', aniso='Anisotropic', aniso_r='Anisotropic Rotation',
                     spec='Specular IOR Level', film='Thin Film Thickness', film_ior='Thin Film IOR', tangent='Tangent')
        if 'aniso' in kw and 'tangent' not in kw:  # hướng cán cố định theo trục, tránh tâm xoáy giả trên mặt phẳng
            nw = s.geo.outputs['Normal']; flat = s.m('GREATER_THAN', s.ab(s.Nz), .75); mt = s.node('ShaderNodeMix', data_type='VECTOR')
            s.w(mt.inputs[0], flat); s.w(mt.inputs[4], s.v('CROSS_PRODUCT', nw, (0, 0, 1))); s.w(mt.inputs[5], s.v('CROSS_PRODUCT', nw, (0, 1, 0))); kw['tangent'] = mt.outputs[1]
        for a, v in kw.items(): s.w(b.inputs[names[a]], v)
        s.k.new(surface or b.outputs[0], s.go.inputs[0])
        return s.nt


def attach(mat, group, values, nhe=None):
    """Thay ruột vật liệu bằng nhóm nút V2, giữ nguyên tên và mọi chỗ đang dùng vật liệu."""
    mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); o.location = (300, 0)
    q = nt.nodes.new('ShaderNodeGroup'); q.node_tree = group; q.name = 'THONG_SO'; q.label = 'Thông số chỉnh'; q.width = 240
    for a, v in values.items():
        if a in q.inputs: q.inputs[a].default_value = v
    nt.links.new(q.outputs[0], o.inputs['Surface'])
    trong = {'VL-021': (.82, .88, .86), 'VL-022': (.78, .84, .83), 'VL-023': (.60, .60, .56), 'VL-024': (.66, .74, .78), 'VL-037': (.66, .84, .88), 'VL-038': (.62, .78, .84)}.get(group.name[:6])
    if trong:  # ánh sáng lọt qua kính, băng để vật phía sau không bị tối đen
        lp = nt.nodes.new('ShaderNodeLightPath'); d = nt.nodes.new('ShaderNodeBsdfTransparent'); d.inputs[0].default_value = (*trong, 1); x = nt.nodes.new('ShaderNodeMixShader'); k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MAXIMUM'; lp.location, d.location, x.location, k.location = (-300, 300), (-60, 220), (120, 60), (-120, 340)
        nt.links.new(lp.outputs['Is Shadow Ray'], k.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], k.inputs[1]); nt.links.new(k.outputs[0], x.inputs[0]); nt.links.new(q.outputs[0], x.inputs[1]); nt.links.new(d.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs['Surface'])
    elif nhe:  # tia khuếch tán phụ chỉ đọc màu trung bình: ảnh gần như không đổi, đỡ khoảng 40% thời gian tính
        lp = nt.nodes.new('ShaderNodeLightPath'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*nhe, 1); x = nt.nodes.new('ShaderNodeMixShader'); lp.location, d.location, x.location = (-300, 300), (-60, 220), (120, 60)
        nt.links.new(lp.outputs['Is Diffuse Ray'], x.inputs[0]); nt.links.new(q.outputs[0], x.inputs[1]); nt.links.new(d.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs['Surface'])
    return q
