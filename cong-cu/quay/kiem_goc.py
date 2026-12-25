"""Kiểm danh sách góc quay: kiem_goc.py phim/phim-01 thu_muc_wav. Đủ câu, đúng thứ tự, không trùng mã, lời vừa thời lượng từng cảnh."""
import sys, re, os, wave
P, W = sys.argv[1:3]; o = lambda f, m: [[c.strip() for c in l.strip().strip('|').split('|')] for l in open(f'{P}/{f}') if re.match(m, l)]
L = [r[0] for r in o('loi-thoai.md', r'\| \d\d-\d\d')]; G = o('goc-quay.md', r'\| \d\d[a-z] '); d = {}; loi = []
for m in L:
    with wave.open(f'{W}/{m}.wav') as w: d[m] = w.getnframes() / w.getframerate()
C = [c for g in G for c in g[4].split()]
if C != L: loi.append(f'câu lệch: thiếu {sorted(set(L) - set(C))}, thừa {sorted(set(C) - set(L))}, đúng thứ tự {sorted(C) == C}')
if len({g[0] for g in G}) != len(G): loi.append('trùng mã góc')
for g in G:
    if len(g) != 7: loi.append(f'{g[0]}: {len(g)} cột')
    if [c for c in g[4].split() if c[:2] != g[0][:2]]: loi.append(f'{g[0]}: câu của cảnh khác')
T = 0
for k in sorted({g[0][:2] for g in G}):
    t = sum(int(g[1]) for g in G if g[0][:2] == k); a = [d[m] for m in L if m[:2] == k]; n = sum(a) + .45 * len(a)
    # đặt câu lần lượt: bắt đầu cùng góc của nó hoặc sau câu trước
    x = v = 0
    for g in (g for g in G if g[0][:2] == k):
        v = max(v, x + .4)
        for m in g[4].split(): v += d[m] + .45
        x += int(g[1])
    if v - .45 > t: loi.append(f'cảnh {k}: lời dài quá {v - .45 - t:.1f} giây')
    print(k, t, 'giây, lời', round(sum(a), 1)); T += t
print(len(G), 'góc,', sum(g[3] == 'động' for g in G), 'góc động,', f'{T // 60} phút {T % 60} giây, lời {sum(d.values()):.0f} giây'); print('LỖI' if loi else 'ĐẠT', *loi, sep='\n'); sys.exit(bool(loi))
