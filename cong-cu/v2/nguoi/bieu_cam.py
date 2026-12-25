"""15 biểu cảm, khẩu hình tiếng Việt (tổ hợp cơ mặt) và cách đọc một câu thành chuỗi khẩu hình."""
import re, unicodedata
E, B, M, N = 'eye-', 'eyebrows-', 'mouth-', 'nose-'
BIEU_CAM = {
 'binh_thuong': {M+'corner-puller': .12},
 'mim_cuoi': {M+'corner-puller': .55, E+'slit': .18, B+'extern-up': .10},
 'cuoi_lon': {M+'upward-retraction': .56, M+'open': .17, M+'corner-puller': .46, M+'elevation': .10, N+'elevation': .05, E+'slit': .48, B+'up': .12, N+'dilatation': .2},
 'buon': {B+'inner-up': .85, M+'depression': .62, E+'closure': .12, N+'depression': .2},
 'khoc_nen': {B+'inner-up': 1.0, B+'down': .35, E+'slit': .75, M+'depression': .55, M+'depression-retraction': .22, M+'compression': .30, N+'elevation': .35, 'neck-platysma': .5},
 'gian': {B+'down': 1.0, E+'opened-up': .42, M+'parling': .55, M+'elevation': .40, M+'depression': .45, M+'open': .05, N+'dilatation': .9, N+'elevation': .55, 'neck-platysma': .08},
 'quat': {B+'down': 1.0, E+'opened-up': .2, M+'open': .56, M+'depression-retraction': .10, M+'elevation': .62, N+'dilatation': .9, N+'elevation': .55, 'neck-platysma': .0},
 'so': {B+'inner-up': .85, B+'up': .55, E+'opened-up': .95, M+'retraction': .30, M+'parling': .45, M+'open': .12, M+'elevation': .22, 'neck-platysma': .15},
 'hoang_hot': {B+'inner-up': .7, B+'up': .9, E+'opened-up': 1.1, M+'open': .50, M+'retraction': .06, M+'elevation': .45, 'neck-platysma': .0},
 'ngac_nhien': {B+'up': .75, B+'inner-up': .75, B+'extern-up': .25, E+'opened-up': .8, M+'open': .30, M+'protusion': .18},
 'ghe_tom': {N+'elevation': .95, N+'compression': .5, B+'down': .55, E+'slit': .40, M+'elevation': .45, M+'depression': .25},
 'dau_don': {B+'down': .75, B+'inner-up': .45, E+'slit': 1.0, M+'part-later': .42, M+'upward-retraction': .18, N+'elevation': .5, 'neck-platysma': .15},
 'met_moi': {E+'closure': .52, B+'inner-up': .60, M+'depression': .42, M+'parling': .38, M+'open': .05, N+'depression': .25},
 'nghi_ngo': {B+'left-extern-up': .95, B+'left-up': .45, B+'right-down': .70, E+'right-slit': .45, E+'left-slit': .12, M+'pursing': .22, M+'compression': .22},
 'quyet_tam': {B+'down': .42, B+'extern-up': .30, E+'slit': .16, M+'compression': .62, M+'elevation': .10, N+'dilatation': .55},
}
# neck-platysma kéo rách khoé miệng khi đang há: chỉ dùng mạnh lúc ngậm miệng
KHAU_HINH = {
 'nghi': {}, 'A': {M+'open': .52, M+'parling': .20}, 'AW': {M+'open': .32, M+'parling': .25}, 'E': {M+'open': .26, M+'retraction': .60, M+'parling': .20}, 'EE': {M+'open': .13, M+'retraction': .75, M+'parling': .30}, 'I': {M+'open': .05, M+'retraction': .85, M+'parling': .30},
 'O': {M+'open': .36, M+'protusion': .50, M+'pursing': .25}, 'OO': {M+'open': .20, M+'protusion': .60, M+'pursing': .50}, 'U': {M+'open': .07, M+'protusion': .55, M+'pursing': .78}, 'UW': {M+'open': .05, M+'retraction': .42, M+'parling': .45, M+'depression': .10}, 'OW': {M+'open': .34, M+'part-later': .25, M+'parling': .10, M+'depression': .12},
 'MBP': {M+'compression': .62}, 'PHV': {M+'compression': .22, M+'elevation': .24, M+'open': .06}, 'TDN': {M+'open': .07, M+'parling': .38, M+'elevation': .42}, 'KG': {M+'open': .27, M+'corner-puller': .12, M+'depression': .18}, 'CHX': {M+'open': .06, M+'protusion': .28, M+'part-later': .20}, 'H': {M+'open': .42, M+'protusion': .10, M+'part-later': .10},
}
NGUYEN = [('ươ', ('UW', 'OW')), ('uô', ('U', 'OO')), ('iê', ('I', 'EE')), ('yê', ('I', 'EE')), ('ưa', ('UW', 'OW')), ('ua', ('U', 'OW')), ('ia', ('I', 'OW')), ('ô', ('OO',)), ('ơ', ('OW',)), ('ư', ('UW',)), ('ă', ('A',)), ('â', ('AW',)), ('ê', ('EE',)), ('a', ('A',)), ('e', ('E',)), ('o', ('O',)), ('u', ('U',)), ('i', ('I',)), ('y', ('I',))]
PHU = [('ngh', 'KG'), ('ng', 'KG'), ('nh', 'CHX'), ('ph', 'PHV'), ('th', 'TDN'), ('tr', 'CHX'), ('ch', 'CHX'), ('kh', 'KG'), ('gh', 'KG'), ('gi', 'CHX'), ('qu', 'U'), ('m', 'MBP'), ('b', 'MBP'), ('p', 'MBP'), ('v', 'PHV'), ('t', 'TDN'), ('đ', 'TDN'), ('n', 'TDN'), ('l', 'TDN'), ('d', 'CHX'), ('s', 'CHX'), ('x', 'CHX'), ('r', 'CHX'), ('c', 'KG'), ('k', 'KG'), ('g', 'KG'), ('h', 'H')]
def _bo_dau(t):
    t = unicodedata.normalize('NFD', t.lower()); return unicodedata.normalize('NFC', ''.join(c for c in t if c not in '\u0300\u0301\u0303\u0309\u0323'))
def doc(cau, t0, moi=.21):
    """Câu tiếng Việt → [(giây, khẩu hình)]; mỗi tiếng một nhịp, dấu câu thì ngậm miệng."""
    K, t = [(t0 - .08, 'nghi')], t0
    for tu in re.findall(r'[\wÀ-ỹ]+|[,.!?]', cau):
        if tu in ',.!?': K.append((t + .04, 'nghi')); t += .22; continue
        w = _bo_dau(tu); d = next(((p, v) for p, v in PHU if w.startswith(p)), None); seq = []
        if d: seq.append((d[1], .22)); w = w[len(d[0]):]
        n = next(((p, v) for p, v in NGUYEN if w.startswith(p)), None)
        if n: k = len(n[1]); seq += [(v, .56 / k) for v in n[1]]; w = w[len(n[0]):]
        if w:
            c = next((v for p, v in PHU if w.startswith(p)), None) or next((v[0] for p, v in NGUYEN if w.startswith(p)), None)
            if c: seq.append((c, .22))
        s = sum(q for _, q in seq) or 1
        for v, q in seq: K.append((t, v)); t += moi * q / s
    K.append((t + .05, 'nghi')); return K
