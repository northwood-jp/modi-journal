"""コラムのトップ画像（1200×630、仕様書きタグ風）を作る。
紹介する商品の切り抜きがあれば、タグを左に寄せて、右側に商品を並べる"""
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts') + '/'   # リポジトリに入れたフォントを使う
SERIF, SANS = D + 'NotoSerifJP-Bold.otf', D + 'NotoSansJP-Bold.otf'
f = lambda p, s: ImageFont.truetype(p, s, index=0)


def fit(d, text, path, size, maxw):
    while size > 20 and d.textlength(text, font=f(path, size)) > maxw:
        size -= 2
    return f(path, size)


def _shadow_paste(canvas, item, box_h, center, angle, max_w=None):
    """切り抜きを高さ box_h にそろえて、影をつけて置く"""
    item = item.crop(item.getbbox())
    r = box_h / item.height
    if max_w:
        r = min(r, max_w / item.width)          # 横に広い服（シャツなど）が文字にかぶらないように
    it = item.resize((max(1, int(item.width * r)), box_h), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)
    x, y = int(center[0] - it.width / 2), int(center[1] - it.height / 2)
    pad = 50
    a = Image.new('L', (it.width + pad * 2, it.height + pad * 2), 0)
    a.paste(it.split()[3], (pad, pad))
    for blur, op, dx, dy in ((14, 0.45, 12, 16), (3, 0.30, 3, 4)):
        m = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, op=op: int(v * op))
        sh = Image.new('RGBA', a.size, (20, 22, 14, 0))
        sh.putalpha(m)
        canvas.alpha_composite(sh, (x - pad + dx, y - pad + dy))
    canvas.alpha_composite(it, (x, y))


def make(no, title_lines, sub, fn, cutouts=None):
    W, H = 1200, 630
    import pick_cutout
    cutouts = pick_cutout.drop_similar(cutouts or [])[:3]
    im = Image.new('RGB', (W, H), (62, 66, 44))
    d = ImageDraw.Draw(im)
    random.seed(no)
    for _ in range(16000):
        x, y = random.randrange(W), random.randrange(H)
        c = random.randint(-8, 8)
        d.point((x, y), fill=(62 + c, 66 + c, 44 + c))
    tx, ty, tw, th = 110, 60, 980, 510          # 枠の大きさはいつも同じ
    cw = 620 if cutouts else tw                    # 文字を置く幅（商品があるときは左側だけ）
    d.rectangle([tx + 10, ty + 10, tx + tw + 10, ty + th + 10], fill=(40, 42, 28))
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(236, 230, 214))
    d.rectangle([tx + 16, ty + 16, tx + tw - 16, ty + th - 16], outline=(40, 40, 32), width=3)
    d.text((tx + 50, ty + 44), 'MoDi COLUMN  No.%02d' % no, font=f(SANS, 30 if not cutouts else 26), fill=(60, 60, 50))
    d.text((tx + cw - 50, ty + 44), 'ARCHIVE', font=f(SANS, 30 if not cutouts else 26), fill=(60, 60, 50), anchor='ra')
    d.line([tx + 50, ty + 96, tx + cw - 50, ty + 96], fill=(40, 40, 32), width=2)
    cx = tx + cw // 2
    n = len(title_lines)
    y = ty + (190 if n == 1 else 150)
    for ln in title_lines:
        ft = fit(d, ln, SERIF, 72 if n == 1 else 60, cw - 110)
        d.text((cx, y), ln, font=ft, fill=(25, 25, 20), anchor='ma')
        y += ft.size + 14
    if sub:
        d.text((cx, y + 20), sub, font=fit(d, sub, SANS, 30 if not cutouts else 26, cw - 100), fill=(80, 80, 70), anchor='ma')
    d.line([tx + 50, ty + th - 92, tx + cw - 50, ty + th - 92], fill=(40, 40, 32), width=2)
    foot = 'MILITARY ARCHIVE CURATION STORE' if cutouts else 'MILITARY ARCHIVE CURATION STORE  ―  memento mori & carpe diem.'
    d.text((cx, ty + th - 70), foot, font=fit(d, foot, SANS, 22, cw - 90), fill=(60, 60, 50), anchor='ma')

    if cutouts:
        canvas = im.convert('RGBA')
        # 枠の右側（文字の右）に、紙の上に置いたように並べる。上は少し枠からはみ出す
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
            h = min(h, 2 * (H - 30 - y), 2 * (y - 18))   # 上下にはみ出さない
            tw_ = 2 * (x - (tx + cw - 40))
            if n > 1:
                tw_ = min(tw_, int(h * 0.62))   # 2点以上は横幅でそろえる＝丈の長さのちがい（コートと上着など）がそのまま見える
            _shadow_paste(canvas, item, h, (x, y), ang, max_w=tw_)
        im = canvas.convert('RGB')
    im.save(fn)
