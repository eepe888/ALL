"""GOEN フード２ 構成変更（2026-10-25 追加依頼）。出力/フード２260830rev3_v3.png を起点に v4 を作る。
酒肴: 3種お漬物のコールスロー・ルイビ豚麻婆厚揚げ翡翠茄子を削除／旬菜づくしの焼き浸し 700 を追加
逸品: スペアリブ・ねばとろばくだん・ソーセージ湯葉巻き&ハッセルバックポテトを削除
揚物（新設）: ささみの匠かつ・海の幸クリームコロッケを逸品から移設／大粒牡蠣フライ 1個500・2個900 を追加／
              本日の海鮮フライ を移設し「豊洲直送」を付ける
〆: 山形県つや姫 → 青森県産 青天の霹靂
甘味: 旬果 ナンテコッタ を削除
実行: 案件フォルダで python 作業/edit2.py
"""
import glob
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, "../../../tools")
import pymupdf
from PIL import Image, ImageChops, ImageDraw, ImageFont

from menu_common import resolve_path
from menu_edit import FONT_DIR, MenuCanvas, find_chars, load_info

MM = 25.4
PT = MM / 72
RIGHT = 95.5           # 金額のインク右端（前回そろえた位置）
CUR = "元データ/フード２260830rev3.pdf"
SRC_ROOTS = ["C:/Users/eepeo/OneDrive/Desktop/★制作物/01.画像関連/とんかつGOEN",
             "C:/Users/eepeo/OneDrive/Desktop/ENG用"]

info = load_info("作業/フード２260830rev3.json")
cv = MenuCanvas("出力/フード２260830rev3_v3.png")
DPI = cv.dpi

# ---------------- 白舟筆グリフの索引（今の紙面を優先、無ければ過去のGOENデータ） ----------------
_docs: dict[str, pymupdf.Document] = {}
_index: dict[str, list] = {}


def _scan(path: str) -> None:
    doc = pymupdf.open(resolve_path(Path(path)))
    _docs[path] = doc
    for pno, page in enumerate(doc):
        for b in page.get_text("rawdict")["blocks"]:
            for l in b.get("lines", []):
                for s in l["spans"]:
                    if "Hakushu" not in s["font"]:
                        continue
                    for c in s["chars"]:
                        _index.setdefault(c["c"], []).append((path, pno, c["bbox"], s["size"]))


_scan(CUR)
for root in SRC_ROOTS:
    for p in sorted(glob.glob(root + "/**/*", recursive=True)):
        if p.lower().endswith((".pdf", ".ai")) and "フード２260830rev3" not in unicodedata.normalize("NFC", p):
            try:
                _scan(p)
            except Exception:
                pass

YUJI = str(FONT_DIR / "YujiSyuku-Regular.ttf")
fallback_used: list[str] = []


def glyph(ch: str, size: float) -> Image.Image:
    """1文字を size pt の em 枠（高さ＝size）で、白地に描いた画像を返す。"""
    for path, pno, bb, ssize in _index.get(ch, []):
        page = _docs[path][pno]
        z = DPI * size / ssize / 72
        pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(bb), alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        lum = sorted(img.convert("L").getdata())
        if lum[len(lum) // 2] < 200:       # 写真や色地の上の文字は使わない
            continue
        return img
    # 元データに無い文字 → Yuji Syuku
    fallback_used.append(ch)
    em = round(size * PT / MM * DPI)
    img = Image.new("RGB", (em, em), "white")
    f = ImageFont.truetype(YUJI, size=round(em * 0.9))   # Yuji は白舟筆より大きく見えるので 9 割
    ImageDraw.Draw(img).text((em / 2, em / 2), ch, font=f, fill=(35, 31, 32), anchor="mm")
    return img


def text_img(text: str, size: float) -> Image.Image:
    em = round(size * PT / MM * DPI)
    parts = []
    for ch in text:
        if ch == " ":
            parts.append(Image.new("RGB", (em // 2, em), "white"))
        elif ch == "　":
            parts.append(Image.new("RGB", (em, em), "white"))
        else:
            g = glyph(ch, size)
            if g.height != em:
                g = g.resize((g.width, em))
            parts.append(g)
    out = Image.new("RGB", (sum(p.width for p in parts), em), "white")
    x = 0
    for p in parts:
        out.paste(p, (x, 0))
        x += p.width
    return out


def put(img: Image.Image, x: float, y: float) -> float:
    """白地画像を (x,y)mm に乗算的（暗い方）に重ねる。右端 mm を返す。"""
    px, py = cv.px(x), cv.px(y)
    base = cv.img.crop((px, py, px + img.width, py + img.height))
    cv.img.paste(ImageChops.darker(base, img), (px, py))
    return x + img.width / DPI * MM


def ink_box(img: Image.Image):
    return img.convert("L").point(lambda v: 255 if v < 160 else 0).getbbox()


def put_right(img: Image.Image, right: float, y: float) -> float:
    """インク右端を right mm に合わせて置く。インク左端 mm を返す。"""
    b = ink_box(img)
    x = right - b[2] / DPI * MM
    put(img, x, y)
    return x + b[0] / DPI * MM


def dots(x0: float, x1: float, y: float, size: float) -> None:
    """x0〜x1 に「…」を並べる（収まる数だけ、右寄せ）。"""
    unit = text_img("…", size)
    w = unit.width / DPI * MM
    n = int((x1 - x0) / w)
    for i in range(n):
        put(unit, x1 - (n - i) * w, y)


def dot_y(row_y: float, row_size: float, dot_size: float) -> float:
    return row_y + (row_size - dot_size) * PT * 0.57


def blank(r) -> None:
    cv.draw.rectangle(cv.box(r), fill=(255, 255, 255))


def row_strip(y: float, size: float):
    """行（ダッシュ〜金額、上の「~」も含む）を切り出す。"""
    r = (0, y - 1.9, 100, y + size * PT + 0.8)
    return cv.img.crop(cv.box(r)), r


# ---------------- 酒肴・逸品・揚物を組み直す ----------------
def span_y(text: str) -> float:
    return find_chars(info, text, text[:2])[0][1]


rows = {  # キー: (元の行の上端 mm, 文字サイズ)
    "おまかせ": (span_y("おまかせあて"), 11.4),
    "ザーサイ": (span_y("スパイス生ザーサイ"), 12.3),
    "大根": (span_y("味しみ大根唐揚げ"), 11.4),
    "肉じゃが": (span_y("GOEN の肉じゃが"), 11.0),
    "〆鯖": (span_y("炙り〆鯖"), 12.0),
    "ユッケ": (span_y("ルイビ豚ウデ肉"), 11.0),
    "逸品": (span_y("逸品"), 14.0),
    "味噌煮込み": (span_y("ルイビ豚濃厚豚骨"), 11.0),
    "ささみ": (span_y("大山鶏ささみ"), 12.0),
    "卵焼き": (span_y("名古屋コーチン"), 11.0),
    "いくら": (span_y("いくらトッピング"), 11.0),
    "すき焼き": (span_y("ルイビ豚 モモ肉"), 11.0),
    "コロッケ": (span_y("海の幸クリーム"), 12.0),
    "海鮮": (span_y("本日の海鮮フライ"), 12.0),
}
strips = {k: row_strip(y, s) for k, (y, s) in rows.items()}

TOP, BOTTOM = 18.6, 163.0          # 酒肴見出しの下〜鍋見出しの上
blank((0, TOP, 100, BOTTOM))

P = 7.6                            # 行送り
H_BEFORE, H_AFTER = 8.5, 9.45      # 行→見出し、見出し→行
new_y: dict[str, float] = {}
y = rows["おまかせ"][0]
for k in ["おまかせ", "ザーサイ", "大根", "焼き浸し", "肉じゃが", "〆鯖", "ユッケ"]:
    new_y[k] = y
    y += P
y += H_BEFORE - P
new_y["逸品"] = y
y += H_AFTER
for k in ["味噌煮込み", "卵焼き", "いくら", "すき焼き"]:
    new_y[k] = y
    y += P
y += H_BEFORE - P
new_y["揚物"] = y
y += H_AFTER
for k in ["ささみ", "牡蠣1", "牡蠣2", "コロッケ", "海鮮"]:   # 価格順（2026-10-25 回答）
    new_y[k] = y
    y += P
print("揚物の最終行:", round(new_y["海鮮"], 1), "mm（鍋の見出しは 166.0mm）")

for k, (img, r) in strips.items():
    put(img, 0, r[1] + new_y[k] - rows[k][0])

# 酒肴: 旬菜づくしの焼き浸し 700（並びは酒肴の行と同じ：ダッシュ 3.3／品名 9.6／11.4pt）
yy, s = new_y["焼き浸し"], 11.4
put(text_img("-", s), 3.3, yy)
end = put(text_img("旬菜づくしの焼き浸し", s), 9.6, yy)
left = put_right(text_img("700", s), RIGHT, yy)
dots(end + 1.5, left - 1.2, dot_y(yy, s, 10.4), 10.4)

# 揚物 見出し（逸品と同じ 14pt・同じ x）
x_head = find_chars(info, "逸品", "逸")[0][0]
put(text_img("揚物", 14.0), x_head, new_y["揚物"])

# 大粒牡蠣フライ（1行目: 1個 500／2行目: 2個 900。フード１の「180g フル 2,500」と同じ組み方）
yy, s = new_y["牡蠣1"], 12.0
x_dash = find_chars(info, "大山鶏ささみ", "大")[0][0]
put(text_img("-", s), 3.9, yy)
end = put(text_img("大粒牡蠣フライ", s), x_dash, yy)
p1 = text_img("500", s)
p2 = text_img("900", s)
w_price = max(ink_box(p1)[2] - ink_box(p1)[0], ink_box(p2)[2] - ink_box(p2)[0]) / DPI * MM
cnt_y = lambda y0: y0 + (s - 11.0) * PT * 0.6
c1, c2 = text_img("1個", 11.0), text_img("2個", 11.0)
x_cnt = RIGHT - w_price - 3.0 - c1.width / DPI * MM
put(c1, x_cnt, cnt_y(yy))
put_right(p1, RIGHT, yy)
dots(end + 1.5, x_cnt - 1.5, dot_y(yy, s, 10.0), 10.0)
yy2 = new_y["牡蠣2"]
put(c2, x_cnt, cnt_y(yy2))
put_right(p2, RIGHT, yy2)

# 豊洲直送 本日の海鮮フライ（品名の前に「豊洲直送 」を足し、後ろを詰める）
dy = new_y["海鮮"] - rows["海鮮"][0]
nm = find_chars(info, "本日の海鮮フライ", "本日の海鮮フライ")[0]
nt = find_chars(info, "内容はスタッフまで", "内容はスタッフまで")[0]
jika = find_chars(info, "時価", "時価")[0]
name_img = cv.img.crop(cv.box((nm[0], nm[1] + dy, nm[2], nm[3] + dy), 0.15))
note_img = cv.img.crop(cv.box((nt[0], nt[1] + dy - 0.3, nt[2], nt[3] + dy), 0.15))
jx = jika[0] + (RIGHT - 95.35) - 0.3          # 時価は前回 +0.15mm 動かした
blank((nm[0] - 0.2, nm[1] + dy - 0.5, jx, nm[3] + dy + 0.3))
x = put(text_img("豊洲直送 ", 12.0), nm[0], nm[1] + dy)
put(name_img, x - 0.15, nm[1] + dy - 0.15)
# 「内容はスタッフまで」は 10pt → 9pt に縮めて時価との間をあける（注記の最小 9pt は守る）
NS = 0.9
note_img = note_img.resize((round(note_img.width * NS), round(note_img.height * NS)), Image.LANCZOS)
x = x + (nm[2] - nm[0]) + 1.5
note_h = nt[3] - nt[1] + 0.3 + 0.3
put(note_img, x - 0.15 * NS, nt[1] + dy - 0.3 - 0.15 + note_h * (1 - NS))   # 下端（ベースライン）をそろえる
x_note_end = x + (nt[2] - nt[0]) * NS
print(f"海鮮フライ行: 内容はスタッフまで の右端 {x_note_end:.1f}mm／時価の左 {jx + 0.3:.1f}mm")
if jx - x_note_end > 4:
    dots(x_note_end + 1.2, jx - 0.9, dot_y(nm[1] + dy, 12.0, 10.0), 10.0)

# ---------------- 〆: 山形県つや姫 → 青森県産 青天の霹靂 ----------------
line = "山形県つや姫土鍋ごはん"
yama = find_chars(info, line, "山形県つや姫")[0]
rest = find_chars(info, line, "土鍋ごはん(1 合)")[0]
dts = find_chars(info, line, "…")
rest_img = cv.img.crop(cv.box(rest, 0.15))
p900 = find_chars(info, "900", "900")
price_left = min(b[0] for b in p900 if abs(b[1] - yama[1]) < 1) - 0.44   # 前回 -0.44mm 動かした
blank((yama[0] - 0.2, yama[1] - 0.3, price_left - 0.2, yama[3] + 0.3))
s = 10.5
x = put(text_img("青森県産 青天の霹靂", s), yama[0], yama[1])
put(rest_img, x - 0.15, rest[1] - 0.15)
x += rest[2] - rest[0]
dots(x + 1.2, price_left - 1.5, dot_y(yama[1], s, 10.5), 10.5)

# ---------------- 甘味: 旬果 ナンテコッタ を削除 ----------------
nan = span_y("旬果 ナンテコッタ")
blank((0, nan - 1.9, 100, nan + 12 * PT + 0.6))

# ---------------- 〆と甘味を下へ広げ、パンナコッタ削除跡の余白をならす（2026-10-25 回答） ----------------
# 〆見出しは固定。以降の6つの間（見出し→行、行→行、行→甘味見出し、甘味見出し→行）を同じだけ広げ、
# 最後の行（信玄アイス）を元のパンナコッタの位置まで下げる
low_keys = [("〆1", yama[1], 11.5), ("〆2", span_y("GOEN 厳選季節"), 12.0),
            ("〆3", span_y("( 夜限定)"), 11.5), ("〆4", span_y("ルイビ豚汁"), 11.5),
            ("甘味", span_y("甘味"), 14.0), ("信玄", span_y("店主地元の味"), 12.0)]
step = (nan - low_keys[-1][1]) / len(low_keys)
low = [(k, y0, row_strip(y0, s)) for k, y0, s in low_keys]
blank((0, 236.0, 100, low[-1][2][1][3] + 0.1))
for i, (k, y0, (img, r)) in enumerate(low, start=1):
    put(img, 0, r[1] + step * i)
print(f"〆・甘味: 行間を {step:.2f}mm ずつ広げた（信玄アイス {low[-1][1]:.1f} → {low[-1][1] + step * len(low):.1f}mm）")

print("代替書体（Yuji Syuku）で入れた文字:", "".join(dict.fromkeys(fallback_used)))
out = cv.save_version(CUR, "出力")
