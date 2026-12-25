"""Ghép clip: ghep.py ghep.json thu_muc_clip thu_muc_thoai ra.mp4. tieng: [mã hoặc tên thoại, giây bắt đầu, dB so với thoại, dài tối đa]"""
import sys, json, glob, os, subprocess
K = json.load(open(sys.argv[1])); C, T, R = sys.argv[2:5]; I, F, n = [], [], len(K['canh'])
for c in K['canh']: I += ['-i', f'{C}/{c}.mp4']
dai = sum(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{C}/{c}.mp4'])) for c in K['canh'])
F.append(''.join(f'[{i}:v]' for i in range(n)) + f'concat=n={n}:v=1[v0];[v0]noise=alls=4:allf=t,vignette=PI/6,fade=t=in:d=0.4,fade=t=out:st={dai - .8:.2f}:d=0.8[v]')
A = []
for j, x in enumerate(K['tieng']):
    m, t, db = x[:3]; d = x[3] if len(x) > 3 else None
    if os.path.exists(f'{T}/{m}.wav'): p, thoai = f'{T}/{m}.wav', True
    else:
        g = sorted(glob.glob(f'tai-san/{m.split("-")[0]}/{m}-*/v2/*.wav')); p, thoai = next((q for q in g if q.endswith(f'{m}-mix.wav')), g[0]), False
    I += ['-i', p]; f = f'[{n + j}:a]aformat=sample_rates=48000:channel_layouts=stereo,'
    if d: f += f'atrim=0:{d},afade=t=in:d=0.3,afade=t=out:st={d - 1:.2f}:d=1,'
    f += ('loudnorm=I=-16:TP=-2,' if thoai else f'loudnorm=I={-16 + db}:TP=-4,') + f'aresample=48000,afade=t=in:d=0.02,adelay={round(t * 1000)}:all=1[a{j}]'; F.append(f); A.append((f'[a{j}]', thoai))
o = [a for a, k in A if k]; m = [a for a, k in A if not k]
F.append(''.join(o) + f'amix=inputs={len(o)}:normalize=0:duration=longest,apad=whole_dur={dai:.2f},asplit[t1][t2]'); F.append(''.join(m) + f'amix=inputs={len(m)}:normalize=0:duration=longest[n0]')
F.append('[n0][t1]sidechaincompress=threshold=.03:ratio=4:attack=40:release=500[n1]'); F.append(f'[n1][t2]amix=inputs=2:normalize=0:duration=longest,atrim=0:{dai:.2f},afade=t=out:st={dai - 1:.2f}:d=1,loudnorm=I=-15:TP=-3.6:LRA=9,aresample=48000[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + I + ['-filter_complex', ';'.join(F), '-map', '[v]', '-map', '[a]', '-r', '24', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', R], check=True); print(R, round(dai, 2), 'giây')
