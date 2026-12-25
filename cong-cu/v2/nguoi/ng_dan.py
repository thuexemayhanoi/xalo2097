"""Các nhân vật V2 dựng từ thông số V1 (giới, tuổi, chiều cao, cân nặng) với gương mặt riêng. Mỗi hàm nXXX trả (nhân vật, tham số cho giao)."""
from do_them import *
import do_them as T
from do_dung import *
import do_dung as DD, chuyen_dong as CD
AM, AF, YM, YF, OM, OF = 'middleage_asian_male', 'middleage_asian_female', 'young_asian_male', 'young_asian_female', 'old_asian_male', 'old_asian_female'
DEN = (.020, .013, .010); NAU = (.045, .024, .014); MUOI = (.17, .155, .145); BAC = (.46, .44, .41)
def co_ban(ma, tao, toc=('short04', 'vuot', {}), da={}, mau_toc=DEN, giay=('shoes04', (.050, .036, .026)), rig=None):
    N = Nguoi(ma).tao(ten_rig=rig, **tao); N.co_mat(); G.da(N, **{**dict(nhan=(.74, .60, .48), nep=max(0., min(1., (tao.get('tuoi', .5) - .60) / .22))), **da}); G.mat_uot(N); key, kieu, kw = toc; N.them_do('hair', key, 'Hair'); N.key_toc = key; T.ha_rang(N, .0042, .0036); key.startswith('bob') and T.ep_toc(N, key); cat = key in ('bob01', 'bob02', 'long01', 'braid01'); cat and T.mo_mat(N, key, .027 if key in ('braid01', 'bob01') else .040); buoc = T.mep_buoc(N, key) if key.startswith('ponytail') else None; buoc and T.cat_the(N, key, .002); T.nen_da_dau(N, key, mau_toc); max(mau_toc) > .12 and long_may(N, [q * .72 for q in mau_toc])
    if kieu == 'dai': T.toc_dai(N, key, mau=mau_toc, **{**dict(goc_buoc=buoc), **kw})
    else: G.toc_soi(N, key, kieu, mau=mau_toc, **{'the_an': not cat, **(dict(ben=.0055, giu=.60, kin=True, xa=.021) if key in ('short02', 'short03') else {}), **kw})
    if cat: T.cat_the(N, key, {'braid01': .006, 'bob01': .021}.get(key, .010))
    if giay: o = N.them_do('clothes', giay[0], 'Clothes'); o.data.materials.clear(); o.data.materials.append(vai_moi(N, 'giay', giay[1], ban=.4, bac=.4, nhau=.25, nham=.62, det=300))
    return N
def long_may(N, mau):
    """Lông mày của người tóc bạc: cùng tông tóc, sẫm hơn một chút."""
    for k, o in N.phu.items():
        if not k.startswith('eyebrow'): continue
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    for l in list(n.inputs['Base Color'].links): m.node_tree.links.remove(l)
                    n.inputs['Base Color'].default_value = (*mau, 1)
def dang(N):
    for o in N.rig.children_recursive:   # xương biến dạng sau cùng: vát cạnh và độ dày tính ở dáng gốc, không đổi lưới theo tư thế
        if o.type == 'MESH' and any(m.type == 'BEVEL' for m in o.modifiers):
            for i, m in enumerate(o.modifiers):
                if m.type == 'ARMATURE': o.modifiers.move(i, len(o.modifiers) - 1); break
    for b in N.rig.pose.bones: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = (1, 0, 0, 0)
    CD.dang_dung(N, lech=1.0 if sum(map(ord, N.ma)) % 2 else -.7); return CD.chan_phang(N)
def ten_nhom(N, ten):
    """Đưa người vào một bộ sưu tập riêng, đặt tên như V1."""
    c = bpy.data.collections.new(ten); N.sc.collection.children.link(c)
    for o in [N.rig, *N.rig.children_recursive]:
        for q in list(o.users_collection): q.objects.unlink(o)
        c.objects.link(o)
    return c

def n021(tam):
    ma = 'NGUOI-021'; L = []
    A = co_ban(ma + '_1', dict(gioi=1., tuoi=.37, nang=.46, cao=.52, co=.46, da=YM, cao_m=1.74, mat={'head-oval': .5, 'nose-scale-horiz-incr': .35, 'mouth-scale-horiz-incr': .2, 'eye-scale-incr': .15, 'chin-height-incr': .2}), ('short01', 'dung', dict(n=64000, dai=(.028, .013, .010))), dict(rau=.10), rig=ma + '_rig_1')
    mac(A, 'male_casualsuit04', [1, 0], [vai_moi(A, 'ao_thun', (.105, .165, .215), ban=.25, bac=.35, nhau=.5, seed=1), vai_moi(A, 'quan', (.060, .062, .068), ban=.35, dau=.15, nhau=.8, seed=2)])
    T.mieng(A, 'va_ao', vai_moi(A, 'va', (.22, .13, .06), ban=.3), (.075, T.z_(A, .66)), .075, .065, day=.0016); L.append(A)
    B = co_ban(ma + '_2', dict(gioi=1., tuoi=.60, nang=.60, cao=.44, co=.52, da=AM, cao_m=1.67, mat={'head-square': .55, 'nose-volume-incr': .4, 'nose-hump-incr': .3, 'chin-width-incr': .4, 'mouth-angles-down': .3, 'eye-bag-incr': .5, 'cheek-volume-incr': .25, 'eyebrows-trans-down': .2}), ('short04', 're', {}), dict(rau=.22), mau_toc=(.075, .062, .055), rig=ma + '_rig_2')
    mac(B, 'male_casualsuit03', [0, 1], [vai_moi(B, 'so_mi', (.235, .090, .058), ban=.28, bac=.4, nhau=.8, seed=3), vai_moi(B, 'quan', (.115, .098, .078), ban=.35, nhau=.8, seed=4)])
    from ng_quan import _ghi_le
    vb = vai_moi(B, 'ghi_le', (.060, .066, .058), ban=.35, bac=.04, nhau=.6, seed=5); _ghi_le(B, vb); [T.tui(B, f'tui_{int(x * 1000)}', vb, (x * 1.1, T.z_(B, .16)), .085, .10, .014) for x in (-.085, .085)]
    L.append(B)
    C = co_ban(ma + '_3', dict(gioi=1., tuoi=.52, nang=.50, cao=.60, co=.40, da=AM, cao_m=1.79, mat={'head-rectangular': .5, 'nose-scale-vert-incr': .4, 'nose-curve-convex': .3, 'chin-prominent-incr': .3, 'cheek-bones-incr': .5, 'mouth-scale-horiz-decr': .2, 'eye-scale-decr': .15}), ('short03', 'vuot', dict(dai=(.024, .016, .012))), dict(rau=.30), mau_toc=NAU, rig=ma + '_rig_3')
    mac(C, 'male_casualsuit02', [0, 1], [vai_moi(C, 'ao_len', (.080, .125, .070), det=380, ban=.22, bac=.3, nhau=.45, seed=6), vai_moi(C, 'quan', (.092, .078, .058), ban=.40, dau=.2, nhau=.8, seed=7)])
    vm = vai_moi(C, 'mu', (.125, .105, .070), ban=.35, bac=.08, nhau=.4, seed=8); T.mu(C, 'mu_luoi_trai', vm, vanh=('luoi', .072)); L.append(C)
    for i, N in enumerate(L): dang(N); N.rig.location.x = -.76 + .76 * i; ten_nhom(N, f'{ma}_ban_{i + 1}')
    return L, dict(cao=1.79, nhe=True)

def n022(tam):
    ma = 'NGUOI-022'; L = []
    A = co_ban(ma + '_1', dict(gioi=0., tuoi=.37, nang=.48, cao=.45, co=.45, da=YF, cao_m=1.63, mat={'head-oval': .5, 'nose-scale-horiz-incr': .2, 'eye-scale-incr': .25, 'mouth-lowerlip-volume-incr': .2, 'chin-triangle': .3}), ('bob01', 'dai', dict(dai=(.06, .14), n=19000, lon=.80)), dict(nhan=(.80, .66, .55)), mau_toc=(.040, .025, .017), rig=ma + '_rig_1')
    va = vai_moi(A, 'so_mi', (.205, .115, .072), ban=.34, bac=.22, dau=.08, nhau=.8, seed=1); mac(A, 'male_casualsuit03', [0, 1], [va, vai_moi(A, 'quan', (.078, .080, .088), ban=.42, bac=.3, dau=.10, nhau=.8, seed=2)]); T.so_mi_chi_tiet(A, vai_moi(A, 'so_mi_dap', (.200, .112, .070), ban=.30, bac=.04, dau=.06, nhau=.5, seed=4), G.vl(A, 'cuc', (.055, .040, .030), .45)); L.append(A)
    B = co_ban(ma + '_2', dict(gioi=0., tuoi=.45, nang=.55, cao=.52, co=.52, da=AF, cao_m=1.68, mat={'head-round': .4, 'nose-point-width-incr': .3, 'cheek-bones-incr': .4, 'mouth-scale-horiz-incr': .25, 'eyebrows-angle-up': .2}), ('ponytail01', 'dai', dict(dai=(.09, .16), n=17000, lon=.22, so_lon=700, bay=.025)), dict(nhan=(.70, .56, .44)), mau_toc=(.030, .019, .014), rig=ma + '_rig_2')
    mac(B, 'female_casualsuit01', [0, 1], [vai_moi(B, 'ao_thun', (.060, .150, .160), ban=.25, bac=.10, nhau=.5, seed=3), vai_moi(B, 'quan', (.105, .090, .068), ban=.35, dau=.12, nhau=.8, seed=4)])
    td = vai_moi(B, 'tap_de', (.215, .165, .095), ban=.40, dau=.30, bac=.04, nhau=.7, seed=5); T.bao(B, 'tap_de', td, -72, 72, T.z_(B, .74), T.z_(B, -.62), off=.008, loe=.03, nep=.006, hang=34, cot=48, ngoi=.075); [T.day_deo(B, f'day_{k}', td, [(k * .085, -.12, T.z_(B, .73)), tuple(T.vai_dinh(B, k * .088)), (k * .06, .075, T.z_(B, .84)), (0, .09, T.z_(B, .70))], .012) for k in (-1, 1)]; L.append(B)
    C = co_ban(ma + '_3', dict(gioi=0., tuoi=.72, nang=.56, cao=.40, co=.42, da=OF, cao_m=1.59, mat={'head-fat-incr': .3, 'nose-volume-incr': .3, 'eye-bag-incr': .5, 'mouth-angles-down': .25, 'cheek-volume-incr': .2, 'neck-double-incr': .2}), ('ponytail01', 'dai', dict(dai=(.08, .14), n=17000, lon=.22, so_lon=700, bay=.025)), dict(nhan=(.78, .64, .52)), mau_toc=MUOI, rig=ma + '_rig_3')
    mac(C, 'male_casualsuit02', [0, 1], [vai_moi(C, 'ao_dai_tay', (.175, .130, .110), det=420, ban=.2, bac=.08, nhau=.45, seed=6), vai_moi(C, 'quan', (.060, .055, .060), ban=.3, nhau=.9, seed=7)])
    kh = vai_moi(C, 'khan_vai', (.32, .155, .060), det=330, ban=.15, bac=.3, nhau=.4, seed=8); DD.khan(C, kh, .85, 'khan_len', long_=.014, ha=.012); L.append(C)
    for i, N in enumerate(L): dang(N); N.rig.location.x = -.76 + .76 * i; ten_nhom(N, f'{ma}_ban_{i + 1}')
    return L, dict(cao=1.68, nhe=True)
