"""Dựng tiếng động từ bản thu thật giấy phép CC0 (Freesound, qua bộ FSD50K): cắt sự kiện, khử nền, nối vòng, đổi cỡ, chồng lớp.
Bản thu gốc không nằm trong git; nguon_cc0.csv ghi mã, tên, người thu, giấy phép, SHA-256 để tải lại đúng tệp."""
import os, csv, hashlib, subprocess
from functools import lru_cache
from nen_am import *
DAY = os.path.dirname(os.path.abspath(__file__)); KHO = os.environ.get('XALO_CC0', os.path.join(os.path.expanduser('~'), '.cache', 'xalo2097-cc0')); BANG = os.path.join(DAY, 'nguon_cc0.csv')
URL = 'https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{}/{}.wav'
DUNG = set()   # mã bản thu đã dùng trong lần dựng hiện tại
@lru_cache(None)
def bang(): return {r['ma']: r for r in csv.DictReader(open(BANG, encoding='utf-8'))} if os.path.exists(BANG) else {}
@lru_cache(64)
def _lay(i):
    p = os.path.join(KHO, f'{i}.wav'); r = bang().get(i)
    if not os.path.exists(p): os.makedirs(KHO, exist_ok=True); subprocess.run(['curl', '-sSL', '--fail', '--retry', '3', '-o', p, URL.format(r['tap'], i)], check=True)
    if r: assert hashlib.sha256(open(p, 'rb').read()).hexdigest() == r['sha256'], ('bản thu đổi nội dung', i)
    raw = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i', p, '-af', 'aresample=48000:filter_size=64', '-ac', '1', '-f', 'f32le', 'pipe:1']); x = np.frombuffer(raw, '<f4').astype(float); x = signal.sosfilt(signal.butter(2, 24, 'highpass', fs=FS, output='sos'), x - x.mean()); return x / (np.abs(x).max() + 1e-9)
def lay(i): DUNG.add(str(i)); return _lay(str(i)).copy()
def doi(x, r):
    """Đổi cỡ nguồn âm: r < 1 trầm và chậm hơn, r > 1 cao và nhanh hơn."""
    if abs(r - 1) < 1e-3: return x
    if r < 1: pass
    else: x = signal.sosfiltfilt(signal.butter(6, min(22000, 21000 / r), fs=FS, output='sos'), x)
    m = int(len(x) / r); return np.interp(np.arange(m) * r, np.arange(len(x)), x) if r > 1 else signal.resample(x, m)
def mep(x, vao=.004, ra=.06): x = x.copy(); a = min(len(x) // 2, int(vao * FS)); b = min(len(x) // 2, int(ra * FS)); x[:a] *= .5 - .5 * np.cos(np.pi * np.arange(a) / max(a, 1)); x[len(x) - b:] *= .5 + .5 * np.cos(np.pi * np.arange(b) / max(b, 1)); return x
def sach(x, giam=14., pt=12):
    """Khử nền: hạ các ô phổ nằm sát sàn nhiễu của chính bản thu, tối đa `giam` dB."""
    if len(x) < 9600: return x
    f, t, Z = signal.stft(x, FS, nperseg=2048, noverlap=1536); m = np.abs(Z); san = np.percentile(m, pt, axis=1, keepdims=True) * 2.2; g = np.clip((m - san) / (m + 1e-12), 0, 1) ** .7; g = np.maximum(g, 10 ** (-giam / 20)); k = np.ones((3, 5)) / 15; g = signal.convolve2d(g, k, 'same', 'symm'); return signal.istft(Z * g, FS, nperseg=2048, noverlap=1536)[1][:len(x)]
def bao_db(x, b=.01): n = int(b * FS); m = max(1, len(x) // n); return 10 * np.log10((x[:m * n].reshape(m, n) ** 2).mean(1) + 1e-10), n
def su_kien(x, dai, thu=0, truoc=.025, cach=.35, ra=None):
    """Cắt sự kiện rõ thứ `thu` (0 = to nhất) dài tối đa `dai` giây; tự dừng khi âm đã tắt."""
    e, n = bao_db(x); e = np.convolve(e, np.ones(3) / 3, 'same'); dinh = e.max(); d = np.diff(np.r_[e[0] - 20, e]); cho = [i for i in range(1, len(e)) if e[min(len(e) - 1, i + 3)] > dinh - 16 and e[min(len(e) - 1, i + 3)] - e[max(0, i - 6)] > 7]; g = []
    for i in cho:
        if not g or (i - g[-1]) * n > cach * FS: g.append(i)
    if not g: g = [max(0, int(np.argmax(e)) - 20)]
    nl = [-(10 ** (e[i:i + int(dai * FS / n)] / 10)).sum() for i in g]; i = g[np.argsort(nl)[thu % len(g)]]; a = max(0, i * n - int(truoc * FS)); y = x[a:a + int(dai * FS)]; f, _ = bao_db(y); tat = np.where(f > f.max() - 46)[0]; b = min(len(y), (tat[-1] + 4) * n) if len(tat) else len(y); return mep(y[:b], min(truoc, .012), ra or min(.25, b / FS * .25))
def on_dinh(x, L):
    """Đoạn đều nhất dài L giây."""
    if len(x) <= L * FS: return x
    e, n = bao_db(x, .1); m = int(L * FS / n); d = [np.std(e[i:i + m]) + .25 * abs(np.median(e[i:i + m]) - np.median(e)) for i in range(0, len(e) - m + 1)]; i = int(np.argmin(d)) * n; return x[i:i + int(L * FS)]
def vong(A, x, ghep=.7, lech=.0, deu=.0):
    """Trải bản thu thành vòng kín dài A.T giây: ghép các đoạn bằng nối chéo cùng công suất ở chỗ khớp sóng nhất."""
    n = A.n; x = np.asarray(x, float)
    if deu: e, h = bao_db(x, .4); s_ = np.interp(np.arange(len(x)), (np.arange(len(e)) + .5) * h, e); x = x * 10 ** ((np.median(e) - s_) * deu / 20)
    g = int(min(ghep, len(x) / FS * .3) * FS); L = len(x); so = max(1, math.ceil(n / (L - g))); buoc = n / so; y = np.zeros(n); d = int(buoc) + g; w = np.ones(d + 1); r = np.sin(np.linspace(0, np.pi / 2, g)); w[:g] = r; w[-g:] = r[::-1]
    for k in range(so):
        i0 = int(k * buoc); m = int((k + 1) * buoc) - i0 + g; tu = L - m; o = 0 if tu <= 0 else int(A.g.uniform(0, tu)); c = x[o:o + m]
        if k:   # dịch nhẹ để sóng gặp nhau cùng pha
            dich = min(tu, int(.012 * FS)); ref = y[i0:i0 + g]
            if dich > 8: o = min(o, tu - dich); cc = signal.correlate(x[o:o + g + dich], ref, 'valid', 'fft'); o += int(np.argmax(cc)); c = x[o:o + m]
        ww = np.ones(len(c)); ww[:g] = r; ww[-g:] = r[::-1]; idx = (i0 + np.arange(len(c))) % n; np.add.at(y, idx, c * ww)
    return np.roll(y, int(lech * FS))
def dai_loc(x, lo=None, hi=None, o=2):
    if lo and hi: q = signal.butter(o, [lo, min(hi, 23000)], 'bandpass', fs=FS, output='sos')
    else: q = signal.butter(o, lo or min(hi, 23000), 'highpass' if lo else 'lowpass', fs=FS, output='sos')
    return signal.sosfilt(q, x)
def bu(x, *P):
    """Chỉnh âm sắc: các cặp (tần số, dB, độ rộng quãng tám)."""
    X = np.fft.rfft(x); f = np.maximum(np.fft.rfftfreq(len(x), 1 / FS), 1); g = sum(d * np.exp(-.5 * (np.log2(f / c) / w) ** 2) for c, d, w in P); return np.fft.irfft(X * 10 ** (g / 20), len(x))
def nho(x, muc=-20.):
    """Đưa mức trung bình về `muc` dBFS (đo phần có tiếng)."""
    e, _ = bao_db(x, .05); e = e[e > e.max() - 30]; return x * 10 ** ((muc - 10 * np.log10(np.mean(10 ** (e / 10)))) / 20)
