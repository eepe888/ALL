# CLAUDE.md

飲食店メニュー表の新規作成・更新を行うプロジェクト。正式な仕様は [docs/仕様書.md](docs/仕様書.md)。このファイルは Claude Code での作業手順をまとめたもの。

## ルートの使い分け

迷ったら「修正なら1、新規なら2、印刷所入稿なら最後に3」。

| ルート | 場面 | 手順 | 出力 |
| --- | --- | --- | --- |
| 1. 既存メニューの修正 | 品名・価格の変更、項目の追加・削除 | `/menu-fix`（`.claude/skills/menu-fix/`） | 印刷用PNG（300dpi）「元ファイル名_v番号.png」 |
| 2. 新規メニューの作成 | 0から作る | `/menu-new`（`.claude/skills/menu-new/`）。Canva連携で作成 | Canvaデザイン（リンク）。書き出しはユーザーが必要に応じてCanvaから行う |
| 3. Illustratorで印刷用に変換 | 印刷所入稿・元フォントで仕上げ | [docs/印刷入稿手順.md](docs/印刷入稿手順.md) を案内（Canvaは「PDF（印刷）」で書き出し→Illustratorで変換）。自動化は未実装 | .ai（PDF互換）／入稿用PDF |

## フォルダ構成

```
docs/仕様書.md        正式な仕様
docs/印刷入稿手順.md  Canva書き出し→Illustratorで印刷用に変換する手順（ルート3）
templates/            依頼テンプレート（修正依頼.md／新規作成依頼.md）
stores/               店舗ごとのルール（書体・表記・サイズ・未確定事項）。作業前に必ず読む
tools/                Pythonツール（下記）
fonts/                代替・新規用のGoogle Fonts（Git管理外。tools/fetch_fonts.py で取得）
jobs/<店名>/<yymmdd_内容>/
    依頼.md            依頼テンプレートを埋めたもの＋確認事項の記録
    元データ/          修正前の.ai／PDF（コピー）
    作業/              原本PNG・文字位置JSON・edit.py・プレビュー
    出力/              元ファイル名_v1.png, _v2.png …（版ごとに残す。上書きしない）
```

元データの所在：`Desktop/★制作物/01.画像関連/<取引先>/`（GOENは `とんかつGOEN/`、旧版は `OLD/`）、英語版は `Desktop/ENG用/`。jobs内のバイナリ（.ai/.pdf/.png/.jpg/.json）はGit管理外。

## ツール（tools/）

すべて `python tools/<名前>.py -h` で使い方を表示。初回は `python -m pip install -r requirements.txt` と `python tools/fetch_fonts.py`。

| ツール | 用途 |
| --- | --- |
| `inspect_menu.py <ai/pdf> [--json 出力]` | 用紙サイズ・使用フォント・文字（pt・位置mm）を読み取る。9pt未満の文字も警告 |
| `render_menu.py <ai/pdf> --out <dir> [--dpi]` | 300dpiでPNG化（作業用の原本） |
| `extract_chars.py <ai/pdf> --chars "…" --out <dir>` | 元データのグリフを切り出す。元データに無い文字を一覧表示 |
| `check_image.py <画像> --paper A4` | PNG/JPG入力の解像度が300dpiに足りるか確認 |
| `menu_edit.py` | 修正用ヘルパー（erase／copy_chars／paste_image／draw_text／save_version）。案件の `作業/edit.py` から import |
| `fetch_fonts.py` | Yuji Syuku・Noto Serif JP・Zen Kaku Gothic New・Jost を取得 |

注意：
- Mac由来の.aiはファイル名の濁点が分離（NFD）していることがあり、普通のパス指定では開けない。ツールは自動で吸収するが、シェルの `ls`/`cp` で扱うときは `glob` で指定する。
- `.ai` のページ数が0なら「PDF互換ファイルを作成」がオフ。保存し直しを依頼する。

## 作業ルール（仕様書より・必ず守る）

- **文字の流用**：元データのグリフを優先（`copy_chars`／`extract_chars.py`）。無い文字だけ代替書体（明朝→Noto Serif JP 900、筆→Yuji Syuku、欧文筆記体→Dancing Script）。旧データのApple Chanceryは使わずCaflisch Script Pro Lightに統一（`stores/GOEN.md`）
- **表記**：数字・価格・記号は既存に統一（`stores/<店名>.md` 参照）。依頼文の表記ゆれ（「1枚」「一枚」など）は既存に合わせて直し、直したことを報告する
- **確認**：位置・見出し名・重複・提供条件などの判断は勝手に決めず、作業後に**1点ずつ**質問する（AskUserQuestion を1問ずつ）
- **削除**：削除跡の余白が気になる場合は、詰めるかどうか提案する
- **ファイル名**：「元ファイル名_v番号.png」。既存の版は上書きしない（`save_version` が自動採番）
- **送付**：送付用PDFは「品名＋yymmdd.pdf」（yymmdd＝PDF変換を依頼された日）→ 再修正は日付そのままで「…rev2.pdf」…。**rev＝客先への送付回数**（_vN とは別）。未送付回の修正漏れは rev を上げず上書き。前の送付版は `OLD_送付済/` へ。手順は `/menu-fix` の「4. 送付」、ルールは仕様書の「送付ルール」
- **報告**：結論（何を変えたか）→ 理由・補足 の順
- **画質**：入力解像度が印刷に不足なら一言注意する
- **正確さ**：価格・アレルギー・提供条件は店舗側の最終確認が必要である旨を、納品時に添える

## デザイン基準（新規作成）

- 読みやすさ：注文カウンター 品名18pt以上／卓上 12pt以上／店頭掲示 24pt以上。価格は品名と同等以上。注記9pt以上、外周余白10mm以上
- サイズ：ランチ・平日・モーニング A4縦／朝蕎麦御膳 B5横／ドリンク 100×297mm
- 書体はGoogle Fontsから1〜3種類（モノトーン系：Zen Kaku Gothic New＋Jost、和風：Noto Serif JP＋Yuji Syuku）
- 色は地色1＋文字色1＋アクセント0〜1。内装・外観の素材から決める
- ホット・アイスなどの選択肢は品名の横に小さなタグ

## 対象外・制約

- 料理写真の撮影・生成はしない（支給写真を使う）
- 元フォントの完全再現・.aiの再編集可能な形での返却はできない（ルート3の範囲）
- 商用フォント（秀英初号明朝・白舟筆・Caflisch）はCanvaでは使わない。既存メニューの修正はルート1、元フォントでの仕上げはIllustrator
- Canvaは新規作成（ルート2）専用。印刷用の変換（CMYK・塗り足し・アウトライン化）は必ずIllustratorで行う
- Canva連携ツール（`mcp__claude_ai_Canva__*` など）が見つからない場合は、claude.aiの設定→コネクタでCanvaの接続を案内し、新しいセッションで再開してもらう

## 今後の拡張

- [ ] Illustrator連携（COM＋MCP）でルート3を自動化
- [ ] `stores/` の店舗ルールを充実させ、新規作成の参考データにする
