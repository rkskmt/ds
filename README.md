# Data Science Lectures

線を1本引くところから始めて、決定木、k-NN、線形回帰、ランダムフォレストと進む、全15回のデータサイエンスの Quarto スライドと、授業中に手を動かす A4 ワークシート。

🔗 **ライブ版 → https://rkskmt.github.io/ds/**　（印刷用 PDF は[こちら](https://rkskmt.github.io/ds/handouts.html)）

## セットアップ

### 必要なもの

- [Quarto](https://quarto.org/docs/get-started/) (>= 1.8)
- conda (Miniconda / Anaconda)

### ワンコマンドセットアップ

```bash
python setup.py
conda activate ai
```

`setup.py` が以下をまとめて行う：
- `environment.yml` に基づく conda 環境 `ai` の作成・更新（[ai-lectures](https://github.com/rkskmt/ai-lectures) と共用）
- `QUARTO_PYTHON` 自動設定の activate フック

Windows でも同じコマンドで動く（`conda` が使えるシェル — Miniforge Prompt、または `conda init powershell` 後の PowerShell — で実行）。Linux との違い：
- `d2` は conda-forge ではなく公式リリースから環境内（`Library\bin`）に入れる。conda-forge のパッケージはライセンスファイルにシンボリックリンクを含み、開発者モードか管理者権限がないと conda が展開に失敗するため
- `QUARTO_PYTHON` は activate フックではなく `conda env config vars` で設定する

### ローカルプレビュー

```bash
quarto preview --port 4323
```

ブラウザで `http://localhost:4323` が開く。ファイルを保存するとホットリロードされる。

CSS・テーマの見た目だけを素早く確認するときは、対象デッキ1本に絞り、
Pythonセルを実行しない軽量プレビューを使う：

```bash
tools/preview-style threshold.qmd
```

このモードでは計算セルの出力を生成しない。コードや図の変更を確認するときは
通常の `quarto preview`、公開前は `quarto render` を使う。

### ビルド・デプロイ

```bash
python tools/worksheets.py   # ワークシート → pdf/worksheet-*.pdf
quarto render                # _site/ に出力（pdf/ もコピーされる）
tools/handouts               # スライドの PDF → pdf/ と _site/pdf/
quarto publish gh-pages --id gh-pages --no-render  # 今ある _site/ を GitHub Pages へデプロイ
```

PDF の生成には Chromium（`quarto install chromium`）が要る。`tools/handouts` はさらに、このリポジトリの隣に clone した[テーマ repo](https://github.com/rkskmt/quarto-cleanslidekit-revealjs) と node を使う。

## ワークシート

`worksheets/*.md` が本文、`worksheets/style.css` が紙面の設定。図と表は `{{名前}}` の位置に `tools/worksheets.py` が `data/` から作って入れる。書き方は [doc/worksheets.md](doc/worksheets.md)。

- A4・白黒で印刷する
- `pdf/` は生成物なので git には入れない

## データ

`data/` の CSV は公開データから `tools/make_data.py` で作る。出典とライセンスは [data/README.md](data/README.md)。

## ファイル構成

```
_quarto.yml       サイト設定・resources
_metadata.yaml    スライド共通設定（cleanslidekit-revealjs 形式・d2 フィルタ・lightbox）
environment.yml   conda 環境定義
index.qmd         トップページ（リンク一覧）
handouts.qmd      PDF の一覧
*.qmd             各回のスライド
worksheets/       ワークシートの本文と紙面の設定
data/             スライドとワークシートが読む CSV
explorer/         最終回で使う、売上予測の画面
tools/            データ作成・ワークシート生成・検査
pdf/              生成した PDF（gitignore）
doc/              講義の設計と執筆の規約
_extensions/      Quarto 拡張（cleanslidekit テーマ、d2）
```

スライドの書き方は [ai-lectures](https://github.com/rkskmt/ai-lectures) と同じ。
