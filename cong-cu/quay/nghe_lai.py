"""Máy nghe lại lời thoại: nghe_lai.py loi-doc.json thu_muc_wav ra.json. Chép bằng Whisper, đếm tỉ lệ sai từ có dấu và không dấu."""
import sys, json, os, re, unicodedata, numpy as np, soundfile as sf
from scipy import signal
from faster_whisper import WhisperModel
SO = {'99': 'chín mươi chín', '1998': 'một chín chín tám', '400': 'bốn trăm', '40': 'bốn mươi', '200': 'hai trăm', '300': 'ba trăm', '42': 'bốn mươi hai', '43': 'bốn mươi ba', '44': 'bốn mươi bốn', '16': 'mười sáu', '12': 'mười hai', '20': 'hai mươi', '11': 'mười một', '10': 'mười', **dict(zip('0123456789', 'không một hai ba bốn năm sáu bảy tám chín'.split()))}
def tu(s): return re.findall(r'[^\W_]+', re.sub(r'\d+', lambda m: f' {SO.get(m[0], m[0])} ', unicodedata.normalize('NFC', s.lower())))
def bo(w): return ''.join(c for c in unicodedata.normalize('NFD', w.replace('đ', 'd')) if not unicodedata.combining(c))
def sai(a, b):
    D = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        E = [i]
        for j, y in enumerate(b, 1): E.append(min(D[j] + 1, E[-1] + 1, D[j - 1] + (x != y)))
        D = E
    return D[-1] / max(1, len(a))
M = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=1); R = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else {}
for l in json.load(open(sys.argv[1])):
    f = f'{sys.argv[2]}/{l[0]}.wav'
    if l[0] in R or not os.path.exists(f): continue
    x, sr = sf.read(f); x = x if x.ndim == 1 else x.mean(1); y = signal.resample_poly(x, 1, sr // 16000).astype('float32')
    s, _ = M.transcribe(y / max(np.abs(y).max(), 1e-6) * .8, language='vi', beam_size=4, condition_on_previous_text=False); t = ' '.join(a.text.strip() for a in s); A, B = tu(l[2]), tu(t)
    R[l[0]] = dict(doc=l[2], nghe=t, sai=round(sai(A, B), 2), khong_dau=round(sai([bo(w) for w in A], [bo(w) for w in B]), 2), giay=round(len(x) / sr, 2)); json.dump(R, open(sys.argv[3], 'w'), ensure_ascii=False, indent=0)
print('xong', len(R))
