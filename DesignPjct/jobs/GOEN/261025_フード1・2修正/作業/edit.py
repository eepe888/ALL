"""GOEN フード１・２ 修正（2026-10-25）
フード１: 食べ比べから「or 角煮かつ」削除／トリュフオイル追加 行削除／ロースかつに「90g」追記
フード２: 〆ラーメン → 〆稲庭うどん（価格750は据え置き）
実行: 案件フォルダ（jobs/GOEN/261025_フード1・2修正）で python 作業/edit.py
"""
import sys
from pathlib import Path

sys.path.insert(0, "../../../tools")
from PIL import Image, ImageDraw, ImageFont

from menu_edit import FONT_DIR, MenuCanvas, find_chars, load_info

MM = 25.4


def crop(cv: MenuCanvas, r, pad=0.2):
    return cv.img.crop(cv.box(r, pad))


PRICE_RIGHT = 95.5  # 金額の右端（インク）をそろえる位置 mm（2026-10-25 依頼）


def align_prices(cv: MenuCanvas, info: dict, skip) -> None:
    """紙面右側（x>60mm）の金額を、インクの右端が PRICE_RIGHT になるよう左右に動かす。
    skip(text, y) が True の金額は動かさない。"""
    import re
    for span in info["pages"][0]["spans"]:
        cs = span["chars"]
        t = "".join(c["c"] for c in cs)
        for m in re.finditer(r"[0-9０-９][0-9０-９,]*[0-9０-９]|時価", t):
            sub = cs[m.start():m.end()]
            x0, y0 = sub[0]["bbox_mm"][0], sub[0]["bbox_mm"][1]
            x1, y1 = sub[-1]["bbox_mm"][2], sub[-1]["bbox_mm"][3]
            if x0 < 60 or skip(m.group(), y0):
                continue
            # 実際のインク範囲（グリフが bbox をはみ出すことがあるので少し広めに見る）
            area = (x0 - 0.3, y0, x1 + 1.0, y1)
            g = cv.img.crop(cv.box(area)).convert("L").point(lambda v: 255 if v < 160 else 0)
            b = g.getbbox()
            ink = (area[0] + b[0] / cv.dpi * MM, y0, area[0] + b[2] / cv.dpi * MM, y1)
            d = PRICE_RIGHT - ink[2]
            if abs(d) < 0.05:
                continue
            r = (ink[0] - 0.2, y0, ink[2] + 0.2, y1)
            img = crop(cv, r, pad=0)
            cv.erase(r, pad=0, color=cv.sample_bg(r, ring=0.3))
            paste(cv, img, (r[0] + d, r[1]), pad=0)
            # 左へ寄せて点線と近づきすぎたら、手前の点線を削って 1.5mm あける（文字は削らない）
            if d < 0:
                left = ink[0] + d
                strip = (left - 1.5, y0, left - 0.05, y1)
                sb = cv.img.crop(cv.box(strip)).convert("L").point(lambda v: 255 if v < 160 else 0).getbbox()
                if sb and (sb[3] - sb[1]) / cv.dpi * MM < 0.8:
                    cv.erase(strip, pad=0, color=cv.sample_bg(strip, ring=0.2))
            print(f"  {m.group():>6} y={y0:5.1f}  右端 {ink[2]:.2f} → {PRICE_RIGHT}（{d:+.2f}mm）")


def paste(cv: MenuCanvas, region, to, pad=0.2):
    cv.img.paste(region, (cv.px(to[0] - pad), cv.px(to[1] - pad)))


# ---------------- フード１ ----------------
info1 = load_info("作業/フード１260830rev3.json")
cv1 = MenuCanvas("作業/フード１260830rev3.png")

# (1) 食べ比べ: 「メンチかつor 角煮かつ各45g)」→「メンチかつ各45g)」
line = "角煮かつ各45g"
tsu_end = find_chars(info1, line, "メンチかつ")[0][2]
kaku = find_chars(info1, line, "各45g)")[0]
rest = crop(cv1, kaku)
or_to_end = find_chars(info1, line, "or 角煮かつ各45g)")[0]
cv1.erase(or_to_end, pad=0.2)
paste(cv1, rest, (tsu_end, kaku[1]))

# (2) トリュフオイル追加 の行を削除
truffle = find_chars(info1, "トリュフオイル追加", "・トリュフオイル追加")[0]
price = find_chars(info1, "トリュフオイル追加", "100")[0]
cv1.erase((truffle[0], truffle[1], price[2], price[3]), pad=0.2)
# 残った2行を枠（上辺 約107.9mm／下辺 約128.5mm）の上下中央へ（2026-10-25 確認済み）
# 文字の実際の濃い部分は 112.18〜120.31mm → 中央 116.25 を 118.2 へ
cab = (7.0, 111.6, 93.0, 121.0)
cab_img = crop(cv1, cab, pad=0)
cv1.erase(cab, pad=0, color=cv1.sample_bg(cab, ring=0.3))
paste(cv1, cab_img, (cab[0], cab[1] + 1.95), pad=0)
# 価格の右端をそろえる：「350」（インク右端 89.14mm）を「650」（90.83mm）に合わせて右へ（2026-10-25 依頼）
p350 = (81.0, 119.3, 89.4, 122.4)
p350_img = crop(cv1, p350, pad=0)
cv1.erase(p350, pad=0, color=cv1.sample_bg(p350, ring=0.3))
paste(cv1, p350_img, (p350[0] + 1.69, p350[1]), pad=0)

# (3) ロースかつ に「90g」（ひれかつ 90g と同じ並び）
rosu_line = "ロースかつ  "
rosu_tsu = find_chars(info1, rosu_line, "ロースかつ")[0]
dots = find_chars(info1, rosu_line, "……………")[0]
hire_tsu = find_chars(info1, "ひれかつ 9", "ひれかつ")[0]
hire_90g = find_chars(info1, "ひれかつ 9", "9０g")[0]
hire_dots = find_chars(info1, "ひれかつ 9", "……………")[0]
gap1 = hire_90g[0] - hire_tsu[2]           # つ→90g
gap2 = hire_dots[0] - hire_90g[2]          # 90g→点線
g90 = crop(cv1, hire_90g)
dot_w = (dots[2] - dots[0]) / 5
dots3 = crop(cv1, (dots[0], dots[1], dots[0] + dot_w * 3, dots[3]))
cv1.erase(dots, pad=0.2)
x90 = rosu_tsu[2] + gap1
paste(cv1, g90, (x90, rosu_tsu[1]))
paste(cv1, dots3, (x90 + (hire_90g[2] - hire_90g[0]) + gap2, dots[1]))

Path("作業/prev").mkdir(exist_ok=True)
cv1.preview(or_to_end, "作業/prev/f1_1_tabekurabe.png", margin=6)
cv1.preview(truffle, "作業/prev/f1_2_truffle.png", margin=8)
cv1.preview(dots, "作業/prev/f1_3_rosu.png", margin=10)
# 金額の右端をそろえる（GOEN名物 1,850(1人前)・キャベツ枠・量表記は除く）
print("フード１ 金額そろえ:")
align_prices(cv1, info1, lambda t, y: t == "1,850" or 105 < y < 130 or y < 60
             or t in ("180", "90", "45"))
cv1.save_version("元データ/フード１260830rev3.pdf", "出力")

# ---------------- フード２ ----------------
info2 = load_info("作業/フード２260830rev3.json")
cv2 = MenuCanvas("作業/フード２260830rev3.png")
line2 = "〆ラーメン"
shime = find_chars(info2, line2, "〆")[0]
ramen = find_chars(info2, line2, "ラーメン")[0]
dots2 = find_chars(info2, line2, "…………………")[0]
d2w = (dots2[2] - dots2[0]) / 7
dots6 = crop(cv2, (dots2[0] + d2w, dots2[1], dots2[2], dots2[3]))   # 点線を1つ減らす
# 文字色は元の行（ラーメン）の一番濃い色に合わせる
INK = min(cv2.img.crop(cv2.box(ramen)).getdata(), key=sum)

cv2.erase((ramen[0], ramen[1], dots2[2], ramen[3]), pad=0.2)

PT = 11.0
em = PT / 72 * MM               # 11pt の字幅（mm）
top, bottom = shime[1], shime[3]
x = shime[2]

# 稲・庭: 元データに無い → Yuji Syuku
f = ImageFont.truetype(str(FONT_DIR / "YujiSyuku-Regular.ttf"), size=round(PT / 72 * cv2.dpi))
d = ImageDraw.Draw(cv2.img)
for ch in "稲庭":
    cx, cy = cv2.px(x + em / 2), cv2.px((top + bottom) / 2)
    d.text((cx, cy), ch, font=f, fill=INK, anchor="mm")
    x += em


def clean_glyph(path: Path, src_pt: float, dpi_src: int = 1200) -> Image.Image:
    """切り出したグリフから隣の文字の欠片（余白部分にある塊）を除き、濃さで透過マスクを作る。"""
    g = Image.open(path).convert("L")
    w, h = g.size
    pad = dpi_src / 72  # 1pt
    dark = [[g.getpixel((i, j)) < 160 for i in range(w)] for j in range(h)]
    seen = [[False] * w for _ in range(h)]
    keep = Image.new("L", (w, h), 0)
    for j in range(h):
        for i in range(w):
            if not dark[j][i] or seen[j][i]:
                continue
            stack, comp = [(i, j)], []
            seen[j][i] = True
            while stack:
                a, b = stack.pop()
                comp.append((a, b))
                for na, nb in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if 0 <= na < w and 0 <= nb < h and dark[nb][na] and not seen[nb][na]:
                        seen[nb][na] = True
                        stack.append((na, nb))
            cx = sum(p[0] for p in comp) / len(comp)
            if pad * 1.3 < cx < w - pad * 1.3:
                for p in comp:
                    keep.putpixel(p, 255)
    # 塊の周囲のアンチエイリアスも残す
    from PIL import ImageFilter
    keep = keep.filter(ImageFilter.MaxFilter(7))
    lo = min(g.getdata())
    alpha = g.point(lambda v: max(0, min(255, round((255 - v) * 255 / (255 - lo)))))
    alpha = Image.composite(alpha, Image.new("L", (w, h), 0), keep)
    out = Image.new("RGBA", (w, h), INK + (255,))
    out.putalpha(alpha)
    return out


# う・ど・ん: 過去のGOENデータ（白舟筆）から切り出したグリフを11ptに縮小して貼る
GL = Path("作業/glyph2")
for sub, ch, src_pt in (("a", "う", 12.0), ("b", "ど", 9.0), ("c", "ん", 12.0)):
    g = clean_glyph(GL / sub / f"{ch}_AH-Hakushu-Brush-RS-W6_{src_pt:.1f}pt.png", src_pt)
    s = (PT / src_pt) * (cv2.dpi / 1200)
    g = g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)
    pad_mm = 1.0 * (PT / src_pt) / 72 * MM
    w_mm = g.width / cv2.dpi * MM - 2 * pad_mm
    cv2.img.paste(g, (cv2.px(x - pad_mm), cv2.px(top - pad_mm)), g)
    x += w_mm

paste(cv2, dots6, (x + 2 * (em / 2), dots2[1]))   # 半角スペース2つ分あけて点線
cv2.preview((shime[0], top, dots2[2], bottom), "作業/prev/f2_udon.png", margin=8)

# 品名: 「ルイビ豚と旬菜のしゃぶしゃぶ」→「ルイビ豚の黄金出汁しゃぶしゃぶ」（2026-10-25 確認済み）
# 「黄金出汁」は 送付用/フード２260417rev2.pdf（黄金出汁茶碗蒸し 10pt・白舟筆）から 14pt 相当で切り出す
import pymupdf
from PIL import ImageChops
from menu_common import resolve_path

nline = "ルイビ豚と旬菜のしゃぶしゃぶ"
to_ = find_chars(info2, nline, "と")[0]
no_ = find_chars(info2, nline, "の")[0]
shabu = find_chars(info2, nline, "しゃぶしゃぶ")[0]
no_img = crop(cv2, no_)
shabu_img = crop(cv2, shabu)
cv2.erase((to_[0], to_[1], shabu[2], to_[3]), pad=0.2)

src = pymupdf.open(resolve_path(Path(
    "C:/Users/eepeo/OneDrive/Desktop/★制作物/01.画像関連/とんかつGOEN/送付用/フード２260417rev2.pdf")))
page = src[0]
kogane = None
for b in page.get_text("rawdict")["blocks"]:
    for l in b.get("lines", []):
        for s in l["spans"]:
            t = "".join(c["c"] for c in s["chars"])
            if "黄金出汁茶碗蒸し" in t:
                i = t.index("黄金出汁")
                cs = s["chars"][i:i + 4]
                kogane = (cs[0]["bbox"][0], cs[0]["bbox"][1], cs[3]["bbox"][2], cs[3]["bbox"][3], s["size"])
NAME_PT = 14.0
x0, y0, x1, y1, src_size = kogane
kimg = page.get_pixmap(dpi=round(cv2.dpi * NAME_PT / src_size), clip=pymupdf.Rect(x0, y0, x1, y1), alpha=False)
kimg = Image.frombytes("RGB", (kimg.width, kimg.height), kimg.samples)

x = to_[0]
paste(cv2, no_img, (x, no_[1]))
x += no_[2] - no_[0]
kx, ky = cv2.px(x), cv2.px(to_[1])
base = cv2.img.crop((kx, ky, kx + kimg.width, ky + kimg.height))
cv2.img.paste(ImageChops.darker(base, kimg), (kx, ky))
x += kimg.width / cv2.dpi * MM
paste(cv2, shabu_img, (x, shabu[1]))
cv2.preview((to_[0], to_[1], x + shabu[2] - shabu[0], to_[3]), "作業/prev/f2_name.png", margin=12)

# 金額の右端をそろえる（2,100(1人前)・2,500~ は後ろに付記があるので除く）
print("フード２ 金額そろえ:")
align_prices(cv2, info2, lambda t, y: t in ("2,100", "2,500"))
cv2.save_version("元データ/フード２260830rev3.pdf", "出力")
