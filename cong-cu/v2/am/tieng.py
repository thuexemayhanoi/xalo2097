"""Xuất tiếng động V2: bản gần và bản xa, WAV 48 kHz 24 bit, ảnh phổ, status.json. Dùng: python3 tieng.py <số mã…>"""
import sys, os, json, wave, glob, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from thuc import *
import thuc, cong_thuc as CT
GOC = os.path.abspath(os.path.join(DAY, '..', '..', '..'))
def ghi_wav(p, x):
    x = np.atleast_2d(x.T).T; z = np.round(np.clip(x, -1, 1) * 8388607).astype('<i4').view('uint8').reshape(-1, 4)[:, :3]
    with wave.open(p, 'wb') as w: w.setnchannels(x.shape[1]); w.setsampwidth(3); w.setframerate(FS); w.writeframes(z.copy().tobytes())
def doc_wav(p):
    with wave.open(p, 'rb') as w: k = (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()); b = np.frombuffer(w.readframes(k[3]), 'uint8').reshape(-1, 3)
    return k, ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int8).astype(np.int32) << 16)) / 8388608).reshape(-1, k[0])
def xa(A, x, c):
    """Bản nghe từ xa: không khí nuốt tiếng cao, tiếng vang của nơi chốn nhiều hơn tiếng thẳng."""
    y = A.loc(x, c.get('xa_lo', 70), None, 1); y = A.loc(y, None, c.get('xa_hi', 2400), 1); y = A.loc(y, None, c.get('xa_hi', 2400) * 1.6, 1); return A.vang(chuan(y), c.get('kg_xa', c['kg'] if c['kg'] not in ('phong', 'ngoai') else 'pho'), c.get('uot_xa', .55))
def anh_pho(X, p):
    from PIL import Image
    H = 300; o = []; tong = sum(len(x) for x in X); 
    for x in X:
        w = max(40, int(1180 * len(x) / tong)); f, t, Z = signal.stft(x, FS, nperseg=2048, noverlap=max(0, min(2000, 2048 - len(x) // w))); L = 20 * np.log10(np.abs(Z) + 1e-7); fy = np.geomspace(40, 20000, H)[::-1]; S_ = np.stack([np.interp(fy, f, L[:, min(L.shape[1] - 1, int(i * L.shape[1] / w))]) for i in range(w)], 1); v = np.clip((S_ - (S_.max() - 80)) / 80, 0, 1)
        o.append(np.stack([np.clip(v * 2.2 - .35, 0, 1), np.clip(v * 1.7 - .75, 0, 1) * .85 + v * .1, np.clip(.55 * np.sin(v * 2.6) + (v > .85) * (v - .85) * 3, 0, 1)], -1)); d = np.zeros((90, w, 3)); m = len(x) // w; e = np.abs(x[:m * w].reshape(w, m)).max(1); d[np.abs(np.arange(90)[:, None] - 45) < e[None] * 44 + .5] = (1, .55, .15); o[-1] = np.concatenate([o[-1], d], 0); o.append(np.ones((H + 90, 6, 3)) * .35)
    Image.fromarray((np.concatenate(o, 1) * 255).astype('uint8')).save(p, optimize=True)
def dung(k, j):
    c = CT.C[k]; A = Am(c['T'], c['lap'], k * 100 + j * 7 + 1); y = c['f'](A, j); two = isinstance(y, tuple); Y = []
    for i, x in enumerate(y if two else (y,)):
        x = np.asarray(x, float)[:A.n] if c['lap'] else np.asarray(x, float)
        if not c['lap']: x = x[:A.n]; B_ = Am(len(x) / FS + c.get('duoi', .5), False, 7); B_.n = int(B_.n); x = np.pad(x, (0, max(0, B_.n - len(x))))[:B_.n]
        else: B_ = A
        x = B_.loc(x, 24, None, 1); Y.append(B_.vang(chuan(x), c['kg'], c['uot'])[:B_.n] if c['uot'] else x)
    x = np.stack(Y, -1); z = xa(B_, x.mean(-1), c)[:B_.n]
    if not c['lap']:
        def cat(v): m = np.abs(v if v.ndim == 1 else v.max(-1)); q = np.where(m > m.max() * 10 ** (-52 / 20))[0][-1] + 1; q = min(len(v), max(q, int(.5 * FS)), int(c.get('max', c['T'] + .3) * FS)); r = v[:q].copy(); f = min(int(.04 * FS), q // 4); r[-f:] *= (np.linspace(1, 0, f) ** 1.5).reshape((-1,) + (1,) * (v.ndim - 1)); r[:24] *= np.linspace(0, 1, 24).reshape((-1,) + (1,) * (v.ndim - 1)); return r
        x, z = cat(x), cat(z)
    return x * 10 ** (-4 / 20) / np.abs(x).max(), (z * 10 ** (-12 / 20) / np.abs(z).max())
def mon(k):
    ma = f'SFX-{k:03d}'; d = glob.glob(f'{GOC}/tai-san/SFX/{ma}-*')
    if not d: d = [f'{GOC}/{CT.thu_muc(k)}']
    d = d[0]; v2 = d + '/v2'; os.makedirs(v2, exist_ok=True); c = CT.C[k]; thuc.DUNG.clear(); tep = []; X = []
    for f in glob.glob(f'{v2}/{ma}-*.wav'): os.remove(f)
    for j in range(c['n']):
        for vt, x in zip(('gan', 'xa'), dung(k, j)):
            t = f'{ma}-{j + 1:02d}-{vt}.wav'; ghi_wav(f'{v2}/{t}', x); h, w = doc_wav(f'{v2}/{t}'); noi = None
            if c['lap']: buoc = np.abs(np.diff(w, axis=0)); noi = [round(float(np.abs(w[0] - w[-1]).max()), 5), round(float(np.percentile(buoc, 99.9)), 5)]; assert noi[0] <= max(noi[1] * 1.6, .002), (ma, 'nối vòng', noi)
            assert h[1:3] == (3, FS) and db(np.abs(w).max()) <= -3; e, _ = bao_db(w.mean(-1), .1)
            tep.append(dict(tep=t, vi_tri=vt, kenh=h[0], thoi_luong_giay=round(h[3] / FS, 3), dinh_dbfs=db(np.abs(w).max()), rms_dbfs=db(np.sqrt((w ** 2).mean())), san_dbfs=round(float(np.percentile(e, 5)), 1), noi_vong_chenh_va_buoc_p999=noi))
            if vt == 'gan' or j == 0: X.append(w.mean(-1))
    X = X[:1] + X[2:] + X[1:2]; anh_pho(X, f'{v2}/preview.png'); ng = [dict(ma='freesound ' + i, ten=bang()[i]['ten'], nguoi_thu=bang()[i]['nguoi'], giay_phep='CC0 1.0', sha256=bang()[i]['sha256']) for i in sorted(thuc.DUNG, key=int)]
    open(f'{v2}/{ma}.py', 'w').write(f'"""Dựng lại {ma} bản V2. Công thức: cong-cu/v2/am/cong_thuc.py, mục {k}."""\nimport os, sys, runpy\nP = os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "cong-cu", "v2", "am", "tieng.py")\nsys.argv = [P, "{k}"]; runpy.run_path(P, run_name="__main__")\n')
    json.dump(dict(ma=ma, cap='V2', trang_thai='Chờ QA độc lập', nguon=('Bản thu thật CC0 trên Freesound (qua bộ FSD50K), cắt, ghép vòng, phối lớp' if ng else 'Tổng hợp nguyên bản của dự án') + (' cùng tiếng tổng hợp của dự án' if ng and c.get('th') else ''), giay_phep='CC0 1.0 cho từng bản thu; phần dựng thuộc chủ dự án' if ng else 'Thuộc chủ dự án', ban_thu=ng, dinh_dang='WAV PCM 24 bit 48 kHz', lap_vong=c['lap'], so_bien_the=c['n'], mo_ta_nghe=c['mt'], tep=tep, cong_cu='numpy, scipy, ffmpeg', seed=k * 100 + 1), open(f'{v2}/status.json', 'w'), ensure_ascii=False, indent=1); return tep
if __name__ == '__main__':
    for k in [int(a) for a in sys.argv[1:]] or sorted(CT.C):
        t = mon(k); print('SFX_V2', k, len(t), round(sum(os.path.getsize(f) for f in glob.glob(f'{GOC}/tai-san/SFX/SFX-{k:03d}-*/v2/*.wav')) / 1e6, 1), 'MB', flush=True)
