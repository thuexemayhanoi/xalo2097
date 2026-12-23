"""Bảng thử vật liệu V2: cầu, mặt phẳng, mẫu ứng dụng, dải tham số; mọi mã cùng góc và cùng đèn."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

class Bang:
    def __init__(s, code, col, S):
        s.code, s.col, s.S = code, col, S
    def link(s, name, me, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
        o = bpy.data.objects.new(s.code + '_v2_' + name, me); s.col.objects.link(o); o.location = Vector(loc) * s.S; o.rotation_euler = rot
        for m in (mat if isinstance(mat, (list, tuple)) else [mat] if mat else []): me.materials.append(m)
        if smooth:
            for f in me.polygons: f.use_smooth = True
        return o
    def uvattr(s, me, fn):
        a = me.attributes.new('VL_uv', 'FLOAT_VECTOR', 'POINT')
        for i, v in enumerate(me.vertices): a.data[i].vector = fn(i, v.co)
    def grid(s, nx, ny, fn, uv=None, close_u=False):
        """Lưới tham số: fn(u,v)->xyz theo đơn vị bảng; uv(u,v)->mét."""
        vs = [Vector(fn(i / nx, j / ny)) * s.S for j in range(ny + 1) for i in range(nx + 1)]
        fs = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        me = bpy.data.meshes.new('luoi'); me.from_pydata(vs, [], fs); me.update()
        if uv:
            a = me.attributes.new('VL_uv', 'FLOAT_VECTOR', 'POINT')
            for j in range(ny + 1):
                for i in range(nx + 1): x, y = uv(i / nx, j / ny); a.data[j * (nx + 1) + i].vector = (x * s.S, y * s.S, 1)
        return me
    def box(s, name, loc, dims, mat, bev=.02, rot=(0, 0, 0), seg=3):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=Vector(dims) * s.S, verts=bm.verts)
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev * s.S, segments=seg, profile=.6, affect='EDGES')
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = s.link(name, me, mat, loc, rot, True)
        return o
    def sphere(s, name, loc, r, mat, seg=96, uv=True):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r * s.S); bmesh.ops.rotate(bm, matrix=Matrix.Rotation(math.radians(74), 3, 'X'), verts=bm.verts)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return s.link(name, me, mat, loc, (0, 0, 0), True)
    def cyl(s, name, loc, r, h, mat, rot=(0, 0, 0), seg=48, bev=0):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r * s.S, radius2=r * s.S, depth=h * s.S)
        if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if any(len(f.verts) > 4 for f in e.link_faces)], offset=bev * s.S, segments=2, affect='EDGES')
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = s.link(name, me, mat, loc, rot)
        for f in me.polygons: f.use_smooth = len(f.vertices) == 4
        return o
    def curve(s, name, pts, r, mat, res=3, cyc=False, loc=(0, 0, 0)):
        c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r * s.S; c.bevel_resolution = res
        for p in (pts if isinstance(pts[0][0], (tuple, list, Vector)) else [pts]):
            sp = c.splines.new('POLY'); sp.points.add(len(p) - 1); sp.use_cyclic_u = cyc
            for q, v in zip(sp.points, p): q.co = tuple(Vector(v) * s.S) + (1,)
        o = bpy.data.objects.new(s.code + '_v2_' + name, c); s.col.objects.link(o); o.location = Vector(loc) * s.S
        if mat: c.materials.append(mat)
        return o

def schlick(N, K, manh=1.0):
    """Phản chiếu theo góc nhìn cho kính mỏng, giống nhau ở mặt trước và mặt sau (nút Fresnel phản xạ toàn phần ở mặt sau)."""
    w = N.new('ShaderNodeLayerWeight'); w.inputs['Blend'].default_value = .5; p = N.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 5; K.new(w.outputs['Facing'], p.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .96 * manh; a.inputs[2].default_value = .04 * manh; K.new(p.outputs[0], a.inputs[0]); return a.outputs[0]

def simple(name, col, rough=.7, metal=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m

def stage(code, S, dark=False):
    """Phòng chụp trung tính: sàn xám cong, ba đèn và hai dải sáng để đọc độ bóng."""
    sc = bpy.context.scene; col = bpy.data.collections.new(code + '_bang_V2'); sc.collection.children.link(col); B = Bang(code, col, S)
    gray = simple(code + '_v2_nen', (.105, .108, .112) if not dark else (.03, .031, .034), .62)
    me = B.grid(4, 40, lambda u, v: ((u - .5) * 26, -7 + v * 12 if v < .75 else 2 + 3.2 * math.sin((v - .75) * 4 * math.pi / 2), 0 if v < .75 else 3.2 * (1 - math.cos((v - .75) * 4 * math.pi / 2)) * 3.2), None)
    B.link('phong_nen', me, gray, smooth=True)
    def area(n, loc, to, e, c, sx, sy):
        l = bpy.data.lights.new(code + '_v2_' + n, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx * S, sy * S; l.energy = e * S * S; l.color = c
        o = bpy.data.objects.new(code + '_v2_' + n, l); col.objects.link(o); o.location = Vector(loc) * S; o.rotation_euler = ((Vector(to) - Vector(loc))).to_track_quat('-Z', 'Y').to_euler(); return o
    k = .20 if dark else .78
    area('den_chinh', (-3.0, -2.6, 3.6), (0, 0, .2), 330 * k, (1, .93, .84), 1.7, 1.7)
    area('den_vien', (2.6, 2.7, 2.6), (.2, 0, .3), 300 * k, (.70, .84, 1), 2.6, .7)
    area('dai_trai', (-3.4, .9, 1.4), (0, 0, .4), 70 * k, (1, .97, .93), .35, 2.6)
    area('den_bu', (3.4, -3.2, 2.2), (0, 0, .2), 90 * k, (.86, .92, 1), 2.4, 2.4)
    w = sc.world or bpy.data.worlds.new(code + '_v2_troi'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputWorld'); b = nt.nodes.new('ShaderNodeBackground'); g = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); r = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(g.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); nt.links.new(b.outputs[0], o.inputs[0])
    e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.10, .10, .105, 1); e[1].position = 1; e[1].color = (.12, .13, .15, 1); q = r.color_ramp.elements.new(.12); q.color = (.42, .43, .45, 1); q = r.color_ramp.elements.new(.45); q.color = (.20, .21, .235, 1)
    b.inputs[1].default_value = .75 * k
    cam = bpy.data.objects.new(code + '_v2_camera', bpy.data.cameras.new(code + '_v2_ong_kinh')); col.objects.link(cam); cam.location = Vector((-.02, -5.6, 2.75)) * S; cam.data.lens = 52; cam.data.sensor_width = 36
    cam.rotation_euler = (Vector((-.04, -.12, .26)) - Vector((-.02, -5.6, 2.75))).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_start = .01 * S; cam.data.clip_end = 400
    return B, cam

def board(B, clean, dirty, sweep):
    """Hai cầu, hai tấm nghiêng và dải năm cầu nhỏ tham số 0 -> 1."""
    for i, m in enumerate((clean, dirty)):
        x = -1.33 + i * .86
        B.sphere(f'cau_{i}', (x, .45, .37), .37, m); B.box(f'tam_{i}', (x, -.42, .165), (.76, .56, .05), m, .014, (math.radians(24), 0, 0))
    for i, m in enumerate(sweep): B.sphere(f'quet_{i}', (-1.62 + i * .36, -1.10, .115), .115, m, 48)

# ---------- mẫu ứng dụng ----------
def panel(B, c, d):  # tấm thép có gờ, miếng vá, bu lông: đọc mòn cạnh và vệt chảy
    B.box('ung_dung_tam', (.95, .30, .56), (1.12, .05, 1.1), d, .012)
    B.box('ung_dung_va', (.72, .262, .72), (.44, .03, .36), c, .008)
    for i in range(6):
        for z in (.09, 1.03): B.cyl(f'bu_long_{i}_{z}', (.47 + i * .192, .262, z), .026, .03, d, (math.radians(90), 0, 0), 6, .004)
    B.box('ung_dung_go', (.95, .225, .36), (1.12, .10, .06), d, .012); B.box('ung_dung_hop', (1.02, -.42, .15), (.72, .5, .3), c, .035); B.cyl('ung_dung_ong', (.95, -.42, .36), .07, .6, d, (0, math.radians(90), 0), 48, .008)
def plates(B, c, d): panel(B, c, d)
def weld(B, c, d):
    # hai tấm ghép và đường hàn vảy xếp; dọc theo X của bảng
    H = .0075 / B.S
    for k, (m, y0, L) in enumerate(((c, -.42, 1.1), (d, .30, 1.1))):
        up = k == 1; R = (math.radians(24 if not up else 78), 0, 0); base = Vector((.95, y0, .16 if not up else .50))
        def f(u, v, L=L): 
            x = (u - .5) * L; t = (v - .5) * .62; a = abs(t); z = 0.0
            if a < H * 1.05: ph = ((x * B.S - (a / H) ** 2 * .0042) / .0048) % 1.0; z = (H * .42) * math.sqrt(max(0, 1 - (a / (H * 1.05)) ** 2)) * (.80 + .20 * ph)
            return (x, t, z + .02)
        ny = 260
        def vmap(v): q = (v - .5) * 2; return .5 + .5 * math.copysign(abs(q) ** 2.2, q)
        me = B.grid(420, ny, lambda u, v: f(u, vmap(v)), lambda u, v: ((vmap(v) - .5) * .62, (u - .5) * L)); B.link(f'moi_han_{k}', me, m, base, R, True); B.box(f'tam_han_{k}', base, (L, .62, .034), m, .006, R)
def mesh_wire(B, c, d):
    for k, (m, y, z, tilt, n) in enumerate(((c, -.42, .30, 62, 17), (d, .42, .56, 88, 19))):
        L = .52 if k == 0 else .54; r = .0088; P = []; st = 2 * L / (n - 1); amp = r * 1.02
        for i in range(n):
            for ax in (0, 1):
                a = -L + i * st; pts = []
                for j in range((n - 1) * 8 + 1):
                    t = -L - .02 + j * (2 * L + .04) / ((n - 1) * 8); ph = math.cos((t + L) / st * math.pi) * (1 if i % 2 == 0 else -1) * (1 if ax == 0 else -1); pts.append((t, a, amp * ph) if ax == 0 else (a, t, amp * ph))
                P.append(pts)
        o = B.curve(f'luoi_dan_{k}', P, r, m, 3, loc=(.95, y, z)); o.rotation_euler = (math.radians(tilt), 0, 0)
        for q in (-1, 1):
            f = B.curve(f'khung_{k}_{q}', [(-L - .03, q * (L + .02), 0), (L + .03, q * (L + .02), 0)], .02, m, 4, loc=(.95, y, z)); f.rotation_euler = o.rotation_euler; f = B.curve(f'khung_dung_{k}_{q}', [(q * (L + .02), -L - .03, 0), (q * (L + .02), L + .03, 0)], .02, m, 4, loc=(.95, y, z)); f.rotation_euler = o.rotation_euler
def corrugated(B, c, d):
    for k, (m, y, z, tilt) in enumerate(((c, -.46, .17, 24), (d, .38, .56, 86))):
        me = B.grid(360, 24, lambda u, v: ((u - .5) * 1.16, (v - .5) * (1.06 if k else .60), .026 * math.sin(u * 13 * 2 * math.pi)), lambda u, v: ((u - .5) * 1.5, (v - .5) * 1.06)); o = B.link(f'ton_song_{k}', me, m, (.95, y, z), (math.radians(tilt), 0, 0), True)
        q = o.modifiers.new('Dày', 'SOLIDIFY'); q.thickness = .0022
        for i in range(1, 13, 3):
            for v in (-.42, .42):
                h = (1.06 if k else .60); p = Vector(((i + .25) / 13 * 1.16 - .58, v * h, .032)); p.rotate(o.rotation_euler); B.cyl(f'vit_{k}_{i}_{v}', Vector((.95, y, z)) + p, .017, .016, d, o.rotation_euler, 6, .003)
