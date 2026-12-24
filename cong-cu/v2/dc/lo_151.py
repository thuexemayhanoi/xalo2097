"""DAOCU-151..153: đạo cụ cốt truyện, chỉ có vỏ ngoài hư cấu."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix, noise
from lo_001 import arc, smooth
from lo_011 import ngoac
from lo_051 import mop, hop_tron, tr, nhua_trong
from lo_061 import nhuom
from lo_081 import X90
from lo_091 import E3, tam, vango
from lo_101 import nz_, loft, thung, deu
from lo_131 import bach, den_vung, tb
from lo_141 import vu

def vo_xu(m):
    """Vỏ trứng xù: mảng vảy nổi có rãnh sẫm, lỗ li ti, đốm loang; nối tiếp vào vật liệu sẵn có."""
    g = next((n for n in m.node_tree.nodes if n.type == 'GROUP'), None); t_ = g.node_tree if g else m.node_tree; N, K = t_.nodes, t_.links; b = next(n for n in N if n.type == 'BSDF_PRINCIPLED'); tc = N.new('ShaderNodeTexCoord'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 5; K.new(tc.outputs['Object'], no.inputs['Vector']); mx = N.new('ShaderNodeMixRGB'); mx.inputs[0].default_value = .10; K.new(tc.outputs['Object'], mx.inputs[1]); K.new(no.outputs['Color'], mx.inputs[2])
    def vr(sc, a, c): v = N.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = sc; K.new(mx.outputs[0], v.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = c; K.new(v.outputs[0], r.inputs[0]); return r.outputs[0]
    def mt(op, x, y): q = N.new('ShaderNodeMath'); q.operation = op; [K.new(z, q.inputs[i]) if hasattr(z, 'node') else setattr(q.inputs[i], 'default_value', z) for i, z in enumerate((x, y))]; return q.outputs[0]
    to = vr(4.6, .0, .16); nho = vr(15, .0, .20); h = mt('ADD', mt('MULTIPLY', to, .75), mt('MULTIPLY', nho, .25)); bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .055; bp.inputs['Strength'].default_value = 1.; K.new(h, bp.inputs['Height']); c = b.inputs['Normal']; c.links and K.new(c.links[0].from_socket, bp.inputs['Normal']); K.new(bp.outputs[0], c)
    lo_ = N.new('ShaderNodeTexNoise'); lo_.inputs['Scale'].default_value = 2.2; lo_.inputs['Detail'].default_value = 7; K.new(tc.outputs['Object'], lo_.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; [setattr(r.inputs[i], 'default_value', v) for i, v in ((1, .46), (2, .62), (3, .62), (4, 1.12))]; K.new(lo_.outputs[0], r.inputs[0]); g = mt('MULTIPLY', mt('ADD', mt('MULTIPLY', h, .62), .38), r.outputs[0]); q = N.new('ShaderNodeVectorMath'); q.operation = 'SCALE'; cb = b.inputs['Base Color']; K.new(cb.links[0].from_socket, q.inputs[0]); K.new(g, q.inputs['Scale']); K.new(q.outputs[0], cb); return m
def d151(D):
    D.khong_khep = ('_rom', 'vo_ran_no', 'dai_chang')   # cọng rơm, mảnh vỏ rơi và dây của từng bản: giữ nguyên chỗ đã đặt
    return _d151(D)
def _d151(D):  # trứng khủng long khổng lồ: vỏ xù có vân nổi, ba bản (nguyên, nứt, nở), xe trượt gỗ thép có đệm rơm, dây chằng tăng đơ
    vo = D.paint((.36, .33, .25), (.46, .43, .34), lot=(.20, .17, .12), ban=.55, xuoc=.15, gi=0, rough=.78, coat=.04, ten='vo_trung', tl=2.2); trong = D.paint((.55, .47, .34), (.60, .53, .41), ban=.3, xuoc=0, gi=0, rough=.55, coat=.1, ten='long_vo', tl=2); nut_ = D.tron('khe_nut', (.020, .014, .010), .95); thep = D.vl('002', .5, .55, .45, 1.2, 2); go = D.vl('034', .6, .6, 0, 1.5, 2); dai = D.vl('005', .5, .5, 0, 1); rom = D.paint((.42, .30, .11), (.52, .40, .18), ban=.3, xuoc=0, gi=0, rough=.95, coat=0, ten='rom'); rnd = random.Random(151); vo_xu(vo); sf = lambda ten, *t: [(lambda o: ([c.objects.unlink(o) for c in list(o.users_collection)], [bpy.data.collections[f'{D.ma}_{x}'].objects.link(o) for x in t]))(bpy.data.objects[f'{D.ma}_{ten}'])]
    def hinh(o):  # đo quả trứng V1
        lo, hi = D.dims([o]); return lo, hi
    lo, hi = hinh(next(o for o in D.v1 if o.name.endswith('trung_nguyen'))); cz = .5 * (lo.z + hi.z); hz = .5 * (hi.z - lo.z); rr = .5 * (hi.x - lo.x)
    van = lambda d: .050 * max(0, .35 - abs(nz_(d.x * 4.6, d.y * 4.6, d.z * 4.6))) / .35 + .022 * nz_(d.x * 13, d.y * 13, d.z * 13)
    def trung(a, t, z0, o=0): d = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); beo = 1 - .13 * math.cos(t) - .05 * math.cos(t) ** 2; r_ = rr * .955 * beo; e = van(d) + o; return Vector((d.x * (r_ + e), d.y * (r_ + e), z0 + d.z * (hz * .985 + e)))
    zc = cz; nx, ny = 48, 26; D.thay('trung_nguyen', Luoi().grid(nx, ny, lambda u, v: trung(u * math.tau, .012 + (math.pi - .024) * v, zc), closeu=True), vo, goc=80)
    vo_nut = lambda a: R(78) + R(20) * (abs(((a / math.tau * 9 + .9 * nz_(math.cos(a) * 1.7, math.sin(a) * 1.7, 1)) % 1) * 2 - 1) - .5) * (.35 + 1.5 * abs(nz_(math.cos(a) * 2.6, math.sin(a) * 2.6, 7))) + R(15) * nz_(math.cos(a) * 1.9, math.sin(a) * 1.9, 4) + R(4) * nz_(math.cos(a) * 12, math.sin(a) * 12, 2); o2 = next(o for o in D.v1 if o.name.endswith('trung_nut')); z2 = zc
    L = Luoi().grid(nx, 13, lambda u, v: trung(u * math.tau, .012 + (vo_nut(u * math.tau) - .030 - .012) * v, z2 + .035) + Vector((.05, 0, 0)), closeu=True, k=0); L.grid(20, 9, lambda u, v: trung(u * math.tau, .012 + (math.pi - .024) * v, z2 + .015, -.105) + Vector((.022, 0, 0)), closeu=True, k=1); L.grid(nx, 13, lambda u, v: trung(u * math.tau, vo_nut(u * math.tau) + .018 + (math.pi - .012 - vo_nut(u * math.tau) - .018) * v, z2), closeu=True, k=0); L.grid(nx, 3, lambda u, v: trung(u * math.tau, vo_nut(u * math.tau) + (.020 - .050 * v), z2 + .035 * v, -.075), closeu=True, k=1); D.thay(o2.name, L, vo, nut_, goc=80)
    def vet(L, z0, lech, n=9):
        for i in range(n):
            a = i * math.tau / n + rnd.uniform(-.2, .2); t = vo_nut(a); sg = -1 if i % 2 else 1; P = []
            for _ in range(7): P.append(trung(a, t, z0 + (lech if sg < 0 else 0), .006)); a += rnd.uniform(-.09, .09); t += sg * rnd.uniform(.05, .11)
            L.tube(P, .010, 4, None, rf=lambda q: 1.1 - q)
        return L
    D.thay('vo_ran_nut', vet(Luoi(), z2, .035), nut_); sf('vo_ran_nut_luoi_v2', 'dang_nut'); o3 = next(o for o in D.v1 if o.name.endswith('trung_no')); ho = lambda a: R(66) + R(20) * (abs(((a / math.tau * 7) % 1) * 2 - 1) - .5) + R(10) * nz_(math.cos(a) * 2.6, math.sin(a) * 2.6, 9); L = Luoi().grid(nx, 13, lambda u, v: trung(u * math.tau, ho(u * math.tau) + (math.pi - .012 - ho(u * math.tau)) * v, zc), closeu=True, k=0); L.grid(nx, 8, lambda u, v: trung(u * math.tau, ho(u * math.tau) + (math.pi - .05 - ho(u * math.tau)) * v, zc, -.085 - .02 * nz_(u * 12, v * 5)), closeu=True, k=1); L.grid(nx, 1, lambda u, v: trung(u * math.tau, ho(u * math.tau), zc, -.085 * v), closeu=True, k=1); D.thay(o3.name, L, vo, trong, goc=60)
    L = Luoi()
    for i in range(9): a, r_ = i * math.tau / 9 + rnd.uniform(-.2, .2), rnd.uniform(1.75, 2.10); s = rnd.uniform(.20, .38); T = Matrix.Rotation(rnd.uniform(0, 6), 3, 'Z') @ Matrix.Rotation(R(rnd.uniform(-22, 22)), 3, 'X'); q = Luoi(); F = lambda u, v, o: (lambda x, y: Vector((x * s, y * s, .16 * s * (1 - x * x - y * y) + .010 * nz_(x * 5, y * 5, i) + o)))((2 * u - 1) * (1 - .35 * abs(2 * v - 1)), (2 * v - 1) * .8); q.grid(6, 5, lambda u, v: F(u, v, 0), k=0); q.grid(6, 5, lambda u, v: F(u, v, -.055), k=1); [q.grid(6, 1, lambda u, w: F(u, e, -.055 * w), k=1) for e in (0, 1)]; [q.grid(5, 1, lambda v, w: F(e, v, -.055 * w), k=1) for e in (0, 1)]; q = Luoi().nhap(q, None, T); z = min(v.z for v in q.v); L.nhap(tr(q, r_ * math.cos(a), r_ * math.sin(a), .0004 - z))
    D.thay('vo_ran_no', L, vo, trong, goc=60); sf('vo_ran_no_luoi_v2', 'dang_no')
    for o in E3(D, 'ray_xe_truot'):
        c, l_, h_ = tam(D, o); x = c.x; P = smooth([(x, 1.72, .060), (x, 1.2, .0185), (x, 0, .0185), (x, -1.25, .0185), (x, -1.60, .12), (x, -1.755, .36)], 4); L = Luoi(); V = []
        for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]).normalized(); n_ = Vector((1, 0, 0)).cross(t).normalized(); V += [p + Vector((a * .105, 0, 0)) + n_ * b * .018 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        L.raw(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(len(P) - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(range(len(V) - 4, len(V)))], 0); [L.box((x, y, .150), (.075, .11, .23), .012, 1, None, 1) for y in (-1.05, -.35, .35, 1.05)]; [L.hexb((x + math.copysign(.040, x), y, .20), .018, .014, (math.copysign(1, x), 0, 0), 0) for y in (-1.05, -.35, .35, 1.05)]; vango(L, (x, 0, .300), (.15, 2.75, .11), rnd, 1, 2, 1, 7); D.thay(o.name, L, thep, go, goc=40)
    L = Luoi(); [vango(L, (0, y, .395), (2.05, .17, .075), rnd, 0, 2, 0, 6) for y in (-1.10, -.66, -.22, .22, .66, 1.10)]; [vango(L, (s * .62, 0, .470), (.15, 2.2, .10), rnd, 1, 2, 0, 6) for s in (-1, 1)]; D.them('san_xe_truot', L, go, goc=40); L = Luoi().grid(36, 6, lambda u, v: (lambda a, r_: Vector((r_ * math.cos(a), r_ * math.sin(a), .45 + .17 * math.sin(math.pi * min(1, v * 1.1)) + .06 * nz_(u * 40, v * 9))))(u * math.tau, .55 + .55 * v), closeu=True)
    for _ in range(600): a = rnd.uniform(0, 6.28); r_ = rnd.uniform(.62, 1.17); p = Vector((r_ * math.cos(a), r_ * math.sin(a), .45 + .20 * math.sin(math.pi * min(1, (r_ - .55) / .55)) + rnd.uniform(-.04, .025))); d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.45, .40))).normalized() * rnd.uniform(.08, .19); s = d.cross(Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 1))).normalized() * .0065; L.raw([p - d - s, p - d + s, p + d + s, p + d - s], [(0, 1, 2, 3)])
    D.them('rom', L, rom, goc=80)
    C_ = Vector((0, 0, zc)); nut2 = Vector((.05, 0, .035))
    def mat(p):   # điểm trên mặt trứng cùng hướng với p
        h = math.hypot(p.x, p.y); z = p.z - zc; t = math.atan2(h, z)
        for _ in range(5): b_ = 1 - .13 * math.cos(t) - .05 * math.cos(t) ** 2; t = math.atan2(h / (rr * .955 * b_), z / (hz * .985))
        return trung(math.atan2(p.y, p.x), t, zc)
    def vien(y0, f, dv):   # bán kính mặt trứng tại góc f trong mặt cắt y = y0
        a_, b_ = .05, 2.8
        for _ in range(18): r = (a_ + b_) / 2; p = Vector((r * math.cos(f), y0, zc + r * math.sin(f))) - dv; a_, b_ = (r, b_) if (p - C_).length < (mat(p) - C_).length else (a_, r)
        return a_
    def dai_om(y0, nut):   # dây căng: bao lồi của mặt cắt trứng và hai móc
        P = []
        for i in range(57): f = R(-58 + 296 * i / 56); r = max(vien(y0 + e, f, dv) for e in (-.05, .05) for dv in ((Vector(), nut2) if nut and math.sin(f) > .1 else (Vector(),))) + .006; P.append((r * math.cos(f), zc + r * math.sin(f)))
        P = sorted(set(P + [(-.86, .42), (.86, .42)])); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); tr_ = []
        for p in reversed(P):
            while len(tr_) > 1 and cr(tr_[-2], tr_[-1], p) <= 0: tr_.pop()
            tr_.append(p)
        ph = [p for p in P if p[0] > 0 and p[1] < zc]; pt = [p for p in P if p[0] < 0 and p[1] < zc]
        def tay(A, Q, sg):   # từ móc lên chỗ rộng nhất
            H = [A]
            while H[-1][1] < zc - .02:
                nx_ = [q for q in Q if q[1] > H[-1][1] + 1e-6] or [None]
                if nx_[0] is None: break
                H.append(max(nx_, key=lambda q: sg * (q[0] - H[-1][0]) / (q[1] - H[-1][1])))
            return H
        ph2 = tay((.86, .42), ph, 1); pt2 = tay((-.86, .42), pt, -1); W = pt2 + [p for p in reversed(tr_) if p[1] >= zc - .02] + ph2[::-1]; W2 = [W[0]]
        for p in W[1:]:
            q = W2[-1]; l = math.hypot(p[0] - q[0], p[1] - q[1])
            if l < .02: continue
            W2 += [(q[0] + (p[0] - q[0]) * k / max(1, int(l / .30)), q[1] + (p[1] - q[1]) * k / max(1, int(l / .30))) for k in range(1, max(1, int(l / .30)) + 1)]
        return [Vector((x, y0, z)) for x, z in W2]
    def bang_dai(L, W, w=.055, d_=.012, tam_=None):   # dải vải dẹt theo đường W
        V = []
        for i, p in enumerate(W): t = (W[min(i + 1, len(W) - 1)] - W[max(0, i - 1)]).normalized(); n_ = t.cross(Vector((0, 1, 0))).normalized(); n_ = -n_ if n_.dot(p - (tam_ or p - Vector((0, 0, 1)))) < 0 else n_; V += [p + Vector((0, dy, 0)) + n_ * dr for dy, dr in ((-w, 0), (w, 0), (w, d_), (-w, d_))]
        return L.raw(V, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(len(W) - 1) for j in range(4)] + [(3, 2, 1, 0), tuple(4 * len(W) - 4 + j for j in range(4))], 0)
    khoa = lambda L, y0: [L.box((s * .872, y0, .455), (.05, .15, .16), .012, 1, None, 1) for s in (-1, 1)]
    for n, o in enumerate(E3(D, 'dai_chang')):
        y0 = -.62 if n == 0 else .62; L = bang_dai(Luoi(), dai_om(y0, 0), tam_=C_); khoa(L, y0); D.thay(o.name, L, dai, thep, goc=60); sf(o.name[len(D.ma) + 1:] + '_luoi_v2', 'dang_nguyen') if o.type != 'MESH' else None
        L = bang_dai(Luoi(), dai_om(y0, 1), tam_=C_); khoa(L, y0); D.them(f'dai_chang_nut_{n + 1}', L, dai, thep, goc=60); sf(f'dai_chang_nut_{n + 1}', 'dang_nut'); L = Luoi(); khoa(L, y0)
        for s in (-1, 1): bang_dai(L, smooth([Vector((s * x, y0 + .03 * math.sin(x * 7 + n), z)) for x, z in ((.90, .50), (.99, .52), (1.07, .36), (1.10, .12), (1.20, .008), (1.42, .030), (1.62, .006))], 2))
        D.them(f'dai_chang_no_{n + 1}', L, dai, thep, goc=60); sf(f'dai_chang_no_{n + 1}', 'dang_no')
    an = [o for o in D.v1 if o.hide_render]; return dict(goc=(-28, 8), can=((.2, -1.1, 2.4), .24, -30, 4), phong=1.05, note='Ba bản trứng nằm trong ba collection dang_nguyen, dang_nut, dang_no như V1; mỗi bản có vết nứt, mảnh vỡ và dây chằng riêng, bật một collection là đủ')

def d152(D):
    D.khong_khep = ('vai_bo_san', 'soc_do', 'chu_chi_canh', 'tan_du')   # vải nằm trên đất, không chạm khối
    return _d152(D)
def _d152(D):  # khối niêm phong 8 m (đạo cụ hình ảnh): vỏ thép đen ghép tấm, gân, xích, biển đỏ, đèn đỏ, dấu niêm, dù gập phía sau, vải rơi
    den = D.paint((.020, .021, .023), (.050, .050, .052), lot=(.18, .17, .16), ban=.55, xuoc=.55, gi=.42, rough=.45, coat=.05, ten='thep_den', tl=2.2); d2 = D.paint((.030, .031, .034), (.065, .064, .066), lot=(.18, .17, .16), ban=.6, xuoc=.6, gi=.50, rough=.5, coat=0, ten='thep_den_2', tl=2.2, seed=5); do = D.paint((.36, .030, .018), (.46, .11, .07), ban=.5, xuoc=.55, gi=.4, rough=.55, coat=0, ten='son_do', tl=1.6); chu = D.tron('chu', (.62, .59, .50), .6); xich = D.vl('002', .5, .5, .5, 1.4, 3); ld = D.tron('den_do', (1, .018, .006), .4, 0, 1.15); vai = nhuom(D, '049', (.36, .33, .26), 'vai_du', 3.0, .55, .3, 0, 1.6); day = nhuom(D, '049', (.24, .21, .15), 'day', 2.8, .5, .2, 0); rnd = random.Random(152); X, Y, Z = 4.0, .39, 2.06
    def th(u, v): a = u * math.tau; e = 7; k = (abs(math.cos(a)) ** e + abs(math.sin(a)) ** e) ** (-1 / e); x = -X + 2 * X * v; t = max(0, (abs(x) - 3.55) / .45); f = 1 - .16 * t ** 2; return Vector((x, (Y - .055) * math.cos(a) * k * f, Z / 2 + (Z / 2 - .06) * math.sin(a) * k * f))
    L = Luoi().grid(40, 10, th, closeu=True, k=0); [L.raw([th(i / 40, v) for i in range(40)], [tuple(range(40))], 0) for v in (0, 1)]; [L.box((x, 0, Z / 2), (.075, 2 * Y, Z), .018, 1, None, 1) for x in (-3.4, -2.3, 2.3, 3.4)]; [L.box((0, s * (Y - .040), z), (6.9, .036, .10), .008, 1, None, 1) for s in (-1, 1) for z in (.28, 1.78)]; [L.box((x, 0, .035), (.5, .74, .07), .012, 1, None, 1) for x in (-2.85, 0, 2.85)]; [L.lathe([(0, .012), (.020, .010), (.027, 0)], (x, s * Y, z), (0, s, 0), 8, 1) for s in (-1, 1) for x in (-3.4, -2.3, 2.3, 3.4) for z in (.20, .55, .90, 1.25, 1.60, 1.88)]; D.thay('phien_niem_phong_tuong_trung', L, den, d2, goc=40)
    y = -.4000; L = Luoi().prism(tb(3.38, .630, .040, 5), .040, (0, y - .020, 1.030), (90, 0, 0), .010, 0, 2); [L.hexb((a * 1.60, y - .040, 1.03 + b * .225), .026, .020, (0, -1, 0), 1) for a in (-1, 1) for b in (-1, 0, 1)]; [L.box((a * 1.45, y + .028, 1.03 + b * .20), (.12, .078, .12), .008, 1, None, 1) for a in (-1, 0, 1) for b in (-1, 1)]; D.thay('bien_bao_do_hoa', L, do, xich, goc=40); D.thay('chu_chi_canh', Luoi().text('NIÊM PHONG', .330, (0, y - .0410, 1.075), (90, 0, 0), None, .0006, min_=1).text('KHÔNG MỞ · KHO SỐ 9', .125, (0, y - .0410, .805), (90, 0, 0), None, .0006, min_=1), chu); L = Luoi(); [L.raw([Vector((-3.25 + .20 * i + a, -.3710, z + b)) for a, b in ((0, 0), (.10, 0), (.18, .10), (.08, .10))], [(0, 1, 2, 3)]) for i in range(33) for z in (.230, 1.730)]; D.them('soc_do', Luoi().nhap(tr(L, 0, -.0030, 0)), do, goc=180)
    L = Luoi()
    for x in (-2.85, 2.85):   # xích quấn trọn thân: từ khoen chân trước, qua nóc, xuống khoen chân sau
        P = smooth([(x + dx, e * y_, z_) for e, dx, y_, z_ in ((-1, 0, .420, .13), (-1, .01, .400, .28), (-1, .03, .378, .75), (-1, -.02, .380, 1.35), (-1, 0, .396, 1.76), (-1, 0, .345, Z - .10), (-1, 0, .270, Z - .036), (-1, .01, .12, Z - .030), (1, -.01, .12, Z - .030), (1, 0, .270, Z - .036), (1, 0, .345, Z - .10), (1, 0, .396, 1.76), (1, .03, .380, 1.35), (1, -.02, .378, .75), (1, .01, .400, .28), (1, 0, .420, .13))], 3); Q = [0]
        for a, b in zip(P, P[1:]): Q.append(Q[-1] + (b - a).length)
        n = 26
        for i in range(n):
            s_ = Q[-1] * (i + .5) / n; j_ = max(k for k in range(len(Q)) if Q[k] <= s_); f = (s_ - Q[j_]) / max(1e-6, Q[min(j_ + 1, len(Q) - 1)] - Q[j_]); p = P[j_].lerp(P[min(j_ + 1, len(P) - 1)], f); t = (P[min(j_ + 1, len(P) - 1)] - P[j_]).normalized(); a_ = Vector((1, 0, 0)); a_ = (a_ - t * a_.dot(t)).normalized(); b_ = t.cross(a_); u = (a_ * .80 + b_ * .60) if i % 2 else (a_ * .80 - b_ * .60); L.tube([p + t * .117 * math.cos(q) + u * .040 * math.sin(q) for q in [math.tau * k / 8 for k in range(8)]], .0135, 4, 0, closed=True)
        for e in (-1, 1): L.box((x, e * .400, .085), (.20, .05, .09), .010, 1, None, 0); L.ring((x, e * .428, .115), .040, .012, 'X', 14, 5, 0)
    D.them('xich', L, xich); L = Luoi(); [L.nhap(hop_tron(.17, .20, .075, .02, 0, 1, .010, 4, None, 2), 0, X90, (x, -.418, 1.02)) for x in (-2.83, 2.83)]; [L.tube([(x + .055 * math.cos(R(a)), -.455, 1.12 + .085 * math.sin(R(a))) for a in range(0, 181, 20)], .0125, 7, 0) for x in (-2.83, 2.83)]; D.them('khoa', L, D.vl('009', .5, .5, .25, 1.5)); L = Luoi(); [L.lathe([(.056, -.075), (.056, 0), (.066, .002), (.066, .010), (.060, .022), (.050, .024)], (x, -.394, 1.52), (0, -1, 0), 28, 0) for x in (-1.95, 1.95)]; [L.lathe([(.052, .020), (.040, .048), (.018, .060), (0, .062)], (x, -.394, 1.52), (0, -1, 0), 24, 1) for x in (-1.95, 1.95)]; [L.lathe([(.052, Z - .14), (.052, Z + .030), (.046, Z + .034)], (x, 0, 0), 'Z', 24, 0) for x in (-3.75, 3.75)]; [L.lathe([(.046, Z + .03), (.044, Z + .095), (.022, Z + .118), (0, Z + .120)], (x, 0, 0), 'Z', 24, 1) for x in (-3.75, 3.75)]; D.them('den_do', L, xich, ld)
    for x in (-1.95, 1.95): lp = bpy.data.lights.new(f'{D.ma}_anh_{x}', 'POINT'); lp.energy = 22; lp.color = (1, .05, .02); lp.shadow_soft_size = .06; ob = bpy.data.objects.new(f'{D.ma}_anh_{int(x * 100)}', lp); D.col.objects.link(ob); ob.location = (x, -.62, 1.52)
    G = E3(D, 'vai_bo_san')
    for j, o in enumerate(G):
        c, l_, h_ = tam(D, o); w, d = .95 + .25 * (j % 3), .70 + .2 * (j % 2); g = R(51 * j); F = lambda u, v: (lambda x, y_: Vector((c.x + .4 + x * math.cos(g) - y_ * math.sin(g), max(.47, c.y + .35 + x * math.sin(g) + y_ * math.cos(g)) if j % 2 else min(-.47, -.74 + .6 * (x * math.sin(g) + y_ * math.cos(g))), max(.0005, .0015 + .0012 * j + (.075 * max(0, nz_(x * 2.6 + j, y_ * 3.2, j) - .08) + .024 * max(0, math.sin(x * 9 + nz_(x * 3, y_ * 3, j) * 5))) * (1 - max(abs(2 * u - 1), abs(2 * v - 1)) ** 3)))))((u - .5) * w, (v - .5) * d); D.thay(o.name, Luoi().grid(16, 11, F), vai, goc=80)
    # dù thả: tán dù cam kem trùm nóc rủ qua mép trước, túi dù mở nắp chằng trên nóc, dây dù kéo xuống đất phía trước
    dc_, dk = D.paint((.50, .150, .035), (.60, .24, .08), ban=.5, xuoc=.3, gi=0, rough=.9, coat=0, ten='vai_du_cam', tl=1.6), vai
    def tan(u, v):   # tán dù phủ sát nóc, dồn nếp, mép trước rủ so le, đầu phải tuột xuống gần đất
        x = -1.72 + 3.74 * u; gay = .050 * math.sin(x * 7.4 + 1.6 * nz_(x * 1.3, 2)) + .034 * math.sin(x * 15 + 3 * nz_(x * 2, 5)); tuot = max(0, (u - .66) / .34) ** 1.5; hem = 1.70 + .10 * nz_(x * 1.9, 9) + .045 * math.sin(x * 7.4 + 1) - .78 * tuot; s_ = v * (.70 + (Z - hem)); y0 = .30 + .06 * nz_(x * 2, 4); nocs = Z - .0585
        if s_ < .67:
            t = s_ / .67; y = y0 - (y0 + .345) * t; mep_ = min(1, t / .12, (1 - u) / .05, u / .05); return Vector((x, y, nocs + .002 - .030 * max(0, abs(y) - .27) / .08 + mep_ * (.55 * max(0, gay) * (.5 + .5 * math.sin(t * 5 + x)) + .055 * max(0, nz_(x * 2.1, t * 3, 3)) + .020 * abs(nz_(x * 6, t * 8, 7)))))
        t = min(1, (s_ - .67) / max(.05, Z - hem + .03)); z = nocs - .028 - (nocs - .028 - hem) * t; return Vector((x + .04 * nz_(x * 3, t * 2, 6) - .10 * tuot * t, -.352 - .034 * min(1, t * 6) - (.004 + max(0, gay) * .75) * min(1, t * 2.5), z))
    L = Luoi().grid(64, 13, tan)
    for i, f in enumerate(L.f): xm = sum(L.v[j].x for j in f) / len(f); L.k[i] = int((xm + 1.72) / .5343) % 2
    D.them('tan_du', L, dc_, dk, goc=80); L = loft(Luoi(), [((1.02, .02, Z - .075 + z), .35 * k_, .25 * k_, 5, 0) for z, k_ in ((.055, .90), (.075, .98), (.14, 1.02), (.215, 1.0), (.250, .93), (.262, .80))], 28, 0); [L.box((1.02 + e * .20, .02, Z + .090), (.06, .525, .225), .006, 1, None, 1) for e in (-1, 1)]; [L.tube(smooth([(1.02 + e * .20, -.22, Z + .13), (1.02 + e * .20, -.36, Z + .03), (1.02 + e * .21, -.440, Z - .14), (1.02 + e * .22, -.445, 1.46)], 3), .012, 5, 1) for e in (-1, 1)]
    for i in range(5):   # dây dù buộc vào mép vải, chụm qua khóa rồi xõa xuống đất
        u_ = (.46, .56, .64, .70, .76)[i]; a = tan(u_, .985) + Vector((0, -.004, .004)); L.ell(tuple(a), (.034, .030, .034), None, 1, 8, 6); kh = Vector((1.62 + .012 * i, -.452 - .004 * i, .86)); L.tube(smooth([a, a.lerp(kh, .5) + Vector((0, -.020, -.05)), kh, Vector((1.60 + .045 * (i - 2), -.50 - .016 * i, .34)), Vector((1.60 + .12 * (i - 2), -.60 - .03 * (i % 3), .040)), Vector((1.55 + .26 * (i - 2), -.74 - .04 * ((i * 2) % 5), .012))], 2), .010, 5, 1)
    L.box((1.645, -.460, .86), (.12, .06, .05), .008, 1, None, 1); D.them('tui_du', L, vai, day, goc=60); return dict(goc=(-24, 9), can=((.9, -.43, 1.10), .16, -20, 4), phong=1.02, note='Đạo cụ hình ảnh: chỉ có vỏ ngoài hư cấu, bên trong rỗng, không có chi tiết hoạt động')

def d153(D):   # đốm sáng, hạt sáng và hai vành treo giữa không trung là chủ ý theo yêu cầu
    D.khong_khep = ('dom_sang', 'hat_sang', 'cung_quang')
    return _d153(D)
def _d153(D):  # bình trắng hư cấu cao 2 m: đế côn sứ, vỏ kính, đốm sáng treo giữa hai cung sáng, vành trắng, móc gắn sàn xe, chữ HIỆN VẬT
    B = bach(D, .30, .30); su = D.paint((.60, .60, .57), (.64, .64, .61), ban=.42, xuoc=.35, gi=0, rough=.25, coat=.25, ten='gom_trang'); kinh = nhua_trong(D, 'vo_kinh', (.90, .97, 1), .03, .96); sang = D.tron('dom_sang', (.62, .90, 1), .4, 0, 32); cung = D.tron('cung_sang', (.30, .74, 1), .4, 0, 12); cam = D.vl('004', .5, .55, .35); cao = D.vl('017', .4, .4, 0); xam = B['xam']
    L = Luoi().lathe([(0, .010), (.440, .010), (.450, .020), (.450, .085), (.438, .098), (.400, .110), (.375, .150), (.330, .350), (.292, .550), (.268, .720), (.262, .800), (.290, .850), (.345, .880), (.352, .900), (.352, .945), (.340, .960), (.300, .968), (.120, .972), (.095, .985), (.060, .990), (0, .990)], (0, 0, 0), 'Z', 64, 0); [L.vanh((0, 0, z), lambda a, r_=r_: r_ - .01, lambda a, r_=r_: r_ + .0012, .0045, 0, 64, 'Z', 1) for z, r_ in ((.300, .3398), (.620, .2816))]; D.thay('de_gom_canh_phim', L, su, B['khe'], goc=30); D.them('dai_sang', Luoi().ring((0, 0, .9225), .3535, .0065, 'Z', 64, 7).ring((0, 0, .058), .4515, .0050, 'Z', 64, 6), cung)
    L = Luoi().lathe([(.318, .955), (.322, .99), (.322, 1.66), (.312, 1.72), (.316, 1.72), (.326, 1.66), (.326, .955)], (0, 0, 0), 'Z', 56); D.them('vo_kinh', L, kinh, goc=50); L = Luoi().lathe([(.300, 1.715), (.350, 1.715), (.356, 1.730), (.356, 1.775), (.345, 1.795), (.270, 1.830), (.170, 1.870), (.130, 1.895), (.125, 1.960), (.105, 1.985), (0, 1.990)], (0, 0, 0), 'Z', 60, 0); L.lathe([(.300, 1.715), (.120, 1.712), (.095, 1.690), (.060, 1.682), (0, 1.682)], (0, 0, 0), 'Z', 48, 0); [L.box((.128 * math.cos(R(a)), .128 * math.sin(R(a)), 1.928), (.006, .020, .050), .002, 1, (0, 0, a), 1) for a in range(0, 360, 30)]; D.them('nap_tren', L, su, B['khe'], goc=30); [D.them(f'tru_{i}', Luoi().tube([(.338 * math.cos(R(a)), .338 * math.sin(R(a)), z) for z in (.940, 1.33, 1.735)], .0125, 12), B['thep']) for i, a in enumerate((45, 135, 225, 315))]
    z0 = 1.335; D.thay('dom_sang_trung_tam', Luoi().ell((0, 0, z0), (.050, .050, .060), None, None, 26, 16), sang, goc=80); L = Luoi(); rnd = random.Random(153)
    for i in range(26): a, b_ = rnd.uniform(0, 6.28), rnd.uniform(-1.3, 1.3); r_ = rnd.uniform(.075, .15); p = Vector((r_ * math.cos(b_) * math.cos(a), r_ * math.cos(b_) * math.sin(a), z0 + r_ * math.sin(b_) * 1.1)); L.ell(tuple(p), (.0042, .0042, .0042), None, None, 6, 4)
    D.them('hat_sang', L, sang, goc=80)
    for n, o in enumerate(E3(D, 'cung_quang_vat_the')): T = Matrix.Rotation(R(58 if n else -58), 3, 'X') @ Matrix.Rotation(R(35 * n), 3, 'Z'); L = Luoi().tube([Vector((0, 0, z0)) + T @ Vector((.225 * math.cos(q), .225 * math.sin(q), 0)) for q in [math.tau * i / 60 for i in range(60)]], .0060, 7, 0, closed=True); D.thay(o.name, L, cung)
    lp = bpy.data.lights.new(f'{D.ma}_anh', 'POINT'); lp.energy = 26; lp.color = (.50, .82, 1); lp.shadow_soft_size = .06; ob = bpy.data.objects.new(f'{D.ma}_anh', lp); D.col.objects.link(ob); ob.location = (0, 0, z0); f = lambda x, z, o: (lambda r_, a: Vector((r_ * math.sin(a), -r_ * math.cos(a), z)))((.375 + (.330 - .375) * (z - .150) / .200) + o, x / .35); q = Luoi().text('HIỆN VẬT', .070, (0, 0, 0), (0, 0, 0), None, .0001, min_=1).text('KHÔNG CHẠM', .046, (0, -.068, 0), (0, 0, 0), None, .0001, min_=2); D.thay('bang_trung_bay', Luoi().raw([f(v.x, .245 + v.y, .0012) for v in q.v], q.f), D.tron('muc_dam', (.045, .055, .065), .6), goc=180)
    L = Luoi().prism([(-.56, -.50), (-.50, -.56), (.50, -.56), (.56, -.50), (.56, .50), (.50, .56), (-.50, .56), (-.56, .50)], .010, (0, 0, .005), None, .002, 0, 1); [L.box((a * .440, b * .440, .050), (.10, .10, .085), .010, 1, (0, 0, 45), 0) for a in (-1, 1) for b in (-1, 1)]; [L.hexb((a * .505, b * .505, .010), .020, .018, 'Z', 1) for a in (-1, 1) for b in (-1, 1)]; [L.tube([(a * .440, b * .440, .080), (a * .325, b * .325, .34), (a * .2035, b * .2035, .640)], .0085, 7, 1) for a in (-1, 1) for b in (-1, 1)]; [L.cyl((a * .3527, b * .3527, .277), .016, .10, (-a * .44, -b * .44, 1), 12, .002, 1) for a in (-1, 1) for b in (-1, 1)]; [L.box((a * .1985, b * .1985, .640), (.018, .060, .070), .004, 1, (0, -7, math.degrees(math.atan2(b, a))), 1) for a in (-1, 1) for b in (-1, 1)]; L.box((.80, .50, .030), (.13, .10, .040), .006, 1, (0, 0, 12), 0); L.cyl((.735, .490, .032), .026, .05, (1, .2, 0), 16, .003, 1); D.them('de_gan_san_xe', L, cam, B['thep'], goc=40); L = Luoi().tube(smooth([(.30, .16, .42), (.42, .24, .36), (.50, .34, .12), (.60, .455, .026), (.72, .487, .032)], 3), .016, 9, 0, rf=lambda t: 1 + .08 * math.sin(t * 160)); D.them('cap', L, cao); return dict(goc=(-22, 7), can=((0, 0, 1.36), .30, -18, 4), phong=1.05, note='Đạo cụ hình ảnh hư cấu, không mô phỏng cơ chế; thêm đế gắn thùng xe Trâu Sắt')
