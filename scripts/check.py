#!/usr/bin/env python3
"""読み取り専用の検査。--done は完了時（未コミット・作業木・ブランチ・未push）も確認する。"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []


def run(*args, **kw):
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, **kw)


for name, limit in (('AGENTS.md', 5120), ('CLAUDE.md', 256), ('GEMINI.md', 256)):
    path = ROOT / name
    if not path.is_file():
        errors.append(f'{name}: ありません')
    elif path.stat().st_size > limit:
        errors.append(f'{name}: {limit} bytes を超過（経緯は docs/WORKLOG.md へ）')

for p in [ROOT / '.claude/launch.json', *ROOT.glob('worlds/*.json'), *ROOT.glob('profiles/*.json')]:
    try:
        json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        errors.append(f'{p.name}: {e}')

if shutil.which('node'):
    for p in sorted(ROOT.glob('js/**/*.js')):
        r = run('node', '--input-type=module', '--check', input=p.read_text(encoding='utf-8'))
        if r.returncode:
            errors.append(f'{p.relative_to(ROOT)}: 構文エラー\n{r.stderr.strip()}')
else:
    print('注意: node がないため構文検査を省略')

if '--done' in sys.argv:
    if run('git', 'status', '--porcelain').stdout.strip():
        errors.append('未コミットの変更があります')
    trees = run('git', 'worktree', 'list').stdout.strip().splitlines()
    if len(trees) > 1:
        errors.append('作業木が残っています:\n' + '\n'.join(trees[1:]))
    left = run('git', 'branch', '--format=%(refname:short)').stdout.split()
    if left != ['main']:
        errors.append(f'main 以外のブランチがあります: {left}')
    if run('git', 'rev-list', '--count', 'origin/main..main').stdout.strip() != '0':
        errors.append('未pushのコミットがあります')

print('\n'.join(errors) if errors else 'OK')
sys.exit(1 if errors else 0)
