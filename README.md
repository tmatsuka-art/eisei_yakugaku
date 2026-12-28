# 衛生化学　薬剤師国家試験問題データベース

**最新版はこのリポジトリの `main` です。** [問題台帳を開く](https://tmatsuka-art.github.io/eisei_yakugaku/catalog.html) と、公開中の問題数・講義別の内訳・旧版・補足・未分類を確認できます。問題番号や本文を検索し、行の問題文を開くと選択肢・正答・解説が表示されます。

[学生用アプリ](https://tmatsuka-art.github.io/eisei_yakugaku/) ・ [管理画面](https://tmatsuka-art.github.io/eisei_yakugaku/admin.html) ・ [教員用マニュアル](運用マニュアル_教員用.md) ・ [整理記録](HANDOFF_2026-12-28.md)

## 編集するファイル

| 用途 | 原本 | 変更履歴 |
|---|---|---|
| 過去問 | [hygiene_with_images_v4.jsonl](hygiene_with_images_v4.jsonl) | [過去問の履歴](https://github.com/tmatsuka-art/eisei_yakugaku/commits/main/hygiene_with_images_v4.jsonl) |
| 予想問題 | [future_questions.jsonl](future_questions.jsonl) | [予想問題の履歴](https://github.com/tmatsuka-art/eisei_yakugaku/commits/main/future_questions.jsonl) |
| 講義回・テーマ・問題番号 | [lecture_map.json](lecture_map.json) | [割当の履歴](https://github.com/tmatsuka-art/eisei_yakugaku/commits/main/lecture_map.json) |
| 講義外の関連問題 | [supplementary.json](supplementary.json) | [補足の履歴](https://github.com/tmatsuka-art/eisei_yakugaku/commits/main/supplementary.json) |

## 問題を更新するとき

1. 最新の main を起点にします。既存の問題番号は学習記録やコメントと結び付いています。新規番号には欠番を再利用せず、既存の最大番号と作業中の予約を確認します。
2. 新規の問題は講義回に登録します。複数の回に属しても構いません。特定の回に含めない関連問題は補足ファイルに番号と分野を記録します。補足から講義へ移すときは補足の登録を外します。
3. 保存したい旧版の予想問題は `tags` に `旧版` を入れます。問題と講義の対応や解答履歴を残したまま、学生用の出題・閲覧・検索・成績集計から外れます。補足問題は講義を指定しない場合に引き続き利用できます。
4. [公開処理](https://github.com/tmatsuka-art/eisei_yakugaku/actions) の完了後、台帳を再読み込みします。最新ファイルから毎回集計するため、件数の転記や再生成は不要です。未分類、重複番号、存在しない参照を確認し、学生用でも該当する回を開きます。

**Quiz Live** は別のデータベースです。[自動同期](.github/scripts/sync_quiz_live.mjs) は既存番号の設問・選択肢・正答・選択数・解説を更新します。新規登録、削除、旧版タグや講義別割当は同期されません。

## 古い版の見分け方

`review`、`snapshot-2026-10-06`、`claude/focused-carson-c7e57c` は整理時点の比較・作業用です。`_work/` は改訂案や作業記録、`by_subcat_md/` は分野別の書き出し、`.bak*` は控えです。過去の HANDOFF やレビュー記録の件数は当時のものです。日々の自動処理でも更新日が変わるため、問題の改訂日は上表の個別履歴で確認してください。
