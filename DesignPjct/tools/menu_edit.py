"""ルート1（既存メニューの修正）用の編集ヘルパー。案件ごとの edit.py から import して使う。

基本の流れ:
  1. render_menu.py で原本PNG化、inspect_menu.py --json で文字位置を保存
  2. edit.py で MenuCanvas を開き、消す（erase）→ 元の文字を流用（copy_chars / paste_image）
     → 無い文字だけ代替書体で描く（draw_text）
  3. save_version() で「元ファイル名_v番号.png」として保存

例:
  import sys; sys.path.insert(0, "../../../tools")
  from menu_edit import MenuCanvas, load_info, find_chars

  info = load_info("作業/ドリンク1.5 260301.json")
  cv = MenuCanvas("作業/ドリンク1.5 260301.png")
  five = find_chars(info, "不二才 …………………………………………… 650", "5")[0]   # 「650」の「5」
  eight = find_chars(info, "", "8")[0]                                          # どこかの「8」
  cv.erase(five, pad=0.3)
  cv.copy_chars(eight, to=(five[0], five[1]))
  cv.save_version("元データ/ドリンク1.5 260301.ai", "出力")
"""
from __future__ import annotations

import json
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageFont

from menu_common import PRINT_DPI, next_version_path, setup_stdout

setup_stdout()

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
FALLBACK_FONTS = {
    "筆": "YujiSyuku-Regular.ttf",          # 白舟筆の代替
    "明朝": "NotoSerifJP[wght].ttf",         # 秀英初号明朝の代替
    "ゴシック": "ZenKakuGothicNew-Bold.ttf",
    "欧文": "Jost[wght].ttf",
    "筆記体": "DancingScript[wght].ttf",   # Caflisch Script Pro Light の代替
}

Rect = tuple[float, float, float, float]  # x0, y0, x1, y1（mm）


def load_info(json_path: str | Path) -> dict:
    return json.loads(Path(json_path).read_text(encoding="utf-8"))


def find_chars(info: dict, span_text: str, chars: str, page: int = 1) -> list[Rect]:
    """span_text を含む行の中から、chars（連続した文字列）の範囲を探して返す。span_text="" なら全行が対象。"""
    hits: list[Rect] = []
    for span in info["pages"][page - 1]["spans"]:
        if span_text not in span["text"]:
            continue
        cs = span["chars"]
        text = "".join(c["c"] for c in cs)
        start = text.find(chars)
        while start != -1:
            boxes = [c["bbox_mm"] for c in cs[start:start + len(chars)]]
            hits.append((boxes[0][0], min(b[1] for b in boxes), boxes[-1][2], max(b[3] for b in boxes)))
            start = text.find(chars, start + 1)
    return hits


class MenuCanvas:
    def __init__(self, png_path: str | Path, dpi: int = PRINT_DPI):
        self.img = Image.open(png_path).convert("RGB")
        self.dpi = dpi
        self.draw = ImageDraw.Draw(self.img)

    def px(self, mm: float) -> int:
        return round(mm / 25.4 * self.dpi)

    def box(self, r: Rect, pad: float = 0) -> tuple[int, int, int, int]:
        return (self.px(r[0] - pad), self.px(r[1] - pad), self.px(r[2] + pad), self.px(r[3] + pad))

    def sample_bg(self, r: Rect, ring: float = 1.0) -> tuple[int, int, int]:
        """範囲の外周リングの色の中央値（＝その場所の地色）を返す。"""
        x0, y0, x1, y1 = self.box(r, ring)
        ix0, iy0, ix1, iy1 = self.box(r)
        pixels = [self.img.getpixel((x, y))
                  for x in range(max(x0, 0), min(x1, self.img.width), 2)
                  for y in range(max(y0, 0), min(y1, self.img.height), 2)
                  if not (ix0 <= x < ix1 and iy0 <= y < iy1)]
        return tuple(int(median(p[i] for p in pixels)) for i in range(3))  # type: ignore[return-value]

    def erase(self, r: Rect, pad: float = 0.2, color: tuple[int, int, int] | None = None) -> None:
        """文字を消す。色を指定しなければ周囲の地色で塗る（写真や柄の上では使わないこと）。"""
        self.draw.rectangle(self.box(r, pad), fill=color or self.sample_bg(r, pad + 1.0))

    def copy_chars(self, src: Rect, to: tuple[float, float], pad: float = 0.2) -> None:
        """元データ内の文字（の絵）を別の位置へコピーする。to は貼り付け先の左上（mm）。"""
        region = self.img.crop(self.box(src, pad))
        self.img.paste(region, (self.px(to[0] - pad), self.px(to[1] - pad)))

    def paste_image(self, path: str | Path, to: tuple[float, float]) -> None:
        """extract_chars.py で切り出したグリフ画像などを貼る。to は左上（mm）。透過PNGはそのまま合成。"""
        g = Image.open(path)
        pos = (self.px(to[0]), self.px(to[1]))
        if g.mode == "RGBA":
            self.img.paste(g, pos, g)
        else:
            self.img.paste(g.convert("RGB"), pos)

    def draw_text(self, text: str, font: str, size_pt: float, to: tuple[float, float],
                  color: tuple[int, int, int] | str = (0, 0, 0), weight: int | None = None,
                  anchor: str = "lt") -> Rect:
        """元データに無い文字を代替書体で描く。font は FALLBACK_FONTS のキー（筆／明朝…）かフォントファイルのパス。
        weight は可変フォント（Noto Serif JP・Jost）の太さ（例: 秀英初号明朝Heavyの代替なら900）。"""
        path = FONT_DIR / FALLBACK_FONTS[font] if font in FALLBACK_FONTS else Path(font)
        f = ImageFont.truetype(str(path), size=round(size_pt / 72 * self.dpi))
        if weight is not None:
            try:
                f.set_variation_by_axes([weight])
            except OSError:
                pass  # 可変フォントでない
        pos = (self.px(to[0]), self.px(to[1]))
        self.draw.text(pos, text, font=f, fill=color, anchor=anchor)
        x0, y0, x1, y1 = self.draw.textbbox(pos, text, font=f, anchor=anchor)
        return tuple(v / self.dpi * 25.4 for v in (x0, y0, x1, y1))  # type: ignore[return-value]

    def save_version(self, original: str | Path, out_dir: str | Path) -> Path:
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        out = next_version_path(Path(original), out_dir)
        self.img.save(out, dpi=(self.dpi, self.dpi))
        print(f"→ {out}")
        return out

    def preview(self, r: Rect, out: str | Path, margin: float = 10) -> None:
        """修正箇所の周辺だけ切り出して確認用に保存する。"""
        self.img.crop(self.box(r, margin)).save(out)
