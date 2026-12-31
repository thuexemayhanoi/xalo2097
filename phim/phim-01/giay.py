"""Vẽ các tờ giấy của phim 1 thành ảnh: python3 phim/phim-01/giay.py → phim/phim-01/anh/*.png. Chữ DejaVu, hình tự vẽ."""
import cv2, numpy as np, os, random
from PIL import Image, ImageDraw, ImageFont
def nen_giay(w, h, seed=1):
    r = np.random.default_rng(seed); z = cv2.resize(r.random((max(2, h // 60), max(2, w // 60))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); A = np.ones((h, w, 3)) * [.86, .80, .66] - (z[..., None] * .07) - r.random((h, w, 1)) * .03
    for x in range(0, w, 40): A[:, x:x + 1] *= [.80, .90, .86]
    for y in range(0, h, 40): A[y:y + 1] *= [.80, .90, .86]
    return A
def ve_song(A, dinh, bien=.42, day=3, seed=2, nen=.03, mau=(.10, .09, .12)):
    """Vẽ nét đo: dinh = [(vị trí 0..1, cao 0..1, rộng px)]."""
    h, w = A.shape[:2]; r = np.random.default_rng(seed); x = np.arange(w * 2) / 2; y = np.convolve(r.normal(0, 1, len(x)), np.ones(9) / 9, 'same') * nen * h
    for p, c, rg in dinh: d = (x - p * w) / rg; y += c * bien * h * np.exp(-np.abs(d) ** 1.2) * np.cos(d * 5.5)
    P = (np.c_[x, h * .5 - y] * 16).astype(np.int32); cv2.polylines(A, [P.reshape(-1, 1, 2)], False, mau, day, cv2.LINE_AA, 4); return A
def giay_do(w=1200, h=520, dinh=None, cuoi=False, ghi=True, cuoi_mat=False):
    A = nen_giay(w, h); g = dinh or [(p, .55 + .4 * p, 11) for p in np.cumsum([.09, .17, .145, .12, .10, .082, .066, .052, .04, .032])]; ve_song(A, g); 
    if cuoi_mat:
        c = (int(w * .84), int(h * .3)); q = int(h * .2); cv2.circle(A, c, q, (.78, .12, .08), 7, cv2.LINE_AA); [cv2.circle(A, (c[0] + s * q // 3, c[1] - q // 4), q // 9, (.78, .12, .08), -1, cv2.LINE_AA) for s in (-1, 1)]; cv2.ellipse(A, c, (int(q * .58), int(q * .55)), 0, 20, 160, (.78, .12, .08), 7, cv2.LINE_AA)
    return A

def viet(A, t, p, c, mau, day):
    B = np.ascontiguousarray((A * 255).clip(0, 255).astype(np.uint8)); cv2.putText(B, t, p, cv2.FONT_HERSHEY_DUPLEX, c, [round(x * 255) for x in mau], day, cv2.LINE_AA); A[:] = B / 255.
def viet_nguoc(A, t, p, c, mau, day):   # chữ quay nửa vòng, đọc xuôi từ phía máy quay
    (w, h), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_DUPLEX, c, day); B = np.ascontiguousarray(A[::-1, ::-1]); viet(B, t, (A.shape[1] - p[0] - w, A.shape[0] - p[1] + h), c, mau, day); A[:] = B[::-1, ::-1]
def cuon():
    w, h = 4000, 280; A = nen_giay(w, h, 11); x, d, P = .05, .16, []
    while x < .80: P.append((x, .35 + .75 * x, 13)); x += d; d *= .835
    ve_song(A, P, .40, 4, 3); a = (int(P[0][0] * w), int(h * .10)); b = (int(.93 * w), int(h * .90)); do = (.80, .10, .06); cv2.line(A, a, b, do, 6, cv2.LINE_AA); cv2.line(A, (b[0], 6), (b[0], h - 6), do, 9, cv2.LINE_AA); viet_nguoc(A, '0', (b[0] + 30, int(h * .62)), 3.4, do, 9)
    for i in range(7): viet_nguoc(A, str(i + 1), (int((.93 - .118 * (i + 1)) * w), h - 14), 1.3, (.2, .2, .24), 3)
    return A
def ds(dong, gach={}, w=840, h=1188, chu_to=1.):
    A = (nen_giay(w, h, 21) * 255).clip(0, 255).astype(np.uint8); I = Image.fromarray(A); D = ImageDraw.Draw(I); b = h / (len(dong) + 1.2); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(min(b * .55, w * .115) * chu_to)); r = random.Random(3)
    for i, t in enumerate(dong):
        L = Image.new('L', (w, int(b * 1.1)), 0); ImageDraw.Draw(L).text((70 + r.randint(-8, 14), 8), t, font=F, fill=235); L = L.transform(L.size, Image.AFFINE, (1, .18 + r.uniform(-.03, .03), -10, r.uniform(-.012, .012), 1, 0), Image.BICUBIC); y = int(b * (i + .55)); I.paste(Image.new('RGB', L.size, (30, 36, 78)), (0, y), L); q = D.textlength(t, font=F)
        if i in gach: x0, x1 = (70 + D.textlength(t[:k], font=F) for k in gach[i]); [D.line([(x0 - 26, y + b * (.40 + .13 * k)), (x1 + 22, y + b * (.22 + .13 * k))], fill=(158, 24, 18), width=12) for k in range(2)]
    return np.asarray(I) / 255.
if __name__ == '__main__':
    O = 'phim/phim-01/anh'; os.makedirs(O, exist_ok=True); D = [.45, 1.25, 1.75, 2.15, 2.42]; B = nen_giay(2400, 240, 5); ve_song(B, [(d / 2.6, .8 + .12 * i / 5, 10) for i, d in enumerate(D)], .44, 4, 6)
    for t, A in dict(giay_do=giay_do(), giay_do_cuoi=giay_do(cuoi_mat=True), bang_giay=B, giay_trang=nen_giay(1200, 240, 8), cuon_giay=cuon(), ds_viec=ds(['DANH SÁCH', '', 'thép', 'nhíp', 'dầu', 'nước', 'đồ hộp', 'dây xích']), ds_mot=ds(['1 NGƯỜI', '40 NGÀY', '', '40 lon', '200 lít nước', '300 lít dầu']), ds_gach=ds(['1 NGƯỜI', '40 NGÀY', '', '40 lon', '200 lít nước', '300 lít dầu'], {0: (0, 1)})).items(): cv2.imwrite(f'{O}/{t}.png', (A[..., ::-1] * 255).clip(0, 255).astype(np.uint8))
