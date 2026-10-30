"""GOEN フード１：キャベツの枠をやめ、「とんかつのお供に」の見出し＋通常の行に（2026-10-25 追加依頼）。v4 → v5
v4 の実測：上の写真の下端 104.2mm／枠 107.8〜128.8mm／「限定3食」 135.7mm〜
組み方（フード１の他の品に合わせる）:
  見出し「とんかつのお供に」 11pt・x 3.5（「まずはこちらから」「限定3食」と同じ）
  - もりもり香味野菜キャベツ ……… 650   ダッシュ x 2.6・品名 x 9.0・14pt、金額 14pt 右端 95.5mm
                         ミニサイズ  350   ロースかつの「90g ハーフ 1,280」と同じく下の行に（ラベル 10pt）
  見出し〜2行目のまとまりを、写真の下端と「限定3食」の間の上下中央に置く
実行: 案件フォルダで python 作業/edit5.py
"""
import sys
import unicodedata

sys.path.insert(0, "作業")
sys.path.insert(0, "../../../tools")
from PIL import Image

import glyphlib as gl
from menu_edit import MenuCanvas

# フード１の紙面の文字を最優先で使う
gl._scan("元データ/フード１260830rev3.pdf")
for ch, lst in gl._index.items():
    lst.sort(key=lambda e: 0 if "フード１260830rev3" in unicodedata.normalize("NFC", e[0]) else 1)

RIGHT = 95.5
PHOTO_BOT, NEXT_TOP = 104.2, 135.7

cv = MenuCanvas("出力/フード１260830rev3_v4.png")
cv.draw.rectangle(cv.box((0, PHOTO_BOT + 0.5, 100, NEXT_TOP - 0.6)), fill=(255, 255, 255))   # 枠ごと消す

# いったん白い帯に組んでから、インクの高さで上下中央に置く
sheet = gl.Sheet(Image.new("RGB", (cv.img.width, cv.px(30)), "white"))
y_head, y1 = 2.0, 2.0 + 5.1          # 見出し→品名（「限定3食」→「極上白絹」と同じ 4.9〜5.1mm）
y2 = y1 + 6.0                         # 品名→ミニサイズ（ロースかつ→ハーフ と同じ 6.0mm）
sheet.put(gl.text_img("とんかつのお供に", 11.0), 3.5, y_head)
sheet.put(gl.text_img("-", 14.0), 2.6, y1)
end = sheet.put(gl.text_img("もりもり香味野菜キャベツ", 14.0), 9.0, y1)
p650 = sheet.put_right(gl.text_img("650", 14.0), RIGHT, y1)
sheet.dots(end + 2.0, p650 - 2.5, y1, 14.0)
p350 = sheet.put_right(gl.text_img("350", 14.0), RIGHT, y2)
mini = gl.text_img("ミニサイズ", 10.0)
sheet.put(mini, p350 - 3.0 - mini.width / gl.DPI * gl.MM, y2 + (14.0 - 10.0) * gl.PT * 0.75)

b = gl.ink_box(sheet.img)
block = sheet.img.crop((0, b[1], sheet.img.width, b[3]))
h = block.height / cv.dpi * gl.MM
top = PHOTO_BOT + ((NEXT_TOP - PHOTO_BOT) - h) / 2
gl.Sheet(cv.img).put(block, 0, top)
print(f"見出し〜ミニサイズ {top:.1f}〜{top + h:.1f}mm（上 {top - PHOTO_BOT:.1f}mm／下 {NEXT_TOP - top - h:.1f}mm）")
print("代替書体（Yuji Syuku）で入れた文字:", "".join(dict.fromkeys(gl.fallback_used)) or "なし")
cv.preview((0, PHOTO_BOT, 100, NEXT_TOP), "作業/prev/f1v5_otomo.png", margin=3)
cv.save_version("元データ/フード１260830rev3.pdf", "出力")
