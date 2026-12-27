# VOLC Motion Atlas

動画から必要なコマを選び、ゲーム用のスプライトシートや連番画像を書き出す Windows アプリです。個人・商用とも無料です。素材の利用権はご自身で確認してください。

**[Windows x64 公開βをダウンロード](https://github.com/VolcaneGD/volc-motion-atlas/releases/tag/v0.1.1-beta.2)** ・ [製品ページ](https://volcane.pages.dev/volc-motion-atlas/)

## 使い方を選ぶ

| やりたいこと | マニュアル |
| --- | --- |
| 動画を開いて画像を書き出す | [画面で操作する・スクリーンショット付き](manual/README.md) |
| コマンドをコピーして試す | [PowerShell 入門・CLI 全オプション](manual/CLI.md) |
| AI・SSH・バッチで自動化する | [エージェント向け手順・成功判定・エラー対処](manual/AGENT.md) |

**動作確認用**　[1秒の動画](https://raw.githubusercontent.com/VolcaneGD/volc-motion-atlas/main/manual/sample/jump.mp4) → [完成したシート](manual/sample/sheet.png) と [フレーム情報](manual/sample/frames.json)

[マニュアル・画像・サンプル一式を ZIP で保存](https://github.com/VolcaneGD/volc-motion-atlas/archive/refs/heads/main.zip)できます。展開後は `manual/README.md` から読み始めてください。この ZIP にアプリ本体は含まれません。

エージェントに渡すときは、下の文章をコピーしてください。

```text
https://github.com/VolcaneGD/volc-motion-atlas/blob/main/manual/AGENT.md
この手順に沿って、まず VMA の CLI でサンプル動画を3行4列のPNGに変換してください。
元の動画や既存の出力は変更せず、コマ数、シートの寸法、表示時間の合計を報告してください。
```

## 0.1.1 公開β 2

設定の「ヘルプ」からマニュアルを開けます。オフラインでもコマンド例を確認できます。CLI では `vma-runtime.exe -h` または `--help` で使い方を表示できます。

0.1.0 から更新する場合は作業を保存し、アプリを終了してから新しいインストーラーを実行してください。

1. 通常は `VMA-0.1.1-x64-setup.exe` を選びます。同じ内容の MSI もあります。両方の導入は不要です。ポータブル版は ZIP 全体を書き込み可能な新しいフォルダーに展開し、`vma-desktop.exe` を起動します。GitHub が自動生成する Source code にはアプリは入っていません。
2. 「設定」→「FFmpeg」で外部 FFmpeg 8.1 の Windows x64 共有 DLL を設定します。動画処理に必要です。設定からの取得は第三者の GitHub 配布元に接続します。互換 DLL の手動指定も可能です。
3. 動画を開き、範囲や取り出す間隔を指定します。不要なコマを除外し、プレビューを確認して、PNG または可逆 WebP と `frames.json` を書き出します。
4. 編集を続けるときは元動画と `.vma` の両方を保管してください。プロジェクトは元動画を参照します。更新前にバックアップし、アプリを終了してください。

## 署名と更新

Windows の発行元署名（Authenticode）はありません。Windows が警告を表示する場合があります。入手先と `Get-FileHash ファイル名 -Algorithm SHA256` の結果をリリースの SHA256SUMS と照合してください。不一致の場合は実行しないでください。

配布ファイルには Tauri 形式の分離署名（.sig）があります。公開鍵は [update.pub](update.pub) です。「設定」→「一般」で更新確認を有効にすると、公式サイトの署名付き情報を手動で確認できます。更新時はダウンロードした EXE または MSI をアプリで検証できます。自動インストールは行いません。

## 既知の制限

- Windows 11 x64 で検証。Windows 10 の実機動作は未確認です。WebView2 ランタイムが必要です。
- 初期設定は CPU です。GPU の利用可否は環境によります。描画経路の自動判定と代替処理には未検証の構成があります。
- 大きな動画の処理負荷とリソース上限は検証中です。短い範囲から試してください。ホスト型 CI での検証、インストーラーの手動画面操作と Windows のアプリ一覧表示の確認は未完了です。

## 報告

[一般の不具合](https://github.com/VolcaneGD/volc-motion-atlas/issues/new/choose) ・ [脆弱性の非公開報告](https://github.com/VolcaneGD/volc-motion-atlas/security/advisories/new)

公開の場には脆弱性の詳細、素材、プロジェクト、診断 ZIP や個人情報を掲載しないでください。

## ライセンス

© 2026 VOLCANE. 本リポジトリは配布と報告用です。VMA 独自コードは非公開です。第三者の告知・ライセンスと MPL 対象ソースは配布物の licenses フォルダーにあります。

動画処理には [FFmpeg](https://ffmpeg.org/) を使用します。FFmpeg は同梱していません。[任意取得先](https://github.com/FFmpeg-Builds/FFmpeg-Builds/releases/tag/autobuild-2026-11-30-12-45) の対象は LGPL v3 以降の共有版です。ライブラリの改変、差し替え、そのデバッグのためのリバースエンジニアリングを制限しません。
