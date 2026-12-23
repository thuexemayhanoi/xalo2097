"""VL-001..016 và VL-060: kim loại, sơn, gỉ, mối hàn, tôn, băng và cát phủ."""
RUST = [(.0, (.022, .008, .005)), (.30, (.075, .022, .009)), (.50, (.165, .046, .013)), (.68, (.30, .092, .022)), (.84, (.42, .16, .045)), (1, (.50, .25, .10))]

def rust_layer(s, P, big=4.0):
    """Màu, độ nhám và chiều cao của lớp gỉ thật: mảng lớn sẫm nhạt, bột vàng cam, hạt mịn 1-3 mm, vảy bong."""
    a = s.noise(P, big, 7, .62); m = s.noise(s.warp(P, big * 9, .012), big * 11, 6, .66); g = s.noise(P, 420, 3, .72); fl = s.vor(s.warp(P, 45, .012), 90, 'F1', 'Distance')
    t = s.clamp(s.add(s.mul(s.sub(a, .5), .95), s.mul(s.sub(m, .5), 1.05), s.mul(s.sub(g, .5), .62), .44))
    col = s.ramp(t, RUST); pow_ = s.mul(s.rng(s.add(m, s.mul(g, .35)), .70, .84), .6); col = s.mixc(pow_, col, (.52, .25, .085)); dark = s.rng(s.add(s.noise(P, big * 3.1, 6, .7), s.mul(s.sub(g, .5), .3)), .56, .68); col = s.mixc(s.mul(dark, .62), col, (.045, .017, .010))
    return col, s.rng(g, .3, .7, .78, .98), s.add(s.mul(a, .6), s.mul(m, .8), s.mul(g, .42), s.mul(fl, -.35), s.mul(dark, -.25))

def crisp(s, lvl, a, b, k=.10):
    """Rìa mảng gỉ lởm chởm theo hạt, không nhòe như bóng sơn."""
    return s.rng(s.add(lvl, s.mul(s.sub(s.noise(s.P, 260, 3, .7), .5), k)), a, b)

def steel_base(s, col=(.30, .31, .33), streak=26):
    x = s.noise(s.vm(s.P, (streak, streak, 1.5)), 1.0, 5, .6); c = s.noise(s.P, 2.4, 4, .55)
    return s.bright(s.mixc(1, col, s.ramp(c, [(.3, .72), (.7, 1.16)]), 'MULTIPLY'), s.rng(x, .3, .7, .84, 1.12)), x, c

def grime(s, amount, col=(.055, .043, .031)):
    """Bẩn đọng khe, mặt ngửa và chảy thành vệt xuống dưới."""
    n = s.noise(s.P, 3.1, 9, .70); dr = s.noise(s.vm(s.P, (22, 22, .9)), 1.0, 5, .64); gr = s.add(s.noise(s.P, 480, 3, .75), s.mul(s.noise(s.P, 75, 4, .7), .6))
    k = s.add(s.mul(s.ao(.06), .75), s.mul(s.rng(n, .44, .68), .55), s.mul(s.rng(dr, .5, .74), .42))
    return s.clamp(s.mul(k, amount, s.rng(gr, .62, .94, .45, 1.25))), col

def finish(s, col, rough, metal, normal, ban, xuoc, scr=None, mask=None, sr=.12, sc=(.62, .62, .62), **kw):
    """mask: chỗ đã gỉ, xước không để lại vệt sáng ở đó; sr: xước làm nhám thêm bao nhiêu; sc: màu đáy vết xước."""
    if scr is not None:
        if mask is not None: scr = s.mul(scr, s.mixf(mask, 1.0, .12))
        rough = s.add(rough, s.mul(scr, sr)); col = s.mixc(s.mul(scr, .55), col, sc)
    g, gc = grime(s, ban)
    col = s.mixc(s.mul(g, .88), col, s.mixc(s.noise(s.P, 40, 3), gc, (.12, .095, .068)))
    return s.out(color=col, rough=s.clamp(s.mixf(g, rough, .84)), metal=s.mul(metal, s.inv(s.mul(g, .85))), normal=normal, **kw)

def v001(s):  # thép mới cán: vảy cán xanh đen, vệt trục cán, dấu dầu tay
    p = s.p; base, st, c = steel_base(s, (.255, .275, .315))
    scale = s.rng(s.noise(s.vm(s.P, (5, 5, 1.2)), 1.0, 8, .66), .44, .60)
    col = s.mixc(s.mul(scale, .8), base, s.mixc(c, (.075, .092, .125), (.125, .128, .145)))
    rc, rr, rh = rust_layer(s, s.P, 7); rk = crisp(s, s.add(s.noise(s.P, 6, 8, .7), s.mul(p['Do_gi'], .42)), .76, .83)
    scr = s.scratch(s.UV, 1, 1, s.p['Do_xuoc'])
    oil = s.mul(s.rng(s.noise(s.P, 5.5, 3, .5, 1.2), .52, .60), p['Do_ban'])
    col = s.mixc(rk, col, rc); r = s.add(s.rng(st, .2, .8, .24, .40), s.mul(scale, .14)); r = s.mixf(rk, s.mixf(s.mul(oil, .7), r, .13), rr)
    n = s.bump(s.add(s.mul(st, .3), s.mul(scale, .25)), .0006); n = s.bump(s.mul(rh, rk), .0012, n); n = s.bump(scr, .0005, n, .7)
    return finish(s, col, r, s.mixf(rk, .95, .1), n, s.mul(p['Do_ban'], .6), None, scr, aniso=.45)

def v002(s, nang=False):  # thép gỉ
    p = s.p; base, st, c = steel_base(s, (.31, .315, .32)); q = s.warp(s.P, 9, .05); big = s.noise(q, 3.2 if not nang else 2.4, 9, .68)
    drip = s.rng(s.noise(s.vm(s.P, (17, 17, 1.1)), 1.0, 5, .62), .50, .72); lvl = s.add(big, s.mul(drip, .10), s.mul(s.edge(.008), .10), s.mul(p['Do_gi'], .34 if not nang else .42)); lo = .70 if not nang else .58
    rk = crisp(s, lvl, lo + .005, lo + .055); halo = s.rng(lvl, lo - .11, lo + .03); pv = s.vor(s.warp(s.P, 60, .006), 130, 'F1'); pid = s.sep(s.vor(s.warp(s.P, 60, .006), 130, 'F1', 'Color')); pits = s.mul(s.rng(pv, s.mul(pid[1], .16), s.add(s.mul(pid[1], .34), .02), 1, 0), s.m('GREATER_THAN', pid[0], .55)); rc, rr, rh = rust_layer(s, q, 4.5)
    if nang:  # gỉ nặng: vảy bong từng lớp, mép vểnh sáng, lõi sẫm rỗ sâu
        l1 = s.noise(s.warp(s.P, 11, .06), 6.5, 9, .70); l2 = s.noise(s.warp(s.P, 17, .04), 12, 8, .70); f1, f2 = s.rng(l1, .525, .535), s.rng(l2, .575, .585); r1, r2 = s.band(l1, .518, .016), s.band(l2, .570, .013)
        rc = s.mixc(s.mul(f1, .55), rc, s.bright(rc, .42)); rc = s.mixc(s.mul(f2, .6), rc, (.040, .016, .010)); rc = s.mixc(s.mul(s.mx(r1, r2), .55), rc, (.47, .20, .062)); rh = s.add(s.mul(rh, .55), s.mul(f1, -1.3), s.mul(f2, -.9), s.mul(s.mx(r1, r2), .45))
    col = s.mixc(s.mul(halo, .55), base, (.20, .105, .048)); col = s.mixc(rk, col, rc); col = s.mixc(s.mul(pits, s.mul(rk, .75)), col, (.022, .010, .007)); scr = s.mul(s.scratch(s.UV, 1, 1, p['Do_xuoc']), s.inv(rk))
    r = s.mixf(rk, s.add(s.rng(st, .2, .8, .26, .44), s.mul(halo, .2)), rr); n = s.bump(st, .0004); n = s.bump(s.mul(rh, rk), .0038 if nang else .0017, n); n = s.bump(s.mul(pits, rk), -.0010, n, .8)
    return finish(s, col, r, s.mixf(rk, .92, .04), n, s.mul(p['Do_ban'], .7), None, scr)
def v003(s): return v002(s, True)

def paint(s, c0, c1, primer, rough=.42, chip=0.0, coat=.0, chipscale=5.0, fade=.6, under=None, peel=False, nen=0.0, canh=.30):
    """Sơn thật có bốn lớp: sơn, sơn lót, thép, gỉ. Bong từ cạnh, phai ở mặt ngửa, gỉ chảy từ chỗ bong."""
    p = s.p; q = s.warp(s.P, 14, .03)
    n1 = s.noise(q, chipscale, 9, .66); fine = s.noise(s.P, 42, 4, .6); e = s.edge(.007)
    if peel: n1 = s.add(s.mul(n1, .8), s.mul(s.vor(s.warp(s.P, 7, .1), 8, 'SMOOTH_F1', smooth=.2), .26))
    lvl = s.add(n1, s.mul(e, s.rng(s.noise(s.P, 9, 4), .3, .7, canh * .17, canh)), s.mul(p['Do_gi'], .30), chip)
    bong = s.rng(lvl, .755, .762); lot = s.rng(lvl, .735, .742); vien = s.rng(lvl, .66, .745)
    fd = s.clamp(s.add(nen, s.mul(s.rng(s.noise(s.P, 1.7, 6, .6), .35, .68), s.sub(.72, s.mul(nen, .3))), s.mul(s.rng(s.Nz, -.1, .9), .36)))
    col = s.mixc(s.mul(fd, fade), c0, c1); col = s.bright(col, s.rng(fine, .3, .7, .93, 1.05))
    chalk = s.mul(s.rng(s.noise(s.vm(s.P, (13, 13, .8)), 1.0, 5, .6), .5, .72), .30); col = s.mixc(s.mul(chalk, fade), col, s.mixc(.55, c1, (.72, .64, .54)))
    stain = s.mul(vien, s.rng(s.noise(s.vm(s.P, (30, 30, 1.0)), 1.0, 4, .6), .42, .66)); col = s.mixc(s.mul(stain, .62), col, (.17, .062, .02))
    rc, rr, rh = rust_layer(s, s.P, 9); st = s.mixc(crisp(s, s.noise(s.P, 11, 5), .42, .56, .22), (.33, .33, .335), rc)
    scr = s.scratch(s.UV, 1, 1.3, p['Do_xuoc'])
    col = s.mixc(s.mul(scr, .7), col, primer); col = s.mixc(lot, col, primer); col = s.mixc(bong, col, st)
    r = s.add(s.mixf(s.mul(fd, fade), rough, rough + .22), s.mul(chalk, .25)); r = s.mixf(bong, r, .66)
    n = s.bump(s.noise(s.P, 130, 2, .5), .00025); n = s.bump(s.add(s.mul(lot, -.4), s.mul(bong, -.6), s.mul(s.mul(bong, rh), .3)), .0014, n); n = s.bump(s.mul(scr, -1.0), .0004, n, .8)
    return finish(s, col, r, s.mul(bong, .55), n, p['Do_ban'], None, None, coat=s.mul(coat, s.inv(lot)), coat_r=s.add(.09, s.mul(p['Do_ban'], .25)))

def v004(s): return paint(s, (.54, .118, .018), (.56, .250, .115), (.33, .30, .27), .47, .0, .05, 4.2, .90, nen=.38, canh=.42)
def v005(s): return paint(s, (.72, .37, .012), (.74, .48, .11), (.30, .11, .06), .36, .025, .12, 6.0, .55, peel=True)

def v006(s):  # trắng bóng Điều Phối: men gốm lạnh, vỏ cam nhẹ, vệt nước bẩn mảnh
    p = s.p; c = s.mixc(s.noise(s.P, 1.1, 3), (.78, .81, .84), (.86, .875, .89)); fine = s.noise(s.P, 60, 2, .4)
    drip = s.mul(s.rng(s.noise(s.vm(s.P, (46, 46, .7)), 1.0, 4, .55), .55, .72), s.rng(s.noise(s.P, 3, 4), .40, .62)); drip = s.mul(drip, p['Do_ban'], 1.25)
    scr = s.scratch(s.UV, 1.2, 1.6, p['Do_xuoc']); lvl = s.add(s.noise(s.warp(s.P, 15, .03), 5.5, 8, .66), s.mul(s.edge(.006), .14), s.mul(p['Do_gi'], .26)); chip = s.rng(lvl, .79, .795)
    col = s.mixc(s.mul(drip, .72), c, (.16, .15, .135)); col = s.mixc(s.mul(scr, .5), col, (.36, .38, .41)); col = s.mixc(chip, col, (.22, .235, .26))
    n = s.bump(fine, .00012); n = s.bump(s.mul(s.add(chip, s.mul(scr, .3)), -1.0), .0008, n)
    return finish(s, col, s.add(.17, s.mul(drip, .4), s.mul(p['Do_ban'], .08)), s.mul(chip, .7), n, s.mul(p['Do_ban'], 1.05), None, None, coat=s.mul(.9, s.inv(chip)), coat_r=s.add(.035, s.mul(p['Do_ban'], .12)))

def brushed(s, col, r0, axis=(1.2, 240, 1), scr_l=1.0, ox_c=None, smear=.5):
    p = s.p; u, vv, _ = s.sep(s.UV); b = s.noise(s.cmb(s.mul(u, axis[0]), s.mul(vv, axis[1] * 4), 0.0), 1.0, 3, .65); wide = s.noise(s.cmb(s.mul(u, .7), s.mul(vv, 30), 0.0), 1.0, 3, .5); X = p['Do_xuoc']
    scr = s.mul(s.scratch(s.UV, .9, scr_l, 1.0), s.rng(X, .0, .8, .12, 1)); deep = None
    for ang, sc, off in ((27, 1.0, 0.0), (-52, 1.4, 4.0), (8, .8, 9.0)):
        d = s.rng(s.noise(s.vm(s.rot(s.va(s.UV, (off, off, 0)), ang), (2.6 * sc, 210 * sc, 1)), 1.0, 1, .4), s.sub(.755, s.mul(X, .085)), s.sub(.785, s.mul(X, .085))); deep = d if deep is None else s.mx(deep, d)
    deep = s.mul(deep, s.rng(X, .10, .45)); lip = s.mul(s.scratch(s.vs(s.UV, 1.02), .5, scr_l, 1.0), s.rng(X, .3, 1)); c = s.bright(col, s.rng(s.add(s.mul(b, .6), s.mul(wide, .4)), .3, .7, .80, 1.14)); c = s.mixc(s.mul(deep, .55), c, (.16, .16, .165)); c = s.mixc(s.mul(lip, .5), c, (.86, .86, .86))
    sm = s.mul(s.rng(s.noise(s.P, 7, 3, .5, 1.6), .50, .62), p['Do_ban']); vf = s.vor(s.P, 13, 'F1'); prints = s.mul(s.rng(vf, .17, .23, 1, 0), s.rng(s.m('SINE', s.mul(vf, 520)), -.2, .5), s.m('GREATER_THAN', s.sep(s.vor(s.P, 13, 'F1', 'Color'))[0], .72), p['Do_ban'])
    r = s.add(r0, s.rng(b, .3, .7, -.06, .08), s.mul(sm, .22 * smear), s.mul(prints, .2), s.mul(scr, .10)); c = s.mixc(s.mul(s.mx(sm, prints), .30), c, (.27, .25, .21))
    lvl = s.add(s.noise(s.P, 8, 8, .7), s.mul(s.edge(.008), .06), s.mul(p['Do_gi'], .40)); ox = crisp(s, lvl, .79, .85, .14)
    if ox_c is None: rc, rr, rh = rust_layer(s, s.P, 9); halo = s.mul(s.rng(lvl, .62, .80), s.rng(s.noise(s.vm(s.P, (30, 30, 1.3)), 1.0, 4), .40, .62)); c = s.mixc(s.mul(halo, .55), c, (.33, .17, .07)); c = s.mixc(s.mul(ox, .85), c, rc)
    else: g = s.noise(s.P, 210, 4, .7); c = s.mixc(ox, c, s.mixc(g, ox_c[0], ox_c[1])); rh = g
    r = s.mixf(ox, r, .82); n = s.bump(b, .00012); n = s.bump(s.add(s.mul(deep, -1.0), s.mul(scr, -.4)), .0011, n); n = s.bump(s.mul(ox, rh), .0008, n); return c, r, n, scr, ox
def v007(s):  # nhôm xước: phủ oxit trắng xám
    c, r, n, scr, ox = brushed(s, (.60, .605, .615), .30, (1.0, 170), .8, ((.40, .40, .385), (.70, .70, .67))); return finish(s, c, r, s.mixf(ox, .97, .12), n, s.mul(s.p['Do_ban'], .75), None, scr, aniso=.6)
def v008(s):  # thép không gỉ: vệt chải mảnh, ố trà và gỉ điểm khi Do_gi tăng
    c, r, n, scr, ox = brushed(s, (.55, .555, .56), .16, (.6, 380), 1.6, None, 1.0); return finish(s, c, r, s.mixf(ox, 1.0, .12), n, s.mul(s.p['Do_ban'], .75), None, s.mul(scr, .6), aniso=.7)

def v009(s):  # đồng oxy hóa: nâu cà phê, lõi đồng ở cạnh cọ, xanh patin chảy
    p = s.p; a = s.noise(s.warp(s.P, 8, .06), 3.0, 9, .66); f = s.noise(s.P, 48, 4, .6); e = s.edge(.008); drip = s.rng(s.noise(s.vm(s.P, (21, 21, .8)), 1.0, 5, .6), .46, .70)
    tarn = s.ramp(a, [(.25, (.115, .042, .022)), (.5, (.30, .115, .048)), (.68, (.52, .22, .095)), (.85, (.72, .34, .17))])
    k = s.add(s.noise(s.P, 4.4, 8, .66), s.mul(drip, .16), s.mul(s.ao(.05), .16), s.mul(p['Do_gi'], .30)); pat = crisp(s, k, .68, .77, .16); core = s.rng(k, .78, .92)
    pc = s.mixc(core, s.mixc(f, (.07, .235, .195), (.14, .37, .30)), (.36, .60, .50)); shine = s.mul(e, s.inv(pat))
    col = s.mixc(shine, tarn, (.86, .42, .22)); col = s.mixc(pat, col, pc); scr = s.mul(s.scratch(s.UV, 1, 1, p['Do_xuoc']), s.inv(pat))
    r = s.mixf(pat, s.mixf(shine, s.rng(a, .3, .75, .52, .27), .18), .9); n = s.bump(s.add(s.mul(pat, .6), s.mul(s.mul(f, pat), .7)), .0014); n = s.bump(s.noise(s.P, 25, 3), .0003, n)
    return finish(s, col, r, s.mixf(pat, .96, .0), n, s.mul(p['Do_ban'], .5), None, scr)

def v010(s):  # crom cũ: soi gương, xước mờ thành mạng, rỗ gỉ sẫm li ti mọc cụm, bong tới thép gỉ
    p = s.p; haze = s.rng(s.noise(s.P, 2.6, 7, .64), .46, .66); where = s.rng(s.add(s.noise(s.P, 5, 7, .66), s.mul(s.ao(.05), .12), s.mul(p['Do_gi'], .34)), .60, .78)
    dot = s.add(s.mul(s.noise(s.P, 190, 5, .74), .72), s.mul(s.noise(s.warp(s.P, 40, .01), 58, 4, .66), .28)); pit = s.mul(s.rng(s.add(dot, s.mul(where, .125)), .655, .685), s.rng(where, .05, .35))
    lvl = s.add(s.noise(s.warp(s.P, 20, .03), 7, 8, .68), s.mul(p['Do_gi'], .24), s.mul(s.edge(.006), .10)); bong = crisp(s, lvl, .765, .785, .07); vien = s.rng(lvl, .69, .775)
    rc, rr, rh = rust_layer(s, s.P, 10); col = s.mixc(s.mul(haze, .5), (.66, .67, .675), (.43, .42, .39)); col = s.mixc(s.mul(vien, .78), col, (.115, .066, .034)); col = s.mixc(pit, col, (.040, .021, .012)); col = s.mixc(bong, col, rc); k = s.mx(pit, bong)
    tay = s.scratch(s.UV, 1.2, 1, p['Do_xuoc']); mo = s.mul(s.scratch(s.va(s.UV, (3.3, 1.7, 0)), 2.6, .45, p['Do_xuoc']), .55); scr = s.mx(tay, mo); lau = s.mul(s.rng(s.noise(s.vm(s.rot(s.UV, 24), (4, 60, 1)), 1.0, 4, .6), .50, .72), p['Do_xuoc'])
    r = s.add(.035, s.mul(haze, s.mixf(p['Do_ban'], .05, .22)), s.mul(vien, .34), s.mul(lau, .17)); r = s.mixf(k, r, .88)
    n = s.bump(s.add(s.mul(pit, -.30), s.mul(bong, s.add(-.35, s.mul(rh, .55)))), .00045); n = s.bump(s.noise(s.P, 6, 2), .0009, n, .25); n = s.bump(s.mul(scr, s.mixf(k, -1.0, 0.0)), .00035, n)
    return finish(s, col, r, s.mixf(k, 1.0, .05), n, s.mul(p['Do_ban'], .45), None, scr, mask=k, sr=.42, sc=(.40, .40, .40))

def v011(s):  # mối hàn: VL_uv.x = khoảng cách tới tâm đường hàn, VL_uv.y = dọc đường hàn
    p = s.p; u, vv, _ = s.sep(s.UV); d = s.ab(u); j = s.noise(s.cmb(0.0, vv, 0.0), 45, 2); half = .0072
    arc = s.add(vv, s.mul(s.pw(s.m('DIVIDE', d, half), 2.0), -.0042), s.mul(j, .0016)); ph = s.m('FRACT', s.m('DIVIDE', arc, .0048)); ripple = s.pw(ph, .55)
    bead = s.rng(d, half * .92, half * 1.12, 1, 0); toe = s.band(d, half * 1.05, .0016)
    wob = s.add(d, s.mul(s.noise(s.cmb(0.0, vv, 0.0), 14, 4), .010), -.005); tint = s.ramp(s.rng(wob, .006, .046, smooth=False), [(.0, (.11, .10, .11)), (.14, (.17, .19, .24)), (.30, (.06, .10, .27)), (.42, (.17, .075, .19)), (.56, (.36, .165, .06)), (.74, (.40, .29, .14)), (1, (.30, .305, .31))])
    base, st, c = steel_base(s, (1.0, 1.0, 1.0), 40); col = s.mixc(1.0, tint, base, 'MULTIPLY')
    bc = s.mixc(ripple, (.20, .175, .16), (.50, .475, .45)); bc = s.mixc(s.rng(s.noise(s.UV, 120, 3), .52, .64), bc, (.21, .13, .075)); col = s.mixc(bead, col, bc); col = s.mixc(s.mul(toe, .75), col, (.035, .03, .03))
    sp = s.vor(s.UV, 62, 'F1'); spk = s.mul(s.rng(sp, .10, .15, 1, 0), s.mul(s.rng(d, .012, .10, 1, 0), s.inv(bead)), s.rng(s.noise(s.UV, 20, 2), .45, .55)); col = s.mixc(spk, col, (.10, .09, .085))
    rc, rr, rh = rust_layer(s, s.P, 12); rk = crisp(s, s.add(s.noise(s.P, 14, 7, .7), s.mul(p['Do_gi'], .42), s.mul(toe, .10)), .74, .82, .14); col = s.mixc(rk, col, rc)
    r = s.mixf(bead, s.rng(st, .2, .8, .30, .46), s.rng(ripple, 0, 1, .42, .27)); r = s.mixf(rk, r, rr)
    n = s.bump(s.mul(bead, s.add(s.mul(ripple, .8), s.mul(s.noise(s.UV, 260, 3), .25))), .0016); n = s.bump(s.add(spk, s.mul(toe, -.7), s.mul(s.mul(rh, rk), .4)), .0011, n)
    return finish(s, col, r, s.mixf(rk, .9, .08), n, s.mul(p['Do_ban'], .5), None, s.mul(s.scratch(s.UV, 2, .5, p['Do_xuoc']), s.inv(bead)))

def zinc(s, cell=26, tone=(.46, .475, .49)):
    q = s.warp(s.P, 18, .02); cid = s.vor(q, cell, 'F1', 'Color'); a, b, c = s.sep(cid); fern = s.noise(s.vm(s.rot(q, 35), (90, 320, 90)), 1.0, 3)
    return s.bright(tone, s.add(s.rng(a, 0, 1, .70, 1.18), s.rng(fern, .3, .7, -.08, .08))), s.add(.30, s.mul(b, .20)), s.vor(q, cell, 'DISTANCE_TO_EDGE'), a
def v012(s):  # dây thép mạ kẽm của lưới: ánh kim xám, hoa kẽm mờ, gỉ dồn vào nút giao và rỉ xuống
    p = s.p; c, r, ed, a = zinc(s, 60, (.40, .415, .425)); die = s.noise(s.vm(s.P, (150, 150, 9)), 1.0, 3); rc, rr, rh = rust_layer(s, s.P, 14)
    nut_ = s.ao(.018); lvl = s.add(s.mul(s.noise(s.P, 9, 8, .68), .86), s.mul(nut_, .50), s.mul(p['Do_gi'], .36)); rk = crisp(s, lvl, .74, .80, .14); quang = s.mul(s.rng(lvl, .60, .75), s.inv(rk)); muoi = s.mul(s.rng(s.add(s.noise(s.P, 30, 7, .72), s.mul(p['Do_ban'], .10)), .66, .74), s.inv(rk))
    col = s.bright(c, s.rng(die, .3, .7, .82, 1.1)); col = s.mixc(s.mul(quang, .55), col, (.17, .115, .075)); col = s.mixc(s.mul(muoi, .34), col, (.46, .46, .44)); col = s.mixc(rk, col, rc); scr = s.mx(s.scratch(s.UV, 1, .8, p['Do_xuoc']), s.mul(s.scratch(s.va(s.UV, (2.1, .7, 0)), 1.8, .4, p['Do_xuoc']), .7))
    n = s.bump(s.add(s.mul(die, .4), s.mul(rk, s.mul(rh, 1.2))), .0007); n = s.bump(s.mul(scr, s.mixf(rk, -1.0, 0.0)), .0004, n); return finish(s, col, s.mixf(rk, s.add(r, s.mul(quang, .16), s.mul(muoi, .22)), rr), s.mixf(rk, s.mixf(muoi, .94, .72), .05), n, s.mul(p['Do_ban'], .8), None, scr, mask=rk, sr=.10, sc=(.70, .71, .72))
def v013(s):  # tôn sóng: hoa kẽm, gỉ ăn từ mép dưới và lỗ vít, vệt nước dọc sóng
    p = s.p; c, r, ed, a = zinc(s, 24, (.42, .43, .435)); x, y, z = s.sep(s.raw); u, vv, _ = s.sep(s.UV); rc, rr, rh = rust_layer(s, s.P, 5)
    drip = s.rng(s.noise(s.vm(s.P, (15, 15, .55)), 1.0, 5, .62), .46, .70); big = s.noise(s.warp(s.P, 7, .08), 2.7, 9, .68)
    lvl = s.add(big, s.mul(drip, .17), s.mul(p['Do_gi'], .36), s.mul(s.ao(.04), .06)); rk = crisp(s, lvl, .745, .80, .13); halo = s.rng(lvl, .60, .77)
    col = s.mixc(s.mul(halo, .5), c, (.24, .145, .075)); col = s.mixc(s.mul(drip, .26), col, (.30, .29, .27)); col = s.mixc(rk, col, rc); hole = s.mul(s.rng(lvl, 1.02, 1.025), s.rng(s.noise(s.P, 16, 3), .5, .54))
    n = s.bump(s.add(s.mul(a, .1), s.mul(rk, rh)), .0016); return finish(s, s.mixc(hole, col, (.01, .006, .004)), s.mixf(rk, s.add(r, s.mul(halo, .2)), rr), s.mixf(rk, .88, .04), n, s.mul(p['Do_ban'], .7), None, s.scratch(s.UV, 1, 1.4, p['Do_xuoc']))

def v014(s):  # thép cháy xém: lưỡi lửa liếm, ám nâu, viền ủ nhiệt mảnh, muội than, vảy sơn cháy cong mép, gỉ mới
    s.P = s.va(s.P, (3.71, 5.23, 7.47)); p = s.p; base, st, c = steel_base(s, (.27, .272, .275)); lick = s.noise(s.vm(s.warp(s.P, 3, .22), (4.2, 4.2, 1.05)), 1.0, 7, .62); heat = s.add(s.mul(s.noise(s.warp(s.P, 4, .1), 1.6, 6, .58), .55), s.mul(lick, .45), s.mul(p['Do_gi'], .40), -.10)
    tint = s.ramp(heat, [(.38, (.275, .28, .285)), (.45, (.265, .235, .19)), (.495, (.165, .118, .085)), (.527, (.105, .078, .080)), (.555, (.078, .086, .102)), (.59, (.080, .076, .072)), (.66, (.034, .032, .031))])
    tint = s.mixc(s.mul(s.rng(s.noise(s.P, 19, 6, .68), .42, .62), .55), tint, s.bright(tint, .62)); soot = s.rng(s.add(heat, s.mul(s.noise(s.P, 26, 7, .70), .15)), .635, .715); gr = s.noise(s.P, 260, 4, .72)
    bg = s.add(s.noise(s.warp(s.P, 14, .045), 11, 9, .74), s.mul(s.noise(s.P, 46, 6, .7), .16)); cid = s.sep(s.noise(s.P, 34, 5, .7, color=True)); plate = s.mul(s.rng(bg, .640, .655), soot); curl = s.mul(s.rng(bg, .615, .640), s.rng(bg, .640, .652, 1, 0), soot)  # mảng muội bong lộ thép nâu, mép vảy cháy sẫm
    rust = s.mul(s.rng(s.noise(s.warp(s.P, 22, .02), 9, 8, .70), .55, .66), s.rng(heat, .50, .60), s.rng(p['Do_gi'], .15, .75))
    col = s.mixc(1.0, tint, s.ramp(st, [(.3, .82), (.7, 1.12)]), 'MULTIPLY'); col = s.mixc(s.mul(rust, .85), col, s.mixc(gr, (.105, .036, .012), (.21, .088, .034))); col = s.mixc(s.mul(soot, .96), col, s.mixc(gr, (.0045, .0043, .0042), (.018, .017, .0165))); col = s.mixc(s.mul(plate, .9), col, s.mixc(s.rng(cid[1], .35, .65), (.075, .058, .046), (.150, .118, .092))); col = s.mixc(s.mul(curl, .8), col, (.006, .0055, .005))
    r = s.mixf(s.mx(soot, rust), s.rng(st, .2, .8, .30, .46), .96); r = s.mixf(plate, r, .55); n = s.bump(st, .0004); n = s.bump(s.add(s.mul(plate, -.9), s.mul(curl, .35), s.mul(gr, soot, .16), s.mul(rust, gr, .3)), .0017, n)
    return finish(s, col, r, s.mixf(s.mx(soot, rust), .90, .0), n, s.mul(p['Do_ban'], .45), None, s.mul(s.scratch(s.UV, 1, 1, p['Do_xuoc']), s.sub(1.0, s.mul(soot, .55))))

def v015(s):  # thép phủ băng: Do_gi = độ phủ băng. Băng trong chảy thành gờ dọc, thép tối hiện ở chỗ mỏng, rìa sương hạt tinh thể
    s.P = s.va(s.P, (3.71, 5.23, 7.47)); p = s.p; base, st, c = steel_base(s, (.17, .185, .205)); up = s.rng(s.Nz, -.35, .8); q = s.warp(s.P, 9, .035); run = s.noise(s.vm(s.warp(s.P, 5, .06), (15, 15, 1.1)), 1.0, 4, .5); run2 = s.noise(s.vm(s.P, (34, 34, 3.2)), 1.0, 3, .5)
    lvl = s.add(s.mul(s.noise(q, 2.7, 6, .58), .78), s.mul(run, .24), s.mul(up, .26), s.mul(s.ao(.08), .46), s.mul(p['Do_gi'], .36), -.15); ice = s.rng(lvl, .55, .68); day = s.rng(lvl, .62, 1.02); rim = s.mul(s.rng(lvl, .47, .57), s.inv(s.rng(lvl, .575, .70)), .75)
    grain = s.vor(s.P, 420, 'F1', 'Color'); gsep = s.sep(grain); fern = s.noise(s.warp(s.P, 60, .01), 95, 5, .72, 0, 'RIDGED_MULTIFRACTAL'); frost = s.clamp(s.add(s.mul(rim, s.rng(fern, .35, 1.35, .45, 1.3)), s.mul(s.rng(s.noise(s.P, 6, 6, .62), .58, .74), ice, s.rng(gsep[1], .2, .8, .25, 1.0), .42)))
    may = s.rng(s.noise(s.warp(s.P, 7, .05), 6.5, 8, .66), .40, .66); thin = s.mixc(.35, base, (.075, .105, .120)); deep = s.mixc(day, (.095, .150, .180), s.mixc(s.mul(may, s.rng(day, .30, .85)), (.27, .40, .465), (.74, .83, .88))); col = s.mixc(s.mul(ice, s.rng(day, 0, 1, .50, .90)), s.mixc(s.mul(ice, .6), base, thin), deep); bub = s.mul(s.rng(s.vor(s.vm(s.P, (1, 1, .35)), 150, 'F1'), .10, .22, 1, 0), s.rng(s.noise(s.P, 11, 3), .53, .62), day); col = s.mixc(s.mul(bub, .55), col, (.70, .78, .83))
    dirt = s.clamp(s.mul(s.add(s.mul(s.rng(s.noise(s.P, 3, 6, .6), .50, .70), .6), s.mul(s.rng(run, .5, .72), .7)), p['Do_ban'])); col = s.mixc(s.mul(dirt, s.rng(ice, 0, 1, .5, .42)), col, s.mixc(gsep[2], (.060, .050, .038), (.15, .125, .095))); col = s.mixc(frost, col, s.mixc(gsep[0], (.58, .67, .75), (.90, .94, .97)))
    crk = s.mul(s.rng(s.vor(s.warp(s.P, 5, .16, 5), 3.4, 'DISTANCE_TO_EDGE'), 0, .012, 1, 0), s.rng(s.noise(s.P, 2.6, 4), .55, .64), day); scr = s.mul(s.scratch(s.UV, .7, 1.2, 1.0), p['Do_xuoc']); col = s.mixc(s.mul(s.mx(s.mul(crk, .55), s.mul(scr, ice, .40)), .85), col, (.82, .88, .92))
    r = s.mixf(ice, s.rng(st, .2, .8, .28, .44), .22); r = s.mixf(s.mx(frost, s.mul(dirt, .6)), r, s.rng(gsep[1], .1, .9, .35, .95)); h = s.add(s.mul(ice, .55), s.mul(day, 1.15), s.mul(run, ice, 1.1), s.mul(run2, ice, .32)); n = s.bump(h, .0085); n = s.bump(s.add(s.mul(gsep[0], frost, .8), s.mul(scr, ice, -.5), s.mul(crk, -.5)), .0010, n)
    return finish(s, col, r, s.mixf(s.mx(ice, frost), .90, .0), n, s.mul(p['Do_ban'], s.sub(.45, s.mul(ice, .3))), None, s.mul(s.scratch(s.UV, 1, 1, p['Do_xuoc']), s.inv(s.mx(ice, frost))), coat=s.mul(ice, s.inv(s.mul(s.mx(frost, dirt), .85))), coat_r=.035, sss=s.mul(day, .22), sss_s=.012)

def v016(s):  # thép phủ cát: Do_ban = độ phủ cát, đọng mặt ngửa và khe; mặt đứng bị cát mài
    p = s.p; base, st, c = steel_base(s, (.36, .35, .335), 75); up = s.rng(s.Nz, .05, .92); big = s.noise(s.warp(s.P, 6, .08), 3.4, 8, .62); gr = s.sep(s.vor(s.P, 620, 'F1', 'Color'))[0]; gn = s.noise(s.P, 420, 2, .6)
    lvl = s.add(big, s.mul(up, .13), s.mul(s.ao(.06), .24), s.mul(p['Do_ban'], .22), -.11); sand = s.rng(s.add(lvl, s.mul(s.sub(gn, .5), .20)), .60, .68); film = s.rng(lvl, .42, .70)
    dn = s.noise(s.P, 13, 7, .62); sc = s.mixc(gr, (.42, .25, .13), (.64, .42, .24)); sc = s.bright(sc, s.rng(dn, .3, .7, .78, 1.10)); gb = s.sep(s.vor(s.P, 210, 'F1', 'Color')); gs = s.mul(s.rng(s.vor(s.P, 210, 'F1'), .20, .36, 1, 0), s.m('GREATER_THAN', gb[0], .90)); sc = s.mixc(gs, sc, s.mixc(gb[1], (.12, .075, .05), (.80, .66, .50))); mai = s.mul(s.rng(s.noise(s.vm(s.rot(s.UV, 8), (5, 330, 1)), 1.0, 3, .55), .56, .66), s.rng(s.noise(s.UV, 3.1, 4), .38, .60)); xr = s.mx(s.scratch(s.UV, 1, 1.3, p['Do_xuoc']), s.mul(mai, s.add(.15, s.mul(p['Do_xuoc'], .75)))); base = s.mixc(s.mul(xr, .80), base, (.66, .64, .60)); col = s.mixc(s.mul(film, .40), base, (.47, .31, .18)); col = s.mixc(sand, col, sc); rc, rr, rh = rust_layer(s, s.P, 8); rk = s.mul(s.rng(s.add(s.noise(s.P, 6, 8, .7), s.mul(p['Do_gi'], .38)), .70, .78), s.inv(sand)); col = s.mixc(rk, col, rc)
    r = s.mixf(sand, s.mixf(xr, s.add(s.rng(st, .2, .8, .34, .5), s.mul(film, .20)), .22), .95); rip = s.noise(s.vm(s.P, (9, 42, 9)), 1.0, 3)
    n = s.bump(s.mul(sand, s.add(.7, s.mul(gn, .35), s.mul(rip, .9), s.mul(dn, .8), s.mul(gs, .30))), .0036); n = s.bump(s.mul(xr, s.inv(sand), -1.0), .0003, n); n = s.bump(s.mul(rk, rh), .0010, n)
    return s.out(color=col, rough=r, metal=s.mul(s.inv(s.mx(sand, rk)), s.mixf(film, .92, .6)), normal=n)

def v060(s):  # thép nung đỏ: Do_nong 0..1 đổi màu theo nhiệt; vảy oxit đen bong lởm chởm, lộ lõi sáng
    p = s.p; h = s.noise(s.warp(s.P, 5, .08), 2.1, 6, .58); q = s.warp(s.P, 13, .035, 5); l1 = s.noise(q, 8, 9, .70); l2 = s.noise(q, 21, 7, .68); gr = s.noise(s.P, 240, 3, .7)
    cr = s.rng(s.vor(s.warp(s.P, 9, .11, 6), 9, 'DISTANCE_TO_EDGE'), .0, .030, 1, 0); cr = s.mul(cr, s.rng(s.noise(s.P, 6, 4), .56, .70), .55); crust = s.rng(s.add(l1, s.mul(s.sub(l2, .5), .35), s.mul(p['Do_ban'], .24), s.mul(s.sub(gr, .5), .06)), .56, .585); crust = s.mul(crust, s.inv(s.mul(cr, .85))); rim = s.band(l1, s.sub(.56, s.mul(p['Do_ban'], .24)), .05)
    t = s.clamp(s.add(s.mul(s.sub(h, .5), .60), s.mul(s.sub(l2, .5), .20), s.mul(rim, .05), p['Do_nong'])); glow = s.ramp(t, [(.0, (.03, .001, .0)), (.25, (.20, .006, .0)), (.5, (.80, .032, .0)), (.72, (1, .21, .004)), (.9, (1, .46, .045)), (1, (1, .68, .22))]); amp = s.mul(s.pw(t, 2.5), 4.6, s.inv(s.mul(crust, s.sub(.988, s.mul(t, .008)))), s.rng(gr, .3, .7, .86, 1.10))
    col = s.mixc(crust, (.10, .055, .045), s.mixc(gr, (.016, .014, .015), (.060, .050, .050))); n = s.bump(s.add(s.mul(crust, .9), s.mul(l2, .5), s.mul(gr, .25)), .0026); return s.out(color=col, rough=s.mixf(crust, .52, .82), metal=s.mixf(crust, .7, .15), normal=n, emit=glow, emit_s=s.mul(amp, p['Cuong_do']))
