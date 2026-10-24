"""メニュー表ツール共通の定数・関数。"""
from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

PT_PER_MM = 72 / 25.4

# 仕様書「デザイン基準 > サイズ」に対応（幅×高さ mm）
PAPER_SIZES_MM = {
    "A4": (210, 297),       # ランチ・平日・カフェモーニング
    "A4横": (297, 210),
    "B5": (182, 257),
    "B5横": (257, 182),     # 朝蕎麦御膳（蕎麦処よりど）
    "ドリンク": (100, 297),  # 細長い卓上用
}

PRINT_DPI = 300


def setup_stdout() -> None:
    """Windowsコンソールでも日本語を文字化けさせない。"""
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


def resolve_path(path: Path) -> Path:
    """濁点が分離したファイル名（Mac由来のNFD）でも、入力どおりの名前で開けるようにする。"""
    if path.exists():
        return path
    resolved = Path(path.anchor) if path.is_absolute() else Path(".")
    for part in path.parts[1:] if path.is_absolute() else path.parts:
        candidate = resolved / part
        if not candidate.exists() and resolved.is_dir():
            target = unicodedata.normalize("NFC", part)
            candidate = next((p for p in resolved.iterdir() if unicodedata.normalize("NFC", p.name) == target), candidate)
        resolved = candidate
    if not resolved.exists():
        raise SystemExit(f"ファイルが見つかりません: {path}")
    return resolved


def nfc_stem(path: Path) -> str:
    """出力ファイル名用。濁点を結合した形にそろえる。"""
    return unicodedata.normalize("NFC", path.stem)


def pt_to_mm(pt: float) -> float:
    return pt / PT_PER_MM


def required_px(size_mm: tuple[float, float], dpi: int = PRINT_DPI) -> tuple[int, int]:
    return tuple(round(mm / 25.4 * dpi) for mm in size_mm)  # type: ignore[return-value]


def next_version_path(original: Path, out_dir: Path, suffix: str = ".png") -> Path:
    """「元ファイル名_v番号.png」の次の番号のパスを返す（既存の版は上書きしない）。"""
    stem = nfc_stem(original)
    pattern = re.compile(rf"^{re.escape(stem)}_v(\d+){re.escape(suffix)}$")
    nums = [int(m.group(1)) for p in out_dir.glob(f"{stem}_v*{suffix}") if (m := pattern.match(p.name))]
    return out_dir / f"{stem}_v{max(nums, default=0) + 1}{suffix}"
