"""Bộ phận xe tải dùng chung: bánh, cầu, nhíp, khung gầm, cabin, kính, đèn, gương, cản, hình chim én."""
import math, random, bpy, bmesh
from nen import Luoi, R, Vector, Matrix
from lo_001 import arc, smooth
from lo_011 import ngoac
from lo_051 import hop_tron, mop
from lo_041 import kinh_mat
from lo_081 import X90
from lo_101 import nz_, loft, deu
from nen_may import MX

SON = dict(do_cu=((.30, .040, .026), (.42, .13, .085)), xanh_xe_cu=((.045, .15, .135), (.13, .25, .22)), son_trang_cu=((.50, .47, .39), (.60, .57, .49)), vang_cu=((.46, .27, .035), (.55, .38, .12)), cam_xuong=((.46, .125, .022), (.56, .25, .10)), son_xanh=((.035, .085, .20), (.10, .17, .30)), reu=((.10, .16, .05), (.18, .23, .10)))
def bo(D, mau='cam_xuong', ban=.50, xuoc=.50, gi=.26, seed=0.0):
    """Bảng vật liệu chung của một chiếc xe cũ."""
    c0, c1 = SON[mau] if isinstance(mau, str) else mau
    return dict(son=D.paint(c0, c1, ban=ban, xuoc=xuoc, gi=gi, tl=.42, seed=seed, ten='son_vo'), son2=D.paint(tuple(x * .62 for x in c0), c0, ban=ban + .1, xuoc=xuoc, gi=gi + .1, tl=.5, seed=seed + 3, ten='son_dam'), va=D.vl('002', .5, .55, .45, .8, seed + 1), gam=D.paint((.022, .023, .025), (.055, .054, .052), ban=.65, xuoc=.4, gi=.45, rough=.6, tl=.9, seed=seed + 2, ten='gam_xe'), thep=D.vl('001', .5, .55, .30, .8, seed), crom=D.vl('010', .45, .45, .25), cao=D.vl('017', .55, .5, 0, 1, seed), den=D.vl('019', .5, .45, 0), kinh=D.vl('021', .16, .20, 0), trong=kinh_mat(D, .12, 'kinh_den_xe'), am=D.tron('den_am', (1, .60, .24), .4, 0, 14), hp=D.tron('xi_nhan', (.80, .17, .012), .25, 0, .25), do=D.tron('den_hau', (.42, .008, .006), .2, 0, .12), chu=D.paint((.58, .55, .46), ban=.45, xuoc=.65, gi=.1, rough=.7, coat=0, ten='chu_son'), toi=D.tron('khe_toi', (.006, .006, .007), .95), vang=D.vl('005', .5, .5, .1), go=D.vl('034', .6, .5, 0, 1.2, seed), dong=D.vl('009', .45, .45, .2), nhom=D.vl('007', .5, .55, .15), vai=D.vl('049', .55, .4, 0, 1.4, seed))

def bo_goc(P, r, n=4, kin=True):
    """Bo từng góc của đa giác bằng cung mềm bán kính r (số hoặc danh sách)."""
    P = [Vector(p) for p in P]; Q = []; m = len(P)
    for i, p in enumerate(P):
        rr = r[i] if isinstance(r, (list, tuple)) else r
        if (not kin and i in (0, m - 1)) or rr <= 0: Q.append(p); continue
        a, b = P[i - 1] - p, P[(i + 1) % m] - p; da, db = min(rr, a.length * .46), min(rr, b.length * .46); a, b = p + a.normalized() * da, p + b.normalized() * db
        Q += [a * (1 - t) ** 2 + p * 2 * t * (1 - t) + b * t * t for t in [j / n for j in range(n + 1)]]
    return Q
def vo_dun(L, P, hw, r=.06, n=4, cx=0, k=0, f=None, kin=(True, True), cat=None):
    """Vỏ đùn theo x từ biên dạng (y, z), mép bo tròn bán kính r; f(x, y, z) -> hệ số thu bề rộng."""
    P = [Vector((p[0], p[1])) for p in P]; m = len(P); A = sum(P[i].x * P[(i + 1) % m].y - P[(i + 1) % m].x * P[i].y for i in range(m)); sg = 1 if A > 0 else -1; N = []
    for i in range(m): d = (P[(i + 1) % m] - P[i - 1]); d = d.normalized() if d.length > 1e-9 else Vector((1, 0)); N.append(Vector((-d.y, d.x)) * sg)
    H = [(-hw + r * (1 - math.sin(R(90 * j / n))), r * (1 - math.cos(R(90 * j / n)))) for j in range(n, -1, -1)]; H = [(-hw + r * (1 - math.cos(R(90 * j / n))), r * (1 - math.sin(R(90 * j / n)))) for j in range(n + 1)]; H = H + [(-x, d) for x, d in H[::-1]]; V = []
    for x, d in H:
        for p, q in zip(P, N): y, z = p + q * d; V.append(Vector((x, y, z)))
    c = len(H); F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(c - 1) for i in range(m)]; F += ([tuple(range(m))[::-1]] if kin[0] else []) + ([tuple(range((c - 1) * m, c * m))] if kin[1] else [])
    if f:  # chia lưới theo lát cắt trước khi thu bề rộng, tránh mặt n-cạnh bị vênh
        bm = bmesh.new(); vs = [bm.verts.new(v) for v in V]
        for q in F:
            try: bm.faces.new([vs[i] for i in q])
            except ValueError: pass
        y0, y1 = min(v.y for v in V), max(v.y for v in V); z0, z1 = min(v.z for v in V), max(v.z for v in V); zs, ys = cat or ([z0 + (z1 - z0) * i / 12 for i in range(1, 12)], [y0 + .10, y0 + .20, y0 + .30, y0 + .42])
        for t, no in [((0, 0, z), (0, 0, 1)) for z in zs] + [((0, y, 0), (0, 1, 0)) for y in ys]: bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=t, plane_no=no, dist=1e-5)
        for v in bm.verts: v.co.x = cx + v.co.x * f(v.co.x, v.co.y, v.co.z)
        return L.bm(bm, k)
    return L.raw([Vector((v.x + cx, v.y, v.z)) for v in V], F, k)
def tam_cong(L, P, off=0, day=.006, k=0):
    """Tấm phẳng từ danh sách điểm 3D đồng phẳng (n-gon), dày theo pháp tuyến."""
    P = [Vector(p) for p in P]; c = sum(P, Vector()) / len(P); n = Vector()
    for i in range(len(P)): n += (P[i] - c).cross(P[(i + 1) % len(P)] - c)
    n.normalize(); m = len(P); return L.raw([p + n * off for p in P] + [p + n * (off + day) for p in P], [tuple(range(m, 2 * m)), tuple(range(m))[::-1]] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], k)
def vien(L, P, r, k=0, m=6): return L.tube([Vector(p) for p in P], r, m, k, closed=True)

def banh(D, lop_, mam_, loi_, B, n=20, sau=.024, k_mau=None, dep=0.0, seed=0, them=()):
    """Thay lốp, mâm, moay-ơ V1 tại đúng tâm. Trả về dict tâm và danh sách object quay."""
    c, lo, hi = D.bb(lop_); s = 1 if c.x > 0 else -1; Ro = (hi.y - lo.y) / 2; hw = (hi.x - lo.x) / 2; Rb = Ro - sau; ri = Ro * .585; ax = 'X' if s > 0 else '-X'; u = Vector((s, 0, 0)); rnd = random.Random(seed + int(c.y * 10))
    pro = [(ri, -hw * .72), (ri + .012, -hw * .88), (ri + .035, -hw * .93), (ri + (Rb - ri) * .5, -hw), (Rb - .045, -hw * .97), (Rb - .014, -hw * .90), (Rb, -hw * .76), (Rb + .002, 0), (Rb, hw * .76), (Rb - .014, hw * .90), (Rb - .045, hw * .97), (ri + (Rb - ri) * .5, hw), (ri + .035, hw * .93), (ri + .012, hw * .88), (ri, hw * .72)]; L = Luoi().lathe(pro, c, 'X', 44); [L.ring(c + u * hw * .985, ri + q, .0045, 'X', 44, 5) for q in (.055, (Rb - ri) * .66)]
    for i in range(n):
        for y, w, da, sk in ((-.66, .56, 0, 10), (.66, .56, .5, -10), (-.20, .32, .25, -16), (.20, .32, .75, 16)): a = 360 * (i + da) / n; q = Vector((0, math.cos(R(a)), math.sin(R(a)))); L.box(c + Vector((y * hw, 0, 0)) + q * (Rb + sau * .36), (w * hw, math.tau * Ro / n * .60, sau * 1.35), .004, 1, Matrix.Rotation(R(a - 90), 3, 'X') @ Matrix.Rotation(R(sk), 3, 'Z'))
    L.v = [Vector((v.x, v.y, max(.001, v.z + (dep * max(0, 1 - (v.z) / .25) if dep else 0)))) for v in L.v]; D.thay(lop_.name, L, B['cao'], goc=40); son = k_mau or B['va']
    M = Luoi().lathe([(ri * .995, hw * .70), (ri * 1.03, hw * .90), (ri * 1.0, hw * .95), (ri * .95, hw * .92), (ri * .925, hw * .80), (ri * .90, hw * .34), (ri * .82, hw * .12), (ri * .66, hw * .20), (ri * .54, hw * .50), (ri * .33, hw * .56), (0, hw * .56)], c, ax, 40, 0); M.lathe([(0, -hw * .5), (ri * .97, -hw * .5), (ri * .99, hw * .5)], c, ax, 24, 1)
    for i in range(8): a = R(45 * i); q = Vector((0, math.cos(a), math.sin(a))); M.lathe([(ri * .085, 0), (ri * .085, .004), (0, .004)], c + q * ri * .745 + u * hw * .155, ax, 12, 1)
    for i in range(10): a = R(36 * i); q = Vector((0, math.cos(a), math.sin(a))); M.hexb(c + q * ri * .435 + u * hw * .53, .0155 * Ro / .53, .016, ax, 2)
    if mam_: D.thay(mam_.name, M, son, B['toi'], B['thep'], goc=36)
    H = Luoi().lathe([(ri * .30, hw * .54), (ri * .30, hw * .92), (ri * .27, hw * .99), (ri * .18, hw * 1.0), (ri * .165, hw * 1.10), (ri * .13, hw * 1.13), (0, hw * 1.13)], c, ax, 28, 0); [H.hexb(c + Vector((0, math.cos(R(a)), math.sin(R(a)))) * ri * .225 + u * hw * .985, .008, .007, ax, 1) for a in range(0, 360, 60)]
    if loi_: D.thay(loi_.name, H, B['gam'], B['thep'], goc=36)
    else: H = D.them(f'moay_o_{lop_.name[8:].replace(".", "_")}', H, B['gam'], B['thep'], goc=36); them = tuple(them) + (H,)
    return dict(c=c, R=Ro, hw=hw, s=s, ob=[o for o in (lop_, mam_, loi_) if o] + list(them))
def cum_banh(D, B, ten=('lop_banh', 'mam', 'loi_mam'), **kw):
    A = [D.nhom(t) if t else [] for t in ten]; W = [banh(D, o, *(min(L, key=lambda q: (D.bb(q)[0] - D.bb(o)[0]).length) if L else None for L in A[1:]), B, seed=i, **kw) for i, o in enumerate(A[0])]; return W
def khop_banh(D, W, vong=3, lai=22):
    """Mỗi bánh một khớp lăn; cặp trước có thêm khớp lái."""
    y0 = min(w['c'].y for w in W)
    for i, w in enumerate(W):
        cha = D.xoay(f'lai_{"T" if w["s"] < 0 else "P"}', w['c'], 'Z', [], lambda t: lai * math.sin(t * math.tau)) if lai and abs(w['c'].y - y0) < .1 else None; D.xoay(f'banh_{i + 1}', w['c'], 'X', w['ob'], lambda t: 360 * vong * t, cha)

def nhip(L, x, y, z, l, n=5, w=.075, k=0):
    for i in range(n): a = l * (1 - .15 * i) / 2; f = lambda t: z - .013 * i + .20 * (t * l / 2) ** 2 / (l / 2) ** 2 * .55; T = [-a + 2 * a * j / 12 for j in range(13)]; P = [(y + t, f(t / (l / 2)) + .0055) for t in T] + [(y + t, f(t / (l / 2)) - .0055) for t in T[::-1]]; L.prism(P, w, (x, 0, 0), MX, 0, k)
    [L.tube([(x - .050, y + e, z + .05), (x - .050, y + e, z - .10), (x + .050, y + e, z - .10), (x + .050, y + e, z + .05)], .0095, 6, k) for e in (-.06, .06)]; [L.cyl((x, y + e * l / 2, z + .115), .030, w * 1.35, 'X', 14, .003, k) for e in (-1, 1)]; return L
def gam(D, B, W, xd=.78, z=.99, dam='dam_doc', ngang='gia_ngang', truc='truc_banh_tach', binh=True, y_binh=None):
    """Khung dầm chữ U, thanh ngang, cầu, nhíp, trục các đăng, bình dầu, bình hơi, ắc quy, ống xả."""
    A = D.nhom(dam)
    for o in A: c, lo, hi = D.bb(o); w, h = min(.11, hi.x - lo.x), hi.z - lo.z; s = 1 if c.x > 0 else -1; L = Luoi().prism([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + .016), (-w / 2 + .016, -h / 2 + .016), (-w / 2 + .016, h / 2 - .016), (w / 2, h / 2 - .016), (w / 2, h / 2), (-w / 2, h / 2)], hi.y - lo.y, c, Matrix(((-s, 0, 0), (0, 0, 1), (0, 1, 0))), .003, 0, 1); [L.lathe([(0, .007), (.010, .005), (.013, 0)], (c.x + s * w / 2, y, c.z + e), (s, 0, 0), 8, 0) for e in (-h * .3, h * .3) for y in [lo.y + .12 + .22 * i for i in range(int((hi.y - lo.y - .2) / .22))]]; D.thay(o.name, L, B['gam'])
    for o in D.nhom(ngang): c, lo, hi = D.bb(o); D.thay(o.name, Luoi().box(c, (hi.x - lo.x, .085, .12), .012, 2).box(c + Vector((0, 0, .05)), (hi.x - lo.x, .12, .012), .003, 1), B['gam'])
    ys = sorted({round(w['c'].y, 2) for w in W}); T = D.nhom(truc); L2 = Luoi()
    for i, y in enumerate(ys):
        w = next(q for q in W if abs(q['c'].y - y) < .02); zc = w['c'].z; xw = abs(w['c'].x) - w['hw'] * .5; L = Luoi().tube([(-xw, y, zc), (0, y, zc), (xw, y, zc)], .058, 14, 0); [L.lathe([(.12, -.05), (.165, -.04), (.165, .05), (.10, .07)], (e * xw, y, zc), 'X' if e > 0 else '-X', 22, 0) for e in (-1, 1)]
        if i: L.ell((0, y, zc), (.36, .34, .36), None, 0, 20, 14); L.lathe([(.15, -.02), (.17, -.01), (.17, .02), (.14, .05), (.06, .10), (.05, .18), (0, .18)], (0, y - .10, zc), '-Y', 22, 0); [L.hexb((.155 * math.cos(R(a)), y - .115, zc + .155 * math.sin(R(a))), .010, .009, '-Y', 0) for a in range(0, 360, 45)]
        [nhip(L, e * min(xd, xw - .16), y, zc + .085, 1.15) for e in (-1, 1)]; (D.thay(T[i].name, L, B['gam']) if i < len(T) else D.them(f'cau_{i}', L, B['gam']))
    zc = W[0]['c'].z; L2.tube([(0, ys[0] + 1.0, z - .16), (0, (ys[0] + ys[-1]) / 2, zc + .12), (0, ys[1] - .28, zc + .02)], .042, 12, 0); L2.box((0, ys[0] + .55, z - .10), (.42, .85, .36), .05, 2, None, 0); L2.lathe([(0, 0), (.12, 0), (.14, .02), (.14, .72), (.12, .74), (0, .74)], (.42, ys[0] + 1.05, z - .20), (0, 1, 0), 22, 1); L2.tube(smooth([(.42, ys[0] + .4, z - .15), (.42, ys[0] + 1.06, z - .20)], 1), .038, 10, 1); L2.tube(smooth([(.42, ys[0] + 1.78, z - .20), (.42, ys[-1] - .5, z - .10), (.50, ys[-1] + .1, z - .02), (.60, ys[-1] + .8, z - .08)], 3), .036, 10, 1); D.them('truyen_dong', L2, B['gam'], B['va'])
    if binh:
        yb = (ys[0] + ys[1]) / 2 if y_binh is None else y_binh; x = xd + .24; L = Luoi().lathe([(0, -.40), (.20, -.40), (.232, -.385), (.236, -.36), (.236, .36), (.232, .385), (.20, .40), (0, .40)], (-x, yb, z - .16), 'Y', 32, 0); [L.vanh((-x, yb + e, z - .16), lambda a: .236, lambda a: .245, .045, .003, 32, 'Y', 1) for e in (-.24, .24)]; L.lathe([(.045, 0), (.045, .03), (.055, .032), (.055, .055), (0, .06)], (-x - .10, yb - .12, z + .045), (-.35, 0, 1), 18, 1); L.tube([(-x + .05, yb + .30, z + .06), (-xd, yb + .36, z)], .008, 6, 1); D.them('binh_dau', L, B['va'], B['thep']); L = Luoi().nhap(hop_tron(.34, .46, .30, .02, 0, 1, .010, 3, None, 2), 0, None, (x - .02, yb - .22, z - .30)); L.box((x + .155, yb - .22, z - .15), (.012, .30, .16), .004, 1, None, 1); [L.lathe([(0, -.26), (.085, -.26), (.10, -.24), (.10, .24), (.085, .26), (0, .26)], (x + .02, yb + .36, z - .10 - .22 * i), 'Y', 22, 1) for i in (0, 1)]; D.them('ac_quy_binh_hoi', L, B['gam'], B['thep'])

CHIM = [(1.0, .02), (.86, .12), (.70, .14), (.52, .12), (.30, .42), (.02, .72), (-.35, .95), (-.12, .55), (.02, .20), (-.20, .10), (-.62, .16), (-1.05, .34), (-.66, .02), (-1.10, -.16), (-.55, -.08), (-.10, -.10), (.02, -.30), (-.10, -.62), (.18, -.42), (.40, -.16), (.66, -.10), (.84, -.06)]
def chim_en(L, O, ux, uy, k, dx=1, k_=0):
    """Hình chim én sơn tay: O tâm, ux/uy trục phẳng, dx = 1 bay theo +ux."""
    O, ux, uy = Vector(O), Vector(ux), Vector(uy); n = len(CHIM); V = [O + ux * (x * k * dx) + uy * (y * k) for x, y in CHIM]; import mathutils; T = mathutils.geometry.tessellate_polygon([[Vector((x, y, 0)) for x, y in CHIM]]); return L.raw(V, [t if dx > 0 else t[::-1] for t in T], k_)

def cabin(D, o, B, W, kt='kinh_truoc', kb='o_kinh_ben', rake=.14, thu=.06, so='02', trai_chim=True, mai=True, r_goc=.10, chu_truoc=None, belt=None):
    """Cabin đầu bằng: vỏ một khối bo cạnh, hốc bánh, kính có gioăng, cửa, gạt mưa, đèn nóc."""
    c, lo, hi = D.bb(o); KT = D.nhom(kt); KB = D.nhom(kb); zt = hi.z; zb = lo.z; hw = (hi.x - lo.x) / 2; h = zt - zb; b0 = [D.bb(q) for q in KT]; zw0 = min(q[1].z for q in b0) if b0 else zb + h * .52; zw1 = max(q[2].z for q in b0) if b0 else zb + h * .84; yf, yb = lo.y, hi.y; dk = rake * h; w = min(W, key=lambda q: abs(q['c'].y - (yf + yb) / 2)); wy, wz, Ra = w['c'].y, w['c'].z, w['R'] * 1.17
    A = Vector((yf, zw0 - .07)); Bt = Vector((yf + dk, zw1 + .08)); P = [(yf + .05, zb), (yf, zb + .12), tuple(A), tuple(Bt), (yf + dk + .14, zt), (yb - .03, zt), (yb, zt - .10), (yb, zb)]; rr = [.05, .06, .05, .05, r_goc * 1.6, r_goc, r_goc, .03]; Q = bo_goc(P, rr, 4); dy = math.sqrt(max(0, Ra * Ra - (zb - wz) ** 2)); co = Ra > zb - wz and yf + .12 < wy - dy and wy + dy < yb - .04
    if co: a0 = math.atan2(zb - wz, dy); Q += [Vector((wy + Ra * math.cos(a0 + (math.pi - 2 * a0) * i / 16), wz + Ra * math.sin(a0 + (math.pi - 2 * a0) * i / 16))) for i in range(17)]
    fz = lambda z: 1 - thu * max(0, min(1, (z - zw0) / (zt - zw0))); fx = lambda x, y, z: fz(z) * (1 - .05 * max(0, 1 - (y - yf) / .35) ** 2); xw = lambda z, y=None: hw * fz(z) * (1 - .05 * max(0, 1 - ((y if y is not None else 99) - yf) / .35) ** 2); D.thay(o.name, vo_dun(Luoi(), Q, hw, .055, 4, c.x, 0, fx), B['son'], goc=38)
    ud = Vector((0, Bt.x - A.x, Bt.y - A.y)); lg = ud.length; ud.normalize(); nf = Vector((0, -ud.z, ud.y)); O = Vector((c.x, A.x, A.y)); KP = lambda x, t, of=0: O + Vector((x * (1 - thu * t * .8), 0, 0)) + ud * (t * lg) + nf * of; G = Luoi()
    for q in KT:
        _, l_, h_ = D.bb(q); x0, x1 = l_.x - c.x, h_.x - c.x; x0, x1 = max(x0, -hw * .91), min(x1, hw * .91); E = bo_goc([(x0, .10), (x1, .10), (x1, .90), (x0, .90)], .055, 3); E = [(e.x, e.y) for e in bo_goc([(x0, .11 * lg), (x1, .11 * lg), (x1, .91 * lg), (x0, .91 * lg)], .07, 4)]; D.thay(q.name, tam_cong(Luoi(), [KP(x, y / lg) for x, y in E], -.004, .010), B['kinh'], goc=30); vien(G, [KP(x, y / lg, .007) for x, y in E], .017, 0)
    PB = lambda s, y, z, of=0: Vector((c.x + s * (xw(z, y) + of), y, z)); door = {}
    for q in KB:
        cq, l_, h_ = D.bb(q); s = 1 if cq.x > c.x else -1; z0, z1 = max(zw0 - .02, l_.z), min(zw1 + .05, h_.z); y0, y1 = max(l_.y, yf + .16), min(h_.y, yb - .14); ck = dk * .75 * max(0, 1 - (y0 - yf) / .5); E = bo_goc([(y0, z0), (y1, z0), (y1, z1), (y0 + ck, z1)], .06, 4); T_ = [PB(s, e.x, e.y) for e in E]; T_ = T_ if s < 0 else T_[::-1]; D.thay(q.name, tam_cong(Luoi(), T_[::-1] if False else T_, -.004, .010), B['kinh'], goc=30); vien(G, [PB(s, e.x, e.y, .007) for e in E], .016, 0); G.tube([PB(s, y0 + .30 * (y1 - y0) + .02, z, .009) for z in (z0, z1)], .008, 6, 1)
        yy0, yy1 = y0 - .085, y1 + .085; E = bo_goc([(yy0, zb + .10), (yy1, zb + .10), (yy1, z1 + .085), (yy0 + ck, z1 + .085)], .06, 4); E = [Vector((e.x, e.y)) for e in deu([Vector((e.x, e.y, 0)) for e in E + [E[0]]], .05)][:-1]
        if co: E = [Vector((wy, wz)) + (e - Vector((wy, wz))).normalized() * max(Ra + .055, (e - Vector((wy, wz))).length) for e in E]
        vien(G, [PB(s, e.x, e.y, .0005) for e in E], .0065, 2, 5); [G.box(PB(s, yy0 + .02, z, .012), (.024, .05, .10), .005, 1, None, 3) for z in (z0 - .12, max(zb + .26, z0 - .52))]; door[s] = (yy0, yy1, z0, z1)
    D.them('gioang_khe', G, B['cao'], B['thep'], B['toi'], B['son2']); L = Luoi()
    for o2 in D.nhom('tay_nam'): cq, l_, h_ = D.bb(o2); s = 1 if cq.x > c.x else -1; q = PB(s, cq.y, cq.z); D.thay(o2.name, Luoi().box(q + Vector((s * .003, 0, 0)), (.010, .20, .075), .004, 1, None, 1).tube([q + Vector((s * .008, -.075, .008)), q + Vector((s * .036, -.060, .012)), q + Vector((s * .036, .060, .012)), q + Vector((s * .008, .075, .008))], .0095, 8, 0), B['crom'], B['toi'])
    if co:
        for s in (-1, 1): L.tube([PB(s, wy + (Ra + .012) * math.cos(a), max(zb, wz + (Ra + .012) * math.sin(a)), .012) for a in [a0 + (math.pi - 2 * a0) * i / 20 for i in range(21)]], .036, 9, 0)
        L.grid(16, 1, lambda u, v: Vector((c.x + (v * 2 - 1) * hw * .97, wy + (Ra - .004) * math.cos(a0 + (math.pi - 2 * a0) * u), wz + (Ra - .004) * math.sin(a0 + (math.pi - 2 * a0) * u))), 1)
    D.them('hoc_banh', L, B['cao'], B['toi'], goc=50); L = Luoi(); xs = (-.62, .10, .62) if hw > .95 else (-.45, .30)
    for x in xs: p = KP(x, .075, .020); q = KP(x + .20, .62, .024); L.tube([p, p.lerp(q, .55) + nf * .02, q], .0065, 6, 0); L.cyl(p, .017, .03, tuple(nf), 12, .003, 0); d = (KP(x + .27, .80, .016) - KP(x + .12, .30, .016)); L.box((KP(x + .27, .80, .017) + KP(x + .12, .30, .017)) / 2, (.010, .012, d.length), .002, 1, d.to_track_quat('Z', 'Y').to_matrix(), 1)
    D.them('gat_mua', L, B['den'], B['cao']); L = Luoi()
    if mai: M0 = KP(0, 1.02, .0); [L.raw([M0 + Vector((x, 0, .025)) for x in (-hw * .90, hw * .90)] + [M0 + Vector((x, -.24, -.045)) for x in (hw * .84, -hw * .84)] + [M0 + Vector((x, 0, .037)) for x in (-hw * .90, hw * .90)] + [M0 + Vector((x, -.24, -.033)) for x in (hw * .84, -hw * .84)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0)]; [L.tube([M0 + Vector((x, -.01, .02)), M0 + Vector((x, -.20, -.02))], .008, 6, 1) for x in (-hw * .6, 0, hw * .6)]
    for x in (-.80, -.27, .27, .80) if hw > .95 else (-.55, 0, .55): p = Vector((c.x + x * hw * .92, yf + dk + .24, zt - .004)); L.nhap(hop_tron(.10, .055, .022, .02, 0, 1, .004, 3, None, 1), 1, None, p); L.nhap(hop_tron(.082, .040, .036, .016, .02, 1, .012, 3, None, 2), 2, None, p)
    L.nhap(hop_tron(.52, .46, .045, .05, zt - .008, 1, .012, 4, None, 2), 0, None, (c.x - .12, yf + dk + .62, 0)); [L.box((c.x + s * hw * (1 - thu) * .955, (yf + dk + yb) / 2, zt - .02), (.030, (yb - yf - dk) * .82, .022), .008, 2, None, 3) for s in (-1, 1)]; D.them('noc_cabin', L, B['son2'], B['den'], B['hp'], B['son'], goc=40)
    if trai_chim:
        L = Luoi()
        for s, (yy0, yy1, z0, z1) in door.items(): zc_ = (z0 + max(zb + .12, (wz + Ra + .06) if co and yy0 < wy + dy else zb)) / 2 - .01; ym = yy1 - (yy1 - yy0) * .44; tz = (xw(zc_ + .1) - xw(zc_ - .1)) / .2; k = min(.30, (z0 - zb) * .36); chim_en(L, PB(s, ym, zc_, .0015), (0, -1, 0), (s * tz, 0, 1), k, 1); q = Luoi().text(so, k * .62, (0, 0, 0), (0, 0, 0), None, .0001, min_=1); L.raw([PB(s, ym + .36 * k * 1.9 + s * v.x, zc_ - k * .72 + v.y, .0015) for v in q.v], q.f)
        D.them('chim_en_so', L, B['chu'], goc=180)
    return dict(yf=yf, yb=yb, zb=zb, zt=zt, hw=hw, PB=PB, KP=KP, wy=wy, Ra=Ra, zw0=zw0, zw1=zw1, c=c, cua=door)

def den_pha(D, o, B, r=None, sau=.10, sang=True):
    c, lo, hi = D.bb(o); r = r or (hi.x - lo.x) / 2; y = lo.y + .035; p = Vector((c.x, y, c.z)); L = Luoi().lathe([(r * .80, .012), (r * .84, -.004), (r * .93, -.016), (r * 1.06, -.012), (r * 1.10, .010), (r * 1.06, .05), (r * 1.0, sau)], p, 'Y', 34, 0); L.lathe([(0, sau * .8), (r * .30, sau * .76), (r * .60, sau * .55), (r * .82, .010)], p, 'Y', 28, 1); L.ell(p + Vector((0, sau * .42, 0)), (r * .42, r * .5, r * .42), None, 2, 14, 9); D.thay(o.name, L, B['crom'], B['crom'], B['am'], goc=50); G = Luoi().lathe([(0, -.030), (r * .40, -.026), (r * .70, -.014), (r * .84, 0)], p, 'Y', 30, 0); D.them('kinh_' + o.name[8:].replace('.', '_'), G, B['trong'], goc=80); return p
def luoi_tan(D, B, goc_='mat_luoi', nan=('suon_mat_luoi', 'thanh_mat_luoi')):
    for o in D.nhom(goc_): c, lo, hi = D.bb(o); w, h = hi.x - lo.x, hi.z - lo.z; L = Luoi().box((c.x, hi.y - .01, c.z), (w * .96, .02, h * .94), .004, 1, None, 1); vien(L, [Vector((e.x, lo.y + .012, e.y)) for e in bo_goc([(c.x - w / 2, lo.z), (c.x + w / 2, lo.z), (c.x + w / 2, hi.z), (c.x - w / 2, hi.z)], .05, 4)], .024, 0, 8); D.thay(o.name, L, B['crom'], B['toi'])
    for t in nan:
        for o in D.nhom(t): c, lo, hi = D.bb(o); D.thay(o.name, Luoi().prism([(-.022, -.006), (.018, .010), (.022, .016), (-.018, .002)], hi.x - lo.x, c, MX, .0015, 0, 1), B['crom'])
def guong(D, B, C):
    for o in D.nhom('guong'): c, lo, hi = D.bb(o); s = 1 if c.x > C['c'].x else -1; x0, x1 = (lo.x, hi.x) if s < 0 else (hi.x, lo.x); D.thay(o.name, Luoi().tube(smooth([(x1, hi.y, hi.z), (x0, lo.y + .02, hi.z + .06), (x0, lo.y + .02, lo.z - .06), (x1, hi.y, lo.z)], 3), .0125, 8), B['den'])
    for o in D.nhom('guong_ngoai'): c, lo, hi = D.bb(o); q = Luoi().nhap(hop_tron(.185, .335, .060, .030, -.030, 1, .012, 4, None, 2), 0, X90); q.nhap(hop_tron(.155, .300, .004, .022, -.034, 1, .001, 4, None, 1), 1, X90); D.thay(o.name, Luoi().nhap(q, None, Matrix.Rotation(R(8 if c.x < 0 else -8), 3, 'Z'), c), B['den'], B['crom'], goc=40)
def can(D, B, C, ten='can_xe', bien='CHIM ÉN 02', soc=True, dem=1.0):
    for o in D.nhom(ten):
        c, lo, hi = D.bb(o); w, d, h = hi.x - lo.x, hi.y - lo.y, hi.z - lo.z; T = [(-w / 2, d / 2), (-w / 2, -d * .05), (-w / 2 + .16, -d / 2), (w / 2 - .16, -d / 2), (w / 2, -d * .05), (w / 2, d / 2), (w / 2 - .03, d / 2), (w / 2 - .03, 0), (w / 2 - .18, -d / 2 + .03), (-w / 2 + .18, -d / 2 + .03), (-w / 2 + .03, 0), (-w / 2 + .03, d / 2)]; L = Luoi().prism(T, h, c, None, .008, 0, 2); [L.hexb((c.x + x, lo.y, c.z + e * h * .28), .015, .012, '-Y', 1) for x in (-w * .36, -w * .12, w * .12, w * .36) for e in (-1, 1)]
        for s in (-1, 1): L.tube(smooth([(c.x + s * w * .22, lo.y - .005, c.z + .02), (c.x + s * w * .22, lo.y - .085, c.z + .02), (c.x + s * w * .22, lo.y - .095, c.z - .06), (c.x + s * w * .22, lo.y - .04, c.z - .075)], 3), .014, 9, 1); L.cyl((c.x + s * w * .40, lo.y + .055, c.z), .062, .10, 'Y', 24, .010, 2); L.lathe([(0, -.012), (.045, -.006), (.054, .002)], (c.x + s * w * .40, lo.y + .006, c.z), 'Y', 22, 3)
        L.box((c.x, lo.y - .006, c.z), (.52, .008, .125), .003, 1, None, 4); L.text(bien, .068, (c.x, lo.y - .0108, c.z), (90, 0, 0), 5, .0008, min_=1)
        if soc: [L.raw([Vector((c.x + s * (w * .275 + .075 * i + a), lo.y - .0008, c.z + b * h * .42)) for a, b in ((0, -1), (.040, -1), (.075, 1), (.035, 1))], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 6) for s in (-1, 1) for i in range(2)]
        D.thay(o.name, L, B['gam'], B['thep'], B['den'], B['hp'], B['chu'], B['toi'], B['vang'], goc=36)
def bac_chan(D, B):
    for o in D.nhom('bac_len'): c, lo, hi = D.bb(o); s = 1 if c.x > 0 else -1; l = hi.y - lo.y; L = Luoi().box((c.x, c.y, lo.z + .015), (hi.x - lo.x, l * .72, .022), .005, 2); [L.box((c.x + e, c.y + (i - 5) * l * .062, lo.z + .029), (.055, .012, .006), .002, 1, (0, 0, 35 if (i + j) % 2 else -35)) for i in range(11) for j, e in enumerate((-.05, .05))]; [L.box((c.x - s * .04, c.y + e * l * .28, lo.z + .10), (.03, .04, .18), .005, 1, None, 1) for e in (-1, 1)]; D.thay(o.name, L, B['thep'], B['gam'])
    for o in D.nhom('chan_bun'): c, lo, hi = D.bb(o); L = Luoi().grid(5, 8, lambda u, v: Vector((lo.x + (hi.x - lo.x) * u, c.y + .06 * (1 - v) ** 2 + .008 * math.sin(u * 5), lo.z - .16 + (hi.z - lo.z + .16) * v))).grid(5, 8, lambda u, v: Vector((lo.x + (hi.x - lo.x) * u, c.y + .012 + .06 * (1 - v) ** 2 + .008 * math.sin(u * 5), lo.z - .16 + (hi.z - lo.z + .16) * v))); L.box((c.x, c.y + .004, hi.z), (hi.x - lo.x + .02, .03, .04), .004, 1, None, 1); D.thay(o.name, L, B['cao'], B['gam'], goc=60)
def den_hau(D, B, y, x, z):
    """Cụm đèn hậu hai bên và biển số sau."""
    L = Luoi()
    for s in (-1, 1): L.nhap(hop_tron(.30, .13, .045, .02, 0, 1, .008, 3, None, 2), 0, X90, (s * x, y + .045, z)); [L.nhap(hop_tron(.082, .095, .020, .015, 0, 1, .006, 3, None, 2), k, Matrix.Rotation(R(-90), 3, 'X'), (s * x + (i - 1) * .092, y + .043, z)) for i, k in enumerate((1, 2, 1))]
    L.box((0, y + .012, z), (.48, .008, .12), .003, 1, None, 3); D.them('den_hau', L, B['den'], B['do'], B['hp'], B['chu']); return L
def va_dan(D, ten, cho, B, son=None):
    """Miếng vá thép tán đinh: cho = [(tâm, ux, uy, w, h)]."""
    L = Luoi()
    for c, ux, uy, w, h in cho:
        c, ux, uy = Vector(c), Vector(ux).normalized(), Vector(uy).normalized(); n = ux.cross(uy).normalized(); M = Matrix((ux, uy, n)).transposed(); e = .16 * min(w, h); L.prism([(-w / 2 + e, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - e), (w / 2 - e, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2 + e)], .007, c + n * .0035, M, .0015, 0, 1); q = int(max(2, w / .11)), int(max(2, h / .11))
        for i in range(q[0] + 1):
            for j in range(q[1] + 1):
                if i in (0, q[0]) or j in (0, q[1]):
                    x, y = (-w / 2 + .025) + (w - .05) * i / q[0], (-h / 2 + .025) + (h - .05) * j / q[1]
                    if abs(x) + abs(y) < w / 2 + h / 2 - e - .02: L.lathe([(0, .0055), (.0065, .0045), (.0095, 0)], c + n * .007 + ux * x + uy * y, tuple(n), 8, 1)
    D.them(ten, L, son or B['va'], B['thep']); return L
def xe_tai(D, mau, so, ten_cab='khoi_cabin', kb_banh={}, kb_cab={}, kb_gam={}, lai=22, ban=.5, gi=.26, chu=None):
    """Khung chung của mười hai xe Chim Én: bánh, gầm, cabin, đèn, gương, cản, bậc."""
    B = bo(D, mau, ban=ban, gi=gi, seed=int(D.ma[-2:]) * 1.7); W = cum_banh(D, B, **kb_banh); gam(D, B, W, **kb_gam); C = cabin(D, D.o(ten_cab), B, W, so=so, **kb_cab); luoi_tan(D, B); guong(D, B, C); can(D, B, C, bien=f'CHIM ÉN {so}'); bac_chan(D, B); [den_pha(D, o, B) for o in D.nhom('den_pha_gia')]; khop_banh(D, W, lai=lai); return B, W, C

def mui(D, o, B, W, C, so=None, nap=True):
    """Mũi dài: nắp capô thuôn, khe thông hơi hông, sống giữa, chắn bùn trước, hốc bánh."""
    c, lo, hi = D.bb(o); hw = (hi.x - lo.x) / 2; yf, yb, zb, zt = lo.y, hi.y, lo.z, hi.z; l = yb - yf; w = min(W, key=lambda q: abs(q['c'].y - (yf + yb) / 2)); wy, wz, Ra = w['c'].y, w['c'].z, w['R'] * 1.17; Q = bo_goc([(yf + .02, zb), (yf, zb + .10), (yf + .015, zt - .20), (yf + .14, zt - .065), (yb, zt + .02), (yb, zb)], [.03, .05, .12, .16, .0, .0], 5); fx = lambda x, y, z: (.80 + .20 * min(1, max(0, (y - yf) / l)) ** .8) * (1 - .10 * max(0, (z - (zb + .45 * (zt - zb))) / (zt - zb)) ** 1.5)
    D.thay(o.name, vo_dun(Luoi(), Q, hw, .075, 5, c.x, 0, fx, cat=([zb + (zt - zb) * i / 10 for i in range(1, 10)], [yf + l * i / 7 for i in range(1, 7)])), B['son'], goc=40); xw = lambda y, z: hw * fx(0, y, z); L = Luoi(); zm = zt - .30
    for s in (-1, 1):
        for i in range(8): y = yf + l * .34 + .078 * i; L.box((c.x + s * (xw(y, zm) + .002), y, zm - .04), (.012, .040, .26), .003, 1, (0, 0, -s * 5), 1)
        L.tube([Vector((c.x + s * (xw(y, zt - .115) + .001), y, zt - .115 - .055 * max(0, 1 - (y - yf) / .3))) for y in [yf + .05 + (l - .08) * i / 14 for i in range(15)]], .0055, 5, 1); [L.box((c.x + s * (xw(yf + l * t, zt - .13) + .014), yf + l * t, zt - .125), (.022, .035, .10), .006, 1, None, 2) for t in (.22, .80)]
    L.tube([Vector((c.x, y, z)) for y, z in [(yf + .13, zt - .062), (yf + l * .5, zt - .022), (yb - .02, zt + .022)]], .011, 7, 2); L.box((c.x, yf + .10, zt - .055), (.05, .07, .06), .012, 2, (28, 0, 0), 2); D.them('khe_capo', L, B['son'], B['toi'], B['crom']); G = Luoi(); hb = abs(w['c'].x) + w['hw'] * 1.02
    for s in (-1, 1):
        a0, a1 = -12, 192; R1 = Ra + .02; xi, xo = xw(wy, zb + .2) * .86, hb
        def cb(u, v, of=0): a = R(a0 + (a1 - a0) * u); rr = R1 + of - .10 * max(0, v - .72) ** 2 / .0784 * .55; y, z = wy - rr * math.cos(a), wz + rr * math.sin(a) * (1.0 if math.sin(a) > 0 else 1.0); return Vector((c.x + s * (xi + (xo - xi) * v), y, max(z, wz - .02)))
        G.grid(22, 7, cb, 0); G.grid(22, 1, lambda u, v: cb(u, 1, -.0 - .035 * v) + Vector((s * .004 * (1 - v), 0, 0)), 0); G.grid(22, 4, lambda u, v: cb(u, v * .98, -.018), 1); G.tube([cb(i / 22, 1, -.036) for i in range(23)], .012, 6, 1)
    D.them('chan_bun_truoc', G, B['son'], B['toi'], goc=60); return dict(yf=yf, yb=yb, xw=xw, zt=zt, zb=zb, hw=hw)
def thung_kin(D, B, noc='noc_thung', hong='hong_thung', truoc='vach_truoc_thung', cua='canh_sau_tach_khoi', gan=.46, mau=None, moc='moc_canh_sau'):
    """Thùng kín: vách có gân dập, khung nhôm bo góc, đinh tán, hai cánh cửa sau có bản lề và thanh khóa, sàn trong."""
    son = mau or B['son']; N = D.o(noc); c, lo, hi = D.bb(N); L = Luoi().nhap(hop_tron(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, .07, lo.z, 1, .035, 5, None, 3), 0, None, (0, c.y, 0)); [L.box((0, y, hi.z + .004), (hi.x - lo.x - .12, .035, .012), .004, 1, None, 0) for y in [lo.y + .3 + .62 * i for i in range(int((hi.y - lo.y - .4) / .62) + 1)]]; D.thay(N.name, L, son, goc=40); H = {}
    for o in D.nhom(hong):
        ch, l_, h_ = D.bb(o); s = 1 if ch.x > 0 else -1; xo = h_.x if s > 0 else l_.x; L = Luoi().box((xo - s * .03, ch.y, ch.z), (.06, h_.y - l_.y, h_.z - l_.z), .006, 1, None, 0); n = int((h_.y - l_.y) / gan); [L.prism([(-.030, 0), (.030, 0), (.020, .016), (-.020, .016)], h_.z - l_.z - .20, (xo - s * .001, l_.y + (h_.y - l_.y) * (i + .5) / n, ch.z), Matrix(((0, s, 0), (1, 0, 0), (0, 0, 1))), 0, 0) for i in range(n)]
        for z in (l_.z + .05, h_.z - .05): L.box((xo + s * .004, ch.y, z), (.022, h_.y - l_.y, .085), .005, 1, None, 1); [L.lathe([(0, .006), (.008, .004), (.011, 0)], (xo + s * .015, l_.y + .10 + .20 * i, z), (s, 0, 0), 7, 2) for i in range(int((h_.y - l_.y - .15) / .20))]
        [L.box((xo + s * .002, y, ch.z), (.030, .055, h_.z - l_.z), .012, 2, None, 1) for y in (l_.y + .02, h_.y - .02)]; L.box((xo - s * .064, ch.y, ch.z), (.006, h_.y - l_.y - .02, h_.z - l_.z - .02), 0, 1, None, 3); D.thay(o.name, L, son, B['nhom'], B['thep'], B['vai'] if False else B['nhom']); H[s] = (xo, l_, h_)
    o = D.o(truoc)
    if o: ct, l_, h_ = D.bb(o); L = Luoi().box(ct, (h_.x - l_.x, h_.y - l_.y, h_.z - l_.z), .012, 2); [L.box((x, l_.y - .006, ct.z), (.05, .014, h_.z - l_.z - .2), .005, 1) for x in (-.7, -.35, 0, .35, .7)]; D.thay(o.name, L, son)
    KH = []
    for o in D.nhom(cua):
        W_ = o.matrix_world.copy(); I = W_.inverted(); P = [Vector(b) for b in o.bound_box]; a = Vector([min(p[i] for p in P) for i in range(3)]); b = Vector([max(p[i] for p in P) for i in range(3)]); d = b - a; i0 = min(range(3), key=lambda i: d[i]); iw = [i for i in (0, 1) if i != i0][0]; w, h, t = d[iw], d.z, d[i0]; m = (a + b) / 2; ex = Vector([1 if i == iw else 0 for i in range(3)]); en = Vector([1 if i == i0 else 0 for i in range(3)]); WM = W_.to_3x3(); nn = (WM @ en).normalized(); si = 1 if nn.y > 0 or (abs(nn.y) < .2 and nn.x * (W_ @ m).x > 0) else -1; en = en * si; M = Matrix((ex, en, Vector((0, 0, 1)))).transposed(); q = Luoi().box((0, 0, 0), (w, .05, h), .010, 1, None, 0); [q.box((x * w * .5, .028, 0), (.05, .016, h - .02), .005, 1, None, 1) for x in (-.93, .93)]; [q.box((0, .028, z * h * .5), (w - .02, .016, .06), .005, 1, None, 1) for z in (-.95, .95)]; [q.box((x * w, .034, 0), (.026, .026, h + .02), .008, 2, None, 2) for x in (-.18, .20)]; [q.box((x * w, .036, z * h), (.07, .030, .05), .006, 1, None, 2) for x in (-.18, .20) for z in (-.42, 0, .42)]; [q.tube([(x * w, .05, -h * .08), (x * w + .02, .075, -h * .08), (x * w + .16, .075, -h * .09), (x * w + .18, .055, -h * .09)], .009, 7, 2) for x in (-.18, .20)]; [q.box((-w / 2 * (1 if True else -1), .022, z * h), (.10, .030, .055), .006, 1, None, 2) for z in (-.38, -.13, .13, .38)]; q.box((0, -.028, 0), (w - .06, .006, h - .06), 0, 1, None, 3); D.thay(o.name, Luoi().nhap(q, None, WM @ M, W_ @ m), son, B['nhom'], B['thep'], B['nhom'])
    z0 = min(v[1].z for v in H.values()); x0, x1 = -min(abs(v[0]) for v in H.values()), min(abs(v[0]) for v in H.values()); y0, y1 = H[1][1].y, H[1][2].y; L = Luoi().box((0, (y0 + y1) / 2, z0 - .035), (x1 - x0, y1 - y0, .07), .01, 1, None, 0); [L.box((0, y0 + (y1 - y0) * (i + .5) / 14, z0 + .004), (x1 - x0 - .14, .010, .008), 0, 1, None, 1) for i in range(14)]; L.box((0, y1 + .02, z0 - .03), (x1 - x0, .06, .13), .012, 1, None, 1); D.them('san_thung', L, B['gam'], B['thep']); return H
def nhe(t, a, b):
    """Đi từ 0 lên 1 trong khoảng [a, b], về 0 đối xứng cuối clip."""
    t = min(t, 1 - t); x = max(0, min(1, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def dan(L, a, b, w, h, k=0, c=.18, bev=.004):
    """Thanh hộp vát góc (tám cạnh) nối a tới b trong mặt phẳng đứng dọc xe hoặc bất kỳ."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); x = Vector((1, 0, 0)) if abs(d.x) < .9 else Vector((0, 1, 0)); u = d.cross(x).normalized(); x = u.cross(d).normalized(); e = c * min(w, h); P = [(w / 2 - e, -h / 2), (w / 2, -h / 2 + e), (w / 2, h / 2 - e), (w / 2 - e, h / 2), (-w / 2 + e, h / 2), (-w / 2, h / 2 - e), (-w / 2, -h / 2 + e), (-w / 2 + e, -h / 2)]; M = Matrix((x, u, x.cross(u))).transposed(); return L.prism(P, (b - a).length, (a + b) / 2, M, bev, k, 1)
def xi_lanh(D, ten, B, A, P, tam, goc, cha_a, cha_p, r=.06, x=(0,), day=.90, tang=1, ro=None):
    """Xi lanh thủy lực: vỏ xoay quanh A (theo cha_a), cần xoay quanh P (theo khớp cha_p đang quay goc(t) độ quanh trục X tại tam); hai nửa luôn thẳng hàng."""
    A, P, T = Vector(A), Vector(P), Vector(tam); l = (P - A).length; d = (P - A).normalized(); a0 = math.atan2(P.z - A.z, P.y - A.y)
    def lech(t): g = R(goc(t)); y, z = P.y - T.y, P.z - T.z; q = (T.y + y * math.cos(g) - z * math.sin(g), T.z + y * math.sin(g) + z * math.cos(g)); f = math.degrees(math.atan2(q[1] - A.z, q[0] - A.y) - a0); return (f + 180) % 360 - 180
    V, C = Luoi(), Luoi()
    for i in x:
        o = Vector((i, 0, 0)); V.lathe([(0, 0), (r * .9, 0), (r, .012), (r, l * day - .05), (r * 1.12, l * day - .045), (r * 1.12, l * day), (r * .70, l * day + .008)], A + o, tuple(d), 24, 0); V.cyl(A + o, r * .75, r * 2.6, 'X', 18, .004, 1); V.tube([A + o + d * .10 + Vector((0, 0, r)), A + o + d * l * .4 + Vector((0, 0, r * 1.35)), A + o + d * (l * day - .08) + Vector((0, 0, r))], r * .13, 6, 1)
        C.lathe([(r * .62, l * .03), (r * .62, l * .97), (0, l * .97)], P + o, tuple(-d), 20, 0); C.cyl(P + o, r * .72, r * 2.4, 'X', 18, .004, 1)
        if tang > 1: C.lathe([(r * .80, l * .03), (r * .80, l * .10), (r * .62, l * .11)], P + o, tuple(-d), 20, 0)
    v, c = D.them(f'xi_lanh_{ten}', V, B['gam'], B['thep']), D.them(f'ty_{ten}', C, B['crom'], B['gam']); D.xoay(f'vo_{ten}', A, 'X', [v], lech, cha_a); D.xoay(f'ty_{ten}', P, 'X', [c], lambda t: lech(t) - goc(t), cha_p); return v, c
def bac_vong(D, B, W):
    """Bậc lên nằm trên đỉnh vè chắn bùn trước (xe mũi dài, bánh nằm dưới cửa)."""
    w = min(W, key=lambda q: q['c'].y); z = w['c'].z + w['R'] * 1.17 + .035
    for o in D.nhom('bac_len'): c, lo, hi = D.bb(o); s = 1 if c.x > 0 else -1; L = Luoi().box((s * 1.225, w['c'].y, z), (.20, .52, .018), .005, 1); [L.box((s * 1.225 + e, w['c'].y - .22 + .044 * i, z + .011), (.05, .010, .005), 0, 1, (0, 0, 35 if (i + j) % 2 else -35)) for i in range(11) for j, e in enumerate((-.045, .045))]; D.thay(o.name, L, B['thep'])
def khung_dam(D, B, ten, x, y0, y1, z0, z1, nx=7):
    """Khung hai dầm chữ U cho xe V1 chỉ có một khối gầm."""
    L = Luoi(); h = z1 - z0
    for s in (-1, 1): L.prism([(-.05, -h / 2), (.05, -h / 2), (.05, -h / 2 + .016), (-.034, -h / 2 + .016), (-.034, h / 2 - .016), (.05, h / 2 - .016), (.05, h / 2), (-.05, h / 2)], y1 - y0, (s * x, (y0 + y1) / 2, (z0 + z1) / 2), Matrix(((-s, 0, 0), (0, 0, 1), (0, 1, 0))), .003, 0, 1); [L.lathe([(0, .007), (.010, .005), (.013, 0)], (s * (x + .05), y, (z0 + z1) / 2 + e), (s, 0, 0), 7, 0) for e in (-h * .3, h * .3) for y in [y0 + .14 + .28 * i for i in range(int((y1 - y0 - .2) / .28))]]
    [L.box((0, y0 + .1 + (y1 - y0 - .2) * i / (nx - 1), (z0 + z1) / 2), (2 * x - .08, .09, h * .62), .010, 1) for i in range(nx)]; D.thay(ten, L, B['gam'])
def phu_cab(D, B, C, zl=None):
    """Bộ phụ của cabin khi V1 không có: lưới tản nhiệt, gương, tay nắm, bậc lên."""
    yf, hw, zb = C['yf'], C['hw'], C['zb']; z0 = zl or zb + .30; L = Luoi().box((0, yf - .004, z0 + .13), (1.02, .02, .30), .01, 1, None, 1); vien(L, [Vector((e.x, yf - .02, e.y)) for e in bo_goc([(-.52, z0 - .03), (.52, z0 - .03), (.52, z0 + .29), (-.52, z0 + .29)], .05, 4)], .020, 0, 8); [L.prism([(-.022, -.006), (.018, .010), (.022, .016), (-.018, .002)], .98, (0, yf - .022, z0 + .02 + .052 * i), MX, .0015, 0, 1) for i in range(5)]; D.them('mat_luoi_moi', L, B['crom'], B['toi']); G, T = Luoi(), Luoi()
    for s in (-1, 1):
        x0, x1, y, zm = s * (hw - .03), s * (hw + .37), yf + .20, (C['zw0'] + C['zw1']) / 2 + .04; G.tube(smooth([(x0, y + .12, zm + .24), (x1, y, zm + .28), (x1, y, zm - .28), (x0, y + .12, zm - .24)], 3), .0125, 8, 0); q = Luoi().nhap(hop_tron(.185, .335, .060, .030, -.030, 1, .012, 4, None, 2), 0, X90); q.nhap(hop_tron(.155, .300, .004, .022, -.034, 1, .001, 4, None, 1), 1, X90); G.nhap(q, None, Matrix.Rotation(R(-8 * s), 3, 'Z'), (x1, y - .03, zm))
        a, b, zc0, zc1 = C['cua'][s]; q = C['PB'](s, b - .17, zc0 - .16); T.box(q + Vector((s * .003, 0, 0)), (.010, .20, .075), .004, 1, None, 1); T.tube([q + Vector((s * .008, -.075, .008)), q + Vector((s * .036, -.060, .012)), q + Vector((s * .036, .060, .012)), q + Vector((s * .008, .075, .008))], .0095, 8, 0)
        yb_ = C['yb'] - .24; [T.box((s * (hw + .02), yb_, zb - .10 - .24 * i), (.20, .34, .022), .005, 1, None, 2) for i in (0, 1)]; [T.box((s * (hw - .06), yb_ + e * .16, zb - .18), (.03, .035, .42), .005, 1, None, 3) for e in (-1, 1)]
    D.them('guong_moi', G, B['den'], B['crom'], goc=40); D.them('tay_nam_bac', T, B['crom'], B['toi'], B['thep'], B['gam'])
