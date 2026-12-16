"""ジャーナルのバナー用に、商品写真の中から「服だけ」の切り抜きを1枚選ぶ。
・顔や首（肌の色）が上の方にあれば、その部分を切り落とす
・ボタンやラベルの寄りの写真（四角くいっぱいに写っている物）は使わない"""
import numpy as np
from PIL import Image


def _skin_mask(im):
    ycc = np.asarray(im.convert('RGB').convert('YCbCr')).astype(int)
    Y, Cb, Cr = ycc[..., 0], ycc[..., 1], ycc[..., 2]
    return (Cr >= 138) & (Cr <= 175) & (Cb >= 85) & (Cb <= 128) & (Y > 70)


def trim_head(im):
    """上の方にある顔・首・マネキンの頭を切り落とす。切りすぎるときは None"""
    im = im.crop(im.getbbox())
    a = np.asarray(im)[..., 3] > 128
    sk = _skin_mask(im) & a
    if sk.sum() > a.sum() * 0.15:      # 服そのものが肌に近い色（ベージュなど）のときは切らない
        return im
    h = im.height
    rows = a.sum(1)
    share = np.where(rows > 0, sk.sum(1) / np.maximum(rows, 1), 0)
    cut = 0
    for y in range(int(h * 0.38)):
        if share[y] > 0.22:
            cut = y + 1
    if cut == 0:
        return im
    if cut > h * 0.35:
        return None
    out = im.copy()
    al = np.asarray(out.split()[3]).copy()
    al[:cut + int(h * 0.01)] = 0
    out.putalpha(Image.fromarray(al))
    bb = out.getbbox()
    return out.crop(bb) if bb else None


def score(im, n):
    """服だけの写真らしさ（大きいほど良い）。使えないときは None"""
    if im is None or im.width < 80:
        return None
    a = np.asarray(im)[..., 3] > 128
    fill = a.mean()
    ratio = im.height / im.width
    if fill > 0.86 or ratio < 0.85 or ratio > 2.6:
        return None
    skm = _skin_mask(im) & a
    sk = skm.sum() / max(1, a.sum())
    low = skm[int(im.height * 0.3):].sum() / max(1, a[int(im.height * 0.3):].sum())   # 手など（下の方の肌）
    if sk > 0.15:
        low = 0                              # ベージュなど、服の色が肌に近いとき
    return -n * 0.4 - low * 40 - abs(fill - 0.62) * 2


def pick(cutouts):
    """cutouts：商品画像1〜6の切り抜き（RGBA）の並び。いちばん良い1枚（頭は切り落とし済み）を返す"""
    best, bs = None, -1e9
    for n, c in enumerate(cutouts):
        if c is None:
            continue
        a = np.asarray(c)[..., 3] > 128
        if np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]).mean() > 0.10:
            continue                         # 写真の枠で切れている＝寄りの写真
        t = trim_head(c)
        s = score(t, n)
        if s is not None and s > bs:
            best, bs = t, s
    return best


def avg_color(im):
    a = np.asarray(im.convert('RGBA')).astype(int)
    m = a[..., 3] > 128
    return a[..., :3][m].mean(0) if m.any() else np.zeros(3)


def color_dist(c1, c2):
    """色の近さ。明るさの差より、色みの差（赤緑・黄青）を重く見る"""
    def f(c):
        r, g, b = c
        return np.array([(r + g + b) / 3, r - g, (r + g) / 2 - b])
    x = np.abs(f(c1) - f(c2))
    return x[0] * 0.5 + (x[1] + x[2]) * 2


def drop_similar(cutouts, limit=30):
    """同じような色の物を重ねると何かわからなくなるので、前の物と色が近い物は外す（ケンさん 2026-12-16）"""
    out = []
    for c in cutouts:
        if c is None:
            continue
        if all(color_dist(avg_color(c), avg_color(o)) > limit for o in out):
            out.append(c)
    return out
