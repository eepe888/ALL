"""元データのグリフ（文字の絵）を高解像度で切り出す。修正時に既存の文字を流用するために使う。

使い方:
  python tools/extract_chars.py <ファイル.ai|.pdf> --chars "円〇一二三" --out <出力フォルダ>
  python tools/extract_chars.py <ファイル> --chars "¥0123456789," --font Shuei --out <フォルダ> --transparent

- 同じ文字が複数あれば、フォント・サイズごとに1つずつ保存する（例: 円_ShueiShoGoMStd-H_24pt.png）
- 元データに無い文字は「見つからない文字」として一覧表示する → 近い書体で補う
- --transparent: 背景の明るい部分を透過させる（白～淡色地向け）
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pymupdf
from PIL import Image

from menu_common import resolve_path, setup_stdout

SAFE = str.maketrans({c: "_" for c in '\\/:*?"<>|'})


def make_transparent(img: Image.Image, threshold: int = 200) -> Image.Image:
    rgba = img.convert("RGBA")
    gray = img.convert("L")
    # 明るいほど透明に（文字のアンチエイリアスを残す）
    alpha = gray.point(lambda v: 0 if v >= threshold else int(255 * (threshold - v) / threshold) if v > 0 else 255)
    rgba.putalpha(alpha)
    return rgba


def main() -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--chars", required=True, help="切り出したい文字（まとめて指定）")
    ap.add_argument("--font", help="フォント名の一部で絞り込む（例: Shuei, Hakushu）")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--dpi", type=int, default=600)
    ap.add_argument("--pad", type=float, default=1.0, help="切り出し余白（pt）")
    ap.add_argument("--transparent", action="store_true")
    args = ap.parse_args()

    wanted = set(args.chars) - {" ", "　"}
    found: set[str] = set()
    seen: set[tuple[str, str, float]] = set()
    args.out.mkdir(parents=True, exist_ok=True)
    zoom = args.dpi / 72

    doc = pymupdf.open(resolve_path(args.file))
    for page in doc:
        pix = page.get_pixmap(dpi=args.dpi, alpha=False)
        page_img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        for block in page.get_text("rawdict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if args.font and args.font.lower() not in span["font"].lower():
                        continue
                    size = round(span["size"], 1)
                    for ch in span["chars"]:
                        c = ch["c"]
                        key = (c, span["font"], size)
                        if c not in wanted or key in seen:
                            continue
                        seen.add(key)
                        found.add(c)
                        x0, y0, x1, y1 = ch["bbox"]
                        box = tuple(round(v * zoom) for v in (x0 - args.pad, y0 - args.pad, x1 + args.pad, y1 + args.pad))
                        crop = page_img.crop(box)
                        if args.transparent:
                            crop = make_transparent(crop)
                        name = f"{c}_{span['font']}_{size}pt".translate(SAFE)
                        if page.number:
                            name += f"_p{page.number + 1}"
                        out = args.out / f"{name}.png"
                        crop.save(out, dpi=(args.dpi, args.dpi))
                        print(f"→ {out.name}")

    missing = sorted(wanted - found)
    print(f"\n切り出し: {len(found)}/{len(wanted)}文字")
    if missing:
        print(f"見つからない文字（近い書体で補う）: {''.join(missing)}")


if __name__ == "__main__":
    main()
