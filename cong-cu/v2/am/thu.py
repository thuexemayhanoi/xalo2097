"""Dựng thử và cho tai máy chấm: thu.py <mã số…>"""
import sys, importlib, json, os, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, nen_am as N
from scipy.io import wavfile
def tat_ca():
    F, B = {}, {}
    for m in ('am_1', 'am_2', 'am_3'):
        try: M = importlib.import_module(m)
        except ModuleNotFoundError: continue
        B.update(M.B); F.update({int(k[1:]): getattr(M, k) for k in dir(M) if k[0] == 's' and k[1:].isdigit()})
    return F, B
def dung(k, j, F, B):
    T, vong, nb, kg, uot, mt = B[k]; A = N.Am(T, vong, k * 100 + j * 7 + 1); y = np.asarray(F[k](A, j), float)[:A.n]
    if len(y) < A.n: y = np.pad(y, (0, A.n - len(y)))
    y = A.loc(y - y.mean() * (not vong), 22, None, 1); return A, A.vang(N.chuan(y), kg, uot)
if __name__ == '__main__':
    F, B = tat_ca(); ra = os.environ['RA']; ds = [int(x) for x in sys.argv[1:]] or sorted(F); c = []
    for k in ds:
        for j in range(1 if os.environ.get('MOT') else B[k][2]):
            A, y = dung(k, j, F, B); wavfile.write(f'{ra}/{k:03d}-{j + 1}.wav', N.FS, (N.chuan(y, .6) * 32767).astype(np.int16))
    json.dump({k: B[k][5] for k in F}, open(f'{ra}/mo_ta.json', 'w')); print(len(ds), 'xong')
