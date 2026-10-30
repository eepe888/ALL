"""GOEN フード２：品名の変更（2026-10-30 追加依頼）。v6 → v7
  酒肴: 旬菜づくしの焼き浸し → メリメロ旬菜 焼き浸し（700 はそのまま）
  逸品: 白子玉葱おろしポン酢 → 白子ポン酢（1,300 はそのまま）
行（帯）ごと白くして、edit2／edit4 と同じ組み方（ダッシュ・品名・点線・金額）で組み直す。
上下位置は、変わらない金額のインク上端を元の行に合わせる。
実行: 案件フォルダで python 作業/edit7.py
"""
import sys

sys.path.insert(0, "作業")
sys.path.insert(0, "../../../tools")
from PIL import Image

import glyphlib as gl
from menu_edit import MenuCanvas

RIGHT = 95.5
cv = MenuCanvas("出力/フード２260830rev3_v6.png")
k = cv.dpi / gl.MM

# v6 の実測（インク帯）
YAKI = (110.0, 113.5)       # 酒肴 4行目：旬菜づくしの焼き浸し
SHIRAKO = (175.4, 178.8)    # 逸品 5行目：白子玉葱おろしポン酢


def price_top(img: Image.Image, y0_px: int, y1_px: int) -> int:
    """x 85mm より右（金額）のインク上端（px）。"""
    g = img.convert("L").crop((round(85 * k), y0_px, round(96.5 * k), y1_px))
    return y0_px + g.point(lambda v: 255 if v < 160 else 0).getbbox()[1]


def rebuild(band, dash_x, name_x, name, size, price, price_size, dot_size, dot_gap):
    sheet = gl.Sheet(Image.new("RGB", (cv.img.width, cv.px(14)), "white"))
    y = 4.0
    sheet.put(gl.text_img("-", size), dash_x, y)
    end = sheet.put(gl.text_img(name, size), name_x, y)
    left = sheet.put_right(gl.text_img(price, price_size), RIGHT, y - (price_size - size) * gl.PT * 0.3)
    sheet.dots(end + 1.5, left - dot_gap, gl.dot_y(y, size, dot_size), dot_size, align="left")
    # 金額の上端を元の行に合わせて置く
    t_new = price_top(sheet.img, 0, sheet.img.height)
    t_old = price_top(cv.img, round((band[0] - 1.0) * k), round((band[1] + 1.0) * k))
    cv.draw.rectangle(cv.box((0, band[0] - 0.3, 100, band[1] + 0.3)), fill=(255, 255, 255))
    b = gl.ink_box(sheet.img)
    strip = sheet.img.crop((0, b[1], sheet.img.width, b[3]))
    gl.Sheet(cv.img).put(strip, 0, (t_old - (t_new - b[1])) / k)
    cv.preview((0, band[0], 100, band[1]), f"作業/prev/f2v7_{name[:2]}.png", margin=6)


# 酒肴の行（edit2 と同じ：ダッシュ 3.3／品名 9.6／11.4pt、点線 10.4pt）。スペースは紙面の表記に合わせ半角
rebuild(YAKI, 3.3, 9.6, "メリメロ旬菜 焼き浸し", 11.4, "700", 11.4, 10.4, 1.2)
# 逸品の行（edit4 と同じ：ダッシュ 3.9／品名 10.2／11pt、金額 12pt、点線 10pt）
rebuild(SHIRAKO, 3.9, 10.2, "白子ポン酢", 11.0, "1,300", 12.0, 10.0, 0.6)

print("代替書体（Yuji Syuku）で入れた文字:", "".join(dict.fromkeys(gl.fallback_used)) or "なし")
cv.save_version("元データ/フード２260830rev3.pdf", "出力")
