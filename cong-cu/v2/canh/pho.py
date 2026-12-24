"""Bộ dựng phố Thành Phố Số 9: khối nhà cao tầng, nhà phố, vật liệu mặt tiền có đèn cửa sổ bật tắt theo bốn quận."""
import bpy, math, random
import numpy as np
from nen import Luoi, R, Vector, Matrix
from lo_001 import arc, smooth
import nut

def vl_nha(D, gia=(.0, 2.2, 5.5), ti=(.25, .55, .62), ten='mat_tien', tl=1.0, kinh=1.0):
    """Mặt tiền: đọc VL_uv (mét) và thuộc tính nha = (hạt giống, kiểu, quận, tông). Kiểu: 0 băng ngang, 1 ô cửa rời, 2 vách kính, 3 tường ít cửa."""
    for q in range(1, 5):
        if f'quan_{q}' not in D.sc: D.sc[f'quan_{q}'] = 1.0; D.sc.id_properties_ui(f'quan_{q}').update(min=0.0, max=1.0, description=f'đèn cửa sổ quận {q}: 1 bật, 0 tắt')
    s = nut.Shader('pho_nha_' + ten, [('Den', 1, 0, 100), ('Ti_sang', .5, 0, 1), ('Q1', 1, 0, 1), ('Q2', 1, 0, 1), ('Q3', 1, 0, 1), ('Q4', 1, 0, 1), ('Do_ban', .5, 0, 1), ('Do_xuoc', 0, 0, 1), ('Do_gi', .3, 0, 1), ('Ti_le', tl, .1, 100), ('Hat_giong', 0, 0, 100)]); p = s.p
    at = s.node('ShaderNodeAttribute', attribute_name='nha'); sd, kieu, quan = s.sep(at.outputs['Color']); tong = at.outputs['Alpha']; u, vv, _ = s.sep(s.UV); K = [s.mul(s.m('GREATER_THAN', kieu, i / 4 - .05), s.m('LESS_THAN', kieu, i / 4 + .05)) for i in range(4)]; ran = s.white(s.cmb(sd, 3.0, 7.0), True); r1, r2, r3 = s.sep(ran)
    H = s.add(3.2, s.mul(r1, .5)); W = s.add(s.mul(K[0], 1.5), s.mul(K[1], s.add(2.1, s.mul(r2, .9))), s.mul(K[2], 1.35), s.mul(K[3], 4.6)); a = s.m('DIVIDE', u, W); b = s.m('DIVIDE', vv, H); ia, ib = s.m('FLOOR', a), s.m('FLOOR', b); fa, fb = s.m('FRACT', a), s.m('FRACT', b)
    mg = s.add(s.mul(K[0], .035), s.mul(K[1], .20), s.mul(K[2], .025), s.mul(K[3], .30)); lo = s.add(s.mul(K[0], .30), s.mul(K[1], .26), s.mul(K[2], .10), s.mul(K[3], .42)); hi = s.add(s.mul(K[0], .86), s.mul(K[1], .84), s.mul(K[2], .985), s.mul(K[3], .78))
    win = s.mul(s.m('GREATER_THAN', fa, mg), s.m('LESS_THAN', fa, s.inv(mg)), s.m('GREATER_THAN', fb, lo), s.m('LESS_THAN', fb, hi)); wh = s.white(s.cmb(ia, ib, s.mul(sd, 97)), True); w1, w2, w3 = s.sep(wh); blank = s.mul(K[3], s.m('GREATER_THAN', w3, .45)); win = s.mul(win, s.inv(blank))
    tang = s.white(s.cmb(s.m('FLOOR', s.mul(ia, .25)), ib, s.mul(sd, 31))); lit = s.m('LESS_THAN', s.add(s.mul(w1, .72), s.mul(tang, .28)), s.mul(p['Ti_sang'], s.add(.55, s.mul(r3, .8)), s.sub(1.0, s.mul(K[2], 1.0 - kinh)))); y = s.m('DIVIDE', s.sub(fb, lo), s.sub(hi, lo)); rem = s.m('GREATER_THAN', s.add(y, s.mul(w2, 1.7)), 1.55); trong = s.mul(s.add(.35, s.mul(y, .8)), s.sub(1.0, s.mul(rem, .55))); do = s.mul(s.m('GREATER_THAN', s.add(s.noise(s.cmb(s.mul(fa, 3.0), s.mul(fb, 4.0), s.mul(w1, 40)), 1.7, 2)), .48), .35); trong = s.mul(trong, s.sub(1.0, s.mul(do, s.m('LESS_THAN', y, .55))))
    mau = s.ramp(w3, [(0, (1, .50, .18)), (.45, (1, .66, .34)), (.72, (1, .82, .60)), (.86, (.62, .84, 1)), (1, (.40, .72, 1))]); mau = s.mixc(s.mul(K[2], .45), mau, (.70, .86, 1))
    sw = s.add(*[s.mul(p[f'Q{i + 1}'], s.m('GREATER_THAN', quan, i / 4 - .05), s.m('LESS_THAN', quan, i / 4 + .05)) for i in range(4)])
    st = s.noise(s.vm(s.raw, (.55, .55, .045)), 1.0, 6, .66); lon = s.noise(s.raw, .11, 5, .6); hat = s.noise(s.raw, 2.4, 5, .65); go = s.rng(s.m('ABSOLUTE', s.sub(fb, .0)), .0, .055, 1, 0); base = s.ramp(tong, [(0, (.075, .080, .088)), (.3, (.135, .132, .126)), (.55, (.215, .195, .165)), (.75, (.165, .105, .075)), (1, (.30, .30, .295))]); base = s.bright(base, s.mul(s.rng(st, .30, .70, s.sub(1.0, s.mul(p['Do_ban'], .75)), 1.10), s.rng(hat, .3, .7, .88, 1.08), s.rng(lon, .35, .65, .82, 1.1))); base = s.bright(base, s.mixf(s.mul(go, s.inv(K[2])), 1.0, .62)); base = s.mixc(s.mul(s.rng(st, .60, .78), p['Do_gi'], .55), base, (.16, .075, .035))
    kin = s.mixc(w2, (.012, .018, .024), (.040, .055, .064)); col = s.mixc(win, base, kin); n = s.bump(s.mul(win, -1.0), .06); em = s.mul(win, lit, trong, sw, p['Den'], s.add(.55, s.mul(w2, .9)), s.sub(1.0, s.mul(K[2], (1.0 - kinh) * .8)))
    g = s.out(color=col, rough=s.mixf(win, s.rng(hat, .3, .7, .68, .88), s.add(.06, s.mul(w1, .12))), metal=0.0, normal=n, spec=s.mixf(win, .35, .8), emit=mau, emit_s=em); m = bpy.data.materials.new(f'{D.ma}_{ten}'); nut.attach(m, g, dict(Den=gia[0], Ti_sang=ti[0], Do_ban=.55, Do_gi=.35), (.12, .115, .11)); D.muc(m.node_tree, 'nodes["THONG_SO"].inputs["Den"].default_value', gia); D.muc(m.node_tree, 'nodes["THONG_SO"].inputs["Ti_sang"].default_value', ti)
    for i in range(4):
        d = m.node_tree.driver_add(f'nodes["THONG_SO"].inputs["Q{i + 1}"].default_value').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'q'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = D.sc; v.targets[0].data_path = f'["quan_{i + 1}"]'; d.expression = 'q'
    return m

def vl_trong_nha(D, ten, col, gia, quan=0, bay=1.0):
    """Kính nhìn vào trong phòng sáng đèn: trần sáng, kệ và đồ in bóng, rèm từng ô; toạ độ theo mét nên khung nào cũng khác nhau."""
    m = D.sang(ten, col, gia, (.03, .032, .034), quan); nt = m.node_tree; N, K = nt.nodes, nt.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .12
    def nd(t, **k): n = N.new(t); [setattr(n, a, v) for a, v in k.items()]; return n
    def mt(op, a, c=None):
        n = nd('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: K.new(v, n.inputs[i])
        return n.outputs[0]
    def rnd(a, c, k):
        q = nd('ShaderNodeCombineXYZ'); K.new(a, q.inputs[0]); K.new(c, q.inputs[1]); q.inputs[2].default_value = k; w = nd('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); K.new(q.outputs[0], w.inputs[0]); return w.outputs[0]
    g = nd('ShaderNodeNewGeometry'); sp = nd('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], sp.inputs[0]); u = mt('ADD', sp.outputs[0], sp.outputs[1]); z = sp.outputs[2]
    tang = mt('DIVIDE', z, .46); it, ft = mt('FLOOR', tang), mt('FRACT', tang); mon = mt('DIVIDE', u, .15); im, fm = mt('FLOOR', mon), mt('FRACT', mon); h = rnd(im, it, 1.3); do = mt('MULTIPLY', mt('LESS_THAN', ft, mt('MULTIPLY', h, .82)), mt('GREATER_THAN', fm, .10)); ke = mt('LESS_THAN', ft, .07); vung = mt('GREATER_THAN', rnd(mt('FLOOR', mt('DIVIDE', u, 1.25)), mt('FLOOR', mt('DIVIDE', z, 3.0)), 4.1), 1 - .62 * bay); toi = mt('MULTIPLY', mt('MAXIMUM', do, ke), vung)
    nz = nd('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 3; K.new(g.outputs['Position'], nz.inputs['Vector']); nen = mt('ADD', .25, mt('MULTIPLY', nz.outputs[0], 1.1)); sac = mt('ADD', .10, mt('MULTIPLY', rnd(im, it, 7.7), .38)); he = mt('ADD', mt('MULTIPLY', mt('SUBTRACT', 1.0, toi), nen), mt('MULTIPLY', toi, sac))
    k = nd('ShaderNodeMath', operation='MULTIPLY'); k.name = 'manh'; k.inputs[1].default_value = gia[0]; K.new(he, k.inputs[0]); K.new(k.outputs[0], b.inputs['Emission Strength'])
    for d in list(nt.animation_data.drivers) if nt.animation_data else []: nt.driver_remove(d.data_path)
    D.muc(nt, 'nodes["manh"].inputs[1].default_value', gia, quan=quan); return m

class Nha:
    """Gom nhiều khối nhà vào một lưới, giữ toạ độ mặt tiền và thuộc tính từng khối. k = 0 mặt tiền, 1 bê tông mái, 2 thép, 3 đèn hiệu ấm, 4 đèn hiệu lạnh."""
    def __init__(s): s.v, s.f, s.k, s.uv, s.a = [], [], [], [], []
    def mat(s, P, k=0, uv=None, a=(0, 0, 0, .3)): i = len(s.v); s.v += [Vector(p) for p in P]; s.f.append(tuple(range(i, i + len(P)))); s.k.append(k); s.uv.append(uv or [(0, 0)] * len(P)); s.a.append(a)
    def khoi(s, P, z0, z1, a, k=0, nap=1, u0=0.0):
        """Khối lăng trụ đáy đa giác P (ngược kim đồng hồ), mặt bên có uv mét liên tục."""
        n = len(P); u = u0
        for i in range(n):
            p, q = P[i], P[(i + 1) % n]; l = math.hypot(q[0] - p[0], q[1] - p[1]); s.mat([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], k, [(u, z0), (u + l, z0), (u + l, z1), (u, z1)], a); u += round(l / 1.35) * 1.35 + 27
        if nap is not None: s.mat([(*p, z1) for p in P], nap, None, a)
    def hop(s, c, d, k=2, a=(0, 0, 0, .3), rz=0):
        x, y, z = d[0] / 2, d[1] / 2, d[2] / 2; co, si = math.cos(rz), math.sin(rz); P = [(c[0] + X * co - Y * si, c[1] + X * si + Y * co) for X, Y in ((-x, -y), (x, -y), (x, y), (-x, y))]; s.khoi(P, c[2] - z, c[2] + z, a, k, k)
    def dat(s, D, ten, mats, thay=False):
        me = bpy.data.meshes.new(ten); me.from_pydata(s.v, [], s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', [min(k, len(mats) - 1) for k in s.k]); at = me.attributes.new('VL_uv', 'FLOAT_VECTOR', 'CORNER'); at.data.foreach_set('vector', [q for U in s.uv for u, v in U for q in (u, v, 1.0)]); ac = me.attributes.new('nha', 'FLOAT_COLOR', 'CORNER'); ac.data.foreach_set('color', [q for U, a in zip(s.uv, s.a) for _ in U for q in a])
        if thay: o = bpy.data.objects[ten]; I = o.matrix_world.inverted(); me.transform(I); me.update(); o.modifiers.clear(); o.data = me; D.done.add(o.name); return o
        me.update(); o = bpy.data.objects.new(f'{D.ma}_{ten}', me); D.col.objects.link(o); D.new.append(o); return o

def chu_nhat(cx, cy, w, d, rz=0, vat=0.0):
    x, y = w / 2, d / 2; P = [(-x, -y), (x, -y), (x, y), (-x, y)] if not vat else [(-x + vat, -y), (x - vat, -y), (x, -y + vat), (x, y - vat), (x - vat, y), (-x + vat, y), (-x, y - vat), (-x, -y + vat)]; c, s = math.cos(rz), math.sin(rz); return [(cx + X * c - Y * s, cy + X * s + Y * c) for X, Y in P]

def thap(N, cx, cy, w, d, h, rnd, quan=0, rz=0, kieu=None, z0=0.0, den=True):
    """Tháp cao tầng ba phần: đế, thân lùi bậc, đỉnh có máy và đèn báo; gân dọc, gờ tầng kỹ thuật."""
    kieu = rnd.choice((0, 1, 1, 2, 2, 3)) if kieu is None else kieu; sd = rnd.random(); a = (sd, kieu / 4, quan / 4, rnd.random()); vat = rnd.choice((0, 0, min(w, d) * rnd.uniform(.08, .2))); de = min(h * .18, rnd.uniform(9, 16)); N.khoi(chu_nhat(cx, cy, w * 1.12, d * 1.12, rz), z0, z0 + de, (sd * .7 + .1, rnd.choice((0, 1)) / 4, quan / 4, a[3])); z = z0 + de; bac = rnd.choice((1, 2, 2, 3)); W, D_ = w, d
    for i in range(bac):
        hh = (h - de) * (1.0 if bac == 1 else ((.62, .38) if bac == 2 else (.5, .3, .2))[i]); P = chu_nhat(cx, cy, W, D_, rz, vat * (.8 ** i)); N.khoi(P, z, z + hh, a, 0, 1)
        if kieu in (0, 1, 3) and W > 9:  # gân bê tông dọc
            n = max(2, int(W / rnd.uniform(5, 8))); c, s = math.cos(rz), math.sin(rz)
            for j in range(n + 1): X = -W / 2 + W * j / n; [N.hop((cx + X * c - e * D_ / 2 * s, cy + X * s + e * D_ / 2 * c, z + hh / 2), (.55, .7, hh), 1, a, rz) for e in (-1, 1)]
        N.hop((cx, cy, z + hh + .5), (W + .5, D_ + .5, 1.0), 1, a, rz)
        if i < bac - 1 and rnd.random() < .6: N.hop((cx, cy, z + hh * .5), (W + .3, D_ + .3, 2.2), 2, a, rz)
        z += hh; W *= rnd.uniform(.66, .84); D_ *= rnd.uniform(.66, .84)
    for _ in range(rnd.randint(2, 5)): q = rnd.uniform(1.5, max(1.8, W * .35)); N.hop((cx + rnd.uniform(-.3, .3) * W, cy + rnd.uniform(-.3, .3) * D_, z + 1 + q * .4), (q, q * rnd.uniform(.6, 1.3), q * .8), rnd.choice((1, 2)), a, rz)
    if h > 45: ch = rnd.uniform(.10, .24) * h; N.hop((cx, cy, z + ch / 2), (.8, .8, ch), 2, a, rz); N.hop((cx, cy, z + ch * .72), (1.6, 1.6, .5), 2, a, rz); den and N.hop((cx, cy, z + ch + .5), (1.1, 1.1, 1.1), 3, a, rz)
    if den and rnd.random() < .45: e = rnd.choice((-1, 1)); N.hop((cx + e * w * .42 * math.cos(rz) + d * .505 * math.sin(rz), cy + e * w * .42 * math.sin(rz) - d * .505 * math.cos(rz), z0 + de + (h - de) * .28), (.5, .35, (h - de) * .5), rnd.choice((3, 4, 4)), a, rz)
    return z
