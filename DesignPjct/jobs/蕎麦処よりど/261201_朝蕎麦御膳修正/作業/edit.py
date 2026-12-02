"""朝蕎麦御膳 v10：本文（御品書の行より下）を元書体HG行書体で組み直す。
元データ 朝蕎麦261018_B5.ai を300dpi化した原本に描く。見出し・あいさつ文・御品書の行・枠はそのまま。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "tools"))
from PIL import ImageFont  # noqa: E402
from menu_edit import MenuCanvas  # noqa: E402

FONT = "C:/Windows/Fonts/HGRGY.TTC"   # HG行書体（元データと同じ書体）
INK = (0x23, 0x19, 0x16)               # 本文の色（元データ）
NAVY = (9, 60, 96)                     # 枠・見出しの色（元データ）
BG = (253, 254, 246)                   # 地色

cv = MenuCanvas(HERE / "朝蕎麦261018_B5.png")
d = cv.draw


def font(pt):
    return ImageFont.truetype(FONT, round(pt / 72 * cv.dpi), index=0)


def text(s, pt, x, top, color=INK, right=False):
    """top＝全角の字面枠の上端（mm）。元データのbbox上端と同じ基準。right=True なら x が右端。"""
    f = font(pt)
    base = cv.px(top) + round(f.size * 0.88)
    xp = cv.px(x)
    if right:
        xp -= round(f.getlength(s))
    d.text((xp, base), s, font=f, fill=color, anchor="ls")
    return (xp + f.getlength(s)) / cv.dpi * 25.4  # 右端mm


def mm_line(x0, y0, x1, y1, w=0.35, color=NAVY):
    d.line((cv.px(x0), cv.px(y0), cv.px(x1), cv.px(y1)), fill=color, width=max(1, cv.px(w)))


# 1) 本文エリアを消す（枠の内側、御品書の行より下）
cv.erase((5.0, 55.5, 211.0, 149.0), pad=0, color=BG)   # 枠の内側：左4.3／右211.9／下149.9mm

# 2) 御膳の名前と価格（25pt。v5：内容物の「・」と区別するため頭の「・」を外し、御品書の枠の左端に合わせる）
e = text("朝蕎麦御膳", 25, 14.1, 60.5)
text("手打十割", 25, e + 4.4, 60.5)   # 元の「本日の蕎麦 手打十割」と同じ半角分の間隔
text("一八〇〇円", 25, 195.7, 60.5, right=True)


def w(s, pt):
    return font(pt).getlength(s) / cv.dpi * 25.4


# 3) 御膳の内容物
# v6：選択と限定の2行は「・」なしで右寄せ（v4と同じ組み方：右端192.2mm、括弧18pt＋文16pt／限定18pt＋タグ14pt）
R = 192.2
# v8：説明文と選択を1行に。見出しの左端14.1mm〜右端（文末の「。」の空きを見込んで R+1.5）に収まる大きさ
LINE = "各種温かいつけ汁と冷たいそばでご用意します。（鳥・鰯・肉）からお選びください。"
LINE_PT = (R + 1.5 - 14.1) / w(LINE, 10) * 10
print(f"説明文 {LINE_PT:.1f}pt")
text(LINE, LINE_PT, 14.1, 73.0)
ty = 81.5
price_x = R - w("＋五〇〇円", 18)
name_x = price_x - 1.5 - w("鯛出汁のつけ蕎麦", 18)
text("＋五〇〇円", 18, price_x, ty + 0.1)
text("鯛出汁のつけ蕎麦", 18, name_x, ty + 0.1)
tag_x1 = name_x - 3.0
tag_x0 = tag_x1 - w("限定五食", 14) - 2.4
text("限定五食", 14, tag_x0 + 1.2, ty + 1.0, color=NAVY)
d.rectangle((cv.px(tag_x0), cv.px(ty), cv.px(tag_x1), cv.px(ty + 7.0)),
            outline=NAVY, width=cv.px(0.3))
# 残りの3品は字下げ箇条書き（20pt）
L, PT = 22.0, 20
for i, s in enumerate(["・迎え蕎麦湯", "・おむすび二種", "・漬物とおばんざい"]):
    text(s, PT, L, 97.0 + i * 15.0)

# 4) 追加の御品の枠は削除（v2、2026-12-01 ユーザー回答）
# v10：見出しを「追加の御品」に。サブメニューとしてコンパクトに（見出し14pt・品名12pt・注記9.5pt、
#      枠の右端を価格の右端195.7mmにそろえ、右下に寄せる）
TPT, IPT, NPT, PAD, ROW = 14, 12, 9.5, 3.5, 8.0
rows = [("・おむすび", "", "二〇〇円"),
        ("・炭焼きコーヒー", "（ブラックのみ）", "四〇〇円"),
        ("・ライスミルク", "", "五〇〇円")]
inner = max(w(n, IPT) + w(t, NPT) + 4.0 + w(p, IPT) for n, t, p in rows)
bx1, by1 = 195.7, 144.0
bx0 = bx1 - inner - PAD * 2
by0 = by1 - (3.0 + w("一", TPT) + 3.0 + 3.0 + ROW * 3)
d.rectangle((cv.px(bx0), cv.px(by0), cv.px(bx1), cv.px(by1)), outline=INK, width=cv.px(0.3))
title = "追加の御品"
text(title, TPT, (bx0 + bx1) / 2 - w(title, TPT) / 2, by0 + 3.0)
ly = by0 + 3.0 + w("一", TPT) + 2.5
d.line((cv.px(bx0 + PAD), cv.px(ly), cv.px(bx1 - PAD), cv.px(ly)), fill=INK, width=cv.px(0.25))
for i, (name, note, price) in enumerate(rows):
    y = ly + 3.0 + i * ROW
    x = text(name, IPT, bx0 + PAD, y)
    if note:
        text(note, NPT, x, y + w("一", IPT) - w("一", NPT) - 0.2)   # 下端を品名にそろえる
    text(price, IPT, bx1 - PAD, y, right=True)
print(f"追加の御品 枠 {bx1 - bx0:.1f}×{by1 - by0:.1f}mm")

if "--preview" in sys.argv:
    cv.img.save(HERE / "prev_v10.png")
    cv.img.resize((cv.img.width // 3, cv.img.height // 3)).save(HERE / "prev_v10_small.png")
else:
    cv.save_version(HERE.parent / "元データ" / "朝蕎麦261018_B5.ai", HERE.parent / "出力")
