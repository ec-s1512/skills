# reportlab でプランナー PDF を作る実装ガイド

要件に合わせて生成スクリプトを書くときの共通ノウハウ。具体的な実装例は [example_planner.py](../assets/example_planner.py)（年間・月間・週間・デイリー・メモ、右タブ付き）を参照し、必要な部分だけ流用する。

## 基本構造
```python
from reportlab.pdfgen import canvas
c = canvas.Canvas("planner.pdf", pagesize=(W, H))  # 単位は pt (1/72 inch)
# 1ページごとに:
c.bookmarkPage("m01", fit="Fit")          # このページをリンク先として登録
c.addOutlineEntry("1月", "m01", level=0)  # しおり
...描画...
c.showPage()                               # ページ確定
# 最後に:
c.showOutline(); c.save()
```
- **座標原点は左下**。上から配置するときは `H - margin - y` で計算する
- ページのキーは `m01`（月）、`w2027-01-04`（週の開始日）、`d2027-01-01`（日）のように**日付から一意に決まる命名**にすると、どのページからでもリンクを張れる

## リンク
```python
c.linkAbsolute("", "m01", Rect=(x, y, x + w, y + h), thickness=0)
```
- `thickness=0` で枠線を消す（既定だと枠が表示される）
- **後方参照 OK**: まだ作っていないページのキーにリンクしてよい（`save()` 時に解決される）。存在しないキーにすると壊れたリンクになるため、検証スクリプトで確認する
- タップ領域は最小 22pt 程度。文字の外接矩形ではなく、セルやボタン全体を `Rect` にする
- 外部 URL は `c.linkURL(url, rect, thickness=0)`

## しおり（アウトライン）
- `level` は**直前の項目より 2 段以上深くできない**（0 → 2 はエラー）。グループ見出し（例「デイリー」level 0 → 「1月」level 1 → 日 level 2）を先に追加する
- `closed=True` で折りたたみ表示。デイリーなど項目数が多いグループに使う
- しおりの順序は `addOutlineEntry` の呼び出し順

## 日本語フォント
```python
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))  # ゴシック。明朝は "HeiseiMin-W3"
```
- **既定はこの非埋め込み CID フォント**。生成環境に日本語フォント不要で、Goodnotes 6 で表示確認済み
- 書体を固定したい場合のみ `TTFont("Name", "path.ttf")` で埋め込む。静的 TrueType のみ対応（OTF/CFF・可変フォント不可）
- 文字幅は `pdfmetrics.stringWidth(text, font, size)` で取得してボタン幅等を計算する

## カレンダー計算
- `calendar.Calendar(firstweekday)`（0=月曜, 6=日曜）の `monthdatescalendar(y, m)` で前後月を含む週単位の日付リストが得られる
- 週の開始日: `d - timedelta(days=(d.weekday() - first) % 7)`。週ページのキーはこの日付で統一する
- 年をまたぐ週（前年 12 月末や翌年 1 月頭を含む）の扱いを決めておく（対象年外の日付はグレー表示・リンクなし など）

## パフォーマンス
- 背景は線・矩形などのベクター描画を基本にし、大きな画像を全ページに敷かない
- デイリー 365 ページ込みで 2〜3MB 程度が目安。画像を使う場合は 1 回だけ登録して再利用する（`c.drawImage` に同じファイルパスを渡すと reportlab が共有する）

## やってはいけないこと
- 完成 PDF を印刷→PDF 保存などで**フラット化しない**（リンクとしおりが消える）
- ページごとに異なる用紙サイズを混在させない（Goodnotes でのページ送りが不自然になる）
