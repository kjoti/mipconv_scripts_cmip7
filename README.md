# はじめに

これは，MIROC の実験結果から CMIP7 準拠のデータファイルを作成するためのスクリプトです．
変数名（CMIP7 compound name）のリストを与えると，
内部で CMOR クライアントである `mipconv` を呼び出し一括で変換します．

以下のことを行います：
* `branch_time_in_parent` や `parent_time_units` などのグローバル属性の設定
* `cmor_dataset_json` に与える入力ファイルの生成（テンポラリファイルとして内部で生成され，処理終了後に自動で削除されます）
* 実験名と CMIP7 compound name から `mipconv` のコマンドライン引数（入力データパスなど）を設定
* １つのファイルが取り扱いやすいサイズに収まるように，入力データを適切な期間で分割して処理（１ファイルあたりを 10 年分や 100 年分に調整）

# 準備
以下のものが必要です：
* [MIP tables](https://github.com/WCRP-CMIP/cmip7-cmor-tables)
* [mipconv](https://github.com/kjoti/mipconv)
* [軸ファイル](https://github.com/kjoti/cmip7_axes)
* [touza/chak](https://github.com/saitofuyuki/touza) （前処理を必要とする場合）
* Python (>= 3.11)

## 環境変数の設定
以下の環境変数を参照します．`run_scripts.sh` を参考にしてください．

### `MIP_TABLE_DIR`（必須）
`CMIP7_atmos.json` や `CMIP7_coordinate.json` のあるディレクトリを指定します．
CV のテーブル以外はすべて `MIP_TABLE_DIR` の直下にあり，
CV のテーブルは `${MIP_TABLE_DIR}/../tables-cvs/cmor-cvs.json` にあります．

### `CMOR_DRS_VERSION`
出力ディレクトリテンプレートの `<version>` に置き換わる文字列を指定します．
指定しない場合，`vYYYYMMDD`（`YYYY`, `MM`, `DD` は変換時の年月日）が
デフォルト値として用いられます．

### `MIPCONV_EXE` （必須）
コマンド `mipconv` の実行ファイルを絶対パスで指定してください．

### `CHAK_EXE`
コマンド `chak` の実行ファイルを絶対パスで指定してください．
`mipconv` 単体では出来ない処理（例えば，olr + osr のような異なるファイルを
用いた演算）を前処理として行う場合は，`chak` を利用しています．
もし，そのような前処理を必要とする変換を行わないのであれば，
`chak` なしでもスクリプトは動作します．

### `GTAX_PATH` （必須）
軸ファイルのパスを指定してください．
可視化時に用いる軸ファイルとは内容が異なる場合があるので，
必ず `https://github.com/kjoti/cmip7_axes` を用いて作成したものを使用してください．
（特に，海洋の緯度，経度，深さは内容が異なります）．
大気の緯度経度の座標値は内部で計算できるので軸ファイルは無くても問題ありません．

### `DATAROOT`
入力データとなる各実験結果の置き場を指定します．
最終的なデータパスは `${DATAROOT}/実験名/run???/y????/...` となります．
詳細は `cmip7pub/datapath.py` を参照してください．
実験までのパスは関数 `experiment_path` で設定しています．
`run???` 部分のフォーマットは `cmip7pub/experiment_miroc7.py` 内の
リスト `EXPERIMENTS` の要素で調整可能です．
無指定の場合，`${DATAROOT}` はカレントディレクトリになります．

### `OUTDIR`
変換後のファイルの出力先を指定します．
無指定の場合，カレントディレクトリになります．

### `TMPDIR`
テンポラリファイルを作成するディレクトリを指定します．
テンポラリファイルは CMOR が要求する入力ファイル（JSON）や
前処理データファイルの出力先に使用されます．
JSON ファイルは小さく問題ないですが，前処理データファイルは
数十 GB になりえるので十分なサイズが確保できる場所を指定してください．

# 実行
実行方法は `run_samples.sh` を参照してください．
