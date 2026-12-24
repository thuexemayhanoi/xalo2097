"""Đọc và ghi WAV 24 bit 48 kHz. Lưới lượng tử 20 bit (sàn -122 dBFS, thấp hơn nền của mọi bản thu) để git nén gọn hơn."""
import os, wave
import numpy as np
from nen_am import FS
DAY = os.path.dirname(os.path.abspath(__file__))
GOC = os.path.abspath(os.path.join(DAY, '..', '..', '..'))
def ghi_wav(p, x):
    x = np.atleast_2d(x.T).T; z = np.ascontiguousarray((np.round(np.clip(x, -1, 1) * 524287) * 16).astype('<i4')).view('uint8').reshape(-1, 4)[:, :3]
    with wave.open(p, 'wb') as w: w.setnchannels(x.shape[1]); w.setsampwidth(3); w.setframerate(FS); w.writeframes(z.copy().tobytes())
def doc_wav(p):
    with wave.open(p, 'rb') as w: k = (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()); b = np.frombuffer(w.readframes(k[3]), 'uint8').reshape(-1, 3)
    return k, ((b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int8).astype(np.int32) << 16)) / 8388608).reshape(-1, k[0])
