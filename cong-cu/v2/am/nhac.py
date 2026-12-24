"""Xuất nhạc V2: bản tổng stereo và từng lớp mono (cộng lại ra bản tổng phần giữa), WAV 48 kHz 24 bit, điểm cắt, ảnh phổ, status.json. Dùng: python3 nhac.py <số…>"""
import sys, os, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ban_nhac import *
from tep_am import ghi_wav, doc_wav, GOC
from nen_am import db
TEN = dict(trong='nhịp và bộ gõ', hoa_am='hòa âm', chu_de='giai điệu', nen='nền ngân', doi_giong='giai điệu đối', hoi_day='bè nền mảnh', phong='không khí phòng')
DU = {14: 180, 34: 6, 35: 90, 38: 3, 39: 3, 40: 4, 37: 180, 26: 240}   # thời lượng tối thiểu theo yêu cầu
def dau_hieu():
    b = Ban(5, 84, 101); b.ngat('cb_s', 'X.xx.xX.', [26, 26, 26, 28], 0, .5, 1, 104); b.nhip_go('ph', '..x...x.', 0, .5, 1, v=84, pan=.2); no_(b, 0, 112); b.giai('ho', dich(TSK[:4], 62), 0, 110); b.giai('tb', dich(TSK[:4], 50), 0, 112); no_(b, 4, 122); dong(b, [(38, '5', 2.2)], 4, 114, be=('tu', 'tb', 'ho', 'tp')); b.giai('ho', [(74, 2)], 4, 112); b.not_('ch', 62, 4, 2, 90, 'chu_de'); return b
def meo(x):   # méo nhẹ kiểu băng cũ cho nhạc hồi tưởng
    n = len(x); t = np.arange(n) / FS; d = (.0016 * np.sin(TAU * .7 * t) + .00025 * np.sin(TAU * 6.1 * t)) * FS + .002 * FS; q = np.clip(np.arange(n) - d, 0, n - 1); return np.stack([np.interp(q, np.arange(n), x[:, c]) for c in range(x.shape[1])], 1)
def gon(z, L, ra=.6):
    """Bỏ khoảng lặng đầu và cuối, giữ đuôi ngân."""
    m = np.abs(z).max(1); i = np.where(m > 10 ** (-58 / 20))[0]; a = max(0, i[0] - int(.02 * FS)); j = np.where(m > 10 ** (-50 / 20))[0][-1]; b = min(len(z), j + int(.15 * FS)); f = np.ones(b - a); q = min(int(ra * FS), (b - a) // 4); f[-q:] = np.linspace(1, 0, q) ** 1.5; return z[a:b] * f[:, None], {k: v[a:b] * f[:, None] for k, v in L.items()}, a / FS
def anh(z, L, cat, p):
    from PIL import Image, ImageDraw
    x = z.mean(1); w = 1200; H = 280; f, t, Z = signal.stft(x, FS, nperseg=4096, noverlap=max(0, min(4000, 4096 - len(x) // w))); S_ = 20 * np.log10(np.abs(Z) + 1e-7); fy = np.geomspace(30, 16000, H)[::-1]; I = np.stack([np.interp(fy, f, S_[:, min(S_.shape[1] - 1, i * S_.shape[1] // w)]) for i in range(w)], 1); v = np.clip((I - I.max() + 80) / 80, 0, 1); A = np.stack([np.clip(v * 2.2 - .35, 0, 1), np.clip(v * 1.7 - .75, 0, 1) * .85 + v * .1, .55 * np.sin(v * 2.6)], -1); o = [A]
    for i, (k, y) in enumerate(L.items()): m = np.abs(y.mean(1)); e = np.array([m[int(c * len(m) / w):int((c + 1) * len(m) / w)].max() for c in range(w)]); d = np.full((64, w, 3), .07); d[np.abs(np.arange(64)[:, None] - 32) < e[None] / max(np.abs(z).max(), 1e-9) * 31 + .4] = ((1, .55, .15), (.35, .75, 1), (.6, .95, .5), (.9, .6, .95))[i % 4]; o.append(d)
    im = Image.fromarray((np.clip(np.concatenate(o, 0), 0, 1) * 255).astype('uint8')); dr = ImageDraw.Draw(im); [dr.line([(c / (len(x) / FS) * w, 0), (c / (len(x) / FS) * w, im.height)], fill=(255, 255, 255)) for c in cat if 0 < c < len(x) / FS]; im.save(p, optimize=True)
def bai(k, ham=None):
    b = (ham or G[k])(); z, L = b.xong(); 
    if getattr(b, 'meo', False): z = meo(z); L = {a: meo(v) for a, v in L.items()}
    z, L, a = gon(z, L, .25 if len(z) < 8 * FS else .8); du = int(DU.get(k, 0) * FS) - len(z); z = np.pad(z, ((0, max(0, du)), (0, 0))); L = {i: np.pad(v, ((0, max(0, du)), (0, 0))) for i, v in L.items()}; q = 10 ** (-4 / 20) / np.abs(z).max(); return z * q, {i: v * q for i, v in L.items()}, sorted(round(c - a, 2) for c in b.cat if .5 < c - a < len(z) / FS - .3) or [round(float(np.argmax(np.convolve(np.abs(z).max(1), np.ones(960) / 960, 'same'))) / FS, 2)], b
def mon(k):
    ma = f'NHAC-{k:03d}'; d = (glob.glob(f'{GOC}/tai-san/NHAC/{ma}-*') or [f'{GOC}/' + {5: 'tai-san/NHAC/NHAC-005-chu-de-linh', 13: 'tai-san/NHAC/NHAC-013-nen-mua-5-len-quy-dao', 37: 'tai-san/NHAC/NHAC-037-nhac-ket-loat-phim', 43: 'tai-san/NHAC/NHAC-043-chu-de-ke-nuot-sao'}[k]])[0]; v2 = d + '/v2'; os.makedirs(v2, exist_ok=True); [os.remove(f) for f in glob.glob(f'{v2}/*.wav')]; tep = []; dung = set()
    def ghi(ten, x, mt):
        n = 40 * 60 * 0 + int(48e6 / (3 * (1 if x.ndim == 1 else 2))); P = [x[i:i + n] for i in range(0, len(x), n)] if len(x) > n else [x]; 
        if len(P) > 1: c = [int(round(s * FS)) for s in CAT if s * FS < n]; m = c[-1]; P = [x[:m], x[m:]]
        for i, y in enumerate(P): t = f'{ma}-{ten}' + (f'-phan{i + 1}' if len(P) > 1 else '') + '.wav'; ghi_wav(f'{v2}/{t}', y); h, w = doc_wav(f'{v2}/{t}'); assert h[1:3] == (3, FS) and np.abs(w).max() <= 10 ** (-3 / 20); tep.append(dict(tep=t, noi_dung=mt, kenh=h[0], thoi_luong_giay=round(h[3] / FS, 2), dinh_dbfs=db(np.abs(w).max()), rms_dbfs=db(np.sqrt((w ** 2).mean()))))
    z, L, CAT, b = bai(k); anh(z, L, CAT, f'{v2}/preview.png'); ghi('mix', z, 'bản tổng'); [ghi('lop-' + a.replace('_', '-'), v.mean(1), 'lớp ' + TEN[a]) for a, v in L.items()]; dung |= b.dung; sai = float(np.abs(sum(v.mean(1) for v in L.values()) - z.mean(1)).max()); them = {}
    for t, h, mt in ([('dau-hieu-5s', dau_hieu, 'dấu hiệu kênh 5 giây')] if k == 1 else [('ban-diu', n042b, 'bản dịu cho con non')] if k == 42 else []): z2, L2, c2, b2 = bai(k, h); ghi(t + '-mix', z2, mt); [ghi(t + '-lop-' + a.replace('_', '-'), v.mean(1), mt + ', lớp ' + TEN[a]) for a, v in L2.items()]; dung |= b2.dung; them[t] = c2
    open(f'{v2}/{ma}.py', 'w').write(f'"""Dựng lại {ma} bản V2. Nốt nhạc: cong-cu/v2/am/ban_nhac.py, hàm n{k:03d}."""\nimport os, sys, runpy\nP = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "cong-cu", "v2", "am", "nhac.py")\nsys.argv = [P, "{k}"]; runpy.run_path(P, run_name="__main__")\n')
    json.dump(dict(ma=ma, cap='V2', trang_thai='Chờ QA độc lập', nguon='Giai điệu và phối đều tự viết trong dự án; tiếng nhạc cụ lấy từ thư viện mẫu VSCO 2 Community Edition của Versilian Studios', giay_phep='Bản nhạc thuộc chủ dự án; mẫu nhạc cụ CC0', bo_mau=dict(url=GOI, sha256='d02d87b0804194fcb43c8f56cf01a4ef938d4487ffc5e545500bbfe3d20b828f', bo=sorted(dung)), dinh_dang='WAV PCM 24 bit 48 kHz, lưới lượng tử 20 bit', nhip_moi_phut=b.nh, so_not=b.dem, diem_cat_giay=CAT, diem_cat_ban_phu=them, lop=[TEN[a] for a in L], sai_lech_tong_cac_lop=round(sai, 6), tep=tep, cong_cu='numpy, scipy, ffmpeg', seed=k), open(f'{v2}/status.json', 'w'), ensure_ascii=False, indent=1); return tep, d
if __name__ == '__main__':
    for k in [int(a) for a in sys.argv[1:]] or sorted(G): t, d = mon(k); print('NHAC_V2', k, len(t), t[0]['thoi_luong_giay'], 's', round(sum(os.path.getsize(f) for f in glob.glob(f'{d}/v2/*.wav')) / 1e6, 1), 'MB', flush=True)
