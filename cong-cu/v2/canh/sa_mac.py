"""Bộ dựng chung cho bối cảnh mùa cát đỏ: cát gợn gió, núi bàn phân tầng, bụi khô, màn bụi."""
from bang import *
from bang import _N

def vl_cat(D, ten='cat', mau=((.31, .175, .095), (.56, .36, .205)), gon=1.0, tl=1.0, soi=.35):
    """Cát khô: gợn sóng theo gió, mảng đậm nhạt, sỏi nhỏ; tl = cỡ gợn."""
    n = Nut(D, ten); lon = n.nhieu(None, .045, 5, .55); vua = n.nhieu(None, .55, 6, .62); min_ = n.nhieu(None, 34, 3, .7); w = n.mul(n.sub(n.nhieu(None, .16, 3, .5), .5), 5.); g = n.N.new('ShaderNodeNewGeometry'); q = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], q.inputs[0]); phang = n.buoc(q.outputs[2], .80, .97)
    s = n.m_('SINE', n.mul(n.add(n.add(n.mul(n.x, .55), n.mul(n.y, 1.0)), w), 9. / tl)); s = n.mul(n.add(n.mul(s, .5), .5), n.mul(n.buoc(lon, .44, .66), n.buoc(vua, .30, .62))); f = n.buoc(n.add(n.add(n.mul(lon, .55), n.mul(vua, .35)), n.mul(s, .045)), .36, .66); m = n.tron(f, *mau); da = n.gt(n.nhieu(None, 6.5, 2, .5), .76 - .06 * soi); m = n.tron(n.mul(da, soi), m, tuple(c * .42 for c in mau[0])); m = n.tron(n.mul(n.sub(1., phang), .35), m, mau[0])
    r = n.xong(D, m, n.add(.80, n.mul(min_, .15)), noi=n.add(n.add(n.mul(n.mul(s, phang), .55 * gon), n.mul(vua, .9)), n.add(n.mul(min_, .05), n.mul(da, .12))), cao=.055); n.p.inputs['Specular IOR Level'].default_value = .2; return r

def vl_da_do(D, ten='da_do', mau=((.115, .040, .024), (.33, .135, .068), (.50, .27, .15)), day=5.0):
    """Đá trầm tích đỏ: vỉa ngang đậm nhạt uốn nhẹ, vệt nước chảy dọc, cát đọng trên mặt nằm."""
    n = Nut(D, ten); lon = n.nhieu(None, .03, 5, .6); vua = n.nhieu(None, .32, 7, .64); z = n.add(n.z, n.mul(n.sub(lon, .5), 9.)); v1 = n.nhieu(n.ghep(n.mul(n.x, .012), n.mul(n.y, .012), n.mul(z, 1 / day)), 1., 6, .66); doc = n.nhieu(n.ghep(n.mul(n.x, .45), n.mul(n.y, .45), n.mul(n.z, .04)), 1., 5, .6); f = n.add(n.mul(v1, .70), n.mul(vua, .30)); m = n.dai(f, [(.30, mau[0]), (.46, mau[1]), (.56, mau[0]), (.64, mau[2]), (.78, mau[1])]); m = n.tron(n.mul(n.buoc(doc, .55, .75), .45), m, tuple(c * .55 for c in mau[0])); g = n.N.new('ShaderNodeNewGeometry'); q = n.N.new('ShaderNodeSeparateXYZ'); n.K.new(g.outputs['Normal'], q.inputs[0]); m = n.tron(n.buoc(n.add(q.outputs[2], n.mul(n.sub(vua, .5), .5)), .62, .86), m, (.46, .25, .125))
    return n.xong(D, m, .88, noi=n.add(n.mul(v1, 2.2), n.add(n.mul(vua, 1.3), n.mul(doc, .7))), cao=.55)

def nui_ban(L, c, r, h, seed, k=0, nu=72, nv=22, keo=(1., 1.), talus=.42):
    """Núi mặt bàn: sườn đá vụn thoải, vách đứng có rãnh, mặt trên phẳng lượn. r bán kính mặt trên."""
    o = Vector((seed * 3.1, seed * 7.7, 0)); c = Vector(c)
    P = [(1.95, -.04), (1.62, .10), (1.36, .24), (1.17, talus - .02), (1.10, talus), (1.075, .58), (1.055, .60), (1.04, .80), (1.0, .955), (.96, 1.0), (.60, 1.02), (0.001, 1.03)]
    def f(u, v):
        a = math.tau * u; t = v * (len(P) - 1); i = min(int(t), len(P) - 2); q = t - i; rr = P[i][0] * (1 - q) + P[i + 1][0] * q; z = P[i][1] * (1 - q) + P[i + 1][1] * q; d = Vector((math.cos(a), math.sin(a), 0)); vach = max(0, min(1, (z - talus * .6) / .15)) * (rr > .5); g = 1 + .34 * _N.noise(d * 1.1 + o) + .16 * _N.noise(d * 2.7 + o) + vach * (.085 * _N.noise(d * 8 + o + Vector((0, 0, z * 1.5))) - .05 * abs(_N.noise(d * 19 + o)) + .022 * math.sin(z * 34)) + (1 - vach) * .10 * _N.noise(d * 5 + o + Vector((0, 0, z * 4))); return c + Vector((d.x * r * rr * g * keo[0], d.y * r * rr * g * keo[1], h * (z + (.03 * _N.noise(Vector((d.x * rr * 3, d.y * rr * 3, seed))) if z > .9 else 0))))
    L.grid(nu, nv, f, k, closeu=True); return L

def bui_kho(L, c, r, seed, k=0):
    """Bụi cây khô: cành mảnh toả từ gốc, chia hai lần."""
    q = random.Random(seed); c = Vector(c)
    for _ in range(q.randint(9, 15)):
        a, e = q.uniform(0, math.tau), q.uniform(.35, 1.25); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = c + d * r * q.uniform(.45, .65); L.tube([c, p], .012 * r + .003, 4, k)
        for _ in range(3): d2 = (d + Vector((q.gauss(0, .45), q.gauss(0, .45), q.gauss(.1, .35)))).normalized(); L.tube([p, p + d2 * r * q.uniform(.25, .5)], .006 * r + .002, 3, k)
    return L

def khi_cat(D, nang=((-.46, .50, -.70), (-.82, .42, -.17), (.45, .35, -.7)), manh=(1, 1, 1), troi=(1, 1, 1), sao=1.0): khi(D, 'cat', nang, manh, troi, sao)

def man_bui(D, ds, rong=900, ten='man_bui', mau=((.80, .58, .39), (.80, .37, .17), (.080, .056, .068))):
    """Màn bụi xa: ds = [(y, cao, đậm)]."""
    [D.man_suong(f'{ten}_{i}', (0, y, -1), rong, h, mau, (k,) * 3) for i, (y, h, k) in enumerate(ds)]

def nhan_cat(D, ten, nen, tam, ban, n, mat, seed=1, co=((1.2, 4.6), (.5, 1.6), (.08, .34)), goc_=24, tranh=lambda x, y: False):
    """Đụn cát nhỏ gió dồn rải ngẫu nhiên."""
    q = random.Random(seed); L = Luoi(); i = 0
    while i < n:
        x, y = tam[0] + q.uniform(-1, 1) * ban[0], tam[1] + q.uniform(-1, 1) * ban[1]
        i += 1
        if not tranh(x, y): dun_tuyet(L, (x, y, nen(x, y) - .03), (q.uniform(*co[0]), q.uniform(*co[1]), q.uniform(*co[2])), i + seed * 50, goc_ + q.uniform(-12, 12), 0, 14)
    return D.them(ten, L, mat, goc=180)
