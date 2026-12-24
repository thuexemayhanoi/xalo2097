"""Đo mọi tệp WAV V2 của SFX, NHAC, GIONG để người chấm độc lập dùng chung. do_am.py <ra.json> SFX|NHAC|GIONG …
Số đo: định dạng, đỉnh, mẫu chạm trần, lệch một chiều, độ to, im lặng đầu cuối, độ khít khi lặp, khác biệt gần–xa, khác biệt giữa biến thể, tổng lớp so với bản phối, điểm cắt, món giống món."""
import json, re, sys, struct
from pathlib import Path
import numpy as np
G = Path(__file__).resolve().parents[2]

def doc(p):
    b = Path(p).read_bytes(); assert b[:4] == b'RIFF' and b[8:12] == b'WAVE'; i, f, d = 12, None, None
    while i + 8 <= len(b):
        k, n = b[i:i + 4], struct.unpack('<I', b[i + 4:i + 8])[0]
        if k == b'fmt ': f = struct.unpack('<HHIIHH', b[i + 8:i + 24])
        if k == b'data': d = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    a = np.frombuffer(d, np.uint8).reshape(-1, 3).astype(np.int32); x = (a[:, 0] | a[:, 1] << 8 | a[:, 2] << 16); x = np.where(x >= 1 << 23, x - (1 << 24), x) / (1 << 23) if f[5] == 24 else None
    return f, x.reshape(-1, f[1]).astype(np.float32)
db = lambda v: round(float(20 * np.log10(max(1e-9, v))), 1)
def pho(m, sr, n=4096):
    """Mức trung bình 24 dải nửa quãng từ 40 Hz, tính bằng dB, đã bỏ độ to chung."""
    if len(m) < n: m = np.pad(m, (0, n - len(m)))
    buoc = max(n // 2, (len(m) - n) // 200 or 1); K = [np.abs(np.fft.rfft(m[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(m) - n + 1, buoc)]; P = np.mean(K, 0); fr = np.fft.rfftfreq(n, 1 / sr); e = 40 * 2 ** (np.arange(20) / 2)
    v = np.array([P[(fr >= a) & (fr < b)].mean() if ((fr >= a) & (fr < b)).any() else 1e-14 for a, b in zip(e, np.r_[e[1:], 24000])]); v = 10 * np.log10(v + 1e-14); return v - v.max(), float((P * fr).sum() / P.sum())
def tep(p):
    f, x = doc(p); sr = f[2]; m = x.mean(1); d = np.abs(x).max(); ng = 10 ** (-50 / 20) * max(d, 1e-6); on = np.flatnonzero(np.abs(m) > ng); k = sr // 10; E = np.sqrt([np.mean(m[i:i + k] ** 2) for i in range(0, max(1, len(m) - k + 1), k)]); v, c = pho(m, sr)
    r = dict(tep=p.name, tan_so=sr, bit=f[5], kenh=f[1], giay=round(len(x) / sr, 2), dinh_dbfs=db(d), mau_cham_tran=int((np.abs(x) >= .9999).sum()), lech_mot_chieu=round(float(abs(m.mean())), 5), rms_dbfs=db(np.sqrt(np.mean(m ** 2))), im_dau_ms=int(on[0] * 1000 / sr) if len(on) else None, im_cuoi_ms=int((len(m) - 1 - on[-1]) * 1000 / sr) if len(on) else None, dong_db=round(db(np.percentile(E, 95)) - db(np.percentile(E, 10)), 1), trong_tam_hz=round(c))
    s = np.abs(np.diff(m)); r['noi_vong'] = round(float(abs(m[0] - m[-1]) / (np.percentile(s, 99.9) + 1e-9)), 2); return r, v, m
if __name__ == '__main__':
    ra = Path(sys.argv[1]); K = {}; V = {}
    for loai in sys.argv[2:]:
        for d in sorted((G / 'tai-san' / loai).glob(loai + '-*')):
            ma = '-'.join(d.name.split('-')[:2]); W = sorted((d / 'v2').glob('*.wav')) if (d / 'v2').exists() else []
            if not W: K[ma] = dict(loi='không có tệp'); continue
            T, P, M = [], {}, {}
            for p in W:
                try: r, v, m = tep(p); T.append(r); P[p.name] = v; M[p.name] = m if loai == 'NHAC' else None
                except Exception as e: T.append(dict(tep=p.name, loi=repr(e)))
            st = json.loads((d / 'v2/status.json').read_text()); q = dict(so_tep=len(W), tep=T, giay_phep=st.get('giay_phep'), lap_vong=st.get('lap_vong')); g = [n for n in P if 'gan' in n]; x_ = [n for n in P if n.endswith('-xa.wav')]
            D = {t['tep']: t for t in T}
            if loai == 'SFX':
                q['so_bien_the'] = len(g); q['xa_nho_hon_db'] = [round(D[n]['rms_dbfs'] - D[n.replace('gan', 'xa')]['rms_dbfs'], 1) for n in g if n.replace('gan', 'xa') in D]; q['xa_tram_hon_hz'] = [D[n]['trong_tam_hz'] - D[n.replace('gan', 'xa')]['trong_tam_hz'] for n in g if n.replace('gan', 'xa') in D]
                q['khac_bien_the_db'] = [round(float(np.abs(P[a] - P[b]).mean()), 1) for i, a in enumerate(g) for b in g[i + 1:]]; V[ma] = np.mean([P[n] for n in g], 0) if g else None
            if loai == 'NHAC':
                q['diem_cat_giay'] = st.get('diem_cat_giay'); q['tong_lop_lech_db'] = {}
                for n in P:
                    if not n.endswith('mix.wav'): continue
                    b = n[:-7]; L = [k for k in P if k.startswith(b + 'lop-')]; N = min([len(M[n])] + [len(M[k]) for k in L]); t = sum(M[k][:N] for k in L) if L else np.zeros(N); a = float((t @ M[n][:N]) / (t @ t + 1e-9)); q['tong_lop_lech_db'][n] = [len(L), round(db(np.sqrt(np.mean((M[n][:N] - a * t) ** 2))) - D[n]['rms_dbfs'], 1)]
                    if n == ma + '-mix.wav' and q['diem_cat_giay']: q['muc_tai_diem_cat_db'] = [round(db(np.abs(M[n][max(0, int(c * 48000) - 240):int(c * 48000) + 240]).max()) - D[n]['dinh_dbfs'], 1) for c in q['diem_cat_giay'] if isinstance(c, (int, float))]
                V[ma] = P.get(ma + '-mix.wav')
            q['dinh_max'] = max(t.get('dinh_dbfs', 9) for t in T); q['dung_dang'] = all(t.get('tan_so') == 48000 and t.get('bit') == 24 for t in T); K[ma] = q
        N_ = [m for m in V if V[m] is not None and m.startswith(loai)]
        for m in N_: K[m]['gan_nhat'] = sorted((round(float(np.abs(V[m] - V[o]).mean()), 1), o) for o in N_ if o != m)[:2]
    ra.write_text(json.dumps(K, ensure_ascii=False, indent=1)); print(len(K), 'mã', sum(q.get('so_tep', 0) for q in K.values()), 'tệp')
