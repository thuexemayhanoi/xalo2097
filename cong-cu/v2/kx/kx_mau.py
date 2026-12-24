"""Vật mẫu dùng trong cảnh thử kỹ xảo."""
import math, random, bpy
from nen import Luoi, R, Vector

def mu_trum(D, c, vai, long_, len_):
    """Áo choàng trùm mũ viền lông, mặt khuất trong bóng: chỉ để đo cỡ và hướng hơi thở. Mặt nhìn về +x."""
    c = Vector(c); g = random.Random(16); X0 = .118
    def mep(a): return Vector((X0 + .020 * math.cos(a) - .030 * max(0, -math.sin(a)), .098 * math.cos(a), -.010 + .142 * math.sin(a)))
    def mu(u, v):  # từ vành mặt kéo ra sau gáy
        a = u * math.tau; m = mep(a); q = v * math.pi * .5; k = math.cos(q) ** .55; phinh = 1 + .30 * math.sin(v * math.pi) ** .8; nep = .006 * math.sin(a * 7 + v * 9) * math.sin(v * math.pi); return c + Vector((X0 - (X0 + .165) * math.sin(q) ** 1.1 + m.x - X0, m.y * k * phinh * (1 + nep * 4), (m.z + .012) * k * phinh - .012 + .020 * math.sin(v * math.pi) + nep))
    D.them('mu_trum', Luoi().grid(80, 30, mu, closeu=True), vai, goc=80); D.them('long_toi', Luoi().grid(48, 12, lambda u, v: c + (lambda m: Vector((m.x - .012 - .055 * v, m.y * (1 - v) * .96, (m.z + .01) * (1 - v) * .96 - .01)))(mep(u * math.tau)), closeu=True), D.tron('bong_mat', (.012, .012, .014), .9))
    L = Luoi(); n = 2600
    for i in range(n):  # viền lông: sợi ngắn tỏa ra trước
        a = math.tau * i / n * 7 % math.tau; m = c + mep(a); r = Vector((0, math.cos(a), math.sin(a))); d = (r * g.uniform(.2, 1.0) + Vector((g.uniform(.1, 1.0), 0, 0)) + Vector((g.gauss(0, .25), g.gauss(0, .25), g.gauss(0, .25)))).normalized(); l = g.uniform(.022, .046); t = d.cross(Vector((g.random(), g.random(), g.random()))).normalized() * .0013; p = m + r * g.uniform(-.006, .008); e = p + d * l + Vector((0, 0, -.006)); L.raw([p - t, p + t, e], [(0, 1, 2)])
    D.them('vien_long', L, long_); L = Luoi().tube([c + mep(math.tau * i / 48) + Vector((-.004, 0, 0)) for i in range(48)], .012, 10, closed=True); D.them('vien_mu', L, vai)
    L = Luoi(); [L.tube([c + Vector((-.030 + (.092 - i * .004) * math.cos(a), (.088 - i * .002) * math.sin(a), -.170 - i * .030 + .010 * math.sin(a * 2 + i * 1.7))) for a in [math.tau * j / 44 for j in range(44)]], .023, 12, closed=True) for i in range(3)]; D.them('khan', L, len_)
    def ao(u, v): a = u * math.tau; r = .10 + .165 * min(1, v * 1.6) ** .6 + .02 * v; return c + Vector((-.035 + r * .62 * math.cos(a), r * math.sin(a) * (1 + .003 * math.sin(a * 12)), -.225 - .05 * min(1, v * 2) ** 2 - .42 * v + .006 * math.sin(a * 9 + v * 14)))
    D.them('ao_choang', Luoi().grid(72, 24, ao, closeu=True), vai, goc=80)

def giot_kinh(D):
    """Kính xe ở sát máy quay: giọt đọng và vài vệt chảy có giọt dẫn đầu."""
    import numpy as np
    G = np.random.default_rng(190); y = -4.02; m = bpy.data.materials.new(D.ma + '_giot_kinh'); m.use_nodes = True; nt = m.node_tree; N, K = nt.nodes, nt.links; N.clear(); o = N.new('ShaderNodeOutputMaterial'); g = N.new('ShaderNodeNewGeometry'); p = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Normal'], p.inputs[0]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .18; e[0].color = (.42, .52, .64, 1); e[1].position = .72; e[1].color = (.012, .016, .024, 1); q = N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = -1; K.new(p.outputs[2], q.inputs[0]); K.new(q.outputs[0], r.inputs[0]); em = N.new('ShaderNodeEmission'); K.new(r.outputs[0], em.inputs[0]); gl = N.new('ShaderNodeBsdfRefraction'); gl.inputs['IOR'].default_value = 1.33; gl.inputs['Roughness'].default_value = .015; gl.inputs[0].default_value = (.93, .96, 1, 1); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .16; K.new(gl.outputs[0], x.inputs[1]); K.new(em.outputs[0], x.inputs[2]); b = N.new('ShaderNodeBsdfGlossy'); b.inputs['Roughness'].default_value = .05; fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.33; a = N.new('ShaderNodeMixShader'); K.new(fr.outputs[0], a.inputs[0]); K.new(x.outputs[0], a.inputs[1]); K.new(b.outputs[0], a.inputs[2]); K.new(a.outputs[0], o.inputs[0])  # giọt đảo ngược cảnh: dưới sáng màu trời, trên tối màu đất
    n = 420; X = np.stack([G.uniform(-.66, .0, n), G.uniform(.92, 1.62, n)], 1); X = X[(X[:, 0] < -.30) | (X[:, 1] > 1.50) | (X[:, 1] < 1.0)]; r = G.gamma(1.6, .0009, len(X)) + .0005
    u, v = np.meshgrid(np.linspace(0, math.tau, 9)[:-1], np.linspace(0, math.pi, 6)); C = np.stack([np.cos(u) * np.sin(v), -np.cos(v) * .45, np.sin(u) * np.sin(v)], 2).reshape(-1, 3); F = np.array([(j * 8 + i, j * 8 + (i + 1) % 8, (j + 1) * 8 + (i + 1) % 8, (j + 1) * 8 + i) for j in range(5) for i in range(8)]); nc = 16; cx = G.uniform(-.64, -.28, nc); t0 = G.uniform(-2, 3.6, nc); vv = G.uniform(.10, .30, nc); ph = G.uniform(0, 6, nc)
    n1 = len(X); n2 = nc * 9; Rr = np.concatenate([np.stack([r, r, r], 1), np.tile([.0042, .0042, .0062], (nc, 1))] + [np.outer(.0026 * (1 - j / 11) * (.7 + .3 * np.sin(j * 7 + ph)), [1, 1, 1.5]) for j in range(1, 9)]); nn = n1 + n2; one = np.tile([1.0, 0, 0, 0], (nn, 1))
    def fn(f):
        t = (f - 1) / 24; q = np.maximum(0, t - t0) * vv; z = 1.64 - q - .012 * np.sin(q * 60 + ph); P = [np.stack([X[:, 0], np.full(n1, y), X[:, 1]], 1), np.stack([cx + .008 * np.sin(q * 22 + ph), np.full(nc, y), z], 1)]
        for j in range(1, 9): zz = z + j * .013 + .004 * np.sin(j * 5 + ph); P.append(np.stack([cx + .008 * np.sin((1.64 - zz) * 22 + ph), np.full(nc, y), zz], 1))
        return np.concatenate(P), one, 1.0
    for k in 'ab': o = D.manh(k, 'giot_kinh', (C[None] * Rr[:, None, :]).reshape(-1, 3), np.repeat(np.arange(nn), len(C)), (np.arange(nn)[:, None, None] * len(C) + F[None]).reshape(-1, 4), fn, m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
