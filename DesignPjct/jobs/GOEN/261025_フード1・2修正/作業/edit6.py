"""GOEN フード１：GOEN名物の「( ロース、ひれ、メンチかつ各45g)」の行を削除し、
上の行「3種食べ比べ ロース / ひれ / メンチの盛り合わせ」の後ろに「 各45g」を追記（2026-10-26 追加依頼）。
v6 は「 (各45g)」、v7 で括弧なしに（2026-10-26 回答）。v5 → v7
「各45g」は削除する行の白舟筆グリフ（同じ10pt）をそのまま流用する。
実行: 案件フォルダで python 作業/edit6.py
"""
import sys

sys.path.insert(0, "../../../tools")
from menu_edit import MenuCanvas, find_chars, load_info

info = load_info("作業/フード１260830rev3.json")
cv = MenuCanvas("出力/フード１260830rev3_v5.png")

line = "角煮かつ各45g"   # 元データ上の行（v1 で「or 角煮かつ」を消し、「各45g)」を 43.61mm へ寄せてある）
kaku = find_chars(info, line, "各45g")[0]
tsu_end = find_chars(info, line, "メンチかつ")[0][2]
kaku_now = (tsu_end, kaku[1], tsu_end + (kaku[2] - kaku[0]), kaku[3])
PAD = 0.2
kaku_img = cv.img.crop(cv.box(kaku_now, PAD))

# 行を削除（実測のインク帯 47.2〜50.3mm。上の行 〜46.1mm、写真 53.1mm〜 にはかからない範囲）
cv.draw.rectangle(cv.box((0, 46.6, 100, 50.8)), fill=(255, 255, 255))

# 上の行の後ろに「 各45g」（括弧なし）
se = find_chars(info, "メンチの盛り合わせ", "せ")[0]
half_space = 0.88                      # この行（10pt）の半角スペースの幅
x = se[2] + half_space
cv.img.paste(kaku_img, (cv.px(x - PAD), cv.px(se[1] - PAD)))
print(f"「各45g」 {se[2] + half_space:.1f}〜{x + kaku_now[2] - kaku_now[0]:.1f}mm")

cv.preview((0, 28, 100, 53), "作業/prev/f1v6_45g.png", margin=2)
cv.save_version("元データ/フード１260830rev3.pdf", "出力")
