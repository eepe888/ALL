"""GOEN フード２：鍋料理（しゃぶしゃぶ）のブロックを一番上へ移設（2026-10-25 追加依頼）。v4 → v5
v4 の実測（インク範囲）:
  A 酒肴〜揚物   13.2〜160.3mm（見出し・行の帯が20本）
  B 鍋料理       166.2〜226.7mm（見出し・しゃぶしゃぶ・写真・追加メニュー）
  税込注記の下端  12.5mm ／ 〆見出し 231.1mm〜（どちらも固定）
配置:
  B を 15.0mm から（鍋見出しが税込注記に近づきすぎないよう 2.5mm あける）
  B → 酒肴見出し 5.4mm、揚物の最終行 → 〆見出し 5.0mm
  不足分は A の帯どうしの間を少しずつ（約0.1mm）詰めて吸収する
実行: 案件フォルダで python 作業/edit3.py
"""
import sys

sys.path.insert(0, "../../../tools")
from PIL import ImageChops

from menu_edit import MenuCanvas

MM = 25.4
cv = MenuCanvas("出力/フード２260830rev3_v4.png")
k = cv.dpi / MM

A_TOP, A_BOT = 13.2, 160.3
B_TOP, B_BOT = 166.2, 226.7
SHIME = 231.1
B_NEW = 15.0
GAP_B_A, GAP_A_SHIME = 5.4, 5.0
PAD = 0.4


def bands(y0: float, y1: float):
    """y0〜y1 のインクの帯（行ごとの上端・下端 mm）を返す。"""
    g = cv.img.convert("L")
    out, start = [], None
    for py in range(round(y0 * k), round(y1 * k) + 1):
        dark = min(g.crop((0, py, g.width, py + 1)).getdata()) < 160
        if dark and start is None:
            start = py
        elif not dark and start is not None:
            out.append((start / k, py / k))
            start = None
    return out


a_bands = bands(A_TOP - 0.2, A_BOT + 0.5)
a_imgs = [cv.img.crop(cv.box((0, t - PAD, 100, b + PAD))) for t, b in a_bands]
b_img = cv.img.crop(cv.box((0, B_TOP - PAD, 100, B_BOT + PAD)))
cv.draw.rectangle(cv.box((0, A_TOP - PAD, 100, B_BOT + PAD)), fill=(255, 255, 255))


def put(img, y_mm):
    py = cv.px(y_mm)
    base = cv.img.crop((0, py, img.width, py + img.height))
    cv.img.paste(ImageChops.darker(base, img), (0, py))


put(b_img, B_NEW - PAD)
b_end = B_NEW + (B_BOT - B_TOP)
a_new_top = b_end + GAP_B_A
a_new_bot = SHIME - GAP_A_SHIME
shrink = ((A_BOT - A_TOP) - (a_new_bot - a_new_top)) / (len(a_bands) - 1)
for i, ((t, _), img) in enumerate(zip(a_bands, a_imgs)):
    put(img, a_new_top + (t - A_TOP) - shrink * i - PAD)
print(f"鍋料理 {B_NEW:.1f}〜{b_end:.1f}mm ／ 酒肴〜揚物 {a_new_top:.1f}〜{a_new_bot:.1f}mm"
      f"（帯{len(a_bands)}本、間を {shrink:.2f}mm ずつ詰めた）")
cv.save_version("元データ/フード２260830rev3.pdf", "出力")
