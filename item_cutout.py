"""バナー用に、商品の切り抜きを用意する。
・raw/商品ID/ に切り抜き（n.png）があれば、それを使う（コーデで作った物・色違いの写真など）
・なければ画像URL（BASEの商品写真）を取ってきて切り抜き、raw/商品ID/1.png に保存する（次からは使い回し）
・その中から、服だけが写った1枚を pick_cutout で選ぶ"""
import io
import os
import requests
from PIL import Image
import pick_cutout


def _cached(pid):
    d = 'raw/%s' % pid
    if not os.path.isdir(d):
        return []
    fs = sorted((x for x in os.listdir(d) if x.endswith('.png')), key=lambda x: int(x.split('.')[0]) if x.split('.')[0].isdigit() else 99)
    return [Image.open(os.path.join(d, x)).convert('RGBA') for x in fs]


def get(pid, img_url=''):
    """商品IDの切り抜きを1枚返す。用意できなければ None"""
    try:
        cs = _cached(pid)
        if not cs and img_url:
            r = requests.get(img_url, timeout=60, headers={'User-Agent': 'Mozilla/5.0'})
            if r.ok and len(r.content) > 2000:
                import coord_lib
                im = Image.open(io.BytesIO(r.content)).convert('RGB')
                cut = coord_lib.cutout(im)
                os.makedirs('raw/%s' % pid, exist_ok=True)
                cut.save('raw/%s/1.png' % pid)
                cs = [cut.convert('RGBA')]
        return pick_cutout.pick(cs) if cs else None
    except Exception as e:
        print('切り抜きが用意できませんでした:', pid, e)
        return None
