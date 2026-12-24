"""Ghép phim nghe thử cho người duyệt: mỗi món một đoạn ngắn, trên màn hình có mã và tên. nghe_thu.py SFX|NHAC|GIONG <giây mỗi món> <ra.mp4>"""
import sys, os, glob, subprocess, tempfile, numpy as np, openpyxl
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tep_am import doc_wav, GOC
loai, giay, ra = sys.argv[1], float(sys.argv[2]), sys.argv[3]; FS = 48000; n = int(giay * FS)
ws = openpyxl.load_workbook(f'{GOC}/Kho-tai-san-55-phim.xlsx', read_only=True)['Tài sản']; ten = {str(r[0]): str(r[1]) for r in ws.iter_rows(values_only=True) if r and r[0]}
f1 = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; F = lambda s: ImageFont.truetype(f1, s)
def chon(d, ma):
    if loai == 'SFX': return sorted(glob.glob(f'{d}/{ma}-01-gan.wav'))[:1]
    if loai == 'GIONG': return sorted(glob.glob(f'{d}/{ma}-0[13].wav'))
    return (sorted(glob.glob(f'{d}/{ma}-mix*.wav')) or sorted(glob.glob(f'{d}/{ma}-*mix*.wav')))[:1]
def lay(p):
    _, w = doc_wav(p); w = np.asarray(w, float); w = w if w.ndim > 1 else np.stack([w, w], -1); w = w[:, :2] if w.shape[1] > 1 else np.repeat(w, 2, 1); m = np.abs(w).max(1)
    if loai == 'NHAC': i = int(len(w) * .55); i = max(0, min(i, len(w) - n)); w = w[i:i + n]
    elif loai == 'SFX' and len(w) > n: cs = np.r_[0, np.cumsum(m)]; e = ((cs[n:] - cs[:-n]) / n)[::480]; w = w[int(np.argmax(e > e.max() * .7)) * 480:][:n]
    w = w.copy(); k = min(1440, len(w) // 4); w[-k:] *= np.linspace(1, 0, k)[:, None]; w[:240] *= np.linspace(0, 1, 240)[:, None]; return w
t = tempfile.mkdtemp(prefix='nghe'); A = []; L = []; T = 0.
for d in sorted(glob.glob(f'{GOC}/tai-san/{loai}/{loai}-*/v2')):
    ma = '-'.join(os.path.basename(os.path.dirname(d)).split('-')[:2]); P = chon(d, ma)
    if not P: continue
    w = np.concatenate([np.concatenate([lay(p), np.zeros((9600, 2))]) for p in P]); w = np.pad(w, ((0, max(0, int(1.2 * FS) - len(w))), (0, 0))); q = int(round(len(w) / FS * 10)); w = np.pad(w, ((0, max(0, q * 4800 - len(w))), (0, 0)))[:q * 4800]; A.append(w)
    im = Image.new('RGB', (640, 360), (22, 26, 30)); D = ImageDraw.Draw(im); D.rectangle((0, 0, 640, 10), fill=(226, 120, 40)); D.text((36, 90), ma, font=F(64), fill=(255, 176, 84)); s = ten.get(ma, ''); dong = ['']
    for tu in s.split(): dong[-1:] = [f'{dong[-1]} {tu}'.strip()] if D.textlength(f'{dong[-1]} {tu}', font=F(32)) < 570 else [dong[-1], tu]
    [D.text((36, 190 + 44 * i), x, font=F(32), fill=(235, 235, 230)) for i, x in enumerate(dong[:3])]; im.save(f'{t}/{ma}.png'); L += [f"file '{t}/{ma}.png'", f'duration {q / 10}']
L.append(L[-2]); open(t + '/l.txt', 'w').write('\n'.join(L)); X = np.concatenate(A); (np.clip(X, -1, 1) * 32767).astype('<i2').tofile(t + '/a.raw')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', t + '/l.txt', '-f', 's16le', '-ar', '48000', '-ac', '2', '-i', t + '/a.raw', '-r', '10', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', '-t', str(len(X) / FS), ra], check=True)
print(loai, len(A), 'món', round(len(X) / FS / 60, 1), 'phút', round(os.path.getsize(ra) / 1e6, 1), 'MB')
