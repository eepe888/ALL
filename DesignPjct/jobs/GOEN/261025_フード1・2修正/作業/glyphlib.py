"""白舟筆のグリフを元データ（今の紙面→過去のGOENデータ）から流用して文字列を組むヘルパー。
edit2.py と同じ仕組みを、他の edit スクリプトから使えるようにまとめたもの。
元データに無い文字だけ Yuji Syuku（9割の大きさ）で補う。
"""
import glob
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, "../../../tools")
import pymupdf
from PIL import Image, ImageChops, ImageDraw, ImageFont

from menu_common import resolve_path
from menu_edit import FONT_DIR

MM = 25.4
PT = MM / 72
DPI = 300
CUR = "元データ/フード２260830rev3.pdf"
SRC_ROOTS = ["C:/Users/eepeo/OneDrive/Desktop/★制作物/01.画像関連/とんかつGOEN",
             "C:/Users/eepeo/OneDrive/Desktop/ENG用"]
YUJI = str(FONT_DIR / "YujiSyuku-Regular.ttf")

_docs: dict[str, pymupdf.Document] = {}
_index: dict[str, list] = {}
fallback_used: list[str] = []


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
for _root in SRC_ROOTS:
    for _p in sorted(glob.glob(_root + "/**/*", recursive=True)):
        if _p.lower().endswith((".pdf", ".ai")) and "フード２260830rev3" not in unicodedata.normalize("NFC", _p):
            try:
                _scan(_p)
            except Exception:
                pass


def em_px(size: float) -> int:
    return round(size * PT / MM * DPI)


def glyph(ch: str, size: float) -> Image.Image:
    for path, pno, bb, ssize in _index.get(ch, []):
        page = _docs[path][pno]
        z = DPI * size / ssize / 72
        pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(bb), alpha=False)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        lum = sorted(img.convert("L").getdata())
        if lum[len(lum) // 2] < 200:       # 写真や色地の上の文字は使わない
            continue
        return img
    fallback_used.append(ch)
    em = em_px(size)
    img = Image.new("RGB", (em, em), "white")
    f = ImageFont.truetype(YUJI, size=round(em * 0.9))
    ImageDraw.Draw(img).text((em / 2, em / 2), ch, font=f, fill=(35, 31, 32), anchor="mm")
    return img


def text_img(text: str, size: float) -> Image.Image:
    em = em_px(size)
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


def ink_box(img: Image.Image):
    return img.convert("L").point(lambda v: 255 if v < 160 else 0).getbbox()


class Sheet:
    """白地のキャンバス（mm 座標）に、白地画像を暗い方合成で重ねていく。"""

    def __init__(self, img: Image.Image):
        self.img = img

    def px(self, mm: float) -> int:
        return round(mm / MM * DPI)

    def put(self, img: Image.Image, x: float, y: float) -> float:
        px, py = self.px(x), self.px(y)
        base = self.img.crop((px, py, px + img.width, py + img.height))
        self.img.paste(ImageChops.darker(base, img), (px, py))
        return x + img.width / DPI * MM

    def put_right(self, img: Image.Image, right: float, y: float) -> float:
        b = ink_box(img)
        x = right - b[2] / DPI * MM
        self.put(img, x, y)
        return x + b[0] / DPI * MM

    def dots(self, x0: float, x1: float, y: float, size: float, align: str = "right") -> None:
        """x0〜x1 に「…」を並べる。align="left" なら品名側から詰め、余りは金額側に寄せる。"""
        unit = text_img("…", size)
        w = unit.width / DPI * MM
        n = int((x1 - x0) / w)
        start = x0 if align == "left" else x1 - n * w
        for i in range(n):
            self.put(unit, start + i * w, y)


def dot_y(row_y: float, row_size: float, dot_size: float) -> float:
    return row_y + (row_size - dot_size) * PT * 0.57
