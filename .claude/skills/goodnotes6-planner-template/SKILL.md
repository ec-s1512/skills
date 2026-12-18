---
name: goodnotes6-planner-template
description: 'Goodnotes 6 で使うデジタルプランナー・ノートテンプレートの PDF を作成するスキル。要件に合わせて Python (reportlab) の生成スクリプトを書き、ハイパーリンク付きの年間・月間・週間・デイリーページ、インデックスタブ、しおり（アウトライン）を作り、リンク切れを検証する。Use when: Goodnotes / GoodNotes 6 のプランナー作成、デジタルプランナー PDF、手帳テンプレート、iPad 用リンク付き PDF、カスタム用紙テンプレート、リフィル作成。'
argument-hint: '年、サイズ（iPad 横/縦, A4, A5）、週の始まり、言語、デイリーの有無など'
---

# Goodnotes 6 プランナーテンプレート作成

Goodnotes 6 に取り込む、ハイパーリンク付きのデジタルプランナー PDF を生成する。

## 使う場面
- Goodnotes 6 用の年間／月間／週間／デイリープランナーを作りたい
- タップでページ移動できるリンク付き PDF 手帳を作りたい
- 単一ページの用紙テンプレート（リフィル）を作りたい

## 前提知識（必ず確認）
作業前に [公式情報まとめ](./references/goodnotes-official.md) を読むこと。特に重要な点:
- リンクは**取り込む前の PDF に埋め込む**必要がある（Goodnotes 上では画像やエリアにリンクを付けられない）
- **複数ページの PDF をテンプレートとして取り込むと 1 ページ目しか使われない** → リンク付きプランナーは「ドキュメントとして取り込む」
- **フラット化するとリンクとしおりが消える**
- Android / Windows / Web では閲覧モードでリンクをタップする

## 手順

### 1. 要件のヒアリング
不明な点はユーザーに確認する（未指定なら括弧内の既定値を使う）。
- 対象年（今年）・ページ構成（年間／月間／週間／デイリー／メモ／習慣トラッカー等、必要なものを選ぶ）
- ページサイズ（iPad 横 1024×768pt）・週の始まり（月曜）・言語（日本語）
- ナビゲーション（右端タブ・戻るボタン・しおり）とリンクの張り方
- デザイン（アクセントカラー、余白、罫線の種類）
- 日本語フォント（非埋め込み CID フォント。書体固定が必要な場合のみ `.ttf` を埋め込む）

ページ数が多くなる構成（デイリー 365 ページなど）は、重くなる点を伝える。

### 2. 依存関係のインストール
```bash
python3 -m venv .venv && .venv/bin/pip install reportlab pypdf
```

### 3. 生成スクリプトを要件に合わせて書く
スクリプトは**毎回要件に合わせて新規作成**する（ワークスペース内、例: `planner/build_planner.py`）。
- 実装ノウハウ・落とし穴: [reportlab 実装ガイド](./references/reportlab-guide.md)
- 参考実装: [example_planner.py](./assets/example_planner.py)（年間・月間・週間・デイリー・メモ＋右タブ＋しおり）。要件が近ければコピーして改変してよい

作成時の原則:
- 全ページにリンク先キーを `bookmarkPage` で付け、ナビゲーションは `linkAbsolute(..., thickness=0)` で埋め込む
- 日本語は `UnicodeCIDFont("HeiseiKakuGo-W5")`（生成環境に日本語フォント不要、Goodnotes 6 で表示確認済み）
- 単一ページの用紙テンプレートならリンク・しおりは不要。1 ページだけ出力する

### 4. 生成と検証
1. スクリプトを実行して PDF を生成する
2. [check_pdf.py](./scripts/check_pdf.py) で検査する。`unresolved=0`、ページ数・サイズ・しおり件数が想定どおりであることを確認する（不合格なら終了コード 1）
   ```bash
   .venv/bin/python .claude/skills/goodnotes6-planner-template/scripts/check_pdf.py planner.pdf
   ```
3. ユーザーに別の PDF ビューアや Goodnotes 6 で、リンクの動作と日本語表示を確認してもらう（崩れる端末があれば `.ttf` 埋め込みに切り替える）

### 5. Goodnotes 6 への取り込み案内（ユーザーに伝える）
- **プランナー全体**: ファイルアプリ等から Goodnotes に PDF を開く／ライブラリの「新規」→「読み込む」で**ドキュメントとして取り込む**
- リンクのタップ: iPad はそのままタップ。Android / Windows / Web は閲覧モードに切り替えてからタップ
- 書き出し・共有時は PDF Data Format を **Editable** にしないとリンクが消える
- **単一ページの用紙**: Goodnotes メニュー → Manage Notebook Templates → PAPER（または COVER）から取り込む。長押しで貼り付けができない場合はフラット化する（リンク付きプランナーはフラット化しない）
