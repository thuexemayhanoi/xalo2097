"""Đọc thoại: doc_thoai.py loi.json thu_muc. loi.json: [[tên tệp, giọng, câu, nhiệt, tốc độ, bán âm], ...]. VieNeu-TTS, giọng có sẵn, chạy CPU."""
import sys, json, os, subprocess, numpy as np, soundfile as sf
from vieneu import Vieneu
L = json.load(open(sys.argv[1])); D = sys.argv[2]; os.makedirs(D, exist_ok=True); t = Vieneu(device='cpu', backend='onnx', precision='int8', threads=2)
for i, (ten, giong, cau, nh, td, ba) in enumerate(L):
    p = f'{D}/{ten}.wav'
    if os.path.exists(p): continue
    np.random.seed(2097 + i); y = np.asarray(t.infer(cau, voice=giong, temperature=nh), float); sf.write(p + '.tho.wav', y, 48000, subtype='PCM_24'); q = 2 ** (ba / 12)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p + '.tho.wav', '-af', f'asetrate={round(48000 * q)},aresample=48000,atempo={td / q:.5f},highpass=f=70,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.08,areverse', '-c:a', 'pcm_s24le', p], check=True); os.remove(p + '.tho.wav')
    print(ten, round(sf.info(p).duration, 2), 'giây', flush=True)
