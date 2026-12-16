"""トップのスライド用バナー（1200×630）。ジャーナルのバナーと同じ「オリーブの地にベージュの札」でそろえる
・新着・再入荷   new_arrivals(cutouts, fn)
・名作から探す   masterpiece(cutouts, fn)
・はじめての方へ first_guide(fn)"""
import random
from PIL import Image, ImageDraw
import pick_cutout
from header import f, fit, SERIF, SANS, _shadow_paste

W, H = 1200, 630
INK, SUB, LINE = (25, 25, 20), (80, 80, 70), (40, 40, 32)


def _base(seed):
    im = Image.new('RGB', (W, H), (62, 66, 44))
    d = ImageDraw.Draw(im)
    random.seed(seed)
    for _ in range(16000):
        x, y = random.randrange(W), random.randrange(H)
        c = random.randint(-8, 8)
        d.point((x, y), fill=(62 + c, 66 + c, 44 + c))
    tx, ty, tw, th = 110, 60, 980, 510
    d.rectangle([tx + 10, ty + 10, tx + tw + 10, ty + th + 10], fill=(40, 42, 28))
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(236, 230, 214))
    d.rectangle([tx + 16, ty + 16, tx + tw - 16, ty + th - 16], outline=LINE, width=3)
    return im, d, (tx, ty, tw, th)


def _text_block(d, box, cw, label, title_lines, sub, foot):
    tx, ty, tw, th = box
    d.text((tx + 50, ty + 44), label, font=f(SANS, 26), fill=(60, 60, 50))
    d.text((tx + cw - 50, ty + 44), 'MoDi', font=f(SANS, 26), fill=(60, 60, 50), anchor='ra')
    d.line([tx + 50, ty + 96, tx + cw - 50, ty + 96], fill=LINE, width=2)
    cx = tx + cw // 2
    n = len(title_lines)
    y = ty + (180 if n == 1 else 145)
    for ln in title_lines:
        ft = fit(d, ln, SERIF, 72 if n == 1 else 60, cw - 110)
        d.text((cx, y), ln, font=ft, fill=INK, anchor='ma')
        y += ft.size + 14
    if sub:
        d.text((cx, y + 22), sub, font=fit(d, sub, SANS, 26, cw - 100), fill=SUB, anchor='ma')
    d.line([tx + 50, ty + th - 92, tx + cw - 50, ty + th - 92], fill=LINE, width=2)
    d.text((cx, ty + th - 70), foot, font=fit(d, foot, SANS, 22, cw - 90), fill=(60, 60, 50), anchor='ma')


def _place(im, box, cw, cutouts):
    """ジャーナルのバナーと同じ置き方（3点は小さめ＝余白を残す）"""
    tx, ty, tw, th = box
    canvas = im.convert('RGBA')
    left, right = tx + cw - 10, tx + tw - 20
    mid = (left + right) // 2
    n = len(cutouts)
    if n == 1:
        spots = [(mid, ty + th // 2 - 10, 520, -4)]
    elif n == 2:
        spots = [(left + 115, ty + th // 2 - 15, 470, -6), (right - 110, ty + th // 2 + 10, 450, 5)]
    else:
        spots = [(left + 75, ty + th // 2 - 30, 360, -6), (right - 70, ty + th // 2 - 20, 350, 5), (mid + 3, ty + th // 2 + 65, 340, -1)]
    for item, (x, y, h, ang) in zip(cutouts, spots):
        h = min(h, 2 * (H - 30 - y), 2 * (y - 18))
        tw_ = 2 * (x - (tx + cw - 40))
        if n > 1:
            tw_ = min(tw_, int(h * 0.62))   # 2点以上は横幅でそろえる＝丈の長さのちがいがそのまま見える
        _shadow_paste(canvas, item, h, (x, y), ang, max_w=tw_)
    return canvas.convert('RGB')


def new_arrivals(cutouts, fn):
    cutouts = pick_cutout.drop_similar(cutouts)[:3]
    im, d, box = _base(101)
    cw = 620 if cutouts else box[2]
    _text_block(d, box, cw, 'NEW ARRIVAL', ['新着・再入荷'], '今週、MoDi に入った軍モノたち', 'SHOP NOW  →')
    if cutouts:
        im = _place(im, box, cw, cutouts)
    im.save(fn)


def masterpiece(cutouts, fn):
    cutouts = pick_cutout.drop_similar(cutouts)[:3]
    im, d, box = _base(102)
    cw = 620 if cutouts else box[2]
    _text_block(d, box, cw, 'MASTERPIECE', ['名作から探す'], 'M-65、M52、ピーコート。軍が生んだ定番', 'SHOP BY CLASSIC  →')
    if cutouts:
        im = _place(im, box, cw, cutouts)
    im.save(fn)


def first_guide(fn):
    """商品は置かず、3つの入口を札の中に並べる"""
    im, d, box = _base(103)
    tx, ty, tw, th = box
    d.text((tx + 50, ty + 44), 'FOR BEGINNERS', font=f(SANS, 26), fill=(60, 60, 50))
    d.text((tx + tw - 50, ty + 44), 'MoDi', font=f(SANS, 26), fill=(60, 60, 50), anchor='ra')
    d.line([tx + 50, ty + 96, tx + tw - 50, ty + 96], fill=LINE, width=2)
    cx = tx + tw // 2
    d.text((cx, ty + 116), 'はじめての方へ', font=f(SERIF, 60), fill=INK, anchor='ma')
    d.text((cx, ty + 200), 'ミリタリーの服を、はじめて選ぶあなたに', font=f(SANS, 26), fill=SUB, anchor='ma')
    items = [('01', '実物と復刻', 'なにがちがう？'), ('02', 'サイズの選び方', '日本の目安に直して'), ('03', 'MoDi のこと', '3つの約束')]
    bw, gap = 250, 40
    x0 = cx - (bw * 3 + gap * 2) // 2
    for i, (no, t, s) in enumerate(items):
        x = x0 + i * (bw + gap)
        y = ty + 258
        d.rectangle([x, y, x + bw, y + 124], outline=LINE, width=2)
        d.text((x + 16, y + 10), no, font=f(SANS, 18), fill=(120, 110, 80))
        d.text((x + bw // 2, y + 40), t, font=fit(d, t, SERIF, 28, bw - 50), fill=INK, anchor='ma')
        d.text((x + bw // 2, y + 86), s, font=fit(d, s, SANS, 18, bw - 50), fill=SUB, anchor='ma')
    d.line([tx + 50, ty + th - 92, tx + tw - 50, ty + th - 92], fill=LINE, width=2)
    d.text((cx, ty + th - 70), 'READ FIRST  →', font=f(SANS, 22), fill=(60, 60, 50), anchor='ma')
    im.save(fn)
