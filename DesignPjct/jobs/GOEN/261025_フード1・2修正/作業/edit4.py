"""GOEN フード２：白子2品を追加（2026-10-25 追加依頼）。v5 → v6
逸品: 白子玉葱おろしポン酢 1,300（月見すき焼き 1,250 の次。価格順）
揚物: 白子カツレツ 大葉ジェノベーゼ 1,450（クリームコロッケ 1,450 の次）
価格は紙面の表記（¥なし・カンマ区切り）に合わせる。
2行増えるぶんは、酒肴見出し（80.9mm）〜信玄アイス（下端 289.9mm）の間の行間を均等に詰めて収める。
実行: 案件フォルダで python 作業/edit4.py
"""
import sys

sys.path.insert(0, "作業")
sys.path.insert(0, "../../../tools")
from PIL import Image

import glyphlib as gl
from menu_edit import MenuCanvas

RIGHT = 95.5
TOP, BOT = 80.9, 289.9          # この範囲の帯を組み直す（上端・下端は固定）

cv = MenuCanvas("出力/フード２260830rev3_v5.png")
k = cv.dpi / gl.MM


def bands(y0, y1):
    g = cv.img.convert("L")
    out, start = [], None
    for py in range(round(y0 * k), round(y1 * k) + 2):
        dark = min(g.crop((0, py, g.width, py + 1)).getdata()) < 160
        if dark and start is None:
            start = py
        elif not dark and start is not None:
            out.append((start / k, py / k))
            start = None
    return out


bs = bands(TOP - 0.3, BOT + 0.3)
assert len(bs) == 26, f"帯の数が想定と違う: {len(bs)}"
# 0 酒肴見出し, 1-7 酒肴, 8 逸品見出し, 9 味噌煮込み, 10 卵焼き, 11 いくら, 12 すき焼き,
# 13 揚物見出し, 14 ささみ, 15 牡蠣1, 16 牡蠣2, 17 コロッケ, 18 海鮮, 19 〆見出し, 20-23 〆, 24 甘味見出し, 25 信玄
PAD = 0.3
imgs = [cv.img.crop(cv.box((0, t - PAD, 100, b + PAD))) for t, b in bs]


def make_row(name: str, name_size: float, price: str) -> Image.Image:
    """1行（ダッシュ・品名・点線・金額）を白地の帯画像として作る。"""
    sheet = gl.Sheet(Image.new("RGB", (cv.img.width, cv.px(14)), "white"))
    y = 4.0
    sheet.put(gl.text_img("-", name_size), 3.9, y)
    end = sheet.put(gl.text_img(name, name_size), 10.2, y)
    left = sheet.put_right(gl.text_img(price, 12.0), RIGHT, y - (12.0 - name_size) * gl.PT * 0.3)
    sheet.dots(end + 1.5, left - 0.6, gl.dot_y(y, name_size, 10.0), 10.0, align="left")
    g = sheet.img.convert("L").point(lambda v: 255 if v < 160 else 0)
    b = g.getbbox()
    return sheet.img.crop((0, b[1] - cv.px(PAD), sheet.img.width, b[3] + cv.px(PAD)))


shirako_ip = make_row("白子玉葱おろしポン酢", 11.0, "1,300")        # 逸品の行（11pt）
shirako_ag = make_row("白子カツレツ 大葉ジェノベーゼ", 12.0, "1,450")   # 揚物の行（12pt）

# 帯の並び（画像, インクの高さ）と、各帯の前のすき間
items = [(img, b - t) for img, (t, b) in zip(imgs, bs)]
gaps = [bs[i][0] - bs[i - 1][1] for i in range(1, len(bs))]
h = lambda im: im.height / k - 2 * PAD
row_gap = bs[12][0] - bs[11][1]       # 行と行のすき間（いくら→すき焼き）
items.insert(13, (shirako_ip, h(shirako_ip)))
gaps.insert(12, row_gap)               # すき焼き → 白子（逸品）。その後ろは元の すき焼き→揚物見出し の間
items.insert(19, (shirako_ag, h(shirako_ag)))
gaps.insert(18, row_gap)               # コロッケ → 白子（揚物）。その後ろは元の コロッケ→海鮮 の間

total_h = sum(hh for _, hh in items)
f = ((BOT - TOP) - total_h) / sum(gaps)
print(f"行間（すき間）を元の {f:.0%} に縮めて収める（帯 {len(items)} 本）")

cv.draw.rectangle(cv.box((0, TOP - PAD, 100, BOT + PAD)), fill=(255, 255, 255))
sheet = gl.Sheet(cv.img)
y = TOP
for i, (img, hh) in enumerate(items):
    if i:
        y += gaps[i - 1] * f
    sheet.put(img, 0, y - PAD)
    y += hh
print(f"最後の帯の下端: {y:.1f}mm（{BOT}mm に合わせる）")
print("代替書体（Yuji Syuku）で入れた文字:", "".join(dict.fromkeys(gl.fallback_used)) or "なし")
cv.save_version("元データ/フード２260830rev3.pdf", "出力")
