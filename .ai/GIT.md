# Git・Worktree 運用（HRNBFRY/minicraft-for-kids）

- `main` への直接コミット・直接 push は禁止。許可プレフィックス（`feat/`, `fix/`, `chore/`, `docs/`, `refactor/`, `test/`, `ops/`）の作業ブランチで PR を作成する。
- 一時 Worktree は `~/IP/WORKTREES/minicraft-for-kids/<task-id>/` へ作成し、PR マージ後に撤去する（`--force` 禁止）。
- 変更後は `python3 scripts/check_ai_entry.py` および対象テストを実行し、PASS を確認してから PR 化する。
- 大容量メディア・認証秘密・ローカル一時成果は Git へコミットしない。
