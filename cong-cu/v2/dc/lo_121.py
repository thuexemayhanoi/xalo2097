"""DAOCU-121..130: đồ cũ trong nhà, lớp học, đường ray."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix, noise
from lo_001 import arc, smooth
from lo_011 import ngoac

def anh_in(L, P, mau, lop, y, sun=(-.55, -.62, .56)):
    """Chiếu khối 3D xuống mặt giấy, tô bóng sẵn theo đỉnh: trông như người trong ảnh chụp. P: Luoi khối, mau: màu gốc."""
    import bmesh
    me = bpy.data.meshes.new('tam'); me.from_pydata([tuple(v) for v in P.v], [], P.f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); s = Vector(sun).normalized(); b = len(L.v)
    for v in bm.verts: k = .30 + .78 * max(0, v.normal.dot(s)) + .16 * max(0, -v.normal.y); L.v.append(Vector((v.co.x, y - lop * .00006, v.co.z))); L.c.append(tuple(min(1, q * k) for q in mau))
    for f in bm.faces:
        if f.normal.y < .02: L.f.append(tuple(b + v.index for v in f.verts)); L.k.append(0)
    bm.free(); bpy.data.meshes.remove(me)
def vai_anh(o, L, D, ten):
    a = o.data.color_attributes.new('Mau_anh', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(L.c): a.data[i].color = (*c, 1)
    if ten in D.mats: return
def vl_anh(D):
    m = bpy.data.materials.new(f'{D.ma}_giay_anh_cu'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Mau_anh'; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 38; n.inputs['Detail'].default_value = 8; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .70; r.inputs[3].default_value = .80; r.inputs[4].default_value = 1.08; nt.links.new(n.outputs[0], r.inputs[0]); s = nt.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; nt.links.new(a.outputs['Color'], s.inputs[0]); nt.links.new(r.outputs[0], s.inputs['Scale']); nt.links.new(s.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; return m

def d122(D):  # khung ảnh gia đình: khung gỗ nẹp phào, bo giấy, ảnh ba người tông nâu, kính có vết nứt, chân chống, dải băng tang bụi
    go = D.vl('034', .45, .40, 0, 1.6, 2); vang = D.vl('009', .3, .3, .15); bo = D.paint((.60, .54, .42), (.66, .60, .48), ban=.35, xuoc=.1, gi=0, rough=.9, coat=0, ten='bo_giay'); anh = vl_anh(D); kinh = D.vl('021', .16, .12, 0); nhung = D.paint((.05, .035, .03), ban=.4, xuoc=.2, gi=0, rough=.95, coat=0, ten='lung_nhung'); nut = D.tron('vet_nut', (.72, .76, .78), .3)
    W, H = .195, .295; L = Luoi(); pr = [(0, 0), (0, .020), (.004, .027), (.011, .029), (.016, .024), (.022, .022), (.028, .017), (.032, .012), (.032, 0)]  # mặt cắt phào: (vào trong, ra trước)
    C = [(-W, 0), (W, 0), (W, H), (-W, H)]; I = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; m = len(pr)
    for i in range(4):
        j = (i + 1) % 4; seg = 6; v = []
        for t in range(seg + 1):
            for a, b in pr: p = Vector((C[i][0] + I[i][0] * a, C[i][1] + I[i][1] * a)); q = Vector((C[j][0] + I[j][0] * a, C[j][1] + I[j][1] * a)); r = p.lerp(q, t / seg); v.append((r.x, .010 - b, r.y))
        L.raw(v, [(t * m + a, t * m + (a + 1) % m, (t + 1) * m + (a + 1) % m, (t + 1) * m + a) for t in range(seg) for a in range(m)])
    L.box((0, .016, H / 2), (2 * W - .012, .010, H - .012), .002, 1, k=1); [L.box((e * (W - .012), .0225, z), (.010, .003, .022), .0008, 1, k=2) for e in (-1, 1) for z in (.08, .21)]; L.prism([(-.030, .004), (.030, .004), (.018, .200), (-.018, .200)], .005, (0, .060, 0), (78, 0, 0), .0015, 1); L.v = [Vector(v) for v in L.v]; D.thay('lung_khung', L, go, nhung, vang, goc=40)
    L = Luoi(); L.v = []; a, b, c, d = .161, .035, .259, .0; X, Z0, Z1 = .132, .055, .240; y = -.0088; L.raw([(-a, y, b), (a, y, b), (a, y, c), (-a, y, c), (-X, y, Z0), (X, y, Z0), (X, y, Z1), (-X, y, Z1), (-X, y + .0014, Z0), (X, y + .0014, Z0), (X, y + .0014, Z1), (-X, y + .0014, Z1)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11)]); D.thay('giay', L, bo)
    yp = y + .0013; N = Luoi(); N.c = []  # nền ảnh: trời, dãy nhà, xe tải cũ, sân
    def o(x0, x1, z0, z1, c0, c1, lop, xx=0): b_ = len(N.v); N.v += [Vector((x0, yp - lop * .00006, z0)), Vector((x1, yp - lop * .00006, z0)), Vector((x1 - xx, yp - lop * .00006, z1)), Vector((x0 + xx, yp - lop * .00006, z1))]; N.c += [c0, c0, c1, c1]; N.f.append((b_, b_ + 1, b_ + 2, b_ + 3)); N.k.append(0)
    o(-X, X, .105, Z1, (.42, .34, .23), (.24, .19, .13), 0); o(-X, X, Z0, .105, (.13, .095, .06), (.27, .21, .14), 0); rnd = random.Random(122); x = -X
    while x < X: w = rnd.uniform(.016, .034); h = rnd.uniform(.025, .075); q = rnd.uniform(.20, .27); o(x, min(X, x + w), .105, .105 + h, (q, q * .80, q * .56), (q * 1.15, q * .92, q * .66), 1); [o(x + .004 + i * .007, x + .0075 + i * .007, .112 + j * .012, .118 + j * .012, (.13, .10, .07), (.13, .10, .07), 2) for i in range(int((w - .006) / .007)) for j in range(int((h - .008) / .012)) if x + .0075 + i * .007 < X]; x += w
    o(-.130, -.066, .092, .150, (.33, .19, .09), (.42, .25, .12), 3, .004); o(-.124, -.072, .122, .144, (.15, .13, .10), (.22, .19, .15), 4, .003); [o(xx, xx + .010, .100, .110, (.62, .52, .33), (.62, .52, .33), 5) for xx in (-.126, -.080)]; o(-.130, -.066, .086, .093, (.10, .08, .06), (.12, .10, .07), 4)
    da, toc = (.50, .345, .22), (.085, .060, .042)
    def nguoi(cx, zc, s, ao, quan, nu, lop, i):
        """Bán thân ba phần tư: zc cằm; s tỷ lệ."""
        f = lambda px, py, pz: (cx + px * s, py * s, zc + pz * s); T = Luoi(); T.c = []; H_ = Luoi(); H_.c = []
        P = Luoi().cap_(f(0, 0, -.32), f(0, 0, -.62), .125 * s, .115 * s, m=18); anh_in(T, P, quan, lop, yp); P = Luoi().cap_(f(0, 0, -.115), f(0, 0, -.36), .128 * s, .112 * s, m=20); P.cap_(f(-.105, 0, -.060), f(.105, 0, -.060), .052 * s, m=16); anh_in(T, P, ao, lop + 1, yp)
        for e in (-1, 1): P = Luoi().cap_(f(e * .135, 0, -.070), f(e * .168, 0, -.27), .040 * s, .032 * s, m=12); P.cap_(f(e * .168, 0, -.27), f(e * .125, -.05, -.42), .031 * s, .025 * s, m=12); anh_in(T, P, ao, lop + 2, yp); P = Luoi().ell(f(e * .118, -.06, -.455), (.046 * s, .04 * s, .062 * s), u=10, v=8); anh_in(T, P, da, lop + 3, yp)
        P = Luoi().cap_(f(0, 0, .02), f(0, 0, -.045), .034 * s, .040 * s, m=14); anh_in(T, P, tuple(q * .78 for q in da), lop + 3, yp)
        for e in (-1, 1): anh_in(T, Luoi().prism([(0, 0), (e * .060, .030), (e * .035, -.055)], .002, f(0, -.1, -.050), (90, 0, 0), 0), tuple(min(1, q * 1.5) for q in ao), lop + 4, yp)
        if nu: P = Luoi().ell(f(0, .02, .085), (.190 * s, .16 * s, .235 * s), u=18, v=12); P.cap_(f(-.070, .02, .04), f(-.085, .02, -.075), .032 * s, .018 * s); P.cap_(f(.070, .02, .04), f(.085, .02, -.075), .032 * s, .018 * s); anh_in(H_, P, toc, lop + 4, yp)
        P = Luoi().ell(f(0, 0, .080), (.132 * s, .15 * s, .180 * s), u=20, v=14); anh_in(H_, P, da, lop + 5, yp); [anh_in(H_, Luoi().ell(f(e * .067, 0, .078), (.020 * s, .02 * s, .040 * s), u=8, v=6), da, lop + 5, yp) for e in (-1, 1)]
        P = Luoi().ell(f(0, .0, .150), (.150 * s, .16 * s, .082 * s), u=18, v=8); anh_in(H_, P, toc, lop + 7, yp); [anh_in(H_, Luoi().ell(f(e * .029, 0, .086), (.026 * s, .01 * s, .0125 * s), u=10, v=6), (.60, .52, .40), lop + 8, yp) for e in (-1, 1)]; [anh_in(H_, Luoi().ell(f(e * .029, 0, .086), (.012 * s, .01 * s, .0125 * s), u=8, v=6), (.03, .02, .015), lop + 9, yp) for e in (-1, 1)]; [anh_in(H_, Luoi().box(f(e * .030, 0, .108), (.032 * s, .001, .0055 * s), 0, 1, (0, -e * 5, 0)), toc, lop + 9, yp) for e in (-1, 1)]
        anh_in(H_, Luoi().cap_(f(0, 0, .082), f(0, 0, .056), .0070 * s, .0115 * s, m=10), tuple(q * 1.05 for q in da), lop + 8, yp); anh_in(H_, Luoi().ell(f(0, 0, .030), (.046 * s, .01 * s, .0105 * s), u=12, v=6), (.40, .20, .13), lop + 9, yp); anh_in(H_, Luoi().box(f(0, 0, .0312), (.040 * s, .001, .0022 * s), 0), (.16, .07, .05), lop + 10, yp)
        for K in (T, H_): K.v = [Vector((max(-X + .0004, min(X - .0004, v.x)), v.y, max(Z0 + .0004, min(Z1 - .0004, v.z)))) for v in K.v]
        A = D.thay(ngoac(D, 'bong_nguoi', i), T, anh, goc=180); vai_anh(A, T, D, ''); A = D.thay(ngoac(D, 'bong_dau', i), H_, anh, goc=180); vai_anh(A, H_, D, '')
    nguoi(-.052, .172, .235, (.26, .20, .13), (.10, .08, .06), 0, 10, 0); nguoi(.046, .163, .225, (.50, .42, .30), (.17, .13, .09), 1, 24, 1); nguoi(-.002, .104, .195, (.40, .27, .15), (.12, .10, .08), 0, 38, 2); A = D.them('nen_anh', N, anh, goc=180); vai_anh(A, N, D, '')
    D.them('kinh', Luoi().box((0, -.0122, .147), (.322, .0016, .226), .0003, 1), kinh); L = Luoi(); p0 = Vector((.150, -.0133, .245)); P = [p0]; an = 222
    for i in range(7): an += rnd.uniform(-16, 16); P.append(P[-1] + Vector((math.cos(R(an)), 0, math.sin(R(an)))) * .017)
    L.tube(P, .00028, 4); [L.tube([P[k], P[k] + Vector((math.cos(R(q)), 0, math.sin(R(q)))) * l], .00022, 4) for k, q, l in ((2, 270, .030), (4, 170, .024), (5, 255, .018))]; D.them('vet_nut', L, nut)
    return dict(goc=(-24, 12), can=((0, -.01, .150), .26, -8, 6), note='Ảnh ba người vẽ bằng khối chiếu phẳng, không dùng ảnh hay mặt người thật; V1 để bóng trơn')
