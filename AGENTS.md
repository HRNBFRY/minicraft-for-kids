# AGENTS — Minicraft（~/IP/Minicraft）

日本語で作業。子ども向けマイクラ風ブラウザゲーム（素のES Modules＋three.js、ビルドなし、iPad・ゲームパッド・キーボード対応）。全AI（Claude・Codex・Gemini・Geminiアプリ）の共通入口は本書だけ。

## 着手（この順で）
1. `git status --short`・`git worktree list`。他者の未コミット変更は触らず・破棄しない。
2. `git fetch` → `git pull --ff-only`。分岐・コンフリクトがあれば中断して人間に報告。
3. `docs/STATUS.md`（現在の仕様と残件）と `docs/WORKLOG.md` の先頭10件（更新経緯）を読む。古い経緯は必要時のみ `git log`。
4. `docs/ARCHITECTURE.md` で対象ファイルを特定し、それだけ読む。

## セーブデータ保護（最優先）
- `worlds/`・`profiles/` とプレイヤーの localStorage は子どもが遊んで作った大切なデータ。削除・初期化・上書きしない。保存形式の変更は互換維持。
- 修正対象はゲーム本体（`js/`・`css/`・`index.html`）と文書。ワールド定義の追加・変更は依頼がある場合だけ（hookが既存ファイルの変更を止める。許可時のみ `ALLOW_SAVEDATA=1 git commit`）。
- データ消失の可能性が少しでもあれば、変更せず人間に確認。

## IP共通ルールの適用
[ルーター](https://github.com/HRNBFRY/IP-BUSINESS/blob/main/07_operations/ai_policy_routing.md)の**今回の作業に該当する全行**を本repoにも適用する（ローカルは `git -C ~/IP/IP-BUSINESS fetch` 後に `git -C ~/IP/IP-BUSINESS show origin/main:07_operations/ファイル名`）。画像・映像を扱う時は[画像・映像運用正本](https://github.com/HRNBFRY/IP-BUSINESS/blob/main/07_operations/visual_generation_review_policy.md)の全文。特に:
- 既存の実装・素材を優先して再利用。人間の採否は代行しない。公開範囲の変更・課金・外部送信は人間の承認が必要。
- AI分担とモデルは[ai_model_policy](https://github.com/HRNBFRY/IP-BUSINESS/blob/main/07_operations/ai_model_policy.md)（定型CLI・コード修正はClaude／Codex、GUI・画面確認はGemini側）。
- 成果は人間が開いて試せる状態で渡す。テストPASSだけで完了としない。
- AI既定の紺色・黒系UIと、冗長な説明・重複表示は禁止。
- 利用枠：使った契約のみ完了時に1回 `python3 ~/IP/SHARED-TOOLS/scripts/update_ai_quota.py <claude|codex|agy>`。

## Git（必須）
- remote は `HRNBFRY/minicraft-for-kids`（**public**。main への push は GitHub Pages に即公開される。秘密・個人情報を入れない）。
- hook有効化（clone直後に一度）：`git config core.hooksPath .githooks`
- 作業は作業木で：`git worktree add -b topic/<要旨> ~/IP/WORKTREES/Minicraft/<要旨> main`
- `git add` はパス指定。`push --force`・`reset --hard`・履歴改変は禁止。push拒否は報告。
- 同じコミットで `docs/WORKLOG.md` の先頭に1件追記し、仕様・残件が変われば `docs/STATUS.md` を置換更新。`js/`・`css/`・`index.html` を変えたら `js/core/constants.js` の `GAME_VERSION` を更新。
- コミット本文に `AI: Claude|Codex|Gemini|GeminiApp|Human` の行（hookが検査）。

## 完了（必須）
`python3 scripts/check.py` → コミット → 本体(main)で `git merge --no-ff topic/<要旨>` → `git push` → `git worktree remove` → `git branch -d` → `python3 scripts/check.py --done` がOK。
中断時もコミットして残件を `docs/STATUS.md` に書く（残す作業木はパスと撤去条件も記載）。

## 起動・確認
`file://` は不可。`.claude/launch.json` の `minicraft-http`（ポートの正本は `~/Programs/PORTS.md`）。公開版は https://hrnbfry.github.io/minicraft-for-kids/ 。

## Geminiアプリ（ローカルに触れない場合）
公開repoの main にある本書・`docs/STATUS.md`・`docs/WORKLOG.md` を読んで、レビュー・改善案を「対象ファイル／差分／確認方法」で返す。反映とコミットは依頼側AIか人間が行い、提案元が分かるよう WORKLOG に `GeminiApp` と記す。GitHubを読めない場合は依頼側が必要な内容を添付する。
- **視覚・UI見た目・画像生成の担当徹底**：画像生成（Codex/NB3.0）・UI見た目組込み・スクショ/実画面の目視QAを伴うタスクは **Antigravity `helium-medium` へ一括発注徹底**（Sonnet は純ロジック・ビルド・機械テスト専任）。
