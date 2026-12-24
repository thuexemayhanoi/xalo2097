"""Bối cảnh V2 nhóm đường phố: CANH-004 phố và toàn cảnh Thành Phố Số 9."""
import math, random, bpy
from nen import Luoi, R, Vector, Matrix
from lo_001 import arc, smooth
from lo_011 import ngoac
from bo_canh import *
import pho
from pho import Nha, thap, chu_nhat, vl_nha, vl_trong_nha

def hopn(L, n, c, a, sau, z, k=0, b=0):
    """Hộp theo hướng mặt tường: a rộng dọc tường, sau dày theo pháp tuyến n ('x+','x-','y-')."""
    return L.box(c, (sau, a, z) if n[0] == 'x' else (a, sau, z), b, 1, None, k)
def ra(n, c, s, t=0, z=0):
    """Dời điểm c ra khỏi tường s mét, dọc tường t mét, lên z mét."""
    d = {'x+': (1, 0), 'x-': (-1, 0), 'y-': (0, -1)}[n]; return Vector((c[0] + d[0] * s + (t if n[0] == 'y' else 0), c[1] + d[1] * s + (t if n[0] == 'x' else 0), c[2] + z))

class Pho:
    """Bộ gom chi tiết nhà phố: khung, kính tối, kính sáng ba màu, sắt, mái hiên, biển."""
    def __init__(s, D, rnd): s.D, s.rnd = D, rnd; s.khung, s.toi, s.sat, s.hien, s.bien, s.xanh = (Luoi() for _ in range(6)); s.tu = Luoi(); s.sang = [Luoi() for _ in range(3)]; s.chu = [Luoi() for _ in range(3)]
    def o_cua(s, n, c, w, h, sang=None, dieu_hoa=False, ban_cong=False):
        rnd = s.rnd; [hopn(s.khung, n, ra(n, c, .035, e * w / 2), .07, .10, h + .07) for e in (-1, 1)]; [hopn(s.khung, n, ra(n, c, .035, 0, e * h / 2), w + .07, .10 if e > 0 else .20, .07) for e in (-1, 1)]; hopn(s.khung, n, ra(n, c, .030, 0), .045, .05, h); hopn(s.khung, n, ra(n, c, .030, 0, h * .18), w, .05, .04); g = s.toi if sang is None else s.sang[sang]; hopn(g, n, ra(n, c, .004), w, .012, h)
        if sang is not None and rnd.random() < .6: hopn(s.toi, n, ra(n, c, .012, rnd.choice((-1, 1)) * w * .30), w * .36, .004, h * .98)
        if dieu_hoa and (lech := rnd.choice((-.1, .1))) and dieu_hoa == 1: q = ra(n, c, .22, lech, -h / 2 - .42); hopn(s.sat, n, q, .82, .34, .56, 0, .02); f = ra(n, q, .175, -.12); s.sat.lathe([(0, .004), (.20, .004), (.22, .012), (.22, 0)], f, {'x+': (1, 0, 0), 'x-': (-1, 0, 0), 'y-': (0, -1, 0)}[n], 14, 1)
        if ban_cong:
            hopn(s.khung, n, ra(n, c, .50, 0, -h / 2 - .28), w + .9, 1.0, .12, 1); P = [ra(n, c, .02, -w / 2 - .42, -h / 2 - .22), ra(n, c, .96, -w / 2 - .42, -h / 2 - .22), ra(n, c, .96, w / 2 + .42, -h / 2 - .22), ra(n, c, .02, w / 2 + .42, -h / 2 - .22)]; lan_can(s.sat, P, .95, .014, 2, .22, 0)
            if rnd.random() < .55: [s.xanh.ell(ra(n, c, .80, t, -h / 2 - .02 + rnd.uniform(0, .12)), (.16, .16, .20), None, 0, 7, 5) for t in (-.5, -.1, .35)]
            if rnd.random() < .5: [hopn(s.hien, n, ra(n, c, .70, -.4 + i * .27, h * .28 - .3), .20, .012, .52, rnd.randrange(4)) for i in range(4)]
    def nha(s, ten, x0, x1, y0, y1, h, vl, so_co=()):
        """Một căn nhà phố: x0..x1, y0..y1, cao h; mặt phố là phía gần x = 0 và mặt trông về -y."""
        D, rnd = s.D, s.rnd; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, d = x1 - x0, y1 - y0; n = 'x+' if cx < 0 else 'x-'; xm = x1 if cx < 0 else x0; e = 1 if cx < 0 else -1; L = Luoi().box((cx, cy, h / 2), (w, d, h), 0, 1); H = 3.0; T = max(1, int((h - 3.6) / H))
        for i in range(1, T + 1): z = 3.4 + (i - 1) * H; L.box((cx, cy, z), (w + .10, d + .10, .16), .01, 1, None, 1)
        [L.box((cx + a * (w / 2 - .06), cy + b * (d / 2 - .06), h / 2 + .4), (.20, .20, h + .8), .01, 1, None, 1) for a in (-1, 1) for b in (-1, 1)]; [L.box((cx, cy + b * (d / 2 - .06), h + .42), (w, .12, .84), .01, 1) for b in (-1, 1)]; [L.box((cx + a * (w / 2 - .06), cy, h + .42), (.12, d, .84), .01, 1) for a in (-1, 1)]
        D.thay(ten, L, vl, D.vl('028', .7, .4, .4, 2.0, 4)) if ten else D.them(f'nha_them_{len(D.new):03d}', L, vl, D.vl('028', .7, .4, .4, 2.0, 4))
        # mái: bồn nước, ăng ten, tấm pin
        q = (cx + rnd.uniform(-.8, .8), cy + rnd.uniform(-1, 1)); [s.sat.cyl((q[0] + a * .5, q[1] + b * .5, h + .7), .04, 1.4, 'Z', 6, 0) for a in (-1, 1) for b in (-1, 1)]; s.sat.lathe([(0, 0), (.62, 0), (.66, .08), (.66, 1.1), (.4, 1.35), (0, 1.40)], (*q, h + 1.4), 'Z', 18); s.sat.tube([(cx + 1.2 * e, cy + 1.6, h), (cx + 1.2 * e, cy + 1.6, h + 3.4)], .025, 6); [s.sat.box((cx + 1.2 * e, cy + 1.6, h + 2.4 + i * .3), (.02, 1.3 - i * .25, .02), 0, 1) for i in range(4)]
        # tầng cao: cửa sổ mặt phố
        for i in range(T):
            z = 3.4 + i * H + 1.55
            if z + .9 > h: break
            m = 2 if d < 6 else int(d / 2.3)
            for j in range(m): s.o_cua(n, (xm, y0 + d * (j + .5) / m, z), 1.15, 1.45, rnd.choice((0, 0, 0, 1, 2)) if rnd.random() < .62 else None, (rnd.random() < .38) * (1 if i else 2), rnd.random() < .34)
        # tầng trệt: cửa hàng hoặc cửa cuốn, mái hiên, biển
        mo = rnd.random() < .62; hopn(s.tu if mo and rnd.choice((1, 1, 2)) else s.sat, n, ra(n, (xm, cy, 1.45), .01), d * .78, .03, 2.5); [hopn(s.khung, n, ra(n, (xm, cy, 1.45), .05, a * d * .39), .10, .14, 2.6) for a in (-1, -.33, .33, 1)]; [hopn(s.khung, n, ra(n, (xm, cy, z), .05), d * .80, .14, .10) for z in (.22, 2.72)]
        if mo: [hopn(s.hien, n, ra(n, (xm, cy, .62), .09, rnd.uniform(-d * .3, d * .3)), rnd.uniform(.3, .7), .05, rnd.uniform(.3, .9), rnd.randrange(4)) for _ in range(5)]
        else: [hopn(s.sat, n, ra(n, (xm, cy, .3 + k * .16), .035), d * .76, .03, .035, 0) for k in range(15)]
        kh = rnd.randrange(4); g = 10; [s.hien.raw([ra(n, (xm, cy, 3.02), .02, -d * .42 + d * .84 * i / g), ra(n, (xm, cy, 3.02), .02, -d * .42 + d * .84 * (i + 1) / g), ra(n, (xm, cy, 2.62), 1.25, -d * .42 + d * .84 * (i + 1) / g), ra(n, (xm, cy, 2.62), 1.25, -d * .42 + d * .84 * i / g)], [(0, 1, 2, 3), (3, 2, 1, 0)], kh if i % 2 else 4) for i in range(g)]; [s.hien.raw([ra(n, (xm, cy, 2.62), 1.25, -d * .42 + d * .84 * i / g), ra(n, (xm, cy, 2.62), 1.25, -d * .42 + d * .84 * (i + 1) / g), ra(n, (xm, cy, 2.42), 1.26, -d * .42 + d * .84 * (i + 1) / g), ra(n, (xm, cy, 2.42), 1.26, -d * .42 + d * .84 * i / g)], [(0, 1, 2, 3), (3, 2, 1, 0)], kh if i % 2 else 4) for i in range(g)]
        if so_co:
            t, kc = so_co; hopn(s.bien, n, ra(n, (xm, cy, 3.45), .12), d * .82, .14, .62, 0, .02); chu_tuong(s.chu[kc], t, .40, 'X', xm + e * .195, cy, 3.45, e); hopn(s.chu[kc], n, ra(n, (xm, cy, 3.45), .20, 0, -.27), d * .76, .012, .022)
        s.sat.tube([ra(n, (xm, cy, .1), .07, d * .46), ra(n, (xm, cy, h), .07, d * .46)], .05, 7)
    def bien_doc(s, xm, y, z, t, kc, cao=.52):
        """Biển dọc nhô ra khỏi tường, chữ xếp từng con, trông về -y."""
        e = 1 if xm < 0 else -1; l = [c for c in t if c != ' ']; H = len(l) * cao + .3; c = (xm + e * .55, y, z); s.bien.box(c, (.74, .16, H), .03, 2, None, 0); [s.sat.box((xm + e * .10, y, z + k * H * .36), (.24, .06, .06), 0, 1) for k in (-1, 1)]; s.chu[kc].ring((c[0], y - .085, z), 1, 0, 'Y', 4) if False else [s.chu[kc].box((c[0] + a * .345, y - .083, z), (.022, .012, H - .06), 0, 1) for a in (-1, 1)]; [s.chu[kc].box((c[0], y - .083, z + a * (H / 2 - .03)), (.70, .012, .022), 0, 1) for a in (-1, 1)]
        for i, ch in enumerate(l): chu_tuong(s.chu[kc], ch, cao * .92, 'Y', y - .088, c[0], z + H / 2 - .15 - cao * (i + .5), -1)
    def xong(s):
        D = s.D; D.them('tu_kinh', s.tu, vl_trong_nha(D, 'tu_kinh', (1, .66, .36), (.24, .46, .56), 1, 1.55)); kt = D.sang('kinh_toi', (0, 0, 0), (0, 0, 0), (.018, .026, .032)); kt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .08; D.them('khung_cua', s.khung, D.paint((.13, .135, .14), (.22, .22, .22), ban=.6, xuoc=.4, gi=.35, ten='khung_cua'), D.vl('028', .7, .4, .4, 2.0, 5)); D.them('kinh_toi', s.toi, kt); [D.them(f'kinh_sang_{i}', L, vl_trong_nha(D, f'cua_sang_{i}', c, (.30, .85, 1.35), 1)) for i, (L, c) in enumerate(zip(s.sang, ((1, .60, .27), (1, .82, .58), (.45, .80, 1))))]
        D.them('sat_mat_pho', s.sat, D.paint((.20, .21, .21), (.30, .30, .29), ban=.7, xuoc=.5, gi=.6, ten='sat_ngoai'), D.tron('quat_gio', (.02, .02, .02), .8), D.vl('002', .5, .4, .5)); D.them('mai_hien', s.hien, *[D.paint(c, ban=.6, xuoc=.3, gi=0, rough=.85, coat=0, ten=f'bat_{i}') for i, c in enumerate(((.40, .10, .05), (.08, .20, .20), (.42, .27, .08), (.11, .13, .19), (.45, .43, .38)))], goc=80); D.them('bien_hieu', s.bien, D.paint((.035, .04, .045), ban=.5, xuoc=.4, gi=.3, ten='nen_bien')); D.them('cay_ban_cong', s.xanh, D.tron('la_cay', (.045, .11, .035), .7), goc=80)
        [D.them(f'chu_bien_{i}', L, D.sang(f'neon_{i}', c, (1.0, 2.6, 4.2), tuple(q * .6 for q in c), 1), goc=180) for i, (L, c) in enumerate(zip(s.chu, ((1, .36, .07), (.12, .78, 1), (1, .82, .50))))]

def c004(D):  # phố hẹp ướt mưa dưới chân thành phố: nhà phố có cửa hàng, biển sáng; đường ray trên cao; bốn quận cao tầng bật tắt đèn
    rnd = random.Random(4); P = Pho(D, rnd); W = [D.vl('029', .6, .3, .3, 2.0, 1), D.vl('030', .6, .4, .3, 1.0, 5), D.paint((.33, .27, .19), (.42, .36, .27), lot=(.25, .24, .22), ban=.75, xuoc=.3, gi=.12, rough=.9, coat=0, ten='voi_vang', tl=6), D.paint((.13, .20, .20), (.22, .29, .28), lot=(.25, .24, .22), ban=.75, xuoc=.3, gi=.12, rough=.9, coat=0, ten='voi_xanh', tl=6), D.vl('028', .75, .4, .5, 2.0, 2)]; TEN = [('SỬA XE ĐÊM', 0), ('TRẠM PIN 24 GIỜ', 1), ('TIỆM NƯỚC', 1), ('CƠM NÓNG', 0), ('HIỆU THUỐC', 1), ('RADIO CŨ', 2), ('GIẶT ỦI', 2), ('ĐỒ SẮT', 0), ('PHỤ TÙNG', 2)]
    import nen_may
    def bb(o): Q = [o.matrix_world @ v.co for v in o.data.vertices]; return [f(p[i] for p in Q) for f in (min, max) for i in range(3)]
    nha = sorted((o for o in D.v1 if 'modun_nha' in o.name), key=lambda o: o.name); BB = [bb(o) for o in nha]; k = 0
    for o, (x0, y0, _, x1, y1, h) in zip(nha, BB): gan = abs((x0 + x1) / 2) < 9; P.nha(o.name, x0, x1, y0, y1, h, W[k % 5], TEN[k % 9] if gan else ()); k += 1
    for e in (-1, 1):  # nhà chen giữa cho phố kín
        for y0, y1 in ((-22.6, -15.75), (-10.55, -6.95), (-6.85, -3.05), (2.15, 6.35), (11.7, 16.2), (16.3, 21.5)): a, b = 5.9 + rnd.uniform(0, .25), 10.1; P.nha(None, min(e * a, e * b), max(e * a, e * b), y0, y1, rnd.uniform(9.5, 19), W[k % 5], TEN[(k * 5 + 2) % 9]); k += 1
    for t, xm, y, z, kc in (('SỐ 9', -5.9, -13.25, 7.2, 0), ('TRÀ ĐÊM', 5.9, -14.0, 7.6, 1), ('PIN', -5.9, -7.1, 6.0, 1), ('CƠM', 5.9, -4.6, 6.2, 0), ('RADIO', -5.9, 3.2, 8.4, 2), ('THUỐC', 5.9, 7.6, 8.8, 1), ('NHÀ TRỌ', -5.9, 12.4, 9.5, 0), ('GIẶT', 5.9, 14.5, 6.5, 2)): P.bien_doc(xm, y, z, t, kc)
    P.xong(); O = [o for o in D.v1 if 'cua_so' in o.name]  # 215 cửa sổ V1: khung, kính sáng tối, bệ
    kh = bpy.data.materials[f'{D.ma}_khung_cua'] if f'{D.ma}_khung_cua' in bpy.data.materials else D.paint((.13, .135, .14), (.22, .22, .22), ban=.6, xuoc=.4, gi=.35, ten='khung_cua'); Mk = [bpy.data.materials[f'{D.ma}_{n}'] for n in ('cua_sang_0', 'cua_sang_1', 'cua_sang_2', 'kinh_toi')]
    for o in O: x0, y0, z0, x1, y1, z1 = bb(o); c = ((x0 + x1) / 2, y0 + .02, (z0 + z1) / 2); w, h = x1 - x0, z1 - z0; L = Luoi(); [L.box((c[0] + e * w / 2, c[1], c[2]), (.06, .08, h + .06), 0, 1) for e in (-1, 1)]; [L.box((c[0], c[1] - (.03 if e < 0 else 0), c[2] + e * h / 2), (w + .06, .08 if e > 0 else .14, .06), 0, 1) for e in (-1, 1)]; L.box((c[0], c[1], c[2]), (.03, .05, h), 0, 1); L.box((c[0], c[1] + .008, c[2]), (w, .01, h), 0, 1, None, 1); D.thay(o.name, L, kh, Mk[rnd.choice((0, 0, 1, 2)) if rnd.random() < .55 else 3])
    # mặt đường, vỉa hè, vạch, cổng phố
    nh = D.vl('027', .35, .3, .55, 1.0, 2); L = Luoi().box((0, 10, -.15), (62, 78, .30), 0, 1); D.thay('nen_pho', L, nh); L = Luoi()
    for e in (-1, 1): L.box((e * 7.75, 10, .075), (7.6, 77.8, .15), 0, 1); L.box((e * 3.88, 10, .085), (.18, 77.8, .17), .02, 1, None, 1); [L.box((e * 4.9, -28 + i * 1.2, .152), (1.75, 1.17, .012), .004, 1) for i in range(46)]
    D.them('via_he', L, D.vl('028', .7, .4, .2, 1.0, 6), D.vl('028', .8, .5, .2, 1.0, 7)); tr = D.paint((.50, .48, .42), ban=.7, xuoc=.75, gi=0, rough=.7, coat=0, ten='vach_son'); [D.thay(o.name, (lambda b: Luoi().box(((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, .003), (.14, 1.45, .006), 0, 1))(bb(o)), tr) for o in D.v1 if 'vach_duong' in o.name]; L = Luoi(); [L.box((-3.0 + i * .75, -14.2, .003), (.42, 2.6, .006), 0, 1) for i in range(9)]; [L.box((0, y, .003), (.14, 1.45, .006), 0, 1) for y in range(16, 48, 3)]; D.them('vach_qua_duong', L, tr)
    cam = D.vl('004', .6, .6, .5); th = D.vl('002', .6, .5, .5)
    for i, e in enumerate((-1, 1)): L = Luoi().box((e * 4.8, -10, 2.45), (.34, .34, 4.9), .03, 2); L.box((e * 4.8, -10, .22), (.62, .62, .44), .04, 2, None, 1); L.box((e * 4.8, -10, 4.75), (.50, .50, .10), .02, 1, None, 1); [L.box((e * 4.8, -10.18, .8 + j * .16), (.20, .02, .08), 0, 1, (0, 35, 0), 1) for j in range(6)]; D.thay(ngoac(D, 'cong', i), L, th, cam)
    L = Luoi().box((0, -10, 4.9), (9.9, .34, .74), .03, 2); [L.box((0, -10, 4.9 + e * .42), (9.94, .42, .07), .01, 1, None, 1) for e in (-1, 1)]; [L.hexb((x, -10.175, 4.9 + e * .29), .03, .02, (0, -1, 0), 1) for x in (-4.7, -2.4, 2.4, 4.7) for e in (-1, 1)]; [dan(L, (e * 4.75, -10, 4.0), (e * 3.9, -10, 4.55), .10, .10, 1, .2, .01) for e in (-1, 1)]; D.thay('bien_pho', L, D.paint((.04, .05, .055), ban=.5, xuoc=.5, gi=.5, ten='nen_cong'), cam); L = Luoi(); chu_tuong(L, 'THÀNH PHỐ SỐ 9 • 2097', .44, 'Y', -10.18, 0, 4.9, -1); D.thay('chu', L, D.sang('chu_cong', (1, .52, .14), (1.5, 2.8, 4.2), (.6, .5, .3), 1), goc=180)
    L = Luoi(); [day_vong(L, (-5.9, y, z), (5.9, y + rnd.uniform(-2, 2), z + rnd.uniform(-1, 1)), rnd.uniform(.3, .8), rnd.choice((.012, .018, .03))) for y, z in ((-17, 7.6), (-12.8, 8.6), (-8, 6.9), (-7.4, 7.3), (-1, 8.2), (3.6, 7.2), (4.4, 9.4), (9, 8.5), (14, 9.8))]; [day_vong(L, (e * 5.4, -22, 6.6), (e * 5.4, 0, 6.4), .5, .02) for e in (-1, 1)]; D.them('day_dien', L, D.vl('017', .5, .4, 0))
    # đồ đường phố từ kho
    for ma, x, y, rz in (('DAOCU-082', -4.35, -19, 90), ('DAOCU-082', 4.35, -12.5, -90), ('DAOCU-082', -4.35, -4, 90), ('DAOCU-082', 4.35, 4.5, -90), ('DAOCU-082', -4.35, 12, 90), ('DAOCU-082', 4.35, 19.5, -90), ('DAOCU-082', -4.35, 30, 90), ('DAOCU-076', 4.25, -12.0, 0), ('DAOCU-085', 5.35, -7.4, -90), ('DAOCU-086', -5.3, -9.2, 90), ('DAOCU-086', -5.3, -8.4, 80), ('DAOCU-087', 5.2, 1.2, -90), ('DAOCU-083', -4.45, .8, 90), ('DAOCU-093', 2.7, 6.5, 8), ('DAOCU-094', -2.75, -7.0, 174), ('DAOCU-091', .9, -13.2, 0), ('DAOCU-088', 3.2, -10.6, 0), ('DAOCU-088', 3.35, -8.9, 20), ('DAOCU-092', -5.4, -13.4, 78), ('DAOCU-081', -4.3, -11.4, 90), ('DAOCU-079', 1.4, 14.6, 5)): D.dat(ma, (x, y, .15 if abs(x) > 3.9 else 0), rz)
    # đường ray trên cao và đoàn tàu
    bt = D.vl('028', .7, .4, .5, 3.0, 8); L = Luoi(); L.box((0, 27, 12.6), (240, 3.4, 1.1), .1, 1); [L.box((0, 27 + e * 1.55, 13.4), (240, .22, .55), .02, 1) for e in (-1, 1)]; [(L.box((x, 27, 6), (1.5, 1.7, 12), .15, 1), L.box((x, 27, 11.6), (2.2, 4.4, 1.0), .2, 1)) for x in (-92, -66, -40, -14.5, 14.5, 40, 66, 92)]; D.them('duong_ray_cao', L, bt); L, S = Luoi(), Luoi(); [L.raw([(x0 + 13.6 * u, 27 + y, 15.4 + z) for u in (0, 1) for y, z in [(1.35 * math.copysign(abs(math.cos(a)) ** .45, math.cos(a)), 1.45 * math.copysign(abs(math.sin(a)) ** .45, math.sin(a))) for a in [math.tau * i / 20 for i in range(20)]]], [(i, (i + 1) % 20, 20 + (i + 1) % 20, 20 + i) for i in range(20)] + [tuple(range(20)), tuple(range(20, 40))]) for x0 in (-30, -16, -2, 12)]; [S.box((x0 + 1.4 + i * 1.55, 27 - 1.352, 15.75), (1.15, .02, .85), 0, 1) for x0 in (-30, -16, -2, 12) for i in range(8)]; D.them('doan_tau', L, D.vl('006', .5, .4, .2, 1.5)); D.them('cua_tau', S, D.sang('den_tau', (.62, .84, 1), (.4, 1.3, 2.2), (.05, .07, .08)))
    # toàn cảnh: 370 khối V1 thành khu cao tầng thật cỡ, chia bốn quận
    mt = vl_nha(D, (.0, .62, 1.05), (.2, .30, .36)); mai = D.vl('028', .7, .4, .4, 4.0, 9); th2 = D.paint((.10, .11, .12), ban=.6, xuoc=.3, gi=.5, ten='thep_mai'); bao = D.sang('den_bao', (1, .10, .02), (.8, 2.2, 4)); lanh = D.sang('den_hieu', (.12, .62, 1), (.4, 1.6, 2.6)); MM = (mt, mai, th2, bao, lanh); du = D.tron('duong_xa', (.035, .037, .040), .55); xe1, xe2 = D.sang('dong_xe_vang', (1, .72, .38), (.0, 2, 7)), D.sang('dong_xe_do', (1, .10, .04), (.0, 1.4, 5)); f = lambda x, y, z: (x * 13, 98 + (y + 4) * 13, z * 13.5); qn = lambda x, y: (1 if x > 0 else 0) + (2 if y > 290 else 0)
    for o in [o for o in D.v1 if 'Mesh_' in o.name]:
        x0, y0, z0, x1, y1, z1 = bb(o); A, B = f(x0, y0, z0), f(x1, y1, z1); cx, cy = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2; w, d = B[0] - A[0], B[1] - A[1]; r_ = random.Random(o.name)
        if 'Mesh_11' in o.name:
            L = Luoi().box((cx, cy, .02), (w, d, .10), 0, 1); dai = w > d
            for e in (-1, 1): [L.box((cx + (t if dai else e * w * .22), cy + (e * d * .22 if dai else t), .5), ((r_.uniform(1, 3), .5, .5) if dai else (.5, r_.uniform(1, 3), .5)), 0, 1, None, 1 if e > 0 else 2) for t in [r_.uniform(-.48, .48) * max(w, d) for _ in range(5)]]
            D.thay(o.name, L, du, xe1, xe2)
        elif 'Mesh_10' in o.name: N = Nha(); z = A[2]; N.hop((cx, cy, z + .8), (w * .22, d * .22, 1.6), 1); N.hop((cx + w * .12, cy, z + 1.0), (w * .10, d * .12, 2.0), 2); N.dat(D, o.name, MM, True)
        else: N = Nha(); thap(N, cx, cy, w * .92, d * .92, B[2], r_, qn(cx, cy)); N.dat(D, o.name, MM, True)
    for q in range(4):  # khu giữa và chân trời
        N = Nha(); r_ = random.Random(40 + q); e = 1 if q % 2 else -1
        if q < 2:
            for i in range(5):
                for j in range(9):
                    x, y = e * (30 + i * 27 + r_.uniform(-3, 3)), -52 + j * 26 + r_.uniform(-3, 3)
                    if r_.random() < .92: thap(N, x, y, r_.uniform(13, 19), r_.uniform(13, 19), r_.uniform(22, 60) + i * 7, r_, q)
        else:
            for i in range(34): a = r_.uniform(.0, 1.0); y = r_.uniform(650, 1500); thap(N, e * (a * 900 + 20), y, r_.uniform(30, 60), r_.uniform(30, 60), r_.uniform(80, 210) * (1.5 if r_.random() < .15 else 1), r_, q)
        N.dat(D, f'khu_quan_{q + 1}', MM)
    N = Nha(); thap(N, 14, 560, 62, 62, 330, random.Random(9), 2, 0, 2); N.dat(D, 'thap_trung_tam', MM); D.them('nen_xa', Luoi().box((0, 700, -.45), (3000, 2400, .20), 0, 1), du)
    D.man_suong('suong_1', (0, 88, -5), 1200, 70, ((.62, .68, .74), (.72, .36, .24), (.050, .070, .125)), (.30, .42, .40)); D.man_suong('suong_2', (0, 300, -5), 2200, 150, ((.66, .72, .78), (.80, .42, .27), (.065, .085, .150)), (.45, .52, .48)); D.man_suong('suong_3', (0, 625, -5), 3200, 260, ((.70, .75, .80), (.88, .50, .32), (.080, .100, .170)), (.62, .66, .60))
    D.den('nang_ngay', 'SUN', (0, 0, 60), (4.2, 0, 0), (1, .92, .80), 1.2, Vector((-.34, .62, -.80)) + Vector((0, 0, 60))); D.den('nang_chieu', 'SUN', (0, 0, 60), (0, 2.6, 0), (1, .46, .20), 1.5, Vector((-.86, .34, -.30)) + Vector((0, 0, 60))); D.den('trang', 'SUN', (0, 0, 60), (0, 0, .10), (.50, .66, 1), 2, Vector((.5, .3, -.8)) + Vector((0, 0, 60)))
    for i, (x, y) in enumerate(((-2.6, -19), (2.6, -12.5), (-2.6, -4), (2.6, 4.5), (-2.6, 12), (2.6, 19.5), (-2.6, 30))): D.den(f'den_duong_{i}', 'SPOT', (x, y, 7.0), (0, 220, 420), (1, .70, .36), .25, (x * .6, y, 0), quan=1, spot_size=2.0, spot_blend=.7)
    for i, (x, y, z, c, g) in enumerate(((-4.6, -13.4, 6.8, (1, .42, .12), 150), (4.6, -14.2, 7.2, (.20, .80, 1), 170), (-4.6, -6.8, 5.8, (.20, .80, 1), 120), (4.6, 7.4, 8.2, (.20, .80, 1), 150), (-4.6, 3.0, 8.0, (1, .80, .50), 110), (0, -10.5, 4.4, (1, .55, .18), 60))): D.den(f'neon_{i}', 'AREA', (x, y - .3, z), (0, g * .5, g), c, (.8, 2.4), (x * .2, y - 3, 1.2), quan=1)
    D.troi(((.66, .72, .78), (.95, .50, .26), (.060, .055, .080)), ((.28, .42, .60), (.16, .17, .30), (.006, .010, .026)), (1.25, .55, 1.0))
    D.duong([(-1.0, -26, 1.7), (-.6, -19, 1.8), (.2, -11, 2.6), (.4, -4, 5.5)], [(.4, 0, 4.2), (.4, 6, 5), (.3, 20, 8), (3, 120, 24)], 24)
    return dict(goc=[((-1.35, -25.2, 1.65), (.55, 4, 5.2), 24, 3), ((46, -78, 78), (-8, 170, 22), 27, 2), ((2.9, -17.6, 1.6), (-5.6, -7.2, 3.3), 26, 1), ((-1.35, -25.2, 1.65), (.55, 4, 5.2), 24, 1), ((-1.35, -25.2, 1.65), (.55, 4, 5.2), 24, 3, (1,)), ((46, -78, 78), (-8, 170, 22), 27, 3, (2, 3))], phoi3=(.95, .95, .62), note='goc-05 tắt quận 1, goc-06 tắt quận 2 và 3. Bật tắt đèn từng quận: Scene["quan_1"]..["quan_4"] = 1 hoặc 0. Khối V1 Mesh_* giữ tên và gốc, lưới mới đặt đúng cỡ thật cách phố 100 đến 600 m')
