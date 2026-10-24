"""代替・新規作成用のGoogle Fonts（OFL）を fonts/ にダウンロードする。

使い方:
  python tools/fetch_fonts.py
"""
from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path

from menu_common import setup_stdout

BASE = "https://github.com/google/fonts/raw/main/ofl/"
FONTS = {
    # 筆書体の代替（白舟筆の補い）
    "YujiSyuku-Regular.ttf": "yujisyuku/YujiSyuku-Regular.ttf",
    # 明朝の代替（秀英初号明朝の補い）・和風の新規作成
    "NotoSerifJP[wght].ttf": "notoserifjp/NotoSerifJP[wght].ttf",
    # モノトーン系の新規作成
    "ZenKakuGothicNew-Regular.ttf": "zenkakugothicnew/ZenKakuGothicNew-Regular.ttf",
    "ZenKakuGothicNew-Bold.ttf": "zenkakugothicnew/ZenKakuGothicNew-Bold.ttf",
    "Jost[wght].ttf": "jost/Jost[wght].ttf",
    # 欧文筆記体の代替（Caflisch Script Pro Light の補い）
    "DancingScript[wght].ttf": "dancingscript/DancingScript[wght].ttf",
}

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"


def main() -> None:
    setup_stdout()
    FONT_DIR.mkdir(exist_ok=True)
    for name, path in FONTS.items():
        out = FONT_DIR / name
        if out.exists():
            print(f"済: {name}")
            continue
        url = BASE + urllib.parse.quote(path)
        print(f"取得中: {name}")
        urllib.request.urlretrieve(url, out)
    print(f"→ {FONT_DIR}")


if __name__ == "__main__":
    main()
