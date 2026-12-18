# Goodnotes 公式情報（プランナー作成関連）

Goodnotes 公式ヘルプセンター（support.goodnotes.com）の記事を要約したもの。2026-12-18 時点。仕様が変わる可能性があるため、判断に迷う場合は各 URL を再取得して確認すること。

## 1. PDF 内のハイパーリンク（プランナーの中核機能）

出典: [Open hyperlinks in imported PDFs](https://support.goodnotes.com/hc/en-us/articles/13623343439631-Open-hyperlinks-in-imported-PDFs)

- 取り込んだ PDF 内のハイパーリンクで、**同じドキュメント内の別ページ**や**外部 Web サイト**を開ける。公式の例として「デジタルプランナーのインデックスから月間・週間・デイリーページへリンクする」が挙げられている。
- **リンクは取り込む前の PDF に含まれている必要がある**。つまりプランナーのナビゲーションは PDF 生成時に埋め込む。
- iOS: リンクされたテキスト・画像・プランナー要素をタップすると開く。
- Android / Windows / Web: **閲覧モード（Read Only Mode）** に切り替えてからタップする。編集モードでは長押しして「Open Link」を選ぶ。

出典: [Open Hyperlinks in an Imported PDF](https://support.goodnotes.com/hc/en-us/articles/4406218761231-Open-Hyperlinks-in-an-Imported-PDF)

- リンクが開くのは、取り込んだ PDF に有効なハイパーリンクがある場合のみ。操作方法は端末によって異なる。
- 開けない場合の確認手順: 元の PDF を**別の PDF ビューアで開き**、同じリンクを試す。そこでも失敗する場合は PDF にリンクが入っていない。

出典: [Frequently requested features for Android, Windows, and Web](https://support.goodnotes.com/hc/en-us/articles/7922907940367-Frequently-requested-features-for-Android-Windows-and-Web)

- プランナー内のハイパーリンクは Android / Windows / Web でも動作する。

## 2. 閲覧モード（Read Only Mode）

出典: [Read Only Mode](https://support.goodnotes.com/hc/en-us/articles/7452151771663-Read-Only-Mode)

- ドキュメント表示のツールバーにある編集モードアイコンで切り替える。
- 閲覧モードではツールバーが隠れ、誤って書き込まずにスクロールやナビゲーションができる。
- → プランナー利用者にはリンクのタップ時に閲覧モードを使うよう案内するとよい。

## 3. 書き出し時のリンク保持

出典: [PDF outlines and hyperlinks are missing when I export a document](https://support.goodnotes.com/hc/en-us/articles/7353742854543-PDF-outlines-and-hyperlinks-are-missing-when-I-export-a-document)

- **フラット化 PDF（Flattened PDF）** で書き出すと、取り込んだ PDF の**ハイパーリンクとアウトライン（しおり）は無効になる**。
- 保持したい場合は書き出しオプションの PDF Data Format を **Editable** にする。
- Goodnotes 上で作成したリンクは、フラット化 PDF で書き出してもクリックできる。

## 4. カスタムテンプレート（用紙・表紙）の取り込み

出典: [Import and manage custom notebook templates](https://support.goodnotes.com/hc/en-us/articles/7353728093199-Import-and-manage-custom-notebook-templates)

- PDF または画像を、カスタムの**表紙（Cover）**や**用紙（Paper）**テンプレートとして追加できる。
- **複数ページの PDF をテンプレートとして取り込むと、1 ページ目だけが追加される**。選んだサイズカテゴリに合わせて**ファイルがリサイズされることはない**。
- 最もきれいに表示するには、**想定するページ寸法で作成した PDF** を使う。
- Apple 端末: ライブラリ右上の Goodnotes メニュー → Manage Notebook Templates → COVER / PAPER を選択 → サイズ・色・向きを選択 → グループ末尾の Import → From Photos / From Files。
- Android / Windows / Web: Goodnotes メニュー → Manage Notebook Templates → COVER / PAPER → サイズ・色・向き → Edit → Create new group → 「+ Import Template」。
- 既存ページからテンプレートを作るには Share and Export → Export This Page → PDF・Flattened で書き出してから取り込む。
- 削除したカスタムテンプレートは自動復元できない（再取り込みが必要）。そのテンプレートを使っている既存ノートは変わらない。

→ **リンク付きの複数ページプランナーはテンプレートではなく、PDF ドキュメントとして取り込む**。テンプレート登録が向いているのは、単一ページの差し替え用紙（デイリーのリフィル、方眼など）。

## 5. テンプレート PDF のフラット化（貼り付けできない問題）

出典: [Troubleshoot a Missing Paste Option on Custom Templates](https://support.goodnotes.com/hc/en-us/articles/360003430816-Troubleshoot-a-Missing-Paste-Option-on-Custom-Templates)

- カスタム PDF テンプレートを長押ししたときに Paste ではなく「Highlight, Strikeout, Define, Copy」が表示される場合、**選択可能なテキストなどがフラット化されずに残っている**可能性がある。
- フラット化の方法: Mac のプレビューで印刷 → PDF として保存、または Chrome で印刷 → PDF に保存。
- **注意: フラット化すると選択可能・インタラクティブな要素（リンクを含む）が消える可能性がある**。元ファイルは残しておく。
- 個人情報や機密情報を含むテンプレートをオンラインの PDF サービスにアップロードしないこと。

→ 単一ページの用紙テンプレートはフラット化してもよいが、**リンク付きプランナーはフラット化しない**。テキストを選択させたくない場合は、生成時に文字をアウトライン化・画像化するなどリンクを壊さない方法で対処する。

## 6. Goodnotes 上で作成するリンク（参考）

出典: [Create external and internal links](https://support.goodnotes.com/hc/en-us/articles/7353743248143)

- **内部リンク（ページへのリンク）を作成できるのは Goodnotes 6 のみ**。Goodnotes 6 で作成したリンクは GoodNotes 5 でも開ける。
- リンクを付けられるのは入力したテキストのみ。手書き・画像・エレメントには付けられない。
- 同じノート内・別ノートの特定ページへはリンクできるが、ページ内の特定位置や見出しへはリンクできない。

→ 画像やエリア全体をタップ可能にしたいプランナーは、Goodnotes 上ではなく **PDF 生成段階でリンク注釈を埋め込む** 必要がある。

## 7. パフォーマンス

出典: [Goodnotes Crashes - Troubleshooting Basics](https://support.goodnotes.com/hc/en-us/articles/7616931415951-Goodnotes-Crashes-Troubleshooting-Basics)

- ページ数・ストローク数が多いドキュメントや、**大きな PDF（例: プランナー、医学教科書）から作成したドキュメント**では、アプリの動作が重くなることがあると記載されている。

出典: [My PDF is loading slowly or displayed incorrectly](https://support.goodnotes.com/hc/en-us/articles/360003463715-My-PDF-is-loading-slowly-or-displayed-incorrectly)

- PDF の読み込みが遅い・表示が崩れる場合、別のアプリで PDF として再出力してから取り込み直すと改善することがある。

→ ページ数が多くなりやすい（デイリー 365 ページなど）ため、重い背景画像は避けてベクター描画を基本にし、ファイルサイズを抑える。

## 8. Marketplace

出典: [Buy, Download, and Restore Marketplace Content](https://support.goodnotes.com/hc/en-us/articles/7353727452175-Buy-Download-and-Restore-Marketplace-Content)

- Goodnotes Marketplace では、サードパーティのクリエイターによるプランナー、用紙テンプレート、表紙、ステッカーなどが提供されている。
