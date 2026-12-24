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
def vl_san_be_tong(D, ten='be_tong_san', mau=((.115, .110, .100), (.265, .255, .232)), dau=.6, ri=.35, nut=1.):
    """Sàn bê tông ngoài trời: loang cũ, vết dầu, vệt gỉ, nứt chân chim thưa."""
    n = Nut(D, ten); lon = n.nhieu(None, .11, 6, .62); vua = n.nhieu(None, .9, 6, .66); min_ = n.nhieu(None, 26, 3, .7); m = n.tron(n.buoc(n.add(n.mul(lon, .55), n.mul(vua, .45)), .34, .66), *mau); d = n.mul(n.buoc(n.nhieu(None, .34, 5, .7), .60, .72), dau); m = n.tron(d, m, (.034, .032, .030)); g = n.mul(n.buoc(n.nhieu(None, .23, 6, .72), .60, .74), ri); m = n.tron(g, m, (.19, .085, .035)); nu = n.mul(n.buoc(n.m_('ABSOLUTE', n.sub(n.nhieu(None, .20, 7, .56), .5)), 0., .0032, 1, 0), n.mul(n.buoc(n.nhieu(None, .07, 2, .5), .50, .56), nut)); m = n.tron(n.mul(nu, .85), m, (.022, .020, .018)); return n.xong(D, m, n.sub(n.add(.72, n.mul(min_, .2)), n.mul(d, .35)), noi=n.add(n.add(n.mul(min_, .22), n.mul(vua, .35)), n.mul(nu, -.8)), cao=.018)
def cay_dua(L, cao, nghieng, seed, kt=0, kl=1, kk=2):
    """Cây dừa: thân cong có vòng sẹo, 15 tàu lá xẻ, lá khô rủ sát thân."""
    r = random.Random(seed); a0 = r.uniform(0, math.tau); d = Vector((math.cos(a0), math.sin(a0), 0)); C = lambda t: d * nghieng * t ** 1.8 + Z * cao * t; L.grid(9, 34, lambda u, v: C(v) + Vector((math.cos(math.tau * u), math.sin(math.tau * u), 0)) * (.17 - .07 * v + .10 * math.exp(-v * 14) + .012 * (round(v * 34) % 2)), kt, closeu=True); o = C(1)
    for i in range(18):
        kho = i >= 15; a = i * 2.4 + r.uniform(-.2, .2); e = R(r.uniform(-70, -55) if kho else 72 - 6.6 * i + r.uniform(-6, 6)); l = r.uniform(2.5, 3.3) * (.8 if kho else 1); h = Vector((math.cos(a), math.sin(a), 0)); P = [o + h * .08]; g = e
        for j in range(14): P.append(P[-1] + (h * math.cos(g) + Z * math.sin(g)) * l / 14); g -= R(5.2 + 3.0 * j / 14 * 2) * (.3 if kho else 1)
        L.tube(P, .017, 4, kk if kho else kl); s = Vector((-h.y, h.x, 0))
        for j in range(1, 14):
            t = (P[j + 1] - P[j - 1]).normalized() if j < 13 else (P[j] - P[j - 1]).normalized(); w = .62 * math.sin(math.pi * min(1, .16 + j / 14 * .92)) ** .6
            for q in (0, .5):
                b = P[j].lerp(P[min(14, j + 1)], q)
                for sd in (-1, 1): n = (s * sd * .8 + t * .62 - Z * (.35 + .35 * r.random())).normalized(); L.raw([b, b + t * .045, b + n * w * .55 + t * .03 - Z * .02, b + n * w - Z * .10 * w, b + n * w * .55 - t * .005 - Z * .02], [(0, 1, 2, 3, 4)], kk if kho else kl)
    return L
def vl_bo_bien(D, ten='bo_bien', z0=.45, co=3.0, cat=((.27, .225, .155), (.46, .40, .30)), xanh=((.040, .062, .020), (.105, .125, .045)), da=((.060, .056, .048), (.185, .172, .145))):
    """Bờ biển: cát ướt sẫm sát mép nước, cát khô, cỏ trên chỗ thoải cao, đá ở vách dốc có vệt nước và rêu."""
    n = Nut(D, ten); lon = n.nhieu(None, .06, 6, .62); vua = n.nhieu(None, .55, 7, .66); min_ = n.nhieu(None, 9., 5, .7); g = n.N.new('ShaderNodeNewGeometry'); q = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], q.inputs[0]); nz = n.add(q.outputs[2], n.mul(n.sub(vua, .5), .22)); f = n.add(n.mul(lon, .45), n.add(n.mul(vua, .4), n.mul(min_, .15))); c = n.tron(n.buoc(f, .36, .64), *cat); uot = n.buoc(n.add(n.z, n.mul(n.sub(vua, .5), .5)), z0 + .05, z0 + .55, 1, 0); c = n.tron(n.mul(uot, .72), c, tuple(k * .42 for k in cat[0])); x = n.tron(n.buoc(f, .34, .62), *xanh); m = n.tron(n.buoc(n.add(n.z, n.mul(n.sub(lon, .5), 5.)), co - .6, co + .9), c, x); doc = n.nhieu(n.ghep(n.mul(n.x, .5), n.mul(n.y, .5), n.mul(n.z, .06)), 1., 5, .62); d = n.tron(n.buoc(n.add(n.mul(f, .6), n.mul(doc, .4)), .36, .62), *da); d = n.tron(n.mul(n.buoc(n.z, z0 + .2, z0 + 2.2, 1, 0), .75), d, (.018, .024, .014)); vach = n.buoc(nz, .74, .90, 1, 0); m = n.tron(vach, m, d)
    return n.xong(D, m, n.sub(.90, n.mul(uot, .55)), noi=n.add(n.add(n.mul(min_, .18), n.mul(vua, .5)), n.mul(n.mul(vach, doc), 1.6)), cao=.10)
def vl_be_tong_reu(D, ten='be_tong_reu', z0=.45, mau=((.13, .125, .11), (.29, .28, .25)), cao=2.4):
    """Bê tông cũ ven biển: vệt nước dọc, gỉ rỉ, rêu và hà bám dưới mớn nước."""
    n = Nut(D, ten); vua = n.nhieu(None, .7, 6, .66); min_ = n.nhieu(None, 14., 4, .7); doc = n.nhieu(n.ghep(n.mul(n.x, 1.5), n.mul(n.y, 1.5), n.mul(n.z, .10)), 1., 5, .64); m = n.tron(n.buoc(n.add(n.mul(vua, .6), n.mul(min_, .4)), .34, .66), *mau); m = n.tron(n.mul(n.buoc(doc, .52, .74), .62), m, (.040, .038, .032)); m = n.tron(n.mul(n.mul(n.buoc(doc, .60, .70), n.buoc(vua, .50, .62)), .6), m, (.21, .085, .032)); re = n.buoc(n.add(n.z, n.mul(n.sub(n.add(n.mul(vua, .5), n.mul(doc, .5)), .5), 4.5)), z0 + .3, z0 + cao, 1, 0); m = n.tron(n.mul(re, .88), m, n.tron(n.buoc(min_, .4, .6), (.022, .036, .014), (.058, .078, .032))); ph = n.buoc(n.m_('ABSOLUTE', n.sub(n.m_('FRACT', n.mul(n.z, .8)), .5)), .485, .5); return n.xong(D, m, n.sub(.88, n.mul(re, .25)), noi=n.sub(n.add(n.mul(min_, .35), n.mul(vua, .5)), n.mul(ph, .25)), cao=.03)
def ray_tau(L, P, y0=0., k=0, kd=1, buoc=.60, gauge=.97, tv=True, ktv=1, le=None):
    """Hai thanh ray và tà vẹt bê tông trên đường P (điểm đỉnh ray giữa)."""
    P = [Vector(p) for p in P]; T_ = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]; S = [t.cross(Z).normalized() for t in T_]; U = [s.cross(t) for s, t in zip(S, T_)]; pr = [(-.045, 0), (.045, 0), (.045, -.045), (.012, -.06), (.012, -.15), (.075, -.175), (.075, -.19), (-.075, -.19), (-.075, -.175), (-.012, -.15), (-.012, -.06), (-.045, -.045)]; m = len(pr)
    for e in (-1, 1): L.raw([p + s * (e * gauge + a) + u * b for p, s, u in zip(P, S, U) for a, b in pr], [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(P) - 1) for j in range(m)] + [tuple(range(m))[::-1], tuple(range((len(P) - 1) * m, len(P) * m))], k)
    return L
def ta_vet_(L, M, k=1, kc=0, gauge=.97):
    """Một thanh tà vẹt bê tông vát, hai cặp kẹp ray; gốc tại đỉnh ray."""
    q = Luoi(); q.prism([(-.14, 0), (.14, 0), (.10, .20), (-.10, .20)], 2.7, (0, 0, -.39), Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))), .008, k, 1); [(q.box((e * gauge + s * .115, 0, -.175), (.07, .13, .035), .006, 1, None, kc), q.cyl((e * gauge + s * .12, 0, -.15), .017, .05, 'Z', 8, 0, kc)) for e in (-1, 1) for s in (-1, 1)]; return cong(L, q, M)
def cot_dien_ray(L, B, M, cao=7.4, k=0, ks=1):
    """Cột điện đường sắt: giàn thép, tay đỡ, sứ. Trả về điểm treo dây trên và dưới."""
    q = Luoi(); gian(q, (0, 0, -.4), (0, 0, cao), .36, .24, 9, .026, k); q.box((0, 0, -.1), (.7, .7, .3), .03, 1, None, k); a, b = Vector((0, -4.0, cao - 1.2)), Vector((0, -4.0, cao - 2.5)); q.tube([(0, 0, cao - .3), a], .025, 6, k); q.tube([(0, 0, cao - 2.4), a.lerp(b, .3)], .032, 6, k); q.tube([(0, 0, cao - 2.4), (0, -1.6, cao - .75)], .02, 6, k); [q.lathe([(.03, 0), (.07, .02), (.03, .04), (.07, .06), (.03, .08), (.07, .10), (.03, .12)], (0, -.18, z), '-Y', 12, ks) for z in (cao - .35, cao - 2.4)]; cong(L, q, M); return M @ a, M @ b
def vl_ba_lat(D, ten='ba_lat', mau=((.075, .070, .063), (.24, .225, .20)), co=11., ri=.35):
    """Đá ba lát: từng viên một màu, khe tối, vệt gỉ dọc ray."""
    n = Nut(D, ten); v = n.N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = co; n.K.new(n.pos, v.inputs['Vector']); w = n.N.new('ShaderNodeTexVoronoi'); w.feature = 'DISTANCE_TO_EDGE'; w.inputs['Scale'].default_value = co; n.K.new(n.pos, w.inputs['Vector']); sp = n.N.new('ShaderNodeSeparateColor'); n.K.new(v.outputs['Color'], sp.inputs[0]); m = n.tron(sp.outputs[0], *mau); lon = n.nhieu(None, .5, 5, .65); m = n.tron(n.mul(n.buoc(lon, .48, .66), ri), m, (.16, .075, .034)); khe = n.buoc(w.outputs['Distance'], .0, .16, 1, 0); m = n.tron(khe, m, (.014, .013, .012)); return n.xong(D, m, n.add(.78, n.mul(sp.outputs[1], .18)), noi=n.add(n.mul(n.buoc(w.outputs['Distance'], 0., .30), 1.), n.add(n.mul(sp.outputs[2], .55), n.mul(n.nhieu(None, 40, 3, .6), .12))), cao=.045)
