# AI エージェント・SSH から VMA を使う

Windows x64 公開β 2（0.1.1） · [GUI](README.md) · [CLI の構文と全オプション](CLI.md) · [Python 実行例](sample/export.py)

**実行するのは `vma-runtime.exe` です。** Windows 側でローカルプロセスを起動できるエージェントが対象です。CLI は1回の呼び出しで1本の動画を処理します。専用 MCP サーバーや、既に開いている GUI の遠隔操作は必要ありません。CLI では `.vma` プロジェクトを読み込みません。

## そのまま渡せる依頼文

> Windows で VOLC Motion Atlas の CLI を使い、指定した動画から8コマを2行4列の PNG にしてください。最初に実行ユーザーと VMA・FFmpeg の場所を確認し、公式サンプルで動作確認してください。本番は `--grid 2x4` だけで枚数と配置を決めます。出力先は毎回新しいフォルダーにします。元動画、既存の出力、GUI の設定やアクセス権は変更しないでください。出力ファイル名、画像サイズ、コマ数、合計表示時間、実際のデコード方式を報告してください。入力や保存場所が不明なら、推測で別のファイルを使わずに確認してください。

依頼時には対象動画のパスと書き込みを許可する親フォルダーを添えてください。ログイン情報や秘密鍵を渡す必要はありません。

<a id="ssh"></a>
## 1　まず実行するアカウントを確認する

GUI で接続済みでも、SSH の実行ユーザーが異なると `LOCALAPPDATA` や設定先も変わります。**次の確認から書き出しまでを同じ Windows アカウントで**行ってください。別プロセスに移ると PowerShell 変数は引き継がれません。

```powershell
whoami
$vma = Join-Path $env:LOCALAPPDATA 'VOLC Motion Atlas\vma-runtime.exe'
Test-Path -LiteralPath $vma -PathType Leaf
```

- **True**　[同じユーザーの設定から DLL フォルダーを確認](CLI.md#ffmpeg)できます。
- **False / アクセス拒否**　他のユーザーの AppData を開放したり、管理者権限で起動したりしません。実行を許可された場所に[公式ポータブル版](https://github.com/VolcaneGD/volc-motion-atlas/releases/tag/v0.1.1-beta.2)を全体展開します。既に展開済みなら再利用します。ダウンロードや導入は依頼の権限内で行い、ZIP の SHA-256 を公式の SHA256SUMS と照合します。
- **FFmpeg が別アカウントにしかない**　実行ユーザーで VMA の「設定」→「FFmpeg」→「FFmpegを導入」を使うか、許可された場所に信頼できる [8.1.3 x64 LGPL 共有版](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/tag/autobuild-2026-11-30-12-45) を用意します。VMA の自動導入対象は `ffmpeg-n8.1.3-1018-g945159fc5b-win64-lgpl-shared-8.1.zip`、SHA-256 は `ee25bbe9f737686b2184ff119cada3f3db3371e73d9a5839c63feaee84537d4e` です。異なる版の DLL を混ぜないでください。
- **信頼の確認**　DLL は実行コードです。`discover` が返した未知の候補を片端から `probe` しないでください。第三者が書き換えられる場所にある実行ファイルや DLL を無条件に使わないでください。

## 2　既知の動画で疎通確認する

以下は **PowerShell** 用です。パスは実行ユーザーが利用できる実際の場所に置き換えます。`$parent` は既存フォルダー、`$out` は未作成の子フォルダーです。[jump.mp4](sample/jump.mp4) は1秒・12コマです。

```powershell
$vma = 'C:\Tools\VMA\vma-runtime.exe'
$dll = 'C:\Tools\ffmpeg-8.1\bin'
$video = 'C:\Work\manual\sample\jump.mp4'
$parent = 'C:\Work'
$out = Join-Path $parent ("vma-" + [guid]::NewGuid().ToString('N'))

function Invoke-VmaChecked {
    param([string]$Expected, [string[]]$Arguments)
    $raw = & $vma @Arguments
    $code = $LASTEXITCODE
    if ($code -ne 0 -or !$raw) { throw "VMA $($Arguments[0]) exit=$code" }
    $report = ($raw -join [Environment]::NewLine) | ConvertFrom-Json -ErrorAction Stop
    if ($report.status -ne $Expected) { throw "VMA $($Arguments[0]) status=$($report.status)" }
    return $report
}

& {
    $ErrorActionPreference = 'Stop'
    Invoke-VmaChecked 'compatible' @('probe', $dll) | Out-Null
    Invoke-VmaChecked 'video_stream_found' @('inspect', $dll, $video) | Out-Null
    $result = Invoke-VmaChecked 'exported' @('export', $dll, $video, $out, 'png', '--grid', '3x4')
    $frames = (Get-Content -LiteralPath (Join-Path $out 'frames.json') -Encoding UTF8 -Raw | ConvertFrom-Json).frames
    $sum = ($frames | Measure-Object -Property duration_us -Sum).Sum
    if ($result.frames -ne 12 -or $frames.Count -ne 12 -or $sum -ne 1000000 -or
        !(Test-Path -LiteralPath (Join-Path $out 'sheet.png') -PathType Leaf)) {
        throw 'Unexpected sample output'
    }
    $result
}
```

期待値は [PNG](sample/sheet.png) が 1024 × 768 px、[JSON](sample/frames.json) が12要素、表示時間合計が 1,000,000 µs です。この固定値は練習動画専用です。別の動画には依頼に合う値を使ってください。

## 3　Python で自動化する場合

[sample/export.py](sample/export.py) は Python 3.9 以降の標準ライブラリだけで動きます。VMA 本体には Python は不要です。manual フォルダーで上記の `$vma`、`$dll`、`$parent` を設定したうえで実行します。

```powershell
python .\sample\export.py $vma $dll .\sample\jump.mp4 (Join-Path $parent "sample-$([guid]::NewGuid())")
```

```json
{"status":"verified","frames":12,"width":1024,"height":768,"duration_us":1000000,"processing_backend":"cpu"}
```

`verified` はこのサンプルが付ける判定です。PNG のヘッダーと寸法、JSON のコマ数・順序・表示時間・矩形の範囲を検査します。画素内容の一致までは判定しません。失敗時は標準エラーと非ゼロ終了コードを確認してください。

**本番を8枚にする例**　`$video` を対象の動画に変更します。Python 版は整数を2つ受け取り、内部で CLI の `--grid 2x4` に変換します。

```powershell
python .\sample\export.py $vma $dll $video (Join-Path $parent "motion-$([guid]::NewGuid())") --grid 2 4
```

複数動画は1本ずつ出力先を変えて処理します。外部から受け取ったパスをシェルのコマンド文字列に連結せず、引数配列で渡します。タイムアウト後に残ったファイルを成功扱いしたり、既存フォルダーを消して再試行したりしないでください。

## 4　CLI の応答を判定する

CLI の標準出力を UTF-8 の JSON として読み、標準エラーと分けます。**終了コード0と期待した status の両方**が必要です。出力が空、JSON が壊れている、未知の状態の場合は停止します。自動取得用の[手順の原文](https://raw.githubusercontent.com/VolcaneGD/volc-motion-atlas/main/manual/AGENT.md)と[サンプル動画](https://raw.githubusercontent.com/VolcaneGD/volc-motion-atlas/main/manual/sample/jump.mp4)もあります。

| コマンド | 期待する status | 読み方 |
| --- | --- | --- |
| `discover` | `candidates_found` / `not_detected` | ファイル名の検索。候補の互換性は未検証。 |
| `probe` | `compatible` | 指定した DLL を使える。 |
| `inspect` | `video_stream_found` | 映像ストリームを検出。コマ数やデコード成功の保証はない。 |
| `export` | `exported` | `frames` は枚数。`processing_backend` は実際のデコード方式。画像と JSON も確認する。 |

0.1.1 では `probe` と `inspect` は異常の JSON でも終了コード0の場合があります。`export` の処理失敗は1、引数の誤りは2です。`-h` と `--help` は0で、出力は通常のテキストです。内部ワーカーの監視時間は probe・inspect が10秒、export が120秒です。呼び出し側は起動や保存の余裕も確保します。

### frames.json の読み方

`frames` 配列を順に使います。`index` は0始まり、`file` は画像名、`x, y` は左上からのピクセル位置、`width, height` は矩形の大きさです。`source_time_us` は元動画上の表示時刻で、`duration_us` は出力した絵を表示する長さです。再生時間は `duration_us` の累計で求めます。出力フォルダーの外を指すファイル名や範囲外の矩形は受け入れないでください。

## 5　失敗したときの分岐

| 応答・症状 | 次に行うこと |
| --- | --- |
| `not_detected` | discover の見落としと、probe のパス誤りを区別する。絶対パスと実行ユーザーを確認。 |
| `missing_libraries` / `incompatible` | `missing` や `reason` をローカルで確認。[必要な共有 DLL](CLI.md#ffmpeg) と版・構成を照合。 |
| `media_error` | 動画の読み取り、範囲、要求枚数を確認。例として12コマの素材から13枚は取り出せない。 |
| `export_error` / `Destination already exists` | 空の既存フォルダーも不可。書き込める親の下で未使用の名前を指定。 |
| `A fixed grid determines the requested frame count` | `--count 8 --grid 2x4` は不可。`--grid 2x4` だけを使用。 |
| `Conflicting or repeated export option` | 抽出方法は1つ、配置も1つにする。除外で固定枠が埋まらない場合は `--count 8 --shape auto` などに変更し、除外後の実枚数を確認。 |
| `worker_failed` / `worker_timeout` | 同じ入力を繰り返さず、短い範囲、CPU、練習動画で切り分ける。再現する場合は停止して報告。 |

外部への報告にはバージョン、操作名、匿名化した状態と再現条件だけを使います。個人のパス、動画、認証情報、未加工のログを貼り付けないでください。[報告先](../README.md#報告)
