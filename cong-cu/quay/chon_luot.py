"""Chọn lượt đọc rõ nhất: chon_luot.py goc.json lai.json thu_muc_goc thu_muc_lai thu_muc_ra. Tên lượt: <mã>_<số>. Ghi ra <thu_muc_ra>/chon.json."""
import sys, json, os, shutil
G, L = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); A, B, R = sys.argv[3:6]; os.makedirs(R, exist_ok=True); kq = {}
for m, g in G.items():
    n = len(g['doc'].split()); U = [(v, f'{B}/{k}.wav') for k, v in L.items() if k.rsplit('_', 1)[0] == m]
    # nhanh quá 4,6 tiếng mỗi giây hoặc chậm dưới 1,6 thì bị trừ
    diem = lambda v: v['khong_dau'] + .5 * v['sai'] + max(0, n / v['giay'] - 4.6) * .15 + max(0, 1.6 - n / v['giay']) * .3
    v, p = min(U + ([] if U else [(g, f'{A}/{m}.wav')]), key=lambda x: diem(x[0])); shutil.copy(p, f'{R}/{m}.wav'); kq[m] = dict(doc=g['doc'], nghe=v['nghe'], khong_dau=v['khong_dau'], giay=v['giay'], tep=os.path.basename(p))
json.dump(kq, open(f'{R}/chon.json', 'w'), ensure_ascii=False, indent=0); X = {k: v for k, v in kq.items() if v['khong_dau'] > .15}
print(len(kq), 'câu, tổng', round(sum(v['giay'] for v in kq.values())), 'giây; còn chưa rõ', len(X)); [print(k, v['khong_dau'], v['giay'], v['doc'], '|', v['nghe']) for k, v in X.items()]
