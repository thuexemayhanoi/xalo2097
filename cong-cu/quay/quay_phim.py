"""Hàng đợi quay cả phim, ngắt lúc nào cũng tiếp tục được: quay_phim.py <blender> <thu_muc_phim> <thu_muc_tam> [--song 3] [--luong 2] [--chi 01a,01b] [--co 1280x720x12] [--day]
Góc nào có tờ khai đổi thì quay lại. Mỗi góc xong nằm ở <thu_muc_phim>/goc/<mã>.mp4, số đo ở goc/so.json. --day: cứ 6 góc thì lưu lên GitHub."""
import sys, os, json, subprocess, time, hashlib, threading, shutil, re, argparse
P = argparse.ArgumentParser(); [P.add_argument(a) for a in ('bl', 'phim', 'tam')]; P.add_argument('--song', type=int, default=3); P.add_argument('--luong', type=int, default=2); P.add_argument('--chi'); P.add_argument('--co', default='1280x720x12'); P.add_argument('--day', action='store_true'); a = P.parse_args()
Q = os.path.dirname(os.path.abspath(__file__)); G = f'{a.phim}/goc'; os.makedirs(G, exist_ok=True); os.makedirs(a.tam, exist_ok=True); SO = f'{G}/so.json'; so = json.load(open(SO)) if os.path.exists(SO) else {}; khoa = threading.Lock(); W, H, S = a.co.split('x')
ma = a.chi.split(',') if a.chi else [m for l in open(f'{a.phim}/goc-quay.md') if (m := (re.match(r'\| ?(\d\d[a-l]) ?\|', l) or [0, 0])[1])]
dau = lambda m: hashlib.md5(open(f'{a.phim}/to-khai/{m}.json', 'rb').read()).hexdigest()[:10] + '-' + a.co
viec = [m for m in ma if not (so.get(m, {}).get('dau') == dau(m) and os.path.exists(f'{G}/{m}.mp4'))]; print(len(viec), 'góc cần quay', flush=True); xong = []
def day(ep=False):
    if not a.day or not xong or (len(xong) < 6 and not ep): return
    t = f"phim: quay xong {', '.join(xong)}"; xong.clear()
    for _ in range(5):
        if subprocess.run(['git', 'add', G]).returncode == 0 and subprocess.run(['git', 'commit', '-q', '-m', t + '\n\n' + os.environ.get('DUOI', ''), '--', G]).returncode == 0: break
        time.sleep(5)
    for i in range(4):
        if subprocess.run(['git', 'push', '-q', 'origin', 'HEAD']).returncode == 0: print('ĐẨY', t, flush=True); return
        time.sleep(4 * 2 ** i)
def tho():
    while True:
        with khoa:
            if not viec or os.path.exists(f'{a.tam}/dung'): return
            m = viec.pop(0)
        d, t0, s0 = f'{a.tam}/{m}', time.time(), dau(m); r = None
        for lan in range(2):
            with open(f'{a.tam}/{m}.log', 'a') as f: r = subprocess.run(['nice', '-n', '5', 'sh', f'{Q}/quay.sh', a.bl, f'{a.phim}/to-khai/{m}.json', d, f'{a.tam}/{m}.mp4', W, H, S, '3', '2'], stdout=f, stderr=f, env={**os.environ, 'LUONG': str(a.luong)}).returncode
            if r == 0: break
        with khoa:
            if r == 0: shutil.move(f'{a.tam}/{m}.mp4', f'{G}/{m}.mp4'); shutil.rmtree(d, ignore_errors=True); so[m] = dict(dau=s0, phut=round((time.time() - t0) / 60, 1)); json.dump(so, open(SO, 'w'), indent=0, sort_keys=True); xong.append(m)
            print('XONG' if r == 0 else 'LỖI', m, round((time.time() - t0) / 60, 1), 'phút, còn', len(viec), flush=True); day()
L = [threading.Thread(target=tho) for _ in range(a.song)]; [t.start() for t in L]; [t.join() for t in L]; day(True); print('HẾT', flush=True)
