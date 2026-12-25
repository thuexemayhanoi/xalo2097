"""Diễn cảm và chất giọng V2: chọn lượt đọc tốt nhất, chỉnh nhịp, cao độ, cỡ thanh quản, hơi, khàn, bộ đàm, vỏ máy; xuất 10 WAV, voice.json, status.json.
Dùng: giong.py <số giọng…>. Cần: bản đọc thô của giong_doc.py ở XALO_THO, ffmpeg có rubberband, pyworld (chỉ cho giọng máy 006 và 022)."""
import os, sys, json, glob, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thuc import *
from tep_am import ghi_wav, doc_wav, GOC
from nen_am import db
from loi_thoai import LOI
from giong_doc import GIONG, NHIET, hat
import am_1
THO = os.environ.get('XALO_THO', os.path.join(os.path.expanduser('~'), '.cache', 'xalo2097-tho')); CHON = os.path.join(DAY, 'luot_doc.json')
# cảm xúc: nhịp, bán âm, dB, hơi, rung, khàn, tên
CX = dict(binh=(1., 0, 0, 0, 0, 0, 'bình tĩnh'), cang=(1.09, .9, 1.5, 0, 0, .06, 'căng thẳng'), quyet=(1., -.2, 1., 0, 0, .03, 'quyết đoán'), met=(.92, -.6, -1.8, .16, 0, .05, 'mệt mỏi'), buon=(.92, -.4, -1.8, .14, .03, 0, 'buồn'), am=(.97, .4, -.5, .05, 0, 0, 'ấm áp'), vui=(1.04, .9, .5, 0, 0, 0, 'vui'), lanh=(.93, -.5, -.5, 0, 0, 0, 'lạnh lùng'), de_doa=(.90, -.9, -.3, .04, 0, .06, 'đe dọa'), gian=(1.07, 1.3, 2., 0, 0, .16, 'giận dữ'), so=(1.05, .9, -1.2, .18, .12, 0, 'sợ hãi'), lo=(1.06, .7, -.5, .06, .06, 0, 'lo lắng'), mia=(.94, .3, 0, 0, 0, 0, 'mỉa mai'), bi_an=(.90, -.3, -2., .12, 0, 0, 'bí ẩn'), to_mo=(1., .8, 0, 0, 0, 0, 'tò mò'), yeu=(.86, -.3, -3.5, .30, .05, 0, 'yếu ớt'), loi=(1., 0, 0, 0, 0, 0, 'nhiễu lệnh'))
# giọng: nhịp, bán âm, cỡ thanh quản (dưới 1 = to, trầm), hơi, khàn, rung
NV = {1: (.98, -.2, 1., 0, 0, 0), 2: (1.05, .2, 1.01, 0, 0, 0), 3: (.92, -.6, .97, .03, .20, .04), 4: (.97, .2, 1.01, .14, 0, 0), 5: (.92, -2.4, .87, 0, .03, 0), 6: (1., -.2, 1., 0, 0, 0), 7: (.88, -.5, .97, .05, .08, .14), 8: (.95, -.9, .96, .02, .12, 0), 9: (.96, -.2, 1., 0, 0, 0), 10: (.98, .5, 1.03, 0, 0, 0), 11: (.94, .2, .99, .08, 0, 0), 12: (.97, -1., .95, 0, .05, 0), 13: (.95, -1.4, .95, 0, .12, .02), 14: (.98, 0, 1., .02, 0, 0), 15: (1.06, -1.6, .97, 0, .06, 0), 16: (1.06, 1.1, 1.05, 0, 0, 0), 17: (.95, .1, 1.02, .06, 0, 0), 18: (.93, -.8, .97, .07, .06, 0), 19: (.92, -1.2, .94, 0, .05, 0), 20: (.86, -3.2, .85, 0, .10, 0), 21: (.96, -1.6, .94, 0, .12, 0), 22: (.97, 0, 1., 0, 0, 0), 23: (1.03, -.8, .975, 0, 0, 0), 24: (1.05, .4, 1.01, 0, .02, 0), 25: (.95, -1.5, .945, 0, .10, 0)}
def loc_ff(x, chuoi): r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-f', 'f32le', '-ar', '48000', '-ac', '1', '-i', 'pipe:0', '-af', chuoi, '-f', 'f32le', '-ar', '48000', '-ac', '1', 'pipe:1'], input=np.asarray(x, '<f4').tobytes(), stdout=subprocess.PIPE, check=True); return np.frombuffer(r.stdout, '<f4').astype(float)
def uon(x, nhip, ban_am, co):
    """Đổi nhịp, cao độ và cỡ thanh quản độc lập với nhau."""
    p = 2 ** (ban_am / 12)
    if abs(co - 1) < .004 and abs(ban_am) < .05: return loc_ff(x, f'atempo={nhip:.5f}') if abs(nhip - 1) > .004 else x
    return loc_ff(x, f'asetrate={round(48000 * co)},aresample=48000,rubberband=tempo={nhip / co:.6f}:pitch={p / co:.6f}:formant=preserved:pitchq=quality:transients=mixed')
def thi_tham(x, g): f, t, Z = signal.stft(x, FS, nperseg=1024, noverlap=768); m = np.abs(Z); m = signal.convolve2d(m, np.ones((9, 1)) / 9, 'same', 'symm'); m *= np.interp(f, [0, 250, 900, 5000, 24000], [0, .15, 1, 1.25, .8])[:, None]; y = signal.istft(m * np.exp(2j * np.pi * g.random(Z.shape)), FS, nperseg=1024, noverlap=768)[1]; return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
def rung(x, sau, f=5.2):
    n = len(x); t = np.arange(n) / FS; w = np.sin(TAU * f * t + .7 * np.sin(TAU * .9 * t)); d = (.0011 * sau / .14 * w + .0013) * FS; return np.interp(np.clip(np.arange(n) - d, 0, n - 1), np.arange(n), x) * (1 + sau * .9 * w)
def khan(x, a, g): n = len(x); r = signal.sosfilt(signal.butter(2, [38, 120], 'bandpass', fs=FS, output='sos'), g.standard_normal(n)); r /= r.std(); return x * (1 + a * 1.1 * np.clip(r, -2, 2)) + a * .22 * thi_tham(x, g)
def luoc(x, D, g, tron): y = x.copy(); [y.__iadd__(tron * signal.lfilter(np.r_[np.zeros(int(d * FS)), 1.], np.r_[1., np.zeros(int(d * FS) - 1), -g], x)) for d in D]; return y
def may_phang(x, ty, giu, bac=0):
    """Giọng máy: ép đường cao độ còn `giu` phần dao động, tùy chọn theo bậc nốt."""
    import pyworld as pw
    f0, t = pw.harvest(x, FS, f0_floor=70, f0_ceil=520); sp = pw.cheaptrick(x, f0, t, FS); ap = pw.d4c(x, f0, t, FS); v = f0 > 0; m = np.median(np.log2(f0[v])); q = np.where(v, m + (np.log2(np.maximum(f0, 1)) - m) * giu, 0); q = np.where(v, np.round(q * bac) / bac if bac else q, 0); f1 = np.where(v, 2 ** q * ty[0], 0); k = np.clip(np.arange(sp.shape[1]) / ty[1], 0, sp.shape[1] - 1); i = k.astype(int); r = k - i; j = np.minimum(i + 1, sp.shape[1] - 1); sp = np.ascontiguousarray(sp[:, i] * (1 - r) + sp[:, j] * r); ap = np.ascontiguousarray(ap[:, i] * (1 - r) + ap[:, j] * r); return pw.synthesize(f1.astype(float), sp, ap, FS)
def bo_dam(x, g, lo, hi, on, meo): y = dai_loc(dai_loc(x, lo, hi, 3), lo, hi, 1); y = np.tanh(meo * y / (np.abs(y).max() + 1e-9)) / np.tanh(meo); e = np.convolve(np.abs(y), np.ones(2400) / 2400, 'same'); n = dai_loc(g.standard_normal(len(y)), lo, hi, 2); n /= n.std(); return y + on * n * (.6 + .4 * np.clip(1 - e * 6, 0, 1))
def hit(g, dai=.34, muc=.09): n = int(dai * FS); t = np.arange(n) / n; x = dai_loc(g.standard_normal(n), 500, 4200, 2); x /= np.abs(x).max(); return x * np.sin(np.pi * t ** .7) ** 2 * muc
def tia_loi(x, g):   # vấp lệnh: lặp mẩu ngắn
    i = int(len(x) * .42); m = int(.055 * FS); s = x[i:i + m] * np.hanning(m) ** .3; return np.concatenate([x[:i], s, s, s * .9, x[i:]])
def chat(k, x, j, cx, g):
    """Chất riêng của từng nhân vật sau khi đã diễn cảm."""
    x = x / (np.abs(x).max() + 1e-9)
    if k == 1: x = bu(x, (160, 1.5, .6), (3200, 1., .8))
    if k == 5:
        th = loc_ff(x, 'rubberband=pitch=0.5:pitchq=quality'); th = np.pad(th, (0, max(0, len(x) - len(th))))[:len(x)]; e = np.convolve(np.abs(x), np.hanning(3600) / 1800, 'same'); A = Am(len(x) / FS + .02, False, 500 + j); m = nho(np.asarray(am_1.may(A, 620 + 260 * np.pad(e, (0, max(0, A.n - len(e))))[:A.n] / e.max(), .5, go=.3), float), -20)[:len(x)]; t = np.arange(len(x)) / FS
        x = (x + .40 * dai_loc(th, 40, 300, 2)) * (1 + .05 * np.sin(TAU * 23 * t)); x = luoc(x, (.0071, .0113), .25, .06); x = nho(x, -20); x = x + m * (.04 + .10 * (e / e.max())); x = bu(x, (110, 4, .7), (2600, 3.5, .7), (7500, -3, .8))
    if k == 6: d = int(.013 * FS); y = np.pad(x, (d, 0))[:len(x)]; x = dai_loc(.86 * x + .32 * y, 140, None, 2); x = bu(x, (1400, 1.5, .8), (6500, -3, .8))
    if k == 10: x = bo_dam(x, g, 330, 3300, .018, 1.9)
    if k == 12: x = np.tanh(1.1 * x) / np.tanh(1.1); x = bu(x, (220, 2, .6), (1700, 2, .7))
    if k == 15: x = bu(x, (3300, 2.5, .6), (260, -1.5, .7))
    if k == 11: x = bu(x, (200, 1.5, .6), (5200, -2, .7))
    if k == 19: t = np.arange(len(x)) / FS; x = luoc(x, (.0043, .0067), .52, .24) * (1 + .07 * np.sin(TAU * 71 * t)); x = bu(x, (210, 3, .7), (2300, 2, .5), (6500, -4, .8))
    if k == 20:
        t = np.arange(len(x)) / FS; x = bu(dai_loc(x, 85, 5200, 2), (430, 5, .45), (1050, 3, .4), (3000, -3, .8)); x = luoc(x, (.0032,), .45, .28); van = hit(g, .30, .10) * (1 + .7 * np.sign(np.sin(TAU * 31 * np.arange(int(.30 * FS)) / FS))); x = np.concatenate([bu(van, (700, 6, .5)), np.zeros(int(.05 * FS)), x / np.abs(x).max()])
    if k == 21: y = bu(luoc(x, (.0026, .0049), .35, .10), (2700, 4, .7)); y = bo_dam(y, g, 220, 5600, .006, 1.0); c = lambda: dai_loc(g.standard_normal(int(.045 * FS)), 900, 4000, 2) * np.hanning(int(.045 * FS)) * .16; x = np.concatenate([c(), np.zeros(int(.03 * FS)), y / np.abs(y).max(), np.zeros(int(.05 * FS)), c()])
    if k == 22: x = np.round(dai_loc(x, 210, 9000, 2) * 220) / 220; x = luoc(x, (.0058,), .25, .16); t = np.arange(len(x)) / FS; x = x * (1 + .05 * np.sin(TAU * 48 * t))
    return x
def cat_lang(y, dau=.09, cuoi=.18): e, n = bao_db(y); q = np.where(e > e.max() - 40)[0]; a, b = max(0, q[0] * n - int(.03 * FS)), min(len(y), (q[-1] + 5) * n); y = mep(y[a:b], .008, .05); return np.pad(y, (int(dau * FS), int(cuoi * FS)))
def dung(k, j, luot):
    ten, L = LOI[k]; cx = L[j - 1][0]; g = np.random.default_rng(hat(k, j, 7)); raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', f'{THO}/{k:03d}-{j:02d}-{luot}.wav', '-f', 'f32le', '-ac', '1', '-ar', '48000', 'pipe:1']); x = np.frombuffer(raw, '<f4').astype(float); x = dai_loc(x, 60, None, 2); x = cat_lang(x, .02, .05)
    n0, p0, c0, h0, kh0, r0 = NV[k]; n1, p1, d1, h1, r1, kh1, _ = CX[cx]
    if k == 6: x = may_phang(x, (1., 1.), .35)
    if k == 22: x = may_phang(x, (1.16, 1.14), .75, 12)
    if k == 9: h1 = max(h1, .26 * max(0, 1 - (j - 1) / 5))
    x = uon(x, n0 * n1, p0 + p1 * (.4 if k in (5, 6, 20) else 1.), c0); h = min(.45, h0 + h1); r = max(r0, r1); kk = kh0 + kh1
    if k not in (6, 22):
        if kk > .01: x = khan(x, kk, g)
        if r > .01: x = rung(x, r, 5.2 if cx not in ('so', 'lo') else 7.4)
        if h > .01: x = (1 - .55 * h) * x + 1.5 * h * thi_tham(x, g)
        if cx in ('so', 'yeu', 'met') and k not in (5, 20) and j % 2: x = np.concatenate([hit(g, .36, .055 * np.abs(x).max() / .5), np.zeros(int(.04 * FS)), x])
    if cx == 'loi': x = tia_loi(x, g)
    x = chat(k, x, j, cx, g); x = cat_lang(x); dem = -21. - 2. * (k == 11) + d1; e, _ = bao_db(x, .05); x = nho(x, dem); q = np.abs(x).max(); tr = 10 ** (-3.6 / 20)
    if q > tr: s = tr * .72; m = np.abs(x) > s; x = np.where(m, np.sign(x) * (s + (tr - s) * np.tanh((np.abs(x) - s) / (tr - s))), x)
    return x
def mon(k):
    ma = f'GIONG-{k:03d}'; d = (glob.glob(f'{GOC}/tai-san/GIONG/{ma}-*') or [f'{GOC}/' + {4: 'tai-san/GIONG/GIONG-004-giong-linh', 21: 'tai-san/GIONG/GIONG-021-giong-thu-linh-mat-trang'}[k]])[0]; v2 = d + '/v2'; os.makedirs(v2, exist_ok=True); [os.remove(f) for f in glob.glob(f'{v2}/*.wav')]; C = json.load(open(CHON)) if os.path.exists(CHON) else {}; T = []; X = []
    for j, l in enumerate(LOI[k][1], 1):
        c = C.get(f'{k}-{j}', {}); x = dung(k, j, c.get('luot', 0)); t = f'{ma}-{j:02d}.wav'; ghi_wav(f'{v2}/{t}', x); h, w = doc_wav(f'{v2}/{t}'); assert h[:3] == (1, 3, FS) and np.abs(w).max() <= 10 ** (-3 / 20); X.append(x); n1, p1, d1, h1, r1, kh1, tn = CX[l[0]]
        T.append(dict(tep=t, cau=l[1], doc_la=l[2] if len(l) > 2 else l[1], cam_xuc=tn, luot_doc=c.get('luot', 0), seed=hat(k, j, c.get('luot', 0)), nhip=round(NV[k][0] * n1, 3), ban_am=round(NV[k][1] + p1, 2), giay=round(len(x) / FS, 3), dinh_dbfs=db(np.abs(w).max()), rms_dbfs=db(np.sqrt((w ** 2).mean())), may_chep=c.get('chep')))
    from tieng import anh_pho
    anh_pho(X, f'{v2}/preview.png'); cauhinh = dict(ma=ma, nhan_vat=LOI[k][0], engine='VieNeu-TTS 3.8.7 v3 Turbo ONNX CPU int8', giong_goc=GIONG[k], nhip=NV[k][0], ban_am=NV[k][1], co_thanh_quan=NV[k][2], hoi=NV[k][3], khan=NV[k][4], rung=NV[k][5], cam_xuc={CX[c][6]: dict(nhip=CX[c][0], ban_am=CX[c][1], them_db=CX[c][2], hoi=CX[c][3], rung=CX[c][4], khan=CX[c][5], nhiet=NHIET[c]) for c in dict.fromkeys(l[0] for l in LOI[k][1])}, cach_dung='giong_doc.py đọc thô, giong.py diễn cảm; thêm câu mới vào loi_thoai.py', mau=T)
    json.dump(cauhinh, open(f'{v2}/voice.json', 'w'), ensure_ascii=False, indent=1); json.dump(dict(ma=ma, cap='V2', trang_thai='Chờ QA độc lập', so_cau=10, so_cam_xuc=5, nguon=f'Lời tự viết cho dự án; giọng có sẵn "{GIONG[k]}" trong gói VieNeu-TTS, chỉnh diễn cảm bằng mã. Không thu, không nhân bản giọng người thật.', giay_phep='VieNeu-TTS v3 Turbo (Phạm Nguyễn Ngọc Bảo), Apache-2.0', dinh_dang='WAV mono PCM 24 bit 48 kHz, lưới lượng tử 20 bit', tep=[t['tep'] for t in T] + ['voice.json', 'preview.png'], cong_cu='VieNeu-TTS, ffmpeg rubberband, numpy, scipy' + (', pyworld' if k in (6, 22) else '')), open(f'{v2}/status.json', 'w'), ensure_ascii=False, indent=1)
    open(f'{v2}/{ma}.py', 'w').write(f'"""Dựng lại {ma} bản V2. Lời và chất giọng: cong-cu/v2/am/loi_thoai.py, giong.py, mục {k}."""\nimport os, sys, runpy\nP = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "cong-cu", "v2", "am", "giong.py")\nsys.argv = [P, "{k}"]; runpy.run_path(P, run_name="__main__")\n'); return T
if __name__ == '__main__':
    for k in [int(a) for a in sys.argv[1:]] or sorted(LOI): T = mon(k); print('GIONG_V2', k, LOI[k][0], sum(t['giay'] for t in T), 's', flush=True)
