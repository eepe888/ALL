"""PDF互換の.ai／PDFから、用紙サイズ・使用フォント・文字の配置を読み取る。

使い方:
  python tools/inspect_menu.py <ファイル.ai|.pdf>             # 概要（フォント一覧・テキスト）
  python tools/inspect_menu.py <ファイル> --json out.json      # 文字ごとの位置も含めてJSON保存
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pymupdf

from menu_common import PAPER_SIZES_MM, nfc_stem, pt_to_mm, resolve_path, setup_stdout


def guess_paper(w_mm: float, h_mm: float) -> str:
    for name, (pw, ph) in PAPER_SIZES_MM.items():
        if abs(pw - w_mm) < 2 and abs(ph - h_mm) < 2:
            return name
    return "不明"


def inspect(path: Path) -> dict:
    path = resolve_path(path)
    doc = pymupdf.open(path)
    if doc.page_count == 0:
        raise SystemExit(f"{path.name}: ページがありません。「PDF互換ファイルを作成」をオンで保存し直してください。")
    pages = []
    for page in doc:
        w_mm, h_mm = pt_to_mm(page.rect.width), pt_to_mm(page.rect.height)
        spans = []
        for block in page.get_text("rawdict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    text = "".join(c["c"] for c in span["chars"])
                    if not text.strip():
                        continue
                    spans.append({
                        "text": text,
                        "font": span["font"],
                        "size_pt": round(span["size"], 1),
                        "color": f"#{span['color']:06x}",
                        "bbox_mm": [round(pt_to_mm(v), 1) for v in span["bbox"]],
                        "chars": [
                            {"c": c["c"], "bbox_mm": [round(pt_to_mm(v), 2) for v in c["bbox"]]}
                            for c in span["chars"]
                        ],
                    })
        pages.append({
            "page": page.number + 1,
            "size_mm": [round(w_mm, 1), round(h_mm, 1)],
            "paper": guess_paper(w_mm, h_mm),
            "fonts": sorted({f[3] for f in page.get_fonts(full=True)}),
            "spans": spans,
        })
    return {"file": nfc_stem(path) + path.suffix, "pages": pages}


def main() -> None:
    setup_stdout()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--json", type=Path, help="文字ごとの位置を含む詳細をJSONに保存")
    args = ap.parse_args()

    info = inspect(args.file)
    for p in info["pages"]:
        print(f"■ {info['file']}  p{p['page']}  {p['size_mm'][0]}×{p['size_mm'][1]}mm（{p['paper']}）")
        print("  使用フォント:")
        for f in p["fonts"]:
            print(f"    - {f}")
        print("  テキスト（フォント / pt / 左上mm）:")
        for s in p["spans"]:
            x, y = s["bbox_mm"][:2]
            print(f"    {s['text']}  [{s['font']} / {s['size_pt']}pt / ({x}, {y})]")
        small = [s for s in p["spans"] if s["size_pt"] < 9]
        if small:
            print(f"  ※9pt未満の文字が{len(small)}箇所あります（注記は9pt以上が基準）")
    if args.json:
        args.json.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"→ 詳細を保存: {args.json}")


if __name__ == "__main__":
    main()
