# atcoder

AtCoder の解答を管理するリポジトリです。

## ディレクトリ構成

```
.
├── atc                  # 短いコマンド
├── contests/
│   └── abc107/          # コンテスト
│       └── b/           # 問題
│           ├── main.py  # 解答
│           └── tests/   # サンプルケース（Git 管理外）
├── scripts/
│   ├── new.py           # フォルダ作成とサンプル取得
│   └── test.py          # サンプルでテスト
├── snippets/
│   └── snippets.py      # コピペ用のスニペット集
├── templates/
│   └── main.py          # 解答のひな形
└── sandbox/             # 試し書き
```

## 使い方

Python 3 の標準ライブラリだけで動きます。コマンドはリポジトリの直下で実行します。

```sh
# 1. フォルダを作り、サンプルを取得する
python3 scripts/new.py abc107 b

# 2. contests/abc107/b/main.py に解答を書く

# 3. サンプルでテストする
python3 scripts/test.py abc107 b
```

コンテストの全問題をまとめて作る場合は、問題名を省略します。

```sh
python3 scripts/new.py abc107
```

提出は、ブラウザで AtCoder の提出ページから行います。

解答は、次のコマンドでクリップボードにコピーできます（macOS）。コピーしたら提出ページに貼り付けます。

```sh
pbcopy < contests/abc107/b/main.py
```

## 短いコマンド（atc）

`atc` を使うと、短く入力できます。オプションは各スクリプトと同じです。

| コマンド | 同じ操作 |
|---|---|
| `./atc n abc107` | `python3 scripts/new.py abc107` |
| `./atc t abc107 b` | `python3 scripts/test.py abc107 b` |
| `./atc c abc107 b` | `pbcopy < contests/abc107/b/main.py`（macOS） |

## new.py

```sh
python3 scripts/new.py <コンテスト> [問題] [--url URL]
```

| オプション | 意味 | 省略したとき |
|---|---|---|
| `--url URL` | サンプルを取得する問題ページ | `https://atcoder.jp/contests/<コンテスト>/tasks/<コンテスト>_<問題>` |
| `-h`, `--help` | 使い方を表示 | |

`問題` を省略すると、問題一覧ページから全問題を取得します。フォルダ名は問題の記号を小文字にしたもの（`a`、`b` など）です。このとき `--url` は使えません。

1問だけ指定して URL が上の規則と違う問題では、`--url` で指定します。

```sh
python3 scripts/new.py <コンテスト> <問題> --url <問題ページのURL>
```

- 既にある `main.py` は上書きしません。
- `tests/` の `sample-N.in` と `sample-N.out` は、取得し直すと上書きされます。
- ログインしないため、開催中のコンテストの問題は取得できません。

## test.py

```sh
python3 scripts/test.py <コンテスト> <問題> [--timeout 秒]
```

`sandbox` を指定すると、`sandbox/main.py` を `sandbox/tests/` のケースでテストします。`sandbox/` は Git の管理外です。

```sh
./atc t sandbox
```

| オプション | 意味 | 省略したとき |
|---|---|---|
| `--timeout 秒` | 1ケースあたりの制限時間（小数も可） | 2秒 |
| `-h`, `--help` | 使い方を表示 | |

```sh
python3 scripts/test.py abc107 b --timeout 3
```

### 結果の表示

| 表示 | 意味 |
|---|---|
| `[AC ]` | 出力が一致 |
| `[WA ]` | 出力が不一致 |
| `[RE ]` | 実行時エラー |
| `[TLE]` | 制限時間を超過 |
| `[NG ]` | 対応する `.out` ファイルがない |

- 行末の空白と末尾の空行の違いは無視します。
- 出力は文字列として比較するため、小数の誤差を許容する問題では、正しくても `WA` になることがあります。
- 手元とジャッジでは実行速度が異なります。

## テストケースの追加

`tests/` に、同じ名前の `.in`（入力）と `.out`（期待する出力）を置くと、サンプルと一緒に実行されます。

```
tests/my-1.in
tests/my-1.out
```

## ライセンス

[MIT License](LICENSE)
