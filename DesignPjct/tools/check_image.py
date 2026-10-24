"""PNG／JPG入力が印刷に足りる解像度か確認する（300dpi基準）。

使い方:
  python tools/check_image.py <画像> --paper A4
  python tools/check_image.py <画像> --paper ドリンク
  python tools/check_image.py <画像> --mm 100 297
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

from menu_common import PAPER_SIZES_MM, PRINT_DPI, required_px, resolve_path, setup_stdout


def main() -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--paper", choices=list(PAPER_SIZES_MM))
    g.add_argument("--mm", type=float, nargs=2, metavar=("幅", "高さ"))
    args = ap.parse_args()

    size_mm = PAPER_SIZES_MM[args.paper] if args.paper else tuple(args.mm)
    with Image.open(resolve_path(args.image)) as img:
        w, h = img.size
    # 縦横どちら向きでも比較できるよう、長辺同士・短辺同士で比べる
    need = required_px(size_mm)
    have = sorted((w, h), reverse=True)
    long_mm, short_mm = sorted(size_mm, reverse=True)
    dpi = min(have[0] / (long_mm / 25.4), have[1] / (short_mm / 25.4))

    print(f"{args.image.name}: {w}×{h}px → {size_mm[0]:g}×{size_mm[1]:g}mm で約{dpi:.0f}dpi（必要: {need[0]}×{need[1]}px以上）")
    if dpi >= PRINT_DPI * 0.95:
        print("OK: 印刷に十分な解像度です。")
    elif dpi >= 200:
        print("注意: 300dpiに届きません。小さい文字が粗く見える可能性があります。.aiかPDFでの支給を推奨。")
    else:
        print("NG: 印刷には解像度が不足しています。.aiかPDFで支給してもらってください。")


if __name__ == "__main__":
    main()
