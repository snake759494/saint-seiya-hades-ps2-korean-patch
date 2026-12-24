"""그림 글자 교체 공통 함수(전작 도구에서 추림)"""
import os,sys;sys.path.insert(0,os.path.dirname(__file__))
import numpy as np,cv2
from PIL import Image
import imgedit as ie,tim,fit as FT
R=ie.R

def lum(a):
    return a[..., :3].astype(float) @ [0.3, 0.59, 0.11]


def style_mask(img, m):
    """불투명 그림: 글자 마스크 m 으로 스타일 추출"""
    a = np.array(img.convert('RGBA')).astype(float)
    ys, xs = np.nonzero(m)
    bb = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    L = lum(a)
    hi = np.percentile(L[m], 50)
    fillm = m & (L >= hi)
    grad = []
    for y in range(bb[1], bb[3]):
        row = a[y][fillm[y]]
        grad.append(row[:, :3].mean(0) if len(row) else None)
    idx = [i for i, g in enumerate(grad) if g is not None]
    for i in range(len(grad)):
        if grad[i] is None:
            grad[i] = grad[min(idx, key=lambda k: abs(k - i))]
    ring = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
    outline = a[ring][:, :3].mean(0) * 0.5
    return dict(bb=bb, grad=np.array(grad), outline=outline)


def _dark(a, m):
    L = lum(a)
    return tuple(np.median(a[m & (L <= np.percentile(L[m], 15))][:, :3], 0))


def relabel(tb, regs, font='gothic', pi=0, shear=0.0, inner=None, rx=(0.8, 1.2), pct=55, ow_=None):
    """투명 배경 라벨. regs=[(box|None, text, drop_ends)] — 원본 잉크 영역을 측정해 그 영역에 한글을 맞춤"""
    h = tim.pics(tb)[pi]
    im = tim.decode(tb, h).convert('RGBA'); W, H = im.size
    a = np.array(im); out = a.copy()
    for box, text, de in regs:
        box = box or (0, 0, W, H)
        m = np.zeros((H, W), bool); x0, y0, x1, y1 = box
        m[y0:y1, x0:x1] = a[y0:y1, x0:x1, 3] > 100
        bb = FT.ink_box(m, box, drop_ends=de)
        mt = m.copy()
        if de:  # 기호 제외 영역만
            mt[:, :bb[0]] = False; mt[:, bb[2]:] = False
        Lm = lum(a)
        F = ie.color_field(im, mt & (Lm >= np.percentile(Lm[mt], pct)))
        oc = _dark(a, mt)
        hh = bb[3] - bb[1]; ow = max(1, round(hh / 12)) if ow_ is None else ow_
        g = FT.glow_of(a, mt)
        inb = (bb[0] + ow, bb[1] + ow, bb[2] - ow, bb[3] - ow)
        mk = ie.text_mask(text, font, hh, shear=shear)
        lim = (max(x0, 2) + ow, min(x1, W - 2) - ow) if not de else (inb[0] - 2, inb[2] + 2)
        piece = FT.place(mk, inb, rx[0], 1.6, lim=lim)
        res, _ = FT.paint((W, H), [piece], F, oc, ow, inner=inner, glow=g)
        # 지울 영역: 측정한 글자 + 후광 여유
        cx0, cx1 = (bb[0] - 3, bb[2] + 3) if de else (x0, x1)
        out[max(0, y0):y1, max(0, cx0):cx1] = 0
        o = Image.fromarray(out, 'RGBA'); o.alpha_composite(FT.to_img(res)); out = np.array(o)
    new = Image.fromarray(out, 'RGBA')
    return ie.encode(tb, new, pi), new


def plate2(tb, text, box, thr=95, drop_ends=True, font='serif'):
    """불투명 명판: 기호 사이 한자 잉크 영역 정밀 측정 → 지우고 같은 크기·금색 그라데이션으로"""
    im = ie.decode(tb).convert('RGBA'); W, H = im.size
    a = np.array(im)
    x0, y0, x1, y1 = box
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = lum(a)[y0:y1, x0:x1] > thr
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    bb = FT.ink_box(m, box, drop_ends=drop_ends, gap=3)
    mt = m.copy(); mt[:, :bb[0]] = False; mt[:, bb[2]:] = False
    F = ie.color_field(im, mt)
    er = cv2.dilate(mt.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
    a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3]), er, 4, cv2.INPAINT_TELEA)
    oc = (20, 12, 6)
    mk = ie.text_mask(text, font, bb[3] - bb[1])
    piece = FT.place(mk, (bb[0], bb[1], bb[2], bb[3]), 0.8, 1.15)
    res, _ = FT.paint((W, H), [piece], F, oc, 1)
    out = Image.fromarray(a, 'RGBA'); out.alpha_composite(FT.to_img(res))
    return ie.encode(tb, out), out


