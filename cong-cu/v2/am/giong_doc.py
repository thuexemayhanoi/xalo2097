"""Đọc thô 250 câu mẫu bằng VieNeu-TTS v3 Turbo (Apache-2.0), chỉ dùng giọng có sẵn trong gói. Dùng: giong_doc.py <thư mục ra> <số lượt> [số giọng…]"""
import os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loi_thoai import LOI
GIONG = {1: 'Thiện Minh', 2: 'Ngọc Huyền', 3: 'Thiền Tâm Đức', 4: 'Ngọc Linh', 5: 'Xuân Vĩnh', 6: 'Minh Đức', 7: 'Đức Trí', 8: 'Quang Sơn', 9: 'Thục Đoan', 10: 'Thiện Minh', 11: 'Thanh Bình', 12: 'Minh Triết', 13: 'Kim Thanh', 14: 'Mai Anh', 15: 'Đoan Trang', 16: 'Hải Đăng', 17: 'Trúc Ly', 18: 'Thái Sơn', 19: 'Quốc Tuấn', 20: 'Adam', 21: 'Thùy Dung', 22: 'Quỳnh Anh', 23: 'Hải Đăng', 24: 'Xuân Vĩnh', 25: 'Quốc Tuấn'}
NHIET = dict(binh=.70, lanh=.60, met=.70, buon=.75, yeu=.75, loi=.60, bi_an=.75, am=.85, vui=.95, to_mo=.90, mia=.95, so=.90, lo=.90, cang=1.0, gian=1.0, quyet=.85, de_doa=.75)
def hat(k, j, luot): return 209700 + k * 1000 + j * 10 + luot
if __name__ == '__main__':
    from vieneu import Vieneu
    ra, so = sys.argv[1], int(sys.argv[2]); os.makedirs(ra, exist_ok=True); t = Vieneu(device='cpu', backend='onnx', precision='int8', threads=1)
    for luot in range(so):
        for k in [int(a) for a in sys.argv[3:]] or sorted(LOI):
            for j, l in enumerate(LOI[k][1], 1):
                p = f'{ra}/{k:03d}-{j:02d}-{luot}.wav'
                if os.path.exists(p): continue
                np.random.seed(hat(k, j, luot)); y = np.asarray(t.infer(l[2] if len(l) > 2 else l[1], voice=GIONG[k], temperature=NHIET[l[0]]), float); sf.write(p + '.tam', y, 48000, format='WAV', subtype='PCM_24'); os.replace(p + '.tam', p)
            print('DOC', luot, k, flush=True)
