"""Bộ dựng sinh vật V2 (≤150.000 tam giác): da liền, xương, trọng số mềm, bước chân khoá theo dấu chân, clip 5 giây.
blender -b --factory-startup -P cong-cu/v2/sv/nen_sv.py -- SV-003 [--kiem | --xem]"""
import bpy, os, sys, json, math, time, resource, importlib, random, subprocess, tempfile, shutil, hashlib, numpy as np
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
for q in (HERE, HERE.parent / 'canh', HERE.parent / 'may', HERE.parent / 'dc', HERE.parent / 'vl'):
    if str(q) not in sys.path: sys.path.insert(0, str(q))
sys.dont_write_bytecode = True
import nen, bang_mau
from nen import Luoi
from than_da import *
FPS = 24; TRAN = 150000
def ban_ma(ma):
    """Dấu của mã nguồn món này: đổi mã thì khung cũ không dùng lại."""
    f = [q for q in sorted(HERE.glob('loai_*.py')) if f'def m{ma[-3:]}(' in q.read_text()] + [HERE / 'than_da.py', HERE / 'do_sv.py']; return hashlib.sha1(b''.join(q.read_bytes() for q in f)).hexdigest()[:10]

class Sinh:
    """Cả file: cảnh, sân, đèn, các con. Mở file V1 nếu có, giữ tên cũ bằng các gốc rỗng gắn xương."""
    def __init__(s, ma):
        s.ma = ma; s.d = next((ROOT / 'tai-san/SV').glob(ma + '-*')); f = s.d / f'{ma}.blend'; s.co_v1 = f.exists()
        bpy.ops.wm.open_mainfile(filepath=str(f), load_ui=False) if s.co_v1 else bpy.ops.wm.read_factory_settings(use_empty=True)
        s.sc = bpy.context.scene; s.col = bpy.data.collections.get(f'{ma}_v2') or bpy.data.collections.new(f'{ma}_v2'); s.sc.collection.children.link(s.col); s.con = []; s.cu = {}; s.xg_cu = {}
        for o in list(s.sc.objects):
            if o.type == 'ARMATURE': s.xg_cu[o.name] = {b.name: (tuple(o.matrix_world @ b.head_local), tuple(o.matrix_world @ b.tail_local)) for b in o.data.bones}
            if o.type in ('MESH', 'CURVE', 'ARMATURE', 'EMPTY') and o.name.startswith(ma): s.cu[o.name] = (tuple(o.matrix_world.translation), o.parent_bone or '')
        for o in list(s.sc.objects): bpy.data.objects.remove(o, do_unlink=True)
        for a in list(bpy.data.actions): a.use_fake_user = False
        bpy.ops.outliner.orphans_purge(do_recursive=True); s.vl = {}; s.do = {}
    def lk(s, o): s.col.objects.link(o); return o
    def don(s, ten, mau, nham=.6, kim=0., phat=0.):
        if ten not in s.vl: s.vl[ten] = bang_mau.simple(f'{s.ma}_{ten}', mau, nham, kim, phat)
        return s.vl[ten]

class Con:
    """Một con: khối cơ, xương, phụ kiện cứng (răng, vuốt, mắt), động tác."""
    def __init__(s, D, ten, k=.1, kc=.03, m=None):
        s.D = D; s.ten = ten; s.K = Khoi(); s.K.k = k; s.K.kc_ = kc; s.K.kx = kc; s.K.m = m or k * 7; s.B = {}; s.phu = []; s.chan = []; s.tq = {}; D.con.append(s); s.scale = 1.
    def xuong(s, ten, h, t, cha=None): s.B[ten] = (Vector(h), Vector(t), cha)
    def chuoi(s, ten, P, cha=None):
        """Chuỗi xương nối đuôi: tên_1…; trả danh sách."""
        T = ten if isinstance(ten, (list, tuple)) else [f'{ten}_{i + 1}' for i in range(len(P) - 1)]
        for i, n in enumerate(T): s.xuong(n, P[i], P[i + 1], cha); cha = n
        return T
    # ---- da
    def da(s, h, tam=110000, lan=5, nep=None, kw=None, ten='than', mo=8, le=1.0, san=None):
        t0 = time.monotonic(); Q = s.K.P + s.K.C; pad = s.K.k * 2 + h * 3; lo = np.min([np.minimum(q[1], q[2]) - max(q[3], q[4]) * max(1, q[5]) for q in Q], 0) - pad; hi = np.max([np.maximum(q[1], q[2]) + max(q[3], q[4]) * max(1, q[5]) for q in Q], 0) + pad
        P, Fa = luoi_net(s.K.f, lo, hi, h); P = s.K.bam(P, 2, toi=h); N = s.K.grad(P, s.K.k * .1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        if nep: P = P + N * nep(P, N)[:, None].astype(F32)
        if san is not None: P[:, 2] = np.maximum(P[:, 2], san)   # đế chân phẳng
        me = tao_me(f'{s.ten}_{ten}', P, Fa); o = s.o = s.D.lk(bpy.data.objects.new(f'{s.ten}_{ten}', me)); n0 = len(P); giam(o, tam); me = o.data; P = diem_(me); N = phap_(me); E_ = canh_(me)
        X = s.K.f(P + N * h * 3.) / (h * 3); Y = s.K.f(P + N * h * 9.) / (h * 9); tt(me, 'nghi', P); tt(me, 'hoc', lang(len(P), E_, np.clip(np.minimum(X, Y), 0, 1).astype(F32), 2)); s.P, s.N, s.E_ = P, N, E_
        # trọng số xương: gần khối cơ nào theo xương đó, rồi làm mượt qua khớp
        kw = kw or s.K.k * .55; ten_x = list(s.B); W = np.zeros((len(P), len(ten_x)), F32); Ds = []
        for q in Q: Ds.append(s.K.kc(P, q) / q[7])
        Ds = np.stack(Ds, 1); Ds -= Ds.min(1, keepdims=True); Z = np.exp(-Ds / kw)
        for j, q in enumerate(Q): W[:, ten_x.index(q[0])] += Z[:, j]
        W /= W.sum(1, keepdims=True); W = lang(len(P), E_, W, mo); I = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, I, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); s.W, s.WI = w, I
        G = [o.vertex_groups.new(name=n) for n in ten_x]
        for c in range(4):
            for b in np.unique(I[:, c]):
                J = np.nonzero((I[:, c] == b) & (w[:, c] > 0))[0]; r = np.round(w[J, c], 2)
                for v in np.unique(r): G[b].add(J[r == v].tolist(), float(v), 'ADD')
        print('DA', s.ten, 'đỉnh', n0, '->', len(P), 'giây', round(time.monotonic() - t0, 1), flush=True); return o
    def dung_xuong(s, ten='rig'):
        a = bpy.data.armatures.new(f'{s.ten}_{ten}'); r = s.rig = s.D.lk(bpy.data.objects.new(f'{s.ten}_{ten}', a)); bpy.context.view_layer.objects.active = r; bpy.ops.object.mode_set(mode='EDIT')
        for n, (h, t, c) in s.B.items():
            b = a.edit_bones.new(n); b.head, b.tail = h, t; d = (t - h).normalized(); x = Vector((1, 0, 0)); x = x if abs(d.x) < .9 else Vector((0, 0, 1)); b.align_roll(x.cross(d)); b.parent = a.edit_bones.get(c) if c else None
        bpy.ops.object.mode_set(mode='OBJECT'); r.show_in_front = True; a.display_type = 'STICK'; s.R0 = {b.name: b.matrix_local.to_3x3() for b in a.bones}
        for o in [s.o] + s.phu:
            o.parent = r; m = o.modifiers.new('xuong', 'ARMATURE'); m.object = r; m.use_deform_preserve_volume = o is s.o
        for b in r.pose.bones: b.rotation_mode = 'QUATERNION'
        return r
    def gan(s, ten, L, xg, *vl, goc=35):
        """Mảnh cứng bám hẳn một xương (hoặc danh sách xương theo đỉnh)."""
        me = bpy.data.meshes.new(f'{s.ten}_{ten}'); me.from_pydata([tuple(v) for v in L.v], [], L.f); [me.materials.append(m) for m in vl]
        for p, k in zip(me.polygons, L.k): p.material_index = min(k or 0, len(vl) - 1)
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); me.validate(); o = s.D.lk(bpy.data.objects.new(f'{s.ten}_{ten}', me)); goc and me.set_sharp_from_angle(angle=R(goc))
        if isinstance(xg, str): o.vertex_groups.new(name=xg).add(range(len(me.vertices)), 1., 'ADD')
        else: [(o.vertex_groups.get(b) or o.vertex_groups.new(name=b)).add([i], 1., 'ADD') for i, b in enumerate(xg)]
        s.phu.append(o); return o
    # ---- động tác
    def dien(s, ten, N, dang, giu=True):
        """dang(f) → (vị trí gốc, {xương: ma trận xoay thế giới D}). Ghi khoá từng khung vào action."""
        a = bpy.data.actions.new(f'{s.ten}_{ten}'); a.use_fake_user = True; B = list(s.B); q = {b: np.zeros((N, 4), F32) for b in B}; loc = {b: np.zeros((N, 3), F32) for b in B}; tl = {}; goc_ = [b for b in B if s.B[b][2] is None]; s.dau = {}
        for f in range(N):
            vt, D, *them = dang(f); H = {}
            for b in B:
                h, t, c = s.B[b]; Dp = D[c] if c else Matrix.Identity(3); D[b] = D[b] if b in D else Dp.copy(); H[b] = (H[c] + Dp @ (h - s.B[c][0])) if c else Vector(vt if not isinstance(vt, dict) else vt.get(b, h)); R0 = s.R0[b]
                q[b][f] = (R0.inverted() @ Dp.inverted() @ D[b] @ R0).to_quaternion()[:]
                if not c: loc[b][f] = (R0.inverted() @ (H[b] - h))[:]
            if them:
                for b, v in them[0].items(): loc[b][f] = (s.R0[b].inverted() @ (D[s.B[b][2]].inverted() @ Vector(v)))[:]; tl[b] = 1
            s.dau[f] = (H, D)
        x = np.arange(1, N + 1, dtype=F32)
        for b in B:
            Q = q[b]
            for f in range(1, N):
                if Q[f] @ Q[f - 1] < 0: Q[f] *= -1
            for i in range(4): s._fc(a, f'pose.bones["{b}"].rotation_quaternion', i, x, Q[:, i], b)
            if b in goc_ or b in tl: [s._fc(a, f'pose.bones["{b}"].location', i, x, loc[b][:, i], b) for i in range(3)]
        s.rig.animation_data_create(); s.rig.animation_data.action = a; return a
    @staticmethod
    def _fc(a, p, i, x, y, nhom):
        if np.ptp(y) < 1e-6: x, y = x[:1], y[:1]
        fc = a.fcurves.new(p, index=i, action_group=nhom); fc.keyframe_points.add(len(x)); co = np.empty(len(x) * 2, F32); co[0::2] = x; co[1::2] = y; fc.keyframe_points.foreach_set('co', co); fc.keyframe_points.foreach_set('interpolation', np.full(len(x), 1, np.int32)); fc.update()

class Buoc:
    """Đi trên dấu chân: pha tích phân theo nhịp, mỗi lần chạm đất là một dấu cố định nên bàn chân không trượt."""
    def __init__(s, N, nhip, sai, chong, nang, lech):
        """nhip(t) chu kỳ/giây, sai(t) mét/chu kỳ, chong = tỉ lệ thời gian chạm đất, nang = độ nhấc (m), lech = {chân: pha}."""
        s.N, s.b, s.nang, s.lech = N, chong, nang, lech; n = N * 8; t = np.arange(n + 1) / (FPS * 8); w = np.array([nhip(x) for x in t]); st = np.array([sai(x) for x in t]); dp = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2 / (FPS * 8))]); ds = np.concatenate([[0], np.cumsum(np.diff(dp) * (st[1:] + st[:-1]) / 2)]); s.dp, s.ds, s.st0, s.st1 = dp, ds, st[0], st[-1]
        s.pha = dp[::8]; s.quang = ds[::8]; s.manh = w[::8] / max(1e-6, w.max())
    def S(s, p): return s.ds[-1] + (p - s.dp[-1]) * s.st1 if p > s.dp[-1] else (p * s.st0 if p < 0 else float(np.interp(p, s.dp, s.ds)))
    def chan(s, c, f):
        """→ (quãng đường của dấu chân, độ nhấc, u trong chống hoặc −, w trong vung hoặc −)."""
        p = s.pha[f] + s.lech[c]; n = math.floor(p); u = p - n; A = s.S(n + s.b / 2 - s.lech[c]); m = lambda q: float(np.interp(q - s.lech[c], s.pha, s.manh)); s.m_ = mA = m(n + s.b / 2)   # m_: độ mạnh của bước tại dấu chân, để bề ngang hai chân không đổi khi đang chống
        if u < s.b: return A, 0., u / s.b, -1.
        w = (u - s.b) / (1 - s.b); B = s.S(n + 1 + s.b / 2 - s.lech[c]); e = w * w * (3 - 2 * w); s.m_ = mA + (m(n + 1 + s.b / 2) - mA) * e; return A + (B - A) * e, s.nang * math.sin(math.pi * w ** .85) ** 1.2, -1., w

def giai_chan(Dg, hong, chan_dat, X0, goc_ban, L=None):
    """Chân ba đoạn: háng–gối–cổ–bàn. X0 = (háng, gối, cổ, bàn) lúc nghỉ. Trả D của đùi, ống, bàn; tự nhón gót khi với không tới."""
    H0, K0, A0, T0 = X0; a, b = (K0 - H0).length, (A0 - K0).length; pol0 = K0 - H0 - (A0 - H0) * ((K0 - H0).dot(A0 - H0) / (A0 - H0).length_squared); truc = Dg @ Vector((1, 0, 0))
    for i in range(14):
        Db = Matrix.Rotation(R(goc_ban + i * 3.), 3, truc); A = chan_dat + Db @ (A0 - T0); d = (A - hong).length
        if d < (a + b) * .995: break
    d = min(d, (a + b) * .9995); d = max(d, abs(a - b) * 1.02); u = (A - hong).normalized(); pl = Dg @ pol0; pl = (pl - u * pl.dot(u)).normalized(); x = (a * a - b * b + d * d) / (2 * d); y = math.sqrt(max(0, a * a - x * x)); K = hong + u * x + pl * y; n0 = (K0 - H0).cross(A0 - H0).normalized(); n1 = (K - hong).cross(A - hong).normalized()
    return xoay_theo(K0 - H0, n0, K - hong, n1), xoay_theo(A0 - K0, n0, A - K, n1), Db, A
def goc_dui(d1, X0): v = d1 @ (X0[1] - X0[0]); return math.degrees(math.atan2(-v.y, -v.z))
def giai_gioi_han(Dg, ho, ch, X0, th, tran):
    """Như giai_chan nhưng bớt nhón gót khi đùi nhấc quá trần (tìm nhị phân nên góc vẫn liền giữa các khung)."""
    r = giai_chan(Dg, ho, ch, X0, th)
    if goc_dui(r[0], X0) <= tran: return r
    lo, hi = -34., th
    for _ in range(14):
        g = (lo + hi) / 2; r = giai_chan(Dg, ho, ch, X0, g)
        if goc_dui(r[0], X0) <= tran: lo = g
        else: hi = g
    return giai_chan(Dg, ho, ch, X0, lo)
def dang_2chan(c, bu, f, a, x):
    """Dáng hai chân mỗi khung. a: biên độ; x(t): lớp diễn {quay, gat, gam, hit, ham, chop, duoi, cui}."""
    t = f / FPS; p = bu.pha[f]; m = float(bu.manh[f]); X = dict(quay=0., gat=0., gam=0., hit=0., ham=0., chop=0., duoi=0., cui=0., rung=0., lac=0.); X.update(x(t)); s_ = math.sin; co = math.cos; tau = math.tau; g, h = X['gam'], X['hit']; D = {}; mid = p - bu.b / 2; tho = s_(tau * t * a.get('tho', .28)); B = c.B; u = a['u']
    vt = B['hip'][0] + Vector((a['sx'] * u * m * co(tau * mid), -bu.quang[f], a['sz'] * u * m * co(2 * tau * mid) * a.get('dau_z', 1) - u * (.018 * m + a.get('khuyu', 0) * m + .030 * g + .05 * X['cui']) + .004 * u * tho))
    D['hip'] = E(a['p0'] * m + 3. * h - 5 * g + 9 * X['cui'], -a['yaw'] * m * co(tau * p) - .25 * X['duoi'], a['roll'] * m * co(tau * mid)); D['spine'] = D['hip'] @ E(-1.5 * h - 3 * g + .6 * tho, a['yaw'] * .7 * m * co(tau * p) + .10 * X['quay'], -a['roll'] * .6 * m * co(tau * mid)); D['chest'] = D['spine'] @ E(-4 * h - 3 * g - .9 * tho, a['yaw'] * .7 * m * co(tau * p) + .14 * X['quay'], -a['roll'] * .5 * m * co(tau * mid)); r_ = X['rung'] * s_(tau * t * 5.2) * 2.6
    bob = a.get('gat_co', 3.) * m * co(2 * tau * mid - .5); cn = [q for q in B if q.startswith('neck_')]; cha = 'chest'
    for i, n in enumerate(cn): k = 1 / len(cn); D[n] = D[cha] @ E((bob * (1 if i == 0 else -.6) - 20 * h * (1 if i < 1 else .4) + (16 if i == 0 else 7) * g * k * 1.4 + X['gat'] * k * .6 + X['cui'] * 16 * k), X['quay'] * .52 * k + r_ * .5, X['quay'] * .10 * k); cha = n
    D['head'] = D[cha] @ E(-bob * .5 + 12 * h - 25 * g + X['gat'] * .5 - 2 * a['p0'] * m * .4 + X['lac'] * 0 - 4 * X['cui'], X['quay'] * .26 + r_, -X['quay'] * .10 + r_ * .8 + X['lac']); D['jaw'] = D['head'] @ E(a['ham_mo'] * 0 + (X['ham'] + a.get('ham_nghi', 1.5) + 1.2 * tho - a['ham_mo'])); [D.__setitem__(n, D['jaw'] @ E(-10 * g * (i + 1) * .7 + 6 * s_(tau * t * 3 + i) * g)) for i, n in enumerate(q for q in B if q.startswith('luoi_'))]
    ct = [q for q in B if q.startswith('tail_')]; cha = 'hip'
    for i, n in enumerate(ct): D[n] = D[cha] @ E((a.get('duoi_p', 0) if i == 0 else 0) + 1.8 * m * s_(2 * tau * p - i * .7) + (5 if i < 3 else 1) * g * .8 + .5 * tho, a['duoi'] * (m * s_(tau * p - .5 - i * .62) * (.6 + .25 * i) + .35 * s_(tau * t * .22 - i * .6)) + X['duoi'] * (.35 if i == 0 else 1) * (.5 + .16 * i)); cha = n
    for i, b in (('L', 0.), ('R', .5)):
        H0, K0, A0, T0 = (B[f'sau{i}_{q}'][0] for q in ('thigh', 'shin', 'foot', 'toe')); A, z, st, sw = bu.chan(i, f); ho = vt + D['hip'] @ (H0 - B['hip'][0]); hep = 1 - a.get('hep', .25) * bu.m_; ch = Vector((T0.x * hep, T0.y - A, T0.z + z * u))
        th = (a['got'] * em((st - .5) / .5) - 7 * m * (1 - em(st / .15))) if st >= 0 else (a['got'] + a['got2'] * s_(math.pi * min(1, sw * 1.6)) * (1 if sw < .625 else 0)) * (1 - em((sw - .25) / .65)) - 7 * m * em((sw - .5) / .5)
        gn = a.get('ngon', 46) * s_(math.pi * sw ** .8) if sw >= 0 else 0.; tb = B[f'sau{i}_toe'][1] - T0
        if sw >= 0: ch.z += a.get('mui', 1.45) * tb.length * (max(0, s_(R(gn))) + .10 * s_(math.pi * sw))   # ngón cụp khi vung: nâng cả bàn để mũi vuốt không cày đất
        d1, d2, d3, A1 = giai_gioi_han(D['hip'], ho, ch, (H0, K0, A0, T0), th, a.get('dui', 82.) if sw >= 0 else 999.); D[f'sau{i}_thigh'], D[f'sau{i}_shin'], D[f'sau{i}_foot'] = d1, d2, d3; D[f'sau{i}_toe'] = E(gn); c.truot.setdefault(i, []).append((f, st >= 0, math.floor(p + bu.lech[i])))
        if f'truoc{i}_thigh' in B: e = 1 if i == 'L' else -1; q = a.get('tay', 7.) * m * s_(tau * p + (0 if i == 'L' else math.pi)); D[f'truoc{i}_thigh'] = D['chest'] @ E(q + 14 * g, 0, e * 6 * g); D[f'truoc{i}_shin'] = D[f'truoc{i}_thigh'] @ E(-.8 * abs(q) - 10 * g); D[f'truoc{i}_foot'] = D[f'truoc{i}_shin'] @ E(6 * tho - 14 * g)
    if c.tq: import do_sv; [do_sv.chop(c, D, i, max(X['chop'], .35 * g)) for i in 'LR']
    return vt, D
def chuoi_mem(c, D, ten, cha, bien):
    """Chuỗi xương mềm: bien(i, n) → (gật, quay, nghiêng) từng đốt, cộng dồn từ gốc."""
    T = [b for b in c.B if b.startswith(ten + '_') and b[len(ten) + 1:].isdigit()]
    for i, b in enumerate(T): D[b] = D[cha] @ E(*bien(i, len(T))); cha = b
    return cha
def dang_4chan(c, bu, f, a, x):
    """Dáng bốn chân (hoặc nhiều hơn): c.chan = {tên: (háng, gối, cổ, chạm đất, xương mang, pha)}."""
    t = f / FPS; p = bu.pha[f]; m = float(bu.manh[f]); X = dict(quay=0., gat=0., gam=0., hit=0., ham=0., chop=0., duoi=0., cui=0., rung=0., lac=0., nang=0.); X.update(x(t)); s_ = math.sin; co = math.cos; tau = math.tau; g, h = X['gam'], X['hit']; D = {}; tho = s_(tau * t * a.get('tho', .22)); B = c.B; u = a['u']
    vt = B['hip'][0] + Vector((a['sx'] * u * m * co(tau * (p - a['b'] / 2)), -bu.quang[f], a['sz'] * u * m * co(2 * tau * p) - u * (a.get('khuyu', .02) * max(m, a.get('giu', 1.))) + .006 * u * tho + u * X['nang']))
    D['hip'] = E(a.get('p0', 0) * m + a.get('gat_than', .8) * m * s_(2 * tau * p) - a.get('ngua', 0) * g, -a['yaw'] * m * co(tau * p) - .15 * X['duoi'], a['roll'] * m * co(tau * (p - a['b'] / 2))); D['spine'] = D['hip'] @ E(-.5 * g + .5 * tho, a['yaw'] * .9 * m * co(tau * p) + .05 * X['quay'], -a['roll'] * .9 * m * co(tau * (p - a['b'] / 2))); D['chest'] = D['spine'] @ E(-1.5 * g - .5 * tho, a['yaw'] * m * co(tau * (p + .25)) + .07 * X['quay'], a['roll'] * .8 * m * co(tau * (p + .25)))
    r_ = X['rung'] * s_(tau * t * a.get('hz', 4.)) * 1.6; bob = a.get('gat_co', 1.6) * m; n_ = sum(b.startswith('neck_') for b in B); w = lambda i, n: (1. - .5 * i / max(1, n - 1)) / (.75 * n)
    cha = chuoi_mem(c, D, 'neck', 'chest', lambda i, n: (bob * s_(2 * tau * p - i * .55) * .8 + (X['cui'] * 60 - 34 * h * 0 - 46 * g) * w(i, n) * (1 if i < n * .6 else .55) + X['gat'] * w(i, n), X['quay'] * .78 * w(i, n) + r_ * .3 + .7 * s_(tau * t * .3 - i * .5), X['quay'] * .06))
    D['head'] = D[cha] @ E(-bob * .7 * s_(2 * tau * p - n_ * .55) - X['cui'] * 22 + a.get('gam_dau', 14) * g - 10 * h + X['gat'] * .3, X['quay'] * .2 + r_, X['lac'] + r_ * .5)
    if 'jaw' in B: D['jaw'] = D['head'] @ E(X['ham'] + a.get('ham_nghi', .8) + .5 * tho - a['ham_mo'])
    chuoi_mem(c, D, 'tail', 'hip', lambda i, n: (a.get('duoi_p', 0) * (i == 0) + .9 * m * s_(2 * tau * p - i * .6) + 2. * g * (i < 3) + .3 * tho, a['duoi'] * (m * s_(tau * p - .5 - i * .6) * (.5 + .22 * i) + .5 * s_(tau * t * .16 - i * .55)) + X['duoi'] * (.3 + .14 * i), 0))
    for i, (H0, K0, A0, T0, mang, lech) in c.chan.items():
        A, z, st, sw = bu.chan(i, f); bg = c.B[mang][0]; hh = None; P_ = [mang]
        while B[P_[-1]][2]: P_.append(B[P_[-1]][2])
        q = vt; pre = P_[-1]
        for b in P_[::-1][1:]: q = q + D[pre] @ (B[b][0] - B[pre][0]); pre = b
        ho = q + D[mang] @ (H0 - bg); ch = Vector((T0.x * (1 - a.get('hep', .12) * bu.m_), T0.y - A, T0.z + z * u)); go = a['got']; mu = getattr(c, 'mui', 0.)
        th = (go * em((st - .6) / .4)) if st >= 0 else (go + a.get('got2', 10.) * s_(math.pi * min(1, sw * 1.6)) * (sw < .625)) * (1 - em((sw - .3) / .6))
        if sw >= 0: ch.z += mu * max(0, s_(R(th)))
        d1, d2, d3, A1 = giai_chan(D[mang], ho, ch, (H0, K0, A0, T0), th)
        D[f'{i}_thigh'], D[f'{i}_shin'], D[f'{i}_foot'] = d1, d2, d3; c.truot.setdefault(i, []).append((f, st >= 0, math.floor(p + bu.lech[i])))
        if f'{i}_toe' in B: D[f'{i}_toe'] = E(a.get('ngon', 30) * s_(math.pi * sw ** .8) if sw >= 0 else 0.)
    if c.tq: import do_sv; [do_sv.chop(c, D, i, max(X['chop'], .25 * g)) for i in 'LR']
    return vt, D
def do_truot(c, ten, vung=True):
    """Đo quãng trượt của gốc ngón khi bàn chân chống đất, và độ lún."""
    mx = 0.; lun = 0.
    for i, Q in c.truot.items():
        T = {}
        for f, st, n in Q:
            if st: b, T0 = c.dat[i]; q = c.dau[f][0][b] + c.dau[f][1][b] @ (T0 - c.B[b][0]); T.setdefault(n, []).append(q)
        for P in T.values(): mx = max([mx] + [(Vector((a.x - P[0].x, a.y - P[0].y, 0))).length for a in P]); lun = max([lun] + [abs(a.z - c.dat[i][1].z - getattr(c, 'cao', 0.)) for a in P])
    thap = 0.; dui = 0.
    for b in [q for q in c.B if q.endswith('_thigh') and q[:3] in ('sau', 'tru', 'giu')] if vung and not hasattr(c, 'cao') else []:
        k = b[:-6]; kn = c.B[k + '_shin'][0] - c.B[b][0]; mu = k + '_toe' if k + '_toe' in c.B else k + '_foot' if k in c.dat else None
        for H, D in c.dau.values():
            v = D[b] @ kn; dui = max(dui, math.degrees(math.atan2(-v.y, -v.z))) if k[:3] == 'sau' else dui
            if mu: t0 = c.B[mu][1] + (Vector((0, -getattr(c, 'mui', 0.), 0)) if mu.endswith('foot') else Vector()); thap = min(thap, (H[mu] + D[mu] @ (t0 - c.B[mu][0])).z - t0.z)
    c.truot = {}; c.do_n = max(getattr(c, 'do_n', 0), mx); r = dict(truot_chan_mm=round(mx * 1000, 1), lech_cao_mm=round(lun * 1000, 1), **(dict(mui_ban_chan_thap_nhat_mm=round(thap * 1000, 1), dui_sau_nhac_cao_nhat_do=round(dui, 1)) if vung else {})); c.D.do[f'{c.ten[len(c.D.ma) + 1:] or "con"}_{ten}'] = r; return r

def san_quay(S_, mau=(.12, .11, .075), mau2=(.05, .06, .035), chan=(.42, .45, .42), dinh=(.16, .22, .28), nang=(48, -38, 3.2, (1, .82, .60)), bu=.55, suong=90., da=60, co=1., seed=3, moc=None):
    """Bãi đất thử: đất loang, sỏi đá, chân trời mờ sương theo khoảng cách, nắng xiên ấm và trời lạnh."""
    from khung import Nut
    sc = S_.sc; C = S_.san = bpy.data.collections.new(f'{S_.ma}_san_xem'); sc.collection.children.link(C); W = bpy.data.worlds.new(f'{S_.ma}_troi'); sc.world = W; W.use_nodes = True; N, K = W.node_tree.nodes, W.node_tree.links; N.clear(); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(tc.outputs['Generated'], sp.inputs[0]); rp = N.new('ShaderNodeValToRGB'); K.new(sp.outputs[2], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = 0., (*chan, 1); e[1].position, e[1].color = .55, (*dinh, 1); bg = N.new('ShaderNodeBackground'); K.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = bu; ou = N.new('ShaderNodeOutputWorld'); K.new(bg.outputs[0], ou.inputs[0])
    l = bpy.data.lights.new(f'{S_.ma}_nang', 'SUN'); l.energy = nang[2]; l.color = nang[3]; l.angle = R(1.4); o = bpy.data.objects.new(l.name, l); C.objects.link(o); o.rotation_euler = (R(90 - nang[0]), 0, R(nang[1])); v = bpy.data.lights.new(f'{S_.ma}_vien', 'SUN'); v.energy = nang[2] * .13; v.color = (.62, .78, 1.); v.angle = R(8); q = bpy.data.objects.new(v.name, v); C.objects.link(q); q.rotation_euler = (R(62), 0, R(nang[1] + 165)); S_.den = (o, q)
    n = Nut(S_, 'dat_san'); a = n.nhieu(None, .10 / co, 5, .6); b = n.nhieu(None, 1.3 / co, 5, .65); d = n.nhieu(None, 14 / co, 3, .7); col = n.tron(n.buoc(n.add(a, n.mul(n.sub(b, .5), .6)), .40, .62), mau2, mau); col = n.tron(n.mul(n.buoc(d, .55, .75), .5), col, tuple(x * 1.7 for x in mau)); cd = n.N.new('ShaderNodeCameraData'); mo = n.buoc(cd.outputs['View Distance'], suong * .35, suong * 1.7); m = n.xong(S_, col, .95, noi=n.add(n.mul(b, 1.), n.mul(d, .22)), cao=.10 * co); em_ = n.N.new('ShaderNodeEmission'); em_.inputs[0].default_value = (*chan, 1); em_.inputs[1].default_value = bu; mx = n.N.new('ShaderNodeMixShader'); n.K.new(mo, mx.inputs[0]); n.K.new(n.p.outputs[0], mx.inputs[1]); n.K.new(em_.outputs[0], mx.inputs[2]); ot = next(x for x in n.N if x.type == 'OUTPUT_MATERIAL'); n.K.new(mx.outputs[0], ot.inputs[0])
    me = bpy.data.meshes.new(f'{S_.ma}_dat'); k = 1500. * max(1, co); me.from_pydata([(-k, -k, 0), (k, -k, 0), (k, k, 0), (-k, k, 0)], [], [(0, 1, 2, 3)]); me.materials.append(m); C.objects.link(bpy.data.objects.new(me.name, me)); rd = random.Random(seed); da_ = []
    for j in range(4):
        L = Luoi(); L.ell((0, 0, 0), (1, 1, 1), None, 0, 12, 8); me = bpy.data.meshes.new(f'{S_.ma}_da_{j}'); from mathutils import noise as NS; me.from_pydata([tuple(v * (1 + .55 * NS.noise(v * 2.1 + Vector((j * 7, 0, 0))))) for v in map(Vector, L.v)], [], L.f); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=R(38)); da_.append(me)
    for i in range(da): r = (rd.random() ** 3 * .5 + .05) * co; o = bpy.data.objects.new(f'{S_.ma}_soi_{i}', da_[i % 4]); C.objects.link(o); y = rd.uniform(-34, 14) * co; xx = rd.choice((-1, 1)) * rd.uniform(2.2, 16) * co; o.location = (xx, y, r * .10); o.scale = (r, r * rd.uniform(.6, 1.2), r * rd.uniform(.4, .7)); o.rotation_euler = (0, 0, rd.uniform(0, 6.3))
    return C
def cat_hinh(S_, w, h, spp):
    sc = S_.sc; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .08; cy.adaptive_min_samples = 4; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transparent_max_bounces = 12; cy.transmission_bounces = 2; cy.seed = 7; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.film_transparent = False; sc.render.fps = FPS
def xong(S_, fast, anh, clip, note=None, ten_xuong=None, nguon='', them=None):
    """anh: [(tệp, {con: action}, khung, vị trí máy, điểm nhìn, ống kính)]; clip: [(tệp, {con: action}, N, máy(f) → (vị trí, nhìn, ống kính), (w, h))]."""
    out = S_.d / 'v2'; out.mkdir(exist_ok=True); sc = S_.sc; bpy.context.view_layer.update(); tr = {}; cam = bpy.data.objects.new(f'{S_.ma}_v2_camera', bpy.data.cameras.new('camera')); S_.san.objects.link(cam); sc.camera = cam; cam.data.clip_end = 4000; cam.data.clip_start = .02
    for c in S_.con: tr[c.ten] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in [c.o] + c.phu)
    P = np.concatenate([diem_(o.data) for c in S_.con for o in [c.o] + c.phu]) if all(tuple(c.rig.location) == (0, 0, 0) for c in S_.con) else np.concatenate([(np.c_[diem_(o.data), np.ones(len(o.data.vertices))] @ np.array(o.matrix_world).T)[:, :3] for c in S_.con for o in [c.o] + c.phu]); kt = [round(float(x), 2) for x in P.max(0) - P.min(0)]; day = round(float(P[:, 2].min()), 3)
    for n, (vt, xg) in S_.cu.items():   # tên bộ phận V1 đã nhập vào da liền: giữ bằng gốc rỗng bám xương gần nhất
        if bpy.data.objects.get(n) or n.endswith('_rig'): continue
        c = min(S_.con, key=lambda c: (not n.startswith(c.ten), min((Vector(vt) - (h + t) / 2).length for h, t, _ in c.B.values()))); b = min(c.B, key=lambda b: (Vector(vt) - (c.B[b][0] + c.B[b][1]) / 2).length); e = bpy.data.objects.new(n, None); S_.col.objects.link(e); e.empty_display_size = .05; e.hide_render = True; e.parent = c.rig; e.parent_type = 'BONE'; e.parent_bone = b; bpy.context.view_layer.update(); e.matrix_world = Matrix.Translation(vt)
    print('V2_SV_DO', S_.ma, tr, 'kt', kt, 'đáy', day, 'xương', {c.ten: len(c.B) for c in S_.con}, S_.do, flush=True)
    if fast and day < -.5: print('DAY', [(o.name, round(float(diem_(o.data)[:, 2].min()), 2)) for c in S_.con for o in [c.o] + c.phu], flush=True)
    if fast == 'kiem': return
    def dat(A, f, p, n, ln):
        for c, a in A.items():
            c.rig.animation_data.action = a
            for o in [c.o] + c.phu + [c.rig]: o.hide_render = False
        sc.frame_set(f); cam.location = p; cam.rotation_euler = (Vector(n) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = ln
    tm = {}; xem = os.environ.get('XEM_SV', ''); nh = Path(os.environ.get('XEM_RA', '/tmp'))
    if fast == 'xem':
        ds = [(t, A, f, p, n, l) for t, A, f, p, n, l in anh]
        for i, (tep, A, N, cm, *r) in enumerate(clip): ds += [(f'c{i}-{k}', A, 1 + k, *cm(k)) for k in range(int(os.environ.get('XEM_DAU', 0)), N, int(os.environ.get('XEM_BUOC', max(1, N // 6))))]
        ds = [d for i, d in enumerate(ds) if not xem or d[0].startswith(tuple(xem.split(',')))]; w = int(os.environ.get('XEM_W', 480)); cat_hinh(S_, w, w * 9 // 16, 6)
        for t, A, f, p, n, l in ds: dat(A, f, p, n, l); them and them(t, f); t0 = time.monotonic(); sc.render.filepath = str(nh / f'{S_.ma}-{Path(t).stem}.png'); bpy.ops.render.render(write_still=True); tm[t] = round(time.monotonic() - t0, 1)
        print('V2_XEM', S_.ma, tm, flush=True); return
    for t, A, f, p, n, l in anh: cat_hinh(S_, *((1280, 720) if t in ('preview.png', 'can-canh.png') else (960, 540)), 18); dat(A, f, p, n, l); them and them(t, f); t0 = time.monotonic(); sc.render.filepath = str(out / t); bpy.ops.render.render(write_still=True); tm[t] = round(time.monotonic() - t0, 1)
    ld = []
    for ic, (tep, A, N, cm, *r) in enumerate(clip):
        nh_ = 1 if ic == 0 else 2   # clip chính 24 khung/giây, clip phụ 12
        w, h = r[0] if r else (640, 360); cat_hinh(S_, w, h, 7); sc.render.use_persistent_data = True; tmp = Path(tempfile.gettempdir()) / f'{S_.ma}-{Path(tep).stem}-{ban_ma(S_.ma)}'; tmp.mkdir(exist_ok=True); t0 = time.monotonic()   # khung đã dựng được giữ lại, bị ngắt thì chạy tiếp
        for f in range(0, N, nh_):
            kh = tmp / f'{f // nh_:04d}.png'
            if kh.exists(): continue
            dat(A, f + 1, *cm(f)); them and them(tep, f + 1); sc.render.filepath = str(tmp / 'dang.png'); bpy.ops.render.render(write_still=True); os.replace(tmp / 'dang.png', kh)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS // nh_), '-i', str(tmp / '%04d.png'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', str(out / tep)], check=True); tm[tep] = round(time.monotonic() - t0, 1); k = [int((len(range(0, N, nh_)) - 1) * j / 3) for j in range(4)]; [shutil.copy(tmp / f'{j:04d}.png', tmp / f'b{i}.png') for i, j in enumerate(k)]; dai = S_.d / 'v2' / f'dai-{Path(tep).stem}.jpg'; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(tmp / 'b%d.png'), '-vf', 'scale=480:-1,tile=4x1', '-frames:v', '1', '-q:v', '4', str(dai)], check=True); ld.append(dai.name); shutil.rmtree(tmp)
    sc.render.use_persistent_data = False; t, A, f, p, n, l = anh[0]; dat(A, f, p, n, l); them and them(t, f); cat_hinh(S_, 1280, 720, 32); sc.render.filepath = '//preview.png'; sc.frame_start = 1; sc.frame_end = clip[0][2]; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(out / f'{S_.ma}.blend'), compress=True)
    j = dict(ma=S_.ma, cap='V2', trang_thai='Chờ QA độc lập', diem_qa=None, tam_giac=sum(tr.values()), tam_giac_tung_con=tr, gioi_han_tam_giac=TRAN, kich_thuoc_m=kt, day_z=day, xuong={c.ten: list(c.B) for c in S_.con}, dong_tac=sorted(a.name for a in bpy.data.actions if a.use_fake_user), do_chan=S_.do, tep=[a[0] for a in anh] + [c[0] for c in clip] + ld + [f'{S_.ma}.blend'], giay_render=tm, ram_dinh_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024), cong_cu=f'Blender {bpy.app.version_string}, Cycles CPU, OIDN', nguon=nguon or 'Tự dựng bằng mã: da liền từ hàm khoảng cách, vật liệu thủ tục, chuyển động tính từ dấu chân. Không dùng mẫu, ảnh hoặc dữ liệu ngoài. Người đứng làm thước tỉ lệ trong ảnh là NGUOI-001 của kho (nền MPFB, CC0).', giay_phep='Thuộc chủ dự án', cap_nhat=time.strftime('%Y-%m-%d'), loi_con_lai=note or [])
    (out / 'status.json').write_text(json.dumps(j, ensure_ascii=False, indent=2) + '\n'); print('V2_SV', S_.ma, sum(tr.values()), kt, round(sum(tm.values())), 's RAM', j['ram_dinh_mb'], flush=True)

if __name__ == '__main__':
    import nen_sv as G
    a = sys.argv[sys.argv.index('--') + 1:]; fast = 'kiem' if '--kiem' in a else 'xem' if '--xem' in a else False; BANG = {}
    for f in sorted(HERE.glob('loai_*.py')):
        m = importlib.import_module(f.stem); BANG.update({int(n[1:]): getattr(m, n) for n in dir(m) if n[0] == 'm' and n[1:].isdigit()})
    for ma in [x for x in a if x.startswith('SV-')]:
        try: random.seed(int(ma[-3:])); S_ = G.Sinh(ma); kw = BANG[int(ma[-3:])](S_); G.xong(S_, fast, **kw)
        except Exception as e:
            import traceback; traceback.print_exc(); print('V2_LOI', ma, repr(e)[:200], flush=True)
