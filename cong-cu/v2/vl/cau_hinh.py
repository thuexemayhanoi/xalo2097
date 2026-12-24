"""Cấu hình 60 vật liệu V2. S = tỉ lệ bảng thử (1 = cầu đường kính 0,74 m); rong = bề ngang mặt soi vết lặp, mét."""
def kl(sach, ban, quet='Do_gi', **k): return dict(nhom='kim_loai', sach=sach, ban=ban, quet=quet, **k)
def p(b, x, g, **k): return dict(Do_ban=b, Do_xuoc=x, Do_gi=g, Ti_le=1.0, Hat_giong=0.0, **k)
CFG = {
 'VL-001': kl(p(.08, .25, .0), p(.55, .5, .55)), 'VL-002': kl(p(.1, .3, .25), p(.5, .45, .65)), 'VL-003': kl(p(.1, .2, .10), p(.5, .3, .62)),
 'VL-004': kl(p(.12, .3, .10), p(.6, .5, .55)), 'VL-005': kl(p(.12, .3, .10), p(.55, .5, .55)), 'VL-006': kl(p(.03, .1, .0), p(.8, .5, .55), 'Do_ban'),
 'VL-007': kl(p(.06, .3, .0), p(.55, .85, .5), 'Do_xuoc'), 'VL-008': kl(p(.05, .12, .0), p(.6, .5, .55), 'Do_gi'), 'VL-009': kl(p(.05, .2, .12), p(.4, .4, .75)),
 'VL-010': kl(p(.08, .15, .12), p(.5, .5, .75)), 'VL-011': kl(p(.05, .2, .0), p(.4, .4, .6), ung_dung='weld', S=.22, can=60), 'VL-012': kl(p(.05, .2, .1), p(.4, .4, .65), ung_dung='mesh_wire', S=.32),
 'VL-013': kl(p(.1, .2, .12), p(.45, .4, .55), ung_dung='corrugated'), 'VL-014': kl(p(.05, .2, .12), p(.35, .4, .55)), 'VL-015': kl(p(.05, .2, .22), p(.35, .3, .70)),
 'VL-016': kl(p(.15, .3, .1), p(.70, .5, .5), 'Do_ban'),
 'VL-060': kl(p(.1, 0, 0, Do_nong=.42, Cuong_do=1.0), p(.6, 0, 0, Do_nong=.62, Cuong_do=1.0), 'Do_nong', toi=True, them=[('Do_nong', .55, 0, 1), ('Cuong_do', 1, 0, 10)]),
}
def nk(app, sach, ban, quet='Do_ban', **k): return dict(nhom='nhua_kinh', ung_dung=app, sach=sach, ban=ban, quet=quet, **k)
def xd(app, sach, ban, quet='Do_ban', S=2.0, **k): return dict(nhom='xay_dung', ung_dung=app, sach=sach, ban=ban, quet=quet, S=S, rong=20.0, **k)
def tn(app, sach, ban, quet='Do_ban', S=2.0, **k): return dict(nhom='tu_nhien', ung_dung=app, sach=sach, ban=ban, quet=quet, S=S, rong=50.0, **k)
def va(app, sach, ban, quet='Do_ban', S=.12, **k): return dict(nhom='vai_da', ung_dung=app, sach=sach, ban=ban, quet=quet, S=S, rong=1.5, **k)
CFG.update({
 'VL-017': nk('tyre', p(.06, .15, 0), p(.65, .5, 0), S=.8), 'VL-018': nk('tyre', p(.15, .35, 0), p(.6, .8, 0), 'Do_xuoc', S=.8),
 'VL-019': nk('panel', p(.06, .1, 0), p(.6, .65, 0)), 'VL-020': nk('panel', p(.1, .15, .15), p(.5, .45, .75), 'Do_gi'),
 'VL-021': nk('pane', p(.05, .03, 0), p(.55, .22, 0)), 'VL-022': nk('pane', p(.05, .1, .35), p(.45, .3, .85), 'Do_gi'),
 'VL-023': nk('pane', p(.30, .1, 0), p(.80, .3, 0)), 'VL-024': nk('pane', p(0, .05, .25), p(.30, .45, .80), 'Do_gi'),
 'VL-025': xd('flat', p(.1, .2, 0), p(.6, .4, .3)), 'VL-026': xd('flat', p(.1, .2, .30), p(.5, .5, .80), 'Do_gi'), 'VL-027': xd('flat', p(.1, .1, .25), p(.4, .2, .75), 'Do_gi'),
 'VL-028': xd('wall', p(.06, .15, .05), p(.5, .4, .3)), 'VL-029': xd('wall', p(.2, .2, .25), p(.5, .3, .75), 'Do_gi'), 'VL-030': xd('wall', p(.1, .2, .15), p(.55, .4, .65), 'Do_gi', S=1.2),
 'VL-031': xd('flat', p(.28, .2, .1), p(.78, .4, .5)), 'VL-032': dict(nk('tower', p(.06, .1, 0), p(.65, .2, .2), S=12.0, rong=20.0, lap_troi=True)), 'VL-033': xd('wall', p(.12, .15, .1), p(.6, .4, .55), S=1.0), 'VL-034': xd('crate', p(.1, .2, .15), p(.5, .4, .65), 'Do_gi', S=1.2, them=[('Khe', 1, 0, 1)]),
 'VL-046': dict(xd('flat', p(.12, .1, .13), p(.60, .2, .26), 'Do_gi'), rong=20.0),
 'VL-035': tn('drift', p(0, .1, 0), p(.5, .6, 0)), 'VL-036': tn('rough', p(.05, .2, 0), p(.55, .7, 0), them=[('Vet_lop', 1, 0, 1)]), 'VL-037': tn('bang_ho', p(.05, .1, 0, Do_trong=.80), p(.5, .6, 0, Do_trong=.55), them=[('Do_trong', 0, 0, 1)]), 'VL-038': tn('flat', p(.1, .1, .25), p(.5, .3, .8), 'Do_gi'),
 'VL-039': tn('dune', p(.05, .2, 0), p(.55, .8, 0), 'Do_xuoc'), 'VL-040': tn('dune', p(.05, .2, 0), p(.55, .8, 0), 'Do_xuoc'), 'VL-041': tn('flat', p(.05, .1, 0), p(.65, .3, 0)), 'VL-042': tn('flat', p(.1, .2, .2), p(.5, .6, .8), 'Do_gi'),
 'VL-043': tn('rock', p(.1, .2, .1), p(.6, .4, .6), 'Do_gi'), 'VL-044': tn('rough', p(.1, .1, .15), p(.5, .3, .65), 'Do_gi'), 'VL-045': tn('sea', p(0, 0, .12), p(.35, 0, .75), 'Do_gi', them=[('Thoi_gian', 0, 0, 1000)], S=3.0), 'VL-047': tn('trunk', p(.1, .2, .12), p(.4, .4, .62), 'Do_gi', S=.9), 'VL-048': tn('drift', p(.05, .1, 0), p(.5, .3, 0), S=2.5),
 'VL-049': va('drape', p(.06, .15, 0), p(.65, .7, 0)), 'VL-050': va('drape', p(.06, .15, 0), p(.7, .7, 0)), 'VL-051': va('drape', p(.08, .15, 0), p(.55, .8, 0), 'Do_xuoc'), 'VL-052': va('drape', p(.04, .1, 0), p(.6, .8, 0), S=.2), 'VL-056': va('drape', p(.04, .08, 0), p(.65, .6, 0), S=.2),
 'VL-053': va('skin_form', p(0, .0, 0), p(.25, .35, 0)), 'VL-054': va('skin_form', p(.35, .1, 0), p(.8, .4, 0)), 'VL-055': va('hair', p(.04, 0, .05), p(.6, 0, .45), 'Do_gi', S=.14),
 'VL-057': dict(nhom='phat_sang', ung_dung='lamp', sach=p(.05, .05, 0, Cuong_do=1.0), ban=p(.6, .4, 0, Cuong_do=1.0), quet='Cuong_do', S=.36, toi=True, them=[('Cuong_do', 1, 0, 20)], quet_k=2.0),
 'VL-058': dict(nhom='phat_sang', ung_dung='strip', sach=p(.03, .03, 0, Cuong_do=1.0), ban=p(.6, .4, 0, Cuong_do=1.0), quet='Cuong_do', S=.5, toi=True, them=[('Cuong_do', 1, 0, 20)], quet_k=2.0),
 'VL-059': dict(nhom='phat_sang', ung_dung='screen', sach=p(.05, .05, 0, Cuong_do=1.0), ban=p(.6, .5, .5, Cuong_do=1.0), quet='Cuong_do', S=.36, toi=True, them=[('Cuong_do', 1, 0, 20), ('Thoi_gian', 0, 0, 1000)], quet_k=2.0, can=60),
})
