"""Khung chung cho bối cảnh: chia lưới mới về đúng object V1, địa hình, hàng rào lưới, vết sàn, chân trời thành phố, sương vòng, ánh sáng theo mùa, container mở được cửa."""
import bpy, math, random
from mathutils import noise as _N, kdtree
from bo_canh import *
import pho
from pho import Nha, thap, chu_nhat, vl_nha
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
T = lambda p: Matrix.Translation(Vector(p)); RZ = lambda a: Matrix.Rotation(R(a), 4, 'Z')

def manh_roi(L):
    """Tách lưới thành các mảnh rời (danh sách chỉ số mặt)."""
    p = list(range(len(L.v)))
    def tim(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for f in L.f:
        a = tim(f[0])
        for q in f[1:]: p[tim(q)] = a
    G = {}; [G.setdefault(tim(f[0]), []).append(i) for i, f in enumerate(L.f)]; return list(G.values())
def rut(L, F):
    """Lưới con gồm các mặt F."""
    q = Luoi(); mp = {}
    for i in F:
        for v in L.f[i]:
            if v not in mp: mp[v] = len(q.v); q.v.append(L.v[v])
        q.f.append(tuple(mp[v] for v in L.f[i])); q.k.append(L.k[i])
    return q
def phan(D, goc, L, *mats, goc_=32):
    """Chia lưới mới L cho cả nhóm object V1 cùng tên gốc: mảnh nào gần tâm object nào thì về object đó."""
    O = [o for o in (D.nhom(goc) if isinstance(goc, str) else goc) if not o.hide_render]; tam = [D.bb(o)[0] for o in O]; kd = kdtree.KDTree(len(O)); [kd.insert(c, i) for i, c in enumerate(tam)]; kd.balance(); M = manh_roi(L); C = [sum((L.v[v] for i in F for v in L.f[i]), Vector()) / sum(len(L.f[i]) for i in F) for F in M]; ve = [[] for _ in O]
    for m, c in enumerate(C): ve[kd.find(c)[1]].append(m)
    for i in range(len(O)):   # object chưa có mảnh nào thì nhận mảnh gần nhất của object dư
        if ve[i]: continue
        du = [m for j in range(len(O)) if len(ve[j]) > 1 for m in ve[j]]
        if not du: break
        m = min(du, key=lambda m: (C[m] - tam[i]).length); [v.remove(m) for v in ve if m in v]; ve[i].append(m)
    for o, v in zip(O, ve): D.thay(o.name, rut(L, [f for m in v for f in M[m]]), *mats, goc=goc_) if v else an_(D, [o])
def an_(D, O):
    """Object V1 đã có lưới gộp thay thế: giữ tên và vị trí trong file, không render."""
    for o in (D.nhom(O) if isinstance(O, str) else O): o.hide_render = True; o.display_type = 'BOUNDS'; D.done.add(o.name)
def cong(L, q, M=None):
    b = len(L.v); L.v += [(M @ v) if M else v for v in q.v]; L.f += [tuple(b + i for i in f) for f in q.f]; L.k += q.k; return L
# ---- mặt đất
def dia_hinh(D, ten, fn, kich, n, mats, tam=(0, 0), mu=2.2, chon=None, thay=None, tron=True):
    """Mặt đất lưới dày ở giữa, thưa dần ra xa. fn(x, y) là cao độ; chon(x, y, z) chọn vật liệu."""
    r = lambda t: math.copysign(abs(t) ** mu, t); kx, ky = kich if isinstance(kich, (tuple, list)) else (kich, kich); nx, ny = n if isinstance(n, (tuple, list)) else (n, n); V = [Vector((tam[0] + r(-1 + 2 * i / nx) * kx, tam[1] + r(-1 + 2 * j / ny) * ky, 0)) for j in range(ny + 1) for i in range(nx + 1)]
    for v in V: v.z = fn(v.x, v.y)
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; L = Luoi(); L.v = V; L.f = F; L.k = [0] * len(F) if not chon else [chon(*(sum((V[q] for q in f), Vector()) / 4)) for f in F]; return D.thay(thay, L, *mats, goc=180 if tron else 32) if thay else D.them(ten, L, *mats, goc=180 if tron else 32)
fbm = lambda x, y, s=1., n=5, seed=0.: _N.fractal(Vector((x * s + seed, y * s - seed * .7, seed * .31)), 1.0, 2.0, n)
def hon_da(L, c, d, seed, k=0, nu=18, nv=11, goc=.55, xoay=None):
    """Tảng đá: cầu bóp theo nhiễu bậc, có mặt vỡ phẳng."""
    o = Vector((seed * 3.7 % 71, seed * 1.9 % 53, seed * 5.3 % 47)); c, d = Vector(c), Vector(d); M = Matrix.Rotation(xoay if xoay is not None else seed * 1.3, 3, 'Z'); r = random.Random(seed); P = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .8))).normalized(), r.uniform(.62, .92)) for _ in range(9)]
    def f(u, v):
        a, b = math.tau * u, math.pi * max(.0005, min(.9995, v)); n = Vector((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b))); q = 1 + goc * .5 * _N.noise(n * 1.4 + o) + goc * .22 * _N.noise(n * 3.7 + o)
        for m, h in P: t = n.dot(m); q = min(q, h / t) if t > .3 else q
        q += goc * .05 * _N.noise(n * 9 + o); return c + M @ Vector((n.x * q * d.x, n.y * q * d.y, n.z * q * d.z))
    L.grid(nu, nv, f, k, closeu=True); return L
def vet_san(D, ten, cho, kieu='nuoc', z=.006):
    """Vũng nước, loang dầu, đống cát hoặc tuyết mỏng trên mặt sàn: đĩa có độ mờ viền theo nhiễu. cho = [(x, y, bán kính x, bán kính y, góc[, z])]."""
    V, F, A = [], [], []; n = 28
    for q in cho:
        x, y, a, b, g = q[:5]; z_ = q[5] if len(q) > 5 else z; c, s = math.cos(R(g)), math.sin(R(g)); i0 = len(V); V.append((x, y, z_)); A.append(0.)
        for j in range(1, 5): V += [(x + (a * j / 4 * math.cos(t) * c - b * j / 4 * math.sin(t) * s), y + (a * j / 4 * math.cos(t) * s + b * j / 4 * math.sin(t) * c), z_) for t in [math.tau * i / n for i in range(n)]]; A += [j / 4] * n
        F += [(i0, i0 + 1 + i, i0 + 1 + (i + 1) % n) for i in range(n)] + [(i0 + 1 + j * n + i, i0 + 1 + (j + 1) * n + i, i0 + 1 + (j + 1) * n + (i + 1) % n, i0 + 1 + j * n + (i + 1) % n) for j in range(3) for i in range(n)]
    me = bpy.data.meshes.new(ten); me.from_pydata(V, [], F); at = me.attributes.new('mep', 'FLOAT', 'POINT'); at.data.foreach_set('value', A); m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'mep'; g = N.new('ShaderNodeNewGeometry'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 6; K.new(g.outputs['Position'], nz.inputs['Vector']); col, ro, tl, day = dict(nuoc=((.050, .051, .052), .04, .9, .80), dau=((.012, .010, .009), .22, 1.6, .85), cat=((.46, .30, .17), .95, 2.4, 1.), tuyet=((.80, .84, .88), .7, 2.0, 1.), gi=((.16, .065, .025), .9, 2.2, .7), bui=((.24, .215, .18), .95, 1.8, .75))[kieu]
    nz.inputs['Scale'].default_value = tl; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; K.new(nz.outputs['Fac'], q.inputs[0]); q.inputs[1].default_value = -1.7; q.inputs[2].default_value = 1.62; t = N.new('ShaderNodeMath'); t.operation = 'SUBTRACT'; K.new(q.outputs[0], t.inputs[0]); K.new(at.outputs['Fac'], t.inputs[1]); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = 0; r.inputs['From Max'].default_value = .07 if kieu in ('nuoc', 'dau') else .4; r.inputs['To Max'].default_value = day; K.new(t.outputs[0], r.inputs['Value']); K.new(r.outputs[0], p.inputs['Alpha']); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = ro; p.inputs['Specular IOR Level'].default_value = .5 if kieu in ('nuoc', 'dau') else .15; me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(f'{D.ma}_{ten}', me); D.col.objects.link(o); D.new.append(o); o.visible_shadow = False; return o
def vet_banh(D, ten, duong, rong=.26, cach=1.7, z=.008, mau=(.018, .017, .016), day=.55):
    """Vệt bánh xe theo đường gấp khúc: hai dải gai lốp mờ dần."""
    V, F, A = [], [], []
    for P in duong:
        Q = smooth([Vector(p if len(p) == 3 else (*p, 0)) for p in P], 6); l = 0
        for e in (-1, 1):
            i0 = len(V); l = 0
            for i, p in enumerate(Q): d = (Q[min(len(Q) - 1, i + 1)] - Q[max(0, i - 1)]).normalized(); n = Vector((-d.y, d.x, 0)); l += (p - Q[i - 1]).length if i else 0; V += [tuple(p + n * (e * cach / 2 + s * rong / 2) + Z * z) for s in (-1, 1)]; A += [(0., l, 0.), (1., l, 0.)]
            F += [(i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 3, i0 + 2 * i + 2) for i in range(len(Q) - 1)]
    me = bpy.data.meshes.new(ten); me.from_pydata(V, [], F); at = me.attributes.new('ray', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [q for a in A for q in a]); m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'ray'; w = N.new('ShaderNodeTexWave'); w.bands_direction = 'Y'; w.inputs['Scale'].default_value = 5.; w.inputs['Distortion'].default_value = 1.2; K.new(at.outputs['Vector'], w.inputs['Vector']); g = N.new('ShaderNodeNewGeometry'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .8; nz.inputs['Detail'].default_value = 6; K.new(g.outputs['Position'], nz.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .42; r.inputs['From Max'].default_value = .68; r.inputs['To Max'].default_value = day; K.new(nz.outputs['Fac'], r.inputs['Value']); u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; K.new(r.outputs[0], u.inputs[0]); q = N.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = .45; K.new(w.outputs['Fac'], q.inputs['Value']); K.new(q.outputs[0], u.inputs[1]); K.new(u.outputs[0], p.inputs['Alpha']); p.inputs['Base Color'].default_value = (*mau, 1); p.inputs['Roughness'].default_value = .9; me.materials.append(m); o = bpy.data.objects.new(f'{D.ma}_{ten}', me); D.col.objects.link(o); D.new.append(o); o.visible_shadow = False; return o
def vl_luoi(D, ten='luoi_mat_cao', o=.085, soi=.075, col=(.30, .31, .31)):
    """Lưới mắt cáo: sợi chéo hai chiều, chỗ hở trong suốt; đọc toạ độ thế giới nên các tấm khớp nhau."""
    m = bpy.data.materials.new(f'{D.ma}_{ten}'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; p = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], s.inputs[0])
    def mt(op, a, c=0., d=0.):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, x in enumerate((a, c, d)): (K.new(x, q.inputs[i]) if not isinstance(x, (int, float)) else setattr(q.inputs[i], 'default_value', x))
        return q.outputs[0]
    u = mt('ADD', s.outputs[0], s.outputs[1]); a = mt('LESS_THAN', mt('PINGPONG', mt('ADD', u, s.outputs[2]), o / 2), o * soi / 2); b = mt('LESS_THAN', mt('PINGPONG', mt('SUBTRACT', u, s.outputs[2]), o / 2), o * soi / 2); K.new(mt('MAXIMUM', a, b), p.inputs['Alpha']); p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Metallic'].default_value = .8; p.inputs['Roughness'].default_value = .5; return m
# ---- chân trời và không khí
MAU = dict(  # chân trời, đỉnh trời, mặt trời ba mức; sương ba mức
    pho=(((.66, .72, .78), (.95, .50, .26), (.060, .055, .080)), ((.28, .42, .60), (.16, .17, .30), (.006, .010, .026)), ((1, .93, .82), (1, .46, .20), (.50, .66, 1)), ((.62, .68, .74), (.72, .36, .24), (.050, .070, .125)), (4.2, 2.8, .10), (1.15, .55, 1.0)),
    bang=(((.74, .82, .90), (.82, .56, .46), (.050, .080, .130)), ((.34, .50, .70), (.20, .26, .42), (.008, .016, .040)), ((1, .95, .88), (1, .60, .36), (.55, .72, 1)), ((.72, .80, .88), (.62, .46, .46), (.070, .105, .170)), (3.4, 2.4, .22), (1.0, .55, 1.0)),
    cat=(((.86, .70, .52), (.95, .44, .18), (.075, .050, .055)), ((.42, .44, .48), (.27, .22, .29), (.012, .010, .024)), ((1, .90, .74), (1, .55, .29), (.60, .62, .95)), ((.80, .60, .42), (.78, .34, .16), (.075, .055, .070)), (5.0, 3.2, .12), (1.0, .6, 1.0)),
    doc=(((.62, .65, .44), (.82, .50, .20), (.050, .070, .052)), ((.30, .39, .35), (.17, .19, .21), (.006, .014, .019)), ((1, .95, .80), (1, .52, .24), (.55, .85, .95)), ((.56, .60, .40), (.62, .39, .17), (.046, .074, .062)), (3.2, 2.7, .16), (1.0, .6, 1.0)),
    bac=(((.63, .67, .71), (.80, .58, .42), (.055, .064, .084)), ((.20, .25, .32), (.10, .12, .19), (.0030, .0055, .0130)), ((1, .96, .90), (1, .55, .29), (.68, .82, 1)), ((.58, .62, .66), (.60, .44, .36), (.050, .062, .084)), (3.2, 2.7, .30), (.95, .55, 1.0)),
    bien=(((.60, .68, .70), (.92, .52, .30), (.045, .060, .078)), ((.26, .38, .46), (.18, .22, .30), (.006, .013, .022)), ((1, .94, .84), (1, .50, .24), (.52, .72, .95)), ((.56, .64, .66), (.66, .40, .30), (.045, .070, .088)), (3.8, 2.8, .14), (1.05, .6, 1.0)))
def khi(D, mua='pho', nang=((-.34, .62, -.80), (-.86, .34, -.30), (.5, .3, -.8)), manh=(1, 1, 1), troi=(1, 1, 1), sao=0, goc=1.2):
    """Trời, mặt trời, mặt trăng theo bảng màu mùa cho ba mức sáng. nang = hướng tia ngày, chiều, đêm."""
    C, H, S, _, E, B = MAU[mua]
    for i, t in enumerate(('nang_ngay', 'nang_chieu', 'trang')): D.den(t, 'SUN', (0, 0, 60), tuple(E[i] * manh[i] if j == i else 0 for j in range(3)), S[i], (goc, goc * 1.4, 2)[i], Vector(nang[i]) + Vector((0, 0, 60)))
    D.troi(C, H, tuple(b * t for b, t in zip(B, troi)), sao)
def suong_vong(D, mua, vong, tam=(0, 0, 0), day=(1, 1, 1)):
    """Các vòng sương đồng tâm quanh cảnh: nhìn hướng nào cũng có lớp gần, giữa, xa. vong = [(bán kính, cao, đậm)]."""
    c0 = MAU[mua][3]; h0 = MAU[mua][0]
    for i, (r, h, k) in enumerate(vong): t = (i + 1) / len(vong) * .55; mau = tuple(tuple(a * (1 - t) + b * t for a, b in zip(p, q)) for p, q in zip(c0, h0)); D.man_suong(f'suong_vong_{i + 1}', tam, r, h, mau, tuple(k * d for d in day), luoi=Luoi().grid(48, 1, lambda u, v, r=r, h=h: Vector((tam[0] + r * math.cos(math.tau * u), tam[1] + r * math.sin(math.tau * u), tam[2] + h * v)), closeu=True))
def vl_pho(D, sang=(.0, .75, 1.3), ti=(.2, .30, .38), kinh=1.0):
    """Bộ vật liệu nhà nhìn xa cho Nha/thap."""
    return (vl_nha(D, sang, ti, kinh=kinh), D.vl('028', .7, .4, .4, 4.0, 9), D.paint((.10, .11, .12), ban=.6, xuoc=.3, gi=.5, ten='thep_mai'), D.sang('den_bao', (1, .10, .02), (.8, 2.2, 4)), D.sang('den_hieu', (.12, .62, 1), (.4, 1.6, 2.6)))
def chan_troi(D, MM, r0, r1, n, cao, goc=(0, 360), seed=1, ten='chan_troi', rong=(14, 34), tam=(0, 0), z=0.0, chua=None):
    """Cụm nhà cao tầng trên một cung quanh cảnh; chua(x, y) = True thì bỏ chỗ đó."""
    r_ = random.Random(seed); G = [Nha() for _ in range(4)]
    for i in range(n):
        a = R(r_.uniform(*goc)); d = math.sqrt(r_.uniform(r0 * r0, r1 * r1)); x, y = tam[0] + d * math.cos(a), tam[1] + d * math.sin(a)
        if chua and chua(x, y): continue
        q = (1 if x > tam[0] else 0) + (2 if y > tam[1] else 0); thap(G[q], x, y, r_.uniform(*rong), r_.uniform(*rong), r_.uniform(*cao) * (1.6 if r_.random() < .10 else 1), r_, q, r_.uniform(-.25, .25), z0=z)
    return [g.dat(D, f'{ten}_{q + 1}', MM) for q, g in enumerate(G) if g.v]
# ---- container mở được cửa
def khoi_cont(LN=6.06, mo=(0, 0), seed=1, mop=1.0, trong=True):
    """Container dựng theo từng phần, gốc giữa đáy, cửa về -Y. k: 0 sơn thân, 1 khung, 2 sàn gỗ, 3 gioăng, 4 gang."""
    r = random.Random(seed); h = LN / 2; X0 = 1.21; MP = [(Vector((s * X0, r.uniform(-h * .8, h * .8), r.uniform(.5, 2.1))), r.uniform(.3, .75), r.uniform(.05, .13) * mop, Vector((-s, 0, 0))) for s in (-1, 1, 1, -1)] + [(Vector((r.uniform(-.5, .5), r.uniform(-h * .6, h * .6), 2.56)), .8, .08 * mop, Vector((0, 0, -1)))]; P = {k: Luoi() for k in ('than', 'goc', 'song_hong', 'song_noc', 'cua', 'tay_khoa', 'neo_khoa', 'cua_khe')}
    def mm(p):
        p = Vector(p)
        for a, r_, d, q in MP: p = p + q * d * math.exp(-((p - a).length / r_) ** 2)
        return p
    n = round(LN / .379)
    for s in (-1, 1):   # sóng hông, mỗi sóng một mảnh
        b = (LN - .30) / n
        for i in range(n): y0 = -h + .15 + b * i; q = [(y0, .036), (y0 + b * .14, 0), (y0 + b * .5, 0), (y0 + b * .64, .036), (y0 + b, .036)]; P['song_hong'].raw([mm((s * (X0 - .008 - d), y, .165 + 2.29 * j / 5)) for j in range(6) for y, d in q], [(5 * j + e, 5 * j + e + 1, 5 * j + 6 + e, 5 * j + 5 + e) for j in range(5) for e in range(4)], 0)
    n = round(LN / .40)
    for i in range(n): b = (LN - .20) / n; y0 = -h + .10 + b * i; q = [(y0, 0), (y0 + b * .22, .02), (y0 + b * .5, .02), (y0 + b * .72, 0), (y0 + b, 0)]; P['song_noc'].raw([mm((-1.15 + 2.3 * e / 4, y, 2.548 + d + .012 * (1 - (e / 2 - 1) ** 2))) for y, d in q for e in range(5)], [(5 * j + e, 5 * j + e + 1, 5 * j + 6 + e, 5 * j + 5 + e) for j in range(4) for e in range(4)], 0)
    L = P['than']; [L.box((s * 1.175, 0, z), (.07, LN - .30, hh), .006, 1, None, 1) for s in (-1, 1) for z, hh in ((.105, .15), (2.505, .11))]; [L.box((0, e * (h - .05), z), (2.3, .09, hh), .006, 1, None, 1) for e in (-1, 1) for z, hh in ((.085, .15), (2.52, .11))]; L.box((0, 0, .15), (2.32, LN - .16, .028), 0, 1, None, 2); [L.box((0, -h + .4 + i * .6, .06), (2.3, .045, .11), 0, 1, None, 1) for i in range(int((LN - .5) / .6))]; q = [(-1.10 + .11 * i, (0, 0, .034, .034)[i % 4]) for i in range(21)]; L.raw([(x, h - .03 - d, z) for z in (.16, 2.47) for x, d in q], [(i, i + 1, 22 + i, 21 + i) for i in range(20)], 0)
    for s in (-1, 1):
        for e in (-1, 1): P['goc'].box((s * 1.16, e * (h - .08), 1.295), (.118, .15, 2.36), .01, 1, None, 1); [P['goc'].box((s * 1.13, e * (h - .089), z), (.178, .178, .118), .012, 1, None, 4) for z in (.059, 2.532)]
    for i, s in enumerate((-1, 1)):   # hai cánh cửa quay quanh bản lề ngoài
        M = T((s * 1.13, -h - .01, 0)) @ RZ(-s * mo[i]) @ T((-s * 1.13, 0, 0)); d = Luoi(); x0, x1 = .012, 1.10; d.box((s * (x0 + x1) / 2, .0, 1.32), (x1 - x0, .035, 2.24), .006, 1, None, 0); [d.box((s * .556, -.022, .30 + j * .51), (.96, .022, .26), .010, 1, None, 0) for j in range(5)]; [d.box((s * x, -.014, 1.32), (.05, .045, 2.22), .006, 1, None, 0) for x in (.05, 1.06)]; [d.box((s * 1.12, -.01, z), (.05, .05, .16), .008, 1, None, 4) for z in (.42, .95, 1.62, 2.22)]; [d.box((s * x, .006, 1.32), (.02, .05, 2.26), 0, 1, None, 3) for x in (.012, 1.098)]; cong(P['cua'], d, M)
        for x in (.30, .82): k = Luoi().tube([(s * x, -.075, .185), (s * x, -.075, 2.46)], .0165, 8, 4); cong(P['tay_khoa'], k, M); k = Luoi(); [k.box((s * x, -.05, z), (.07, .06, .05), .006, 1, None, 4) for z in (.62, 1.2, 1.55, 2.12)]; k.box((s * (x + .15), -.092, 1.02 + .04 * (x > .5)), (.32, .012, .03), .004, 1, None, 4); cong(P['neo_khoa'], k, M)
    P['cua_khe'].box((0, -h - .004, 1.32), (.03, .02, 2.23), 0, 1, None, 3) if not any(mo) else P['cua_khe'].box((0, -h - .02, .175), (2.2, .05, .02), 0, 1, None, 4); return P
def chu_hong(L, t, k, M, s, y=0, z=1.55, X0=1.21):
    """Chữ phun trên hông container (s = ±1)."""
    q = Luoi().text(t, k, (0, 0, 0), (0, 0, 0), 0, .0001, min_=1); L.raw([M @ Vector((s * (X0 + .003), y + (v.x if s > 0 else -v.x), z + v.y)) for v in q.v], q.f, 0); return L
def den_cao(L, B, p, cao=5.9, huong=(0, 1), k=0, kb=0, day=.09):
    """Cột đèn pha: L nhận thân, B nhận mặt đèn."""
    x, y = p[0], p[1]; h = Vector((huong[0], huong[1], 0)).normalized(); n = Vector((-h.y, h.x, 0)); L.box((x, y, .12), (.5, .5, .24), .02, 1, None, k); L.cyl((x, y, cao / 2), day, cao, 'Z', 12, .004, k, r2=day * .7); L.tube([Vector((x, y, cao)) - n * .55, Vector((x, y, cao)) + n * .55], .035, 8, k)
    for e in (-1, 1): c = Vector((x, y, cao + .02)) + n * .38 * e; d = (h * .75 - Z * .66).normalized(); M3 = d.to_track_quat('Z', 'Y').to_matrix(); L.box(c, (.42, .34, .20), .03, 1, M3, k); B.box(c + d * .104, (.36, .28, .008), 0, 1, M3, kb)
    [L.tube([(x + .16 * math.cos(a), y + .16 * math.sin(a), .25), (x, y, .9)], .018, 6, k) for a in (0, 2.1, 4.2)]; return Vector((x, y, cao)) + h * .1
class Nut:
    """Viết nhanh nút toán cho vật liệu riêng."""
    def __init__(s, D, ten): s.m = bpy.data.materials.new(f'{D.ma}_{ten}'); s.m.use_nodes = True; s.N, s.K = s.m.node_tree.nodes, s.m.node_tree.links; s.p = s.N['Principled BSDF']; g = s.N.new('ShaderNodeNewGeometry'); s.pos = g.outputs['Position']; q = s.N.new('ShaderNodeSeparateXYZ'); s.K.new(s.pos, q.inputs[0]); s.x, s.y, s.z = q.outputs; s.nut = {}
    def _v(s, n, i, x): (s.K.new(x, n.inputs[i]) if not isinstance(x, (int, float, tuple)) else setattr(n.inputs[i], 'default_value', x))
    def m_(s, op, a, b=None, c=None, kep=False):
        q = s.N.new('ShaderNodeMath'); q.operation = op; q.use_clamp = kep
        for i, x in enumerate((a, b, c)):
            if x is not None: s._v(q, i, x)
        return q.outputs[0]
    add = lambda s, a, b: s.m_('ADD', a, b); sub = lambda s, a, b: s.m_('SUBTRACT', a, b); mul = lambda s, a, b: s.m_('MULTIPLY', a, b); lt = lambda s, a, b: s.m_('LESS_THAN', a, b); gt = lambda s, a, b: s.m_('GREATER_THAN', a, b); fl = lambda s, a: s.m_('FLOOR', a); fr = lambda s, a: s.m_('FRACT', a); mx = lambda s, a, b: s.m_('MAXIMUM', a, b); mn = lambda s, a, b: s.m_('MINIMUM', a, b); ab = lambda s, a: s.m_('ABSOLUTE', a)
    def ghep(s, a, b, c=0.): q = s.N.new('ShaderNodeCombineXYZ'); [s._v(q, i, x) for i, x in enumerate((a, b, c))]; return q.outputs[0]
    def ran(s, a, b=0., c=0.): q = s.N.new('ShaderNodeTexWhiteNoise'); s.K.new(s.ghep(a, b, c), q.inputs[0]); return q.outputs['Value']
    def nhieu(s, v=None, sc=1., det=4, ro=.55): q = s.N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det; q.inputs['Roughness'].default_value = ro; s.K.new(v or s.pos, q.inputs['Vector']); return q.outputs['Fac']
    def buoc(s, x, a, b, c=0., d=1.): q = s.N.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; s.K.new(x, q.inputs['Value']); [setattr(q.inputs[n], 'default_value', v) for n, v in (('From Min', a), ('From Max', b), ('To Min', c), ('To Max', d))]; return q.outputs[0]
    def tron(s, f, a, b):
        q = s.N.new('ShaderNodeMix'); q.data_type = 'RGBA'; s._v(q, 0, f)
        for i, x in ((6, a), (7, b)): (setattr(q.inputs[i], 'default_value', (*x, 1)) if isinstance(x, tuple) else s.K.new(x, q.inputs[i]))
        return q.outputs[2]
    def dai(s, x, moc): q = s.N.new('ShaderNodeValToRGB'); e = q.color_ramp.elements; e[0].position, e[0].color = moc[0][0], (*moc[0][1], 1); e[1].position, e[1].color = moc[-1][0], (*moc[-1][1], 1); [setattr(e.new(p), 'color', (*c, 1)) for p, c in moc[1:-1]]; s.K.new(x, q.inputs[0]); return q.outputs[0]
    def xong(s, D=None, mau=None, nham=None, sang=None, mau_sang=None, gia=None, noi=None, cao=.05, trong=None, kim=0.):
        if mau is not None: (s.K.new(mau, s.p.inputs['Base Color']) if not isinstance(mau, tuple) else setattr(s.p.inputs['Base Color'], 'default_value', (*mau, 1)))
        if nham is not None: s._v(s.p, s.p.inputs.find('Roughness'), nham)
        if mau_sang is not None: (s.K.new(mau_sang, s.p.inputs['Emission Color']) if not isinstance(mau_sang, tuple) else setattr(s.p.inputs['Emission Color'], 'default_value', (*mau_sang, 1)))
        if gia is not None: k = s.N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.name = 'manh'; k.inputs[0].default_value = 1.; (s.K.new(sang, k.inputs[0]) if sang is not None else None); k.inputs[1].default_value = gia[0]; D.muc(s.m.node_tree, 'nodes["manh"].inputs[1].default_value', gia); s.K.new(k.outputs[0], s.p.inputs['Emission Strength'])
        if noi is not None: b = s.N.new('ShaderNodeBump'); b.inputs['Distance'].default_value = cao; s.K.new(noi, b.inputs['Height']); s.K.new(b.outputs[0], s.p.inputs['Normal'])
        if trong is not None: s.K.new(trong, s.p.inputs['Alpha'])
        s.p.inputs['Metallic'].default_value = kim; return s.m
def vl_ban_do(D, ten, gia, truc='X', nhieu_=.0, seed=0., o=1.0):
    """Màn hình giao thông: lưới đường xanh, dòng xe đỏ cam mất kiểm soát, vệt nhiễu trắng quét ngang."""
    n = Nut(D, ten); u = {'X': n.x, 'Y': n.y}[truc]; u, v = n.m_('MULTIPLY', u, 1 / o), n.m_('MULTIPLY', n.z, 1 / o); b = n.fl(n.mul(v, 26)); g = n.gt(n.ran(b, seed, 2.), 1 - .10 - .7 * nhieu_); u = n.add(u, n.mul(n.mul(n.sub(n.ran(b, seed, 5.), .5), .35), g)); w = n.sub(n.nhieu(n.ghep(u, v, seed), 1.1, 2), .5); uu, vv = n.add(u, n.mul(w, .5)), n.add(v, n.mul(w, .35))
    dg = lambda x, y, p, d: n.lt(n.ab(n.sub(n.fr(n.add(n.m_('MULTIPLY', x, 1 / p), .5)), .5)), d / p); A = n.mx(dg(uu, vv, .31, .004), dg(vv, uu, .235, .004)); B = n.mx(dg(n.add(uu, n.mul(vv, .8)), vv, .93, .009), dg(n.sub(uu, n.mul(vv, .6)), vv, 1.27, .009)); xe = n.gt(n.ran(n.fl(n.mul(uu, 34)), n.fl(n.mul(vv, 34)), seed), .52); nong = n.buoc(n.nhieu(n.ghep(u, v, seed + 7), .75, 2), .44, .58); L_ = n.mx(n.mul(A, .30), n.mul(B, n.add(.35, n.mul(xe, .65)))); mau = n.tron(n.mul(nong, xe), (.10, .55, .85), (1, .16, .03)); nen_ = n.add(.012, n.mul(n.nhieu(n.ghep(u, v, 3), 2.2, 3), .03)); s_ = n.add(L_, nen_)
    ran = n.ran(n.fl(n.mul(u, 70)), n.fl(n.mul(v, 70)), seed + 1); s_ = n.add(n.mul(s_, n.sub(1., n.mul(g, nhieu_))), n.mul(n.mul(ran, g), .15 + 1.1 * nhieu_)); mau = n.tron(n.mul(g, .85), mau, (.80, .90, 1)); return n.xong(D, (.008, .010, .012), .16, s_, mau, gia)
def vl_led(D, ten, gia, truc='Y', seed=0.):
    """Mặt tủ máy: hàng ổ ngang, chấm đèn trạng thái ngẫu nhiên xanh, xanh lá, vài chấm đỏ."""
    n = Nut(D, ten); u = {'X': n.x, 'Y': n.y}[truc]; cu, cv = n.mul(u, 24), n.mul(n.z, 22); iu, iv = n.fl(cu), n.fl(cv); fu, fv = n.sub(n.fr(cu), .5), n.sub(n.fr(cv), .5); r = n.ran(iu, iv, seed); ch = n.lt(n.add(n.mul(fu, fu), n.mul(fv, fv)), .035); bat = n.mul(ch, n.gt(r, .86)); mau = n.dai(n.ran(iu, iv, seed + 3), [(0, (.10, .60, 1)), (.72, (.30, .85, 1)), (.76, (.15, 1, .45)), (.90, (.2, 1, .5)), (.93, (1, .10, .03)), (1, (1, .10, .03))]); khe = n.lt(n.ab(fv), .40); luoi = n.gt(n.fr(n.mul(u, 80)), .35); b = n.mul(khe, n.add(.5, n.mul(luoi, .5))); return n.xong(D, n.tron(b, (.006, .007, .008), (.045, .050, .054)), .38, bat, mau, gia, b, .006)
def ghe_xoay(c, a, r, lun=0.):
    """Ghế văn phòng xoay: đệm, lưng, trụ, đế năm chân. k: 0 vải, 1 nhựa, 2 thép."""
    P = {k: Luoi() for k in ('ghe', 'lung', 'cot', 'de')}; M = T(c) @ RZ(a); d = P['ghe']; d.grid(10, 10, lambda u, v: Vector(((u - .5) * .50, (v - .5) * .48, .475 - lun + .035 * (math.sin(math.pi * u) * math.sin(math.pi * v)) ** .3 - .02 * math.exp(-((u - .5) ** 2 + (v - .5) ** 2) / .05))), 0); d.box((0, 0, .45 - lun), (.49, .47, .05), .02, 2, None, 0); d.box((0, 0, .415 - lun), (.34, .34, .03), .01, 1, None, 1); q = P['lung']; q.grid(8, 10, lambda u, v: Vector(((u - .5) * (.46 - .06 * v), .255 + .05 * v + .03 * math.sin(math.pi * v) - .05 * (2 * u - 1) ** 2, .60 - lun + .56 * v)), 0); q.grid(8, 10, lambda u, v: Vector(((.5 - u) * (.46 - .06 * v), .285 + .05 * v + .03 * math.sin(math.pi * v) - .05 * (2 * u - 1) ** 2, .60 - lun + .56 * v)), 1); q.tube([(0, .12, .43 - lun), (0, .27, .45 - lun), (0, .315, .75 - lun)], .022, 8, 2)
    for s in (-1, 1): d.tube([(s * .24, .06, .44 - lun), (s * .285, .06, .48 - lun), (s * .285, .06, .655 - lun)], .014, 6, 2); d.box((s * .285, .03, .67 - lun), (.055, .26, .028), .01, 1, None, 1)
    P['cot'].cyl((0, 0, .26), .026, .30, 'Z', 12, .003, 2); P['cot'].cyl((0, 0, .16), .038, .14, 'Z', 12, .004, 1)
    for i in range(5): t = math.tau * i / 5 + r.random(); u = Vector((math.cos(t), math.sin(t), 0)); P['de'].tube([Vector((0, 0, .10)), u * .29 + Z * .075], .017, 6, 1); P['de'].cyl(u * .30 + Z * .030, .029, .045, tuple(Vector((-u.y, u.x, 0))), 10, .006, 1)
    return {k: cong(Luoi(), q, M) for k, q in P.items()}
def vl_duong(D, ten='nhua_duong', truc='Y', lan=3.655, lech=0.0, mau=(.050, .052, .055), nut_=.5, va=.5, uot=0.0):
    """Mặt đường nhìn từ gần tới xa: hạt đá mịn, vệt bánh xe theo làn, miếng vá, vết nứt mảnh, dầu nhỏ giữa làn."""
    n = Nut(D, ten); a, b = (n.x, n.y) if truc == 'Y' else (n.y, n.x); f = n.sub(n.fr(n.mul(n.sub(a, lech), 1 / lan)), .5); hat = n.nhieu(None, 55, 2, .7); lon = n.nhieu(None, .16, 5, .6); vua = n.nhieu(None, 1.3, 5, .65); keo = n.nhieu(n.ghep(n.mul(a, 1.3), n.mul(b, .035), 0), 1.0, 5, .62)
    banh = n.buoc(n.ab(n.sub(n.ab(f), .215)), .04, .14, 1, 0); dau = n.mul(n.buoc(n.ab(f), .02, .09, 1, 0), n.buoc(keo, .42, .62)); w = n.mul(n.sub(n.nhieu(None, .35, 5, .6), .5), 5.0); v = n.N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .13; n.K.new(n.ghep(n.add(n.x, w), n.sub(n.y, w), 0), v.inputs['Vector']); ne = n.mul(n.buoc(v.outputs['Distance'], .0012, .0045, 1, 0), n.mul(n.buoc(lon, .42, .56), nut_ * 1.5))
    ia, ib = n.fl(n.mul(n.sub(a, lech), 1 / lan)), n.fl(n.mul(b, .11)); mv = n.mul(n.lt(n.ran(ia, ib, 4.), .05 * va * 2), n.mul(n.lt(n.ab(f), n.add(.22, n.mul(n.ran(ia, ib, 6.), .2))), n.lt(n.ab(n.sub(n.fr(n.mul(b, .11)), .5)), n.add(.15, n.mul(n.ran(ia, ib, 7.), .3)))))
    s_ = n.add(n.add(.62, n.mul(hat, .42)), n.add(n.mul(n.sub(lon, .5), .55), n.mul(n.sub(vua, .5), .30))); s_ = n.mul(s_, n.add(1., n.mul(banh, .22))); s_ = n.mul(s_, n.sub(1., n.mul(dau, .38))); s_ = n.mul(s_, n.sub(1., n.mul(mv, .34))); s_ = n.mul(s_, n.sub(1., n.mul(ne, .75))); q = n.N.new('ShaderNodeVectorMath'); q.operation = 'SCALE'; q.inputs[0].default_value = mau; n.K.new(s_, q.inputs['Scale'])
    rg = n.sub(n.add(.80, n.mul(n.sub(hat, .5), .16)), n.add(n.mul(banh, .10), n.add(n.mul(dau, .22), uot * .45))); return n.xong(D, q.outputs[0], rg, noi=n.sub(n.mul(hat, .30), ne), cao=.010)
def khu_pho(D, MM, ten, x0, x1, y0, y1, buoc_=52., duong_=13., cao=(7, 22), seed=1, chua=None, z=0.0, cao_diem=.12, le=None):
    """Lưới ô phố thấp tầng có vỉa hè; chua(x, y) = True thì bỏ ô. Trả về các lưới nhà."""
    r = random.Random(seed); G = [Nha() for _ in range(4)]; VH = Luoi()
    for i in range(int((x1 - x0) / buoc_)):
        for j in range(int((y1 - y0) / buoc_)):
            x, y = x0 + (i + .5) * buoc_, y0 + (j + .5) * buoc_; w = buoc_ - duong_
            if chua and chua(x, y): continue
            VH.box((x, y, z + .08), (w, w, .16), .0, 1); k = r.choice((1, 2, 2, 2, 3)); c = w / k
            for a in range(k):
                for b in range(k):
                    if r.random() < .10: continue
                    h = r.uniform(*cao) * (2.6 if r.random() < cao_diem else 1); g = r.randrange(4); thap(G[g], x - w / 2 + c * (a + .5), y - w / 2 + c * (b + .5), c - r.uniform(1.6, 3.4), c - r.uniform(1.6, 3.4), h, r, g, 0, z0=z + .16)
    D.them(f'via_he_{ten}', VH, le or D.vl('028', .7, .4, .3, 2.0, 3)); return [g.dat(D, f'{ten}_{q + 1}', MM) for q, g in enumerate(G) if g.v]
def vl_go(D, ten='go_van', truc='Y', mau=((.105, .072, .043), (.30, .225, .145)), bac=.45):
    """Ván gỗ cũ: mỗi tấm một sắc, thớ chạy dọc tấm, loang bạc xám. truc = chiều dài tấm."""
    n = Nut(D, ten); g = n.N.new('ShaderNodeNewGeometry').outputs['Random Per Island']; k = lambda q, a: n.mul(q, a); d = {'X': (.5, 11, 11), 'Y': (11, .5, 11), 'Z': (11, 11, .5)}[truc]; P = n.ghep(n.add(k(n.x, d[0]), k(g, 31.)), n.add(k(n.y, d[1]), k(g, 17.)), k(n.z, d[2])); tho = n.nhieu(P, 1.6, 6, .68); lon = n.nhieu(n.ghep(n.add(n.x, k(g, 9.)), n.y, n.z), 1.1, 5, .6); m = n.tron(n.buoc(tho, .34, .66), mau[0], mau[1]); m = n.tron(n.mul(n.buoc(lon, .45, .70), bac), m, (.27, .255, .235)); m = n.tron(n.mul(g, .45), m, tuple(c * .55 for c in mau[0])); return n.xong(D, m, n.sub(.92, k(tho, .2)), noi=tho, cao=.006)
def khoi_cuon(D, ten, cho, mau, gia, mem=2.6, seed=0.):
    """Cột khói, hơi nước: ống loe phình theo nhiễu, mép tan mềm nhìn từ hướng nào cũng được. cho = [(chân, bán kính đầu, bán kính cuối, cao, (trôi x, trôi y))]; mau, gia theo ba mức sáng."""
    L = Luoi(); A = []; n, m = 14, 16
    for i, (p, r0, r1, h, (dx, dy)) in enumerate(cho):
        p = Vector(p); o = Vector((i * 7.3 + seed, i * 3.1, 0)); V = []
        for j in range(m + 1):
            t = j / m; c = p + Vector((dx * t ** 1.6, dy * t ** 1.6, h * t)) + Vector((_N.noise(o + Vector((t * 3, 0, 0))), _N.noise(o + Vector((0, t * 3, 5))), 0)) * r1 * .8 * t; r = r0 + (r1 - r0) * t ** .8
            for k in range(n): a = math.tau * k / n; V.append(c + Vector((math.cos(a), math.sin(a), 0)) * r * (1 + .55 * _N.noise(o + Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, t * h / max(r1, .1) * .7))))); A.append(min(1, t * 9) * (1 - t) ** 1.15)
        L.raw(V, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(m) for k in range(n)], 0)
    mt = bpy.data.materials.new(f'{D.ma}_{ten}'); mt.use_nodes = True; nt = mt.node_tree; N, K = nt.nodes, nt.links; N.clear(); ra = N.new('ShaderNodeOutputMaterial'); mx = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); e = N.new('ShaderNodeEmission'); e.name = 'mau'; C = mau if isinstance(mau[0], (tuple, list)) else (mau,) * 3; e.inputs[0].default_value = (*C[0], 1); [D.muc(nt, 'nodes["mau"].inputs[0].default_value', [c[i] for c in C], i) for i in range(3)]
    def mt_(op, a, b): q = N.new('ShaderNodeMath'); q.operation = op; [K.new(x, q.inputs[i]) if not isinstance(x, (int, float)) else setattr(q.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return q.outputs[0]
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = mt_('POWER', mt_('SUBTRACT', 1., lw.outputs['Facing']), mem); at = N.new('ShaderNodeAttribute'); at.attribute_name = 'tan'; g = N.new('ShaderNodeNewGeometry'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.1; nz.inputs['Detail'].default_value = 5; K.new(g.outputs['Position'], nz.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .30; r.inputs['From Max'].default_value = .66; r.inputs['To Min'].default_value = .25; K.new(nz.outputs['Fac'], r.inputs['Value']); v = N.new('ShaderNodeMath'); v.operation = 'MULTIPLY'; v.name = 'day'; v.inputs[1].default_value = gia[0]; D.muc(nt, 'nodes["day"].inputs[1].default_value', gia); K.new(mt_('MULTIPLY', mt_('MULTIPLY', f, at.outputs['Fac']), r.outputs[0]), v.inputs[0]); lp = N.new('ShaderNodeLightPath'); al = mt_('MULTIPLY', v.outputs[0], lp.outputs['Is Camera Ray']); K.new(al, mx.inputs[0]); K.new(tr.outputs[0], mx.inputs[1]); K.new(e.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], ra.inputs[0])
    o = D.them(ten, L, mt, goc=180); q = o.data.attributes.new('tan', 'FLOAT', 'POINT'); [setattr(q.data[i], 'value', a) for i, a in enumerate(A)] if len(o.data.vertices) == len(A) else print('KHOI lệch số đỉnh', ten, len(o.data.vertices), len(A)); o.visible_shadow = False; return o
