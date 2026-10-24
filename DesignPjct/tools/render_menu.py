"""PDF互換の.ai／PDFを印刷用解像度（既定300dpi）でPNG化する。

使い方:
  python tools/render_menu.py <ファイル.ai|.pdf> --out <出力フォルダ>
  python tools/render_menu.py <ファイル> --out <出力フォルダ> --dpi 600   # 文字流用で拡大したいとき

出力名は「元ファイル名.png」（複数ページは「元ファイル名_p2.png」…）。
これは作業用の原本画像で、修正版は edit 後に「元ファイル名_v番号.png」で保存する。
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pymupdf

from menu_common import PRINT_DPI, nfc_stem, resolve_path, setup_stdout


def render(path: Path, out_dir: Path, dpi: int) -> list[Path]:
    path = resolve_path(path)
    doc = pymupdf.open(path)
    if doc.page_count == 0:
        raise SystemExit(f"{path.name}: 画像化できません。「PDF互換ファイルを作成」をオンで保存し直してください。")
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for page in doc:
        pix = page.get_pixmap(dpi=dpi, alpha=False)
        pix.set_dpi(dpi, dpi)
        suffix = "" if page.number == 0 else f"_p{page.number + 1}"
        out = out_dir / f"{nfc_stem(path)}{suffix}.png"
        pix.save(out)
        outputs.append(out)
        print(f"→ {out}  ({pix.width}×{pix.height}px, {dpi}dpi)")
    return outputs


def main() -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--dpi", type=int, default=PRINT_DPI)
    args = ap.parse_args()
    render(args.file, args.out, args.dpi)


if __name__ == "__main__":
    main()
