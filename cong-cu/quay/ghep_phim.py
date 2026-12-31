"""Ghép phim dài: ghep_phim.py ghep.json phu-de.json thu_muc_goc thu_muc_thoai ra.mp4 [tên phim|giây bắt đầu|giây kết thúc]
Trộn tiếng bằng numpy (thoại, tiếng động, nhạc tự hạ khi có lời), chèn phụ đề cháy vào hình, nối góc, đo lại âm lượng. Cần soundfile, scipy, ffmpeg."""
import sys, json, glob, os, subprocess, numpy as np, soundfile as sf
from scipy import signal
from scipy.ndimage import gaussian_filter1d
K, PH, C, T, RA = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), *sys.argv[3:6]; TEN = sys.argv[6].split('|') if len(sys.argv) > 6 else None; SR = 48000; W = os.environ.get('TAM', '/tmp') + '/ghep'; os.makedirs(W, exist_ok=True)
dai = sum(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{C}/{c}.mp4'])) for c in K['canh']); N = int(dai * SR); TH, SX, NC = (np.zeros((N, 2), np.float32) for _ in range(3)); nho = {}
def do_lon(x):   # LUFS gần đúng theo BS.1770 (lọc K, cổng tuyệt đối và tương đối)
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585]; b2, a2 = [1, -2, 1], [1, -1.99004745483398, .99007225036621]; y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0); w, h = int(.4 * SR), int(.1 * SR)
    P = np.array([(y[i:i + w] ** 2).mean(0).sum() for i in range(0, max(len(y) - w, 1), h)]) + 1e-12; L = -.691 + 10 * np.log10(P); P = P[L > -70] if (L > -70).any() else P; g = -.691 + 10 * np.log10(P.mean()) - 10; q = P[-.691 + 10 * np.log10(P) > g]; return -.691 + 10 * np.log10((q if len(q) else P).mean())
def nap(p):
    if p not in nho:
        x, sr = sf.read(p, dtype='float32', always_2d=True); x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]
        if sr != SR: x = signal.resample_poly(x, SR // np.gcd(sr, SR), sr // np.gcd(sr, SR), axis=0).astype(np.float32)
        nho[p] = (x, do_lon(x))
    return nho[p]
for q in K['tieng']:
    m, t, db = q[:3]; d = q[3] if len(q) > 3 else None; thoai = next((f'{T}/{m}{e}' for e in ('.wav', '.flac') if os.path.exists(f'{T}/{m}{e}')), None)
    if thoai: p = thoai
    else: g = sorted(glob.glob(f'tai-san/{m.split("-")[0]}/{m}-*/v2/*.wav')); p = next((x for x in g if x.endswith(f'{m}-mix.wav')), g[0])
    x, L = nap(p); n = int((d or len(x) / SR) * SR)
    if d and len(x) < n and m.startswith('NHAC'): x = np.concatenate([x] * (n // len(x) + 1))
    x = x[:n].copy() * 10 ** (((-16 + db) - L) / 20); r = min(int(.02 * SR), len(x) // 4); r2 = min(int((1.6 if m.startswith('NHAC') else .35 if d else .02) * SR), len(x) // 3); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r2:] *= np.linspace(1, 0, r2)[:, None] ** 1.5
    a = int(t * SR); x = x[:max(N - a, 0)]; (TH if thoai else NC if m.startswith('NHAC') else SX)[a:a + len(x)] += x
bao = gaussian_filter1d((np.abs(TH).max(1)[::480] > .01).astype(np.float32), 22); bao = np.interp(np.arange(N) / 480, np.arange(len(bao)), bao)[:, None]
M = TH + SX * (1 - .45 * bao) + NC * (1 - .55 * bao); M *= 10 ** ((-14.5 - do_lon(M)) / 20); dinh = 10 ** (-3.3 / 20)
if not os.environ.get('KHONG_NEN'):   # tiếng phòng rất nhỏ chạy suốt phim để không có quãng câm tuyệt đối
    nn = np.random.default_rng(97).standard_normal((N, 2)).astype(np.float32); nn = signal.sosfilt(signal.butter(1, [70, 700], 'band', fs=SR, output='sos'), nn, axis=0); M = M + (nn * 10 ** (-49 / 20) / np.sqrt((nn[:SR * 5] ** 2).mean())).astype(np.float32)
e = np.abs(M).max(1); k = 240; q = np.pad(e, (0, -len(e) % k)).reshape(-1, k).max(1); g = np.minimum(1, dinh / np.maximum(q, 1e-6)); g = np.minimum.reduce([np.roll(g, i) for i in range(-3, 4)]); g = np.minimum(gaussian_filter1d(g, 3), g); M = M * np.interp(np.arange(N) / k, np.arange(len(g)) + .5, g)[:, None]; M = np.clip(M, -dinh, dinh); r = int(1.2 * SR); M[-r:] *= np.linspace(1, 0, r)[:, None]; sf.write(f'{W}/tieng.wav', M, SR, subtype='PCM_24'); print('LUFS', round(float(do_lon(M)), 1), 'đỉnh', round(20 * np.log10(np.abs(M).max()), 1), 'dài', round(dai, 2))
gi = lambda s: f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'
def xuong(s):
    if len(s) <= 40: return s
    w = s.split(); i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(s) / 2) - (6 if w[i - 1][-1] in '.,!?' else 0)); return ' '.join(w[:i]) + r'\N' + ' '.join(w[i:])
A = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1280', 'PlayResY: 720', '', '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
     'Style: L,Inter SemiBold,40,&H00F4F7FA,&H0,&H00101214,&H78000000,0,0,0,0,100,100,0,0,1,2.6,1.2,2,70,70,38,1', 'Style: T,Inter Display ExtraBold,86,&H003C96FF,&H0,&H00101418,&H64000000,1,0,0,0,100,100,6,0,1,3,2,5,40,40,40,1', '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for i, (a, b, s) in enumerate(PH):   # câu dài tách theo dấu chấm để tối đa hai dòng
    C_ = [x for x in s.replace('? ', '?|').replace('! ', '!|').replace('. ', '.|').split('|')]; G_, d = [], ''
    for x in C_: d, G_ = (d + ' ' + x, G_) if d and len(d + x) < 70 else (x, G_ + [d] if d else G_)
    G_.append(d); tong = sum(map(len, G_)); t = a; b = min(b, PH[i + 1][0] - .04) if i + 1 < len(PH) else b
    for x in G_: u = t + (b - a) * len(x) / tong; A.append(f'Dialogue: 0,{gi(t)},{gi(u)},L,,0,0,0,,{xuong(x)}'); t = u
if TEN: A.append(f'Dialogue: 1,{gi(float(TEN[1]))},{gi(float(TEN[2]))},T,,0,0,0,,{{\\fad(700,600)}}{TEN[0]}')
open(f'{W}/pd.ass', 'w').write('\n'.join(A)); open(f'{W}/ds.txt', 'w').write('\n'.join(f"file '{os.path.abspath(C)}/{c}.mp4'" for c in K['canh']))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/ds.txt', '-i', f'{W}/tieng.wav', '-vf', f"eq=gamma=1.10,noise=alls=4:allf=t,vignette=PI/8,ass={W}/pd.ass,fade=t=in:d=0.4,fade=t=out:st={dai - 1.4:.2f}:d=1.4", '-map', '0:v', '-map', '1:a', '-r', '24', '-c:v', 'libx264', '-crf', os.environ.get('CRF', '19'), '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', RA], check=True); print(RA, round(os.path.getsize(RA) / 1e6, 1), 'MB')
