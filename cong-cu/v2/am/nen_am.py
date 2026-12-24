"""Bộ tổng hợp tiếng động V2: động cơ, va đập, nước, gió, máy điện, sinh vật… bằng mô hình vật lý đơn giản. Không dùng bản thu.
Mỗi tiếng dựng ở 48 kHz; tiếng lặp dựng theo vòng tròn nên đầu và cuối khớp tuyệt đối."""
import math
import numpy as np
from scipy import signal
FS = 48000; TAU = 2 * math.pi
def db(a): return round(20 * math.log10(max(float(a), 1e-10)), 2)
class Song(np.ndarray):
    """Đoạn sóng: cộng hai đoạn dài ngắn khác nhau thì tự chèn im lặng ở cuối."""
    def __add__(a, b):
        if isinstance(b, np.ndarray) and a.ndim == b.ndim == 1 and len(a) != len(b): n = max(len(a), len(b)); a = np.pad(np.asarray(a), (0, n - len(a))); b = np.pad(np.asarray(b), (0, n - len(b))); return (a + b).view(Song)
        return np.ndarray.__add__(a, b)
    __radd__ = __add__
def _song(f): return lambda *a, **k: np.asarray(f(*a, **k)).view(Song)
class Am:
    """Ngữ cảnh dựng một biến thể: độ dài, vòng lặp hay một lần, bộ số ngẫu nhiên."""
    def __init__(s, giay, vong=False, seed=1): s.T = giay; s.n = int(round(giay * FS)); s.vong = vong; s.g = np.random.default_rng(seed); s.t = np.arange(s.n) / FS; s.y = np.zeros(s.n)
    # ---- nguồn
    def on(s, doc=0., n=None):
        """Nhiễu có độ dốc phổ: 0 trắng, 1 hồng, 2 nâu. Tuần hoàn theo độ dài."""
        n = n or s.n; X = np.fft.rfft(s.g.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / FS); f[0] = f[1]
        if doc: X *= (np.maximum(f, 18) / 1000) ** (-doc / 2)
        x = np.fft.irfft(X, n); return x / x.std()
    def cham(s, hz, a=0., b=1., n=None):
        """Đường cong ngẫu nhiên trôi chậm trong [a, b], tuần hoàn."""
        n = n or s.n; X = np.fft.rfft(s.g.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / FS); X *= np.exp(-(f / hz) ** 2); X[0] = 0; x = np.fft.irfft(X, n); x = x / (x.std() + 1e-12); return a + (b - a) * (.5 + .5 * np.tanh(x * .9))
    # ---- lọc
    def sos(s, x, q):
        if s.vong and len(x) == s.n: return signal.sosfilt(q, np.concatenate([x, x]))[s.n:]
        return signal.sosfilt(q, x)
    def loc(s, x, lo=None, hi=None, o=2):
        if lo and hi: q = signal.butter(o, [lo, min(hi, 23000)], 'bandpass', fs=FS, output='sos')
        elif lo: q = signal.butter(o, lo, 'highpass', fs=FS, output='sos')
        else: q = signal.butter(o, min(hi, 23000), 'lowpass', fs=FS, output='sos')
        return s.sos(x, q)
    def cong(s, x, f, q, a=1.):
        """Bộ cộng hưởng: tần số f, độ nét q."""
        b, a_ = signal.iirpeak(min(f, 22000), q, fs=FS); return a * s.sos(x, signal.tf2sos(b, a_))
    def formant(s, x, F): return sum(s.cong(x, f, q, a) for f, q, a in F)
    def quet(s, x, f, rong=.5, k=28, lo=40, hi=16000):
        """Dải lọc chạy theo thời gian: f(t) là tần số giữa, rong tính bằng quãng tám."""
        c = np.geomspace(lo, hi, k); buoc = np.log2(c[1] / c[0]); L = np.log2(np.maximum(f, 20)); y = np.zeros(len(x))
        for ci in c:
            w = np.exp(-.5 * ((L - np.log2(ci)) / max(rong * .5, buoc * .6)) ** 2)
            if w.max() > .004: y += s.loc(x, ci * 2 ** (-buoc * .5), min(22000, ci * 2 ** (buoc * .5)), 1) * w
        return y
    # ---- đặt sự kiện
    def dat(s, y, t, e, a=1.):
        i = int(round(t * FS)); m = len(e)
        if s.vong: np.add.at(y, (i + np.arange(m)) % s.n, e * a)
        else:
            j0, j1 = max(0, -i), min(m, s.n - i)
            if j1 > j0: y[i + j0:i + j1] += e[j0:j1] * a
        return y
    def ngau(s, mat_do, a=0., b=None):
        """Thời điểm ngẫu nhiên kiểu Poisson, mat_do lần/giây."""
        b = s.T if b is None else b; return np.sort(s.g.uniform(a, b, s.g.poisson(mat_do * (b - a))))
    # ---- va đập
    def chuong(s, F, D, A, dai=None):
        """Tổng các dao động tắt dần."""
        dai = dai or min(6., max(D) * 5); t = np.arange(int(dai * FS)) / FS; y = np.zeros(len(t))
        for f, d, a in zip(F, D, A):
            if f < 21000: m = min(len(t), int(d * 7 * FS) + 8); y[:m] += a * np.exp(-t[:m] / d) * np.sin(TAU * f * t[:m] + s.g.uniform(0, TAU))
        return y
    def mode_tam(s, f0, n=36, ti=1.5, lech=.02):
        """Tần số riêng của tấm chữ nhật, tỉ lệ cạnh ti."""
        F = sorted((i * i + (j * ti) ** 2) for i in range(1, 19) for j in range(1, 19))[:n]; F = np.array(F) / F[0]; return f0 * F * (1 + s.g.normal(0, lech, n))
    def thep(s, f0, tat=.35, cung=.6, n=40, ti=1.6, day=.5, dai=None):
        """Một cú va vào thép: f0 tiếng trầm nhất, tat thời gian ngân, cung 0..1 vật gõ mềm → cứng, day bớt ngân ở tần số cao."""
        n = int(n * 2.4)
        F = s.mode_tam(f0, n, ti); D = tat * (f0 / F) ** day * s.g.uniform(.5, 1.5, n); fc = 300 * 40 ** cung; A = s.g.uniform(.3, 1, n) / (1 + (F / fc) ** 2) * (F / f0) ** -.15; y = s.chuong(F, D, A, dai); m = int(.012 * FS); e = s.g.standard_normal(m) * np.exp(-np.arange(m) / (.0015 + .004 * (1 - cung)) / FS); e = signal.sosfilt(signal.butter(1, min(20000, fc * 1.6), fs=FS, output='sos'), e); y = y / (np.abs(y).max() + 1e-9); y[:m] += e * .55; k = int(.0006 * FS); y[:k] *= np.linspace(0, 1, k); z = y.copy(); q = 0.
        for i in range(int(s.g.integers(2, 5))):   # vật nảy: vài lần chạm liền nhau, lệch chỗ gõ
            q += s.g.uniform(.004, .022); r = int(q * FS); w = s.chuong(F * s.g.uniform(.996, 1.004), D * .8, A * s.g.uniform(0, 1.6, n), dai); w = w / (np.abs(w).max() + 1e-9); r < len(z) and np.add(z[r:], w[:len(z) - r] * .55 * .62 ** i, out=z[r:])
        return z / (np.abs(z).max() + 1e-9)
    def thanh(s, f0, tat=.8, cung=.7, dai=None): F = f0 * np.array([1, 2.756, 5.404, 8.933, 13.34, 18.64]) * (1 + s.g.normal(0, .006, 6)); D = tat * np.array([1, .7, .45, .28, .18, .12]); A = np.array([1, .8, .6, .45, .3, .2]) * np.array([1, cung, cung, cung ** 2, cung ** 2, cung ** 3]); y = s.chuong(F, D, A, dai); return y / np.abs(y).max()
    def bup(s, dai, tat, lo, hi, doc=0., len_=.001):
        """Cú nhiễu tắt dần có dải tần."""
        n = int(dai * FS); x = s.g.standard_normal(n + 2000); x = signal.sosfilt(signal.butter(2, [lo, min(hi, 22000)], 'bandpass', fs=FS, output='sos'), x)[2000:]; t = np.arange(n) / FS; e = np.exp(-t / tat) * np.minimum(1, t / len_) * np.minimum(1, (dai - t) / min(.02, dai * .2)); x = x * e; return x / (np.abs(x).max() + 1e-9)
    def thinh(s, f0, f1, dai, tat):
        """Tiếng thịch trầm: hạ cao độ nhanh."""
        t = np.arange(int(dai * FS)) / FS; f = f1 + (f0 - f1) * np.exp(-t / (tat * .3)); return np.sin(TAU * np.cumsum(f) / FS) * np.exp(-t / tat) * np.minimum(1, t / .002) * np.minimum(1, (dai - t) / .03)
    def vun(s, dai, mat_do, kieu, giam=1., f=(300, 4000), a=(.05, 1.), tat=(.004, .03)):
        """Mảnh vụn: hàng trăm cú va nhỏ thưa dần. kieu: da, thep, kinh, cat."""
        n = int(dai * FS); y = np.zeros(n + FS); t = 0.
        while t < dai:
            r = mat_do * math.exp(-t / dai * 3 * giam) + .4; t += s.g.exponential(1 / r)
            if t >= dai: break
            fr = math.exp(s.g.uniform(math.log(f[0]), math.log(f[1]))); am = s.g.uniform(*a) ** 2 * math.exp(-t / dai * 1.2 * giam); d = s.g.uniform(*tat)
            if kieu == 'da': e = s.bup(d * 6, d, fr * .6, fr * 1.9)
            elif kieu == 'kinh': e = s.chuong(fr * np.array([1, 1.58, 2.24, 2.92, 3.6]) * s.g.uniform(.97, 1.03, 5), d * np.array([1, .8, .6, .5, .4]) * 4, [1, .7, .5, .4, .3], d * 16)
            elif kieu == 'thep': e = s.thep(fr, d * 7, .75, 12, dai=d * 30)
            else: e = s.bup(d * 3, d * .5, fr, fr * 2.4)
            i = int(t * FS); m = min(len(e), len(y) - i); y[i:i + m] += e[:m] * am
        return y[:n]
    # ---- động cơ
    def dong_co(s, vong_phut, xi_lanh=6, tai=.4, ong=(2.6, 1.25), go=.5, giat=.10, turbo=0., tho=1., deu=.15, bom=0.):
        """Nổ theo từng xi lanh: xung áp suất lệch nhau, đi qua ống xả dội, thân máy cộng hưởng, tiếng gõ và xu-páp."""
        r = np.broadcast_to(np.asarray(vong_phut, float), (s.n,)).copy(); tl = np.broadcast_to(np.asarray(tai, float), (s.n,)); pha = np.cumsum(r) / 60 * xi_lanh / 2 / FS
        if s.vong: k = max(1, round(pha[-1] / xi_lanh)) * xi_lanh; pha *= k / pha[-1]
        nz = int(math.floor(pha[-1])); i_no = np.searchsorted(pha, np.arange(nz) + 1e-6); xung = np.zeros(s.n); go_ = np.zeros(s.n); xp = np.zeros(s.n); kx = 1 + s.g.normal(0, deu, xi_lanh); fk = s.g.uniform(.85, 1.2, xi_lanh); m = int(.050 * FS); tt_ = np.arange(m) / FS; mk = int(.016 * FS); tk = np.arange(mk) / FS
        for j, i in enumerate(i_no):
            c = j % xi_lanh; a = kx[c] * (1 + s.g.normal(0, giat)) * (.35 + .9 * tl[i]); tr = .0026 + .0014 * s.g.random(); e = (tt_ / tr) * np.exp(1 - tt_ / tr) - .42 * (tt_ / (tr * 3.2)) * np.exp(1 - tt_ / (tr * 3.2)); e = e + s.g.standard_normal(m) * .22 * np.exp(-tt_ / .007) * (.4 + tl[i]); s.dat(xung, i / FS + s.g.normal(0, .0004), e, a)
            if go: f = 1500 * fk[c] * s.g.uniform(.95, 1.05); s.dat(go_, i / FS, np.exp(-tk / .0022) * np.sin(TAU * f * tk) + .6 * np.exp(-tk / .0012) * np.sin(TAU * f * 2.37 * tk) + .35 * s.g.standard_normal(mk) * np.exp(-tk / .0016), a * (1 + s.g.normal(0, .3)))
            s.dat(xp, i / FS + .011 * s.g.uniform(.9, 1.1), np.exp(-tk / .0010) * np.sin(TAU * 3400 * fk[c] * tk), .5 * s.g.uniform(.6, 1.2))
        y = xung.copy()
        for L in ong:   # sóng dội trong ống xả
            D = int(2 * L / 420 * FS); a = np.zeros(D + 2); a[0] = 1; a[D] = .46; a[D + 1] = .22; z = signal.lfilter([1.], a, np.concatenate([xung, xung]) if s.vong else xung); y = y + .7 * (z[s.n:] if s.vong else z)
        than = s.formant(y, [(62, 3, 1.0), (118, 4, .8), (205, 4, .6), (390, 3, .45), (760, 3, .25)]); x = s.loc(y, 28, 900 + 1400 * float(tl.mean()), 1) * .8 + than * .9; x = np.tanh(x / (np.abs(x).max() + 1e-9) * 2.2) / 1.6
        out = x + go * (.22 * s.loc(go_, 700, 7000, 1) + .10 * s.loc(xp, 2000, 9000, 1)); hut = s.on(1.) * (.25 + .75 * np.abs(s.loc(np.abs(xung), None, 60, 1)) / (np.abs(xung).max() + 1e-9) * 4); out = out + tho * .05 * s.loc(hut, 250, 3800, 1) * (.3 + tl)
        if turbo: f = 3200 + 5200 * (r / max(r.max(), 1)) * (.5 + .5 * tl); ph = np.cumsum(f) / FS; ph = ph * (round(ph[-1]) / ph[-1]) if s.vong else ph; out = out + turbo * .035 * (np.sin(TAU * ph) + .4 * np.sin(TAU * 2 * ph)) * tl + turbo * .03 * s.quet(s.on(0), f, .25) * tl
        if bom: out = out + bom * .08 * s.loc(s.on(.5), 60, 260, 1)
        return out / (np.abs(out).max() + 1e-9)
    def mo_to(s, f, sac=8, nhieu=.25, rang=0., rung=.004):
        """Mô-tơ điện: hài cổ góp + tiếng răng hộp số + nhiễu chổi than. f (Hz) là tần số cơ bản theo thời gian."""
        f = np.broadcast_to(np.asarray(f, float), (s.n,)) * (1 + rung * s.cham(9, -1, 1)); ph = np.cumsum(f) / FS
        if s.vong: ph = ph * max(1, round(ph[-1])) / ph[-1]
        y = sum(np.sin(TAU * k * ph + s.g.uniform(0, 6)) * (.9 / k ** .8) * s.g.uniform(.5, 1) for k in range(1, sac + 1)); 
        if rang: y = y + rang * sum(np.sin(TAU * k * ph + 1.7 * np.sin(TAU * ph / 3)) * .5 for k in (11, 13, 22)) * (1 + .4 * np.sin(TAU * ph / 3))
        return (y + nhieu * s.quet(s.on(0), np.clip(f * 14, 300, 9000), 1.4) * 1.6) / 3
    # ---- nước, khí
    def bot(s, mat_do, f=(400, 3000), tat=.012, a=(.1, 1), len_=.4, bao=None):
        """Bọt nước: mỗi bọt là một tiếng 'tách' cao độ nhích lên."""
        y = np.zeros(s.n)
        for t in s.ngau(mat_do):
            if bao is not None and s.g.random() > bao[min(s.n - 1, int(t * FS))]: continue
            f0 = math.exp(s.g.uniform(math.log(f[0]), math.log(f[1]))); d = tat * (1200 / f0) ** .6 * s.g.uniform(.6, 1.6); m = int(d * 7 * FS); q = np.arange(m) / FS; s.dat(y, t, np.sin(TAU * f0 * q * (1 + len_ * q / d * .12)) * np.exp(-q / d) * np.minimum(1, q / .0008), s.g.uniform(*a) ** 2)
        return y
    def xi(s, lo, hi, e): return s.loc(s.on(0), lo, hi, 2) * e
    # ---- giọng, sinh vật
    def thanh_quan(s, f0, xu=.02, rit=.1, mo=.6):
        """Nguồn dây thanh: xung răng cưa bo, rung cao độ, hơi."""
        f = np.broadcast_to(np.asarray(f0, float), (s.n,)) * (1 + xu * s.cham(28, -1, 1)) * (1 + xu * .6 * s.cham(90, -1, 1)); ph = np.cumsum(f) / FS
        if s.vong: ph = ph * max(1, round(ph[-1])) / ph[-1]
        p = ph % 1.; e = np.where(p < mo, .5 - .5 * np.cos(math.pi * p / mo), np.exp(-(p - mo) / .06)); d = np.diff(e, prepend=e[-1]); d = d / (np.abs(d).max() + 1e-9); return d + rit * s.on(.4) * (.3 + .7 * e)
    # ---- không gian
    def vang(s, x, kieu='xuong', uot=.25):
        """Tiếng vang: phản xạ sớm thưa + đuôi nhiễu tắt dần theo từng dải."""
        P = dict(ngoai=(.9, (.30, .22, .10), 14, .22, .5), pho=(1.6, (.9, .7, .35), 22, .12, .8), ham=(3.4, (2.6, 1.9, .8), 34, .05, 1.), xuong=(2.4, (1.7, 1.4, .8), 40, .045, 1.), phong=(.7, (.35, .30, .2), 26, .02, 1.), nui=(4.5, (2.4, 1.4, .35), 10, .9, 1.2), nuoc=(2.2, (1.8, .7, .12), 30, .06, 1.))[kieu]; T, R3, ns, tre, m_ = P; n = int(T * FS); t = np.arange(n) / FS; h = np.zeros(n)
        for (lo, hi), r in zip(((40, 400), (400, 2500), (2500, 11000)), R3): h += signal.sosfilt(signal.butter(1, [lo, hi], 'bandpass', fs=FS, output='sos'), s.g.standard_normal(n)) * np.exp(-6.9 * t / r) * np.minimum(1, t / (tre * 1.5)) * .16
        for _ in range(ns): i = int(s.g.uniform(.15, 1) ** 1.5 * tre * 3 * FS); h[min(i, n - 1)] += s.g.choice((-1, 1)) * s.g.uniform(.1, .5) * math.exp(-i / FS / (tre * 2))
        if s.vong and len(x) == s.n: H = np.zeros(s.n); m = min(n, s.n); H[:m] = h[:m]; w = np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(H), s.n)
        else: w = signal.fftconvolve(x, h)[:len(x)]
        return x + uot * m_ * w * (x.std() / (w.std() + 1e-9))
    def bao(s, *P):
        """Đường bao tuyến tính từng đoạn: (giây, mức)…"""
        a = np.array(P, float); return np.interp(s.t, a[:, 0], a[:, 1])
for _t in ('chuong', 'thep', 'thanh', 'bup', 'thinh', 'vun'): setattr(Am, _t, _song(getattr(Am, _t)))
def chuan(x, dinh=1.): return x * dinh / (np.abs(x).max() + 1e-12)
def nen(x, d=2.): return np.tanh(chuan(x) * d) / math.tanh(d)
def ro(x, muc=.18):
    """San độ to: kéo RMS về mức, chặn đỉnh êm."""
    x = x / (x.std() + 1e-12) * muc; return np.where(np.abs(x) < .6, x, np.sign(x) * (.6 + .38 * np.tanh((np.abs(x) - .6) / .38)))
