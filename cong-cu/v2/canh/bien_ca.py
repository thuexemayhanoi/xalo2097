"""Bộ biển dùng chung: mặt sóng, bọt, vỏ tàu, giàn thép, container, kè đá, đèn dây."""
from phe_lieu import *
from pho import *
from bang import _N

def cao_song(x, y, cao=.3, seed=0., gio=25., dai=26., n=9):
    """Cao độ mặt biển: tổng sóng đỉnh nhọn, chạy quanh một hướng gió."""
    h = 0.
    for i in range(n): q = (i * .618 + seed) % 1; l = dai * .74 ** i; a = R(gio + (q - .5) * (30 + 14 * i)); f = (x * math.cos(a) + y * math.sin(a)) * math.tau / l + q * 17 + 1.6 * _N.noise(Vector((x / l * .23, y / l * .23, i + seed))); s = .5 + .5 * math.sin(f); h += l * (s ** 1.7 - .42) * (.75 + .5 * _N.noise(Vector((x * .021, y * .021, i * 3.3))))
    return h * cao / (dai * 1.25)
def vl_bien(D, ten='nuoc_bien', sau=(.0045, .022, .026), nong=(.016, .095, .085), z0=.28, cao=.3, gon=1.0, bui_=.35):
    """Nước biển: phản chiếu theo góc, đỉnh sóng ngả lục, bọt theo thuộc tính 'bot'; xa thì bớt gợn để không nhiễu."""
    n = Nut(D, ten); cd = n.N.new('ShaderNodeCameraData'); xa = n.buoc(cd.outputs['View Distance'], 40, 900); gx = n.add(n.mul(n.x, .82), n.mul(n.y, .57)); gy = n.sub(n.mul(n.y, .82), n.mul(n.x, .57)); v = n.ghep(gx, n.mul(gy, .45), 0.); a = n.nhieu(v, .55, 5, .60); b = n.nhieu(v, 2.7, 4, .62); c = n.nhieu(None, .035, 4, .6); at = n.N.new('ShaderNodeAttribute'); at.attribute_name = 'bot'; bot = at.outputs['Fac']; w = n.nhieu(None, 1.9, 6, .68); w2 = n.nhieu(None, 7.5, 4, .7); f = n.buoc(n.add(bot, n.mul(n.sub(n.add(n.mul(w, .62), n.mul(w2, .38)), .5), 1.9)), .52, .78); f = n.mul(f, n.buoc(bot, .02, .10))
    m = n.tron(n.buoc(n.z, z0 - cao * .1, z0 + cao * .95), sau, nong); m = n.tron(n.mul(n.buoc(c, .42, .70), .5), m, tuple(q * 1.9 for q in sau)); m = n.tron(n.mul(n.buoc(bot, .0, .5), .55), m, tuple(q * 1.5 for q in nong)); m = n.tron(f, m, (.62, .67, .66)); r = n.xong(D, m, n.add(n.add(.045, n.mul(xa, .20)), n.mul(f, .6)), noi=n.add(n.mul(n.add(n.mul(a, .75), n.mul(b, .25)), n.sub(1., n.mul(xa, .82))), n.mul(f, .06)), cao=.16 * gon); n.p.inputs['IOR'].default_value = 1.333; return r
def mat_bien(D, vung, buoc, cao, z0, mat, bot=None, thay=None, chua=None, seed=0., gio=25., dai=26., xa=2600., mep=.22):
    """Hai lớp: ô sóng dày quanh cảnh, mặt phẳng xa nối tiếp. bot(x, y) = 0..1 là chỗ có bọt."""
    x0, x1, y0, y1 = vung; nx, ny = int((x1 - x0) / buoc), int((y1 - y0) / buoc); L = Luoi(); V, B = [], []
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; e = min(i / nx, 1 - i / nx, j / ny, 1 - j / ny) / mep; e = min(1, e); e = e * e * (3 - 2 * e); h = cao_song(x, y, cao, seed, gio, dai) * e; V.append(Vector((x, y, z0 + h))); B.append(min(1, max(0, (bot(x, y) if bot else 0) + max(0, h / cao - .75) * .7 * (cao > .7))))
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx) if not (chua and chua(x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny))]; L.v, L.f, L.k = V, F, [0] * len(F); o = D.thay(thay, L, mat, goc=180) if thay else D.them('mat_bien_gan', L, mat, goc=180); at = o.data.attributes.new('bot', 'FLOAT', 'POINT'); assert len(at.data) == len(B); at.data.foreach_set('value', B)
    L = Luoi(); X = [-xa, x0, x1, xa]; Y = [-xa, y0, y1, xa]
    for i in range(3):
        for j in range(3):
            if (i, j) != (1, 1): L.raw([(X[i], Y[j], z0), (X[i + 1], Y[j], z0), (X[i + 1], Y[j + 1], z0), (X[i], Y[j + 1], z0)], [(0, 1, 2, 3)], 0)
    D.them('mat_bien_xa', L, mat); return o
def gian(L, a, b, w0, w1, n, r=.045, k=0, len_=None, rd=.6, nt=6):
    """Dầm giàn bốn thanh cánh từ a tới b, bề rộng w0 → w1 (số hoặc cặp ngang, cao)."""
    a, b = Vector(a), Vector(b); t = (b - a).normalized(); s = t.cross(Vector(len_) if len_ else (Z if abs(t.z) < .9 else Vector((0, 1, 0)))).normalized(); u = s.cross(t); W = [q if isinstance(q, tuple) else (q, q) for q in (w0, w1)]
    def g(i, e, f): q = i / n; return a.lerp(b, q) + s * e * (W[0][0] * (1 - q) + W[1][0] * q) / 2 + u * f * (W[0][1] * (1 - q) + W[1][1] * q) / 2
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; [L.tube([g(0, *c), g(n, *c)], r, nt, k) for c in C]
    for i in range(n + 1):
        for j in range(4): p, q = C[j], C[(j + 1) % 4]; (i % 2 == 0 or i in (0, n)) and L.tube([g(i, *p), g(i, *q)], r * rd, 5, k); i < n and L.tube([g(i, *(p if (i + j) % 2 else q)), g(i + 1, *(q if (i + j) % 2 else p))], r * rd, 5, k)
    return L
def vo_tau(L, M, dai, rong, sau, k=(0, 1, 2), ngan=1.4, nu=70, nv=22, thung=None, be=.9, so=1.0):
    """Vỏ tàu: trục dọc +X là mũi, đáy z = 0. k = (trên, dưới mớn, sàn). Trả về hàm mép(s, phía, hạ)."""
    def B(s, q): m = max(0, (s - (.60 + .14 * q)) / (.40 - .14 * q)); d = max(0, 1 - s / .16); return max(.004, rong / 2 * (.86 + .14 * q) * (1 - m ** (1.7 + .6 * q)) * (1 - (.62 - .38 * q) * d ** 1.6))
    S = lambda s: sau * (1 + so * (.17 * max(0, (s - .62) / .38) ** 2 + .05 * max(0, (.25 - s) / .25) ** 2))
    def f(s, v, e): z = S(s) * v; w = max(0, (s - .68) / .32); return Vector((-dai / 2 + dai * s + (.085 * dai * (v - .55)) * w ** 1.5 + .03 * dai * (v - .4) * max(0, 1 - s / .10) * -1, e * B(s, v) * min(1, v / .20) ** .42, z))
    n0 = len(L.f)
    for e in (-1, 1): L.grid(nu, nv, (lambda u, v: M @ f(u, v ** 1.25, e)) if e < 0 else (lambda u, v: M @ f(1 - u, v ** 1.25, e)), 0)
    L.grid(8, nv, lambda u, v: M @ f(0, v ** 1.25, 1 - 2 * u), 0); IM = M.inverted(); giu = []
    for i in range(n0, len(L.f)):
        c = IM @ (sum((L.v[q] for q in L.f[i]), Vector()) / len(L.f[i])); L.k[i] = k[1] if c.z < ngan else k[0]; giu.append(not (thung and thung(c)))
    L.f = L.f[:n0] + [L.f[n0 + i] for i, g in enumerate(giu) if g]; L.k = L.k[:n0] + [L.k[n0 + i] for i, g in enumerate(giu) if g]; zs = lambda s: S(s) - be
    L.grid(nu, 6, lambda u, v: M @ Vector(((q := f(u * .985, zs(u * .985) / S(u * .985), 1)).x, q.y * (1 - 2 * v) * .985, zs(u * .985))), k[2]); mep = lambda s, e, ha=0.: M @ f(s, 1 - ha / S(s), e)
    for e in (-1, 1): L.tube([mep(i / 60, e) for i in range(61)], .055, 6, k[0])
    L.tube([mep(0, e) for e in (-1, 1)], .055, 6, k[0]); return mep, lambda s: zs(s)
MAU_CONT = [((.26, .070, .030), (.40, .14, .065), 'do_gi'), ((.050, .150, .150), (.11, .25, .24), 'xanh_co_vit'), ((.36, .23, .070), (.50, .35, .14), 'vang_dat'), ((.070, .115, .18), (.15, .21, .28), 'xanh_lam'), ((.36, .34, .29), (.48, .46, .40), 'kem'), ((.105, .150, .080), (.20, .25, .15), 'xanh_reu')]
def kho_cont(D, cho, seed=1, mo=()):
    """Container dùng chung lưới: cho = [(chân, quay z hoặc bộ ba, màu 0..5)]; mo = chỉ số thùng mở cửa."""
    kh = D.paint((.10, .085, .075), (.18, .15, .13), ban=.4, xuoc=.14, gi=.45, coat=0, ten='cont_khung', chip=-.05); phu = [D.vl('034', .6, .4, .2, 1.0, 21), D.tron('cont_gioang', (.02, .02, .02), .8), D.vl('002', .5, .3, .4, 1.0, 21)]; G, O = {}, []
    for i, (p, rz, m) in enumerate(cho): G.setdefault((m % 6, i in mo), []).append((p, rz, 1))
    for (m, h), q in sorted(G.items()):
        L = Luoi(); [cong(L, x) for x in khoi_cont(6.06, (104, 78) if h else (0, 0), seed + m, .9).values()]; a, b, n = MAU_CONT[m]; ten = f'cont_{n}'; s = bpy.data.materials.get(f'{D.ma}_{ten}') or D.paint(a, b, ban=.44, xuoc=.14, gi=.50, tl=.8, coat=0, rough=.62, ten=ten, seed=m, chip=-.04); O += D.nhan(f'vo_{n}_{int(h)}', L, [s, kh, *phu], q, 30)
    return O
def ke_da(D, ten, P, rong, cao, n, mat, seed=1, to=(.7, 1.9), z=0.):
    """Kè đá hộc dọc đường P: sáu mẫu đá nhân bản."""
    r = random.Random(seed); P = [Vector(p) for p in P]; G = [[] for _ in range(6)]; d = [(b - a).length for a, b in zip(P, P[1:])]
    for i in range(n): j = r.choices(range(len(d)), d)[0]; t = r.random(); c = P[j].lerp(P[j + 1], t); e = (P[j + 1] - P[j]).normalized(); w = r.uniform(-1, 1); s = r.uniform(*to); c += Vector((-e.y, e.x, 0)) * w * rong / 2; G[i % 6].append(((c.x, c.y, z + cao * (1 - abs(w) ** 1.5) - s * .12), (r.uniform(-25, 25), r.uniform(-25, 25), r.uniform(0, 360)), s))
    for i, g in enumerate(G): D.nhan(f'{ten}_{i + 1}', hon_da(Luoi(), (0, 0, 0), (.62, .5, .42), seed + i * 3, 0, 14, 9, .7), [mat], g, 34)
def day_den(D, ten, A, B, vong, col, gia, buoc=1.6, quan=0):
    """Dây đèn bóng tròn giữa hai điểm."""
    a, b = Vector(A), Vector(B); n = max(2, round((b - a).length / buoc)); L, S = Luoi(), Luoi(); day_vong(L, a, b, vong, .012, 0, 24)
    for i in range(n + 1): t = i / n; p = a.lerp(b, t) - Z * (vong * 4 * t * (1 - t)); L.cyl(p - Z * .05, .028, .08, 'Z', 8, 0, 0); S.ell(p - Z * .15, (.05, .05, .07), None, 0, 10, 8)
    return L, S
def vl_san_be_tong(D, ten='be_tong_san', mau=((.115, .110, .100), (.265, .255, .232)), dau=.6, ri=.35):
    """Sàn bê tông ngoài trời: loang cũ, vết dầu, vệt gỉ, nứt chân chim thưa."""
    n = Nut(D, ten); lon = n.nhieu(None, .11, 6, .62); vua = n.nhieu(None, .9, 6, .66); min_ = n.nhieu(None, 26, 3, .7); m = n.tron(n.buoc(n.add(n.mul(lon, .55), n.mul(vua, .45)), .34, .66), *mau); d = n.mul(n.buoc(n.nhieu(None, .34, 5, .7), .60, .72), dau); m = n.tron(d, m, (.034, .032, .030)); g = n.mul(n.buoc(n.nhieu(None, .23, 6, .72), .60, .74), ri); m = n.tron(g, m, (.19, .085, .035)); nu = n.mul(n.buoc(n.m_('ABSOLUTE', n.sub(n.nhieu(None, .20, 7, .56), .5)), 0., .0032, 1, 0), n.buoc(n.nhieu(None, .07, 2, .5), .50, .56)); m = n.tron(n.mul(nu, .85), m, (.022, .020, .018)); return n.xong(D, m, n.sub(n.add(.72, n.mul(min_, .2)), n.mul(d, .35)), noi=n.add(n.add(n.mul(min_, .22), n.mul(vua, .35)), n.mul(nu, -.8)), cao=.018)
