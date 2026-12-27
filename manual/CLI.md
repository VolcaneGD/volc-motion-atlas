# PowerShell から VMA を使う

Windows x64 公開β 2（0.1.1） · [画面の操作](README.md) · [エージェント用の実行例と判定表](AGENT.md)

動画を1本指定すると、**新しいフォルダーにシート画像と frames.json** を作ります。GUI を起動しておく必要はありません。起動中の GUI の編集状態は読みません。以下の例は同じ PowerShell で上から順に実行します。

## 1　実行ファイルを確認する

インストーラー版は次の2行です。

```powershell
$vma = Join-Path $env:LOCALAPPDATA 'VOLC Motion Atlas\vma-runtime.exe'
Test-Path -LiteralPath $vma -PathType Leaf
```

ポータブル版は、ZIP全体を展開したフォルダーでターミナルを開き、**代わりに**次の2行を使います。

```powershell
$vma = (Resolve-Path -LiteralPath '.\vma-runtime.exe').Path
Test-Path -LiteralPath $vma -PathType Leaf
```

`True` が出たら次を実行します。先頭の `&` は、空白を含むパスでも実行するための PowerShell の呼び出し演算子です。

```powershell
& $vma --help
& $vma discover
```

0.1.1 は `-h` と `--help` で使用例を標準出力に表示し、**終了コード0** を返します。旧版 0.1.0 の `--help` は終了コード2です。動作判定には次の `probe` を使います。`discover` は PATH などの登録先をファイル名で探します。`not_detected` でも、フォルダーを直接指定すれば使える場合があります。

<a id="ffmpeg"></a>
## 2　FFmpeg の DLL フォルダーを指定する

[GUI で導入](README.md)したインストーラー版と**同じユーザー**なら、設定済みのパスを次のように読み取れます。0.1.1 の保存場所を使った例です。設定ファイルを書き換える必要はありません。

```powershell
$config = Join-Path $env:APPDATA 'com.volc.motionatlas\runtime.json'
$dll = Get-Content -LiteralPath $config -Raw -Encoding UTF8 | ConvertFrom-Json
$dll
```

ポータブル版の設定は展開先の `VMA-data\config\runtime.json` にあります。設定がない場合や手動で展開した場合は、以下のパスを**実際のフォルダーに置き換えて**指定します。

```powershell
$dll = 'C:\Tools\ffmpeg-8.1\bin'
```

Windows x64 用 FFmpeg 8.1 の LGPL 共有版を使用します。信頼できる配布元の同じビルドから揃えてください。`ffmpeg.exe` や ZIP のパスは指定できません。VMA の導入機能で使う構成は次の5本です。

```text
avcodec-62.dll   avformat-62.dll   avutil-60.dll
swresample-6.dll swscale-9.dll
```

`probe` は DLL を実際に読み込みます。候補の出所を確認してから実行します。

```powershell
& $vma probe $dll
```

**`"status":"compatible"`** が目印です。別アカウントからアクセスできない場合は [SSH の手順](AGENT.md#ssh) を参照してください。

## 3　サンプルで書き出す

[練習用 jump.mp4](sample/jump.mp4) を「ダウンロード」に保存します。保存場所が違う場合は `$video` の行を変更してください。出力は動画と同じ親フォルダーに作ります。親に書き込めない場合は `$parent` を書き込み可能な既存フォルダーに指定してください。

```powershell
$video = Join-Path $HOME 'Downloads\jump.mp4'
$parent = Split-Path -Parent $video
$out = Join-Path $parent ("jump-" + [guid]::NewGuid().ToString('N'))
& $vma inspect $dll $video
```

`video_stream_found` を確認してから実行します。**`$out` 自体は作成しません。** もう一度試す場合は上の `$out = ...` の行から実行し、新しい名前を使ってください。

```powershell
& $vma export $dll $video $out png --grid 3x4
```

```json
{"frames":12,"processing_backend":"cpu","status":"exported"}
```

```powershell
Get-ChildItem -LiteralPath $out
$meta = Get-Content -LiteralPath (Join-Path $out 'frames.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$meta.frames.Count
$meta.frames | Measure-Object -Property duration_us -Sum
```

成功時は [sheet.png](sample/sheet.png)（1024 × 768 px）と [frames.json](sample/frames.json) ができ、12コマ、合計 1,000,000 µs になります。`inspect` は映像ストリームの検出までです。実際にデコード・保存できたかは `export` で確認します。

## 4　目的別レシピ

手元の動画に替えるときは `$video` を変更します。以下は毎回新しい出力先を作る例です。

```powershell
# 8枚を2行4列に。元の範囲に8コマ以上必要
& $vma export $dll $video (Join-Path $parent "grid-$([guid]::NewGuid())") png --grid 2x4

# 8枚を横一列にして可逆WebPへ
& $vma export $dll $video (Join-Path $parent "row-$([guid]::NewGuid())") webp --count 8 --shape row

# 先頭時刻が0の動画で0.25秒から0.75秒の直前まで
& $vma export $dll $video (Join-Path $parent "cut-$([guid]::NewGuid())") png --start-us 250000 --end-us 750000

# 2コマに1枚、縦一列
& $vma export $dll $video (Join-Path $parent "step-$([guid]::NewGuid())") png --every 2 --shape column
```

**固定グリッドは枚数も決めます。** `--grid 2x4` だけで8枚です。`--count 8 --grid 2x4` はエラーになります。8枚を自動配置するなら `--count 8 --shape auto` です。

## 5　引数の早見表

```text
vma-runtime.exe discover
vma-runtime.exe probe DLLフォルダー
vma-runtime.exe inspect DLLフォルダー 動画
vma-runtime.exe export DLLフォルダー 動画 新規出力先 png|webp [オプション]
```

`png|webp` は片方を小文字で指定します。オプションは形式の後に「名前 値」の組で書き、同じ名前を繰り返しません。既定は全範囲・全コマ・自動配置・CPUです。

| オプション | 意味・制約 |
| --- | --- |
| `--start-us T`、`--end-us T` | 元動画の表示時刻（PTS）を整数 µs で指定。開始時に見えている絵を含み、終了時刻は含みません。開始は終了より前。先頭が0とは限りません。 |
| `--grid 3x4` | 行数 × 列数。区切りは半角小文字 x。行×列から空きマス数を引いた枚数を範囲全体から抽出。`--shape`、`--fps`、`--every`、`--count` と併用不可。 |
| `--blanks 1` | 空きマス数。例として `--grid 3x4 --blanks 1` は11枚。最低1枚は必要です。 |
| `--shape auto` | 自動配置。`row` は横一列、`column` は縦一列。 |
| `--count 8` | 元のコマ番号を基準に8枚を選択。元の枚数を超える指定は不可。1なら先頭。 |
| `--every 2` | 範囲の最初から2コマに1枚。 |
| `--fps 6` | 指定頻度で表示中の絵を採用。`30000/1001` のような分数も可。同一元フレームの連続採用はまとめるので枚数の指定には使いません。 |
| `--decode cpu` | `auto` は GPU 優先・CPU 再試行あり。`d3d11va` は GPU 指定。実際のデコード方式は `processing_backend` を確認。 |
| `--thumbnail-edge 128` | 縮小プレビュー用。正の整数。上限1024でシートの大きさに応じてさらに制限されます。原寸出力では省略。 |
| `--exclude-file パス` | 元の `source_time_us` の整数配列。抽出後に除外。 |
| `--edits-file パス` | 画像加工の JSON。下記参照。 |

`--count`、`--every`、`--fps` は同時に1種類までです。連番画像の出力や `.vma` の編集・復元は [GUI](README.md) を使います。

## 6　JSON で除外や画像加工を指定する

UTF-8（BOMなし）のファイルを使います。例は manual フォルダーをカレントディレクトリにして実行します。

- [exclude.json](sample/exclude.json) は `[500000]`。練習動画で元時刻0.5秒のコマを除外します。値は `index` ではありません。除いた表示時間は前後のコマに足されません。除外で枚数が減る場合は固定グリッドを外してください。
- [edits.json](sample/edits.json) は左右反転と128 × 128 pxへの変更です。`enabled` が有効化、`rotation` は時計回りの 0・90・180・270 度。`crop` は左上基準の `x, y, width, height`、`size` は `width, height`、`key` は例として `{"color":"#00ff00","tolerance":10}`。使わない加工はサンプルのように null にします。編集ファイルは16 KiB以内です。

```powershell
& $vma export $dll $video (Join-Path $parent "edit-$([guid]::NewGuid())") png --shape auto --exclude-file .\sample\exclude.json --edits-file .\sample\edits.json
```

練習動画なら11コマになります。詳しい [失敗時の対処と出力仕様](AGENT.md) も参照してください。
