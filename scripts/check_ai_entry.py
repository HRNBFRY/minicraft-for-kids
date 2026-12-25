#!/usr/bin/env python3
"""Read-only AI entry guard. Same contract as ELEMENTARIA check_ai_entry.py.

Machine checks: entry size, repo-local reference existence, old-layout (~/Programs) guidance, history headings.
Verify cross-repo links locally with `--cross-repo ~/IP`.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
CONFIG = {
    "limits": {
        "AGENTS.md": 3072,
        "CLAUDE.md": 1024,
        ".ai/GIT.md": 4096,
        ".ai/README.md": 4096
    },
    "extra_entries": [
        ".ai/GIT.md",
        ".ai/README.md"
    ],
    "ignore_refs": [
        "^\\.claude/settings\\.local\\.json$"
    ]
}

EXT = r'(?:md|json|py|mjs|js|ts|tsx|toml|ya?ml|html|txt|csv)'
LOCAL_REF = re.compile(rf'^[\w.\-/@ぁ-んァ-ヶ一-龠]+\.{EXT}$')
STALE = [(re.compile(r'(?:/Users/hiro|~)/Programs/(?!PORTS\.md)'), 'old ~/Programs layout; use the current ~/IP path')]
LABELED = re.compile(r'旧|互換|履歴|legacy|archive|アーカイブ|必要時|必要な時')
BLOB = re.compile(r'https://github\.com/HRNBFRY/([\w.\-]+)/(?:blob|tree)/main/([^\s)`#>\]]+)')
LOCAL_CLONES = {
    'IP-BUSINESS': 'IP-BUSINESS',
    'ELEMENTARIA-IP': 'ELEMENTARIA',
    'ELEMENTARIA': 'ELEMENTARIA/game',
    'ELEMENTARIA-MANGA': 'ELEMENTARIA/manga',
    'ElementariaWeb': 'ELEMENTARIA/web',
    'IP-SHARED-TOOLS': 'SHARED-TOOLS',
    'Gem': 'GEM',
    'PUZZLE-BATTLE': 'PUZZLE-BATTLE/unified-playtest',
    'Eleki-Studio': 'Eleki Studio',
    'FromQubit': 'FromQubit',
    'DeepSea': 'DeepSeaProto',
    'BoxAndBow': 'BoxAndBowProto',
    'minicraft-for-kids': 'Minicraft',
}


def local_has(base, repo, path):
    clone = base / LOCAL_CLONES[repo]
    r = subprocess.run(['git', '-C', str(clone), 'cat-file', '-e', f'origin/main:{path.rstrip("/")}'], capture_output=True)
    return r.returncode == 0


def check(root, cross_repo=None, config=CONFIG):
    issues, sizes = [], {}
    ignore = [re.compile(p) for p in config.get('ignore_refs', [])]
    entries = {'AGENTS.md': config['limits'].get('AGENTS.md'), 'CLAUDE.md': config['limits'].get('CLAUDE.md')}
    for name in config.get('extra_entries', []):
        entries[name] = config['limits'].get(name)
    cross_checked = 0
    for name, limit in entries.items():
        path = root / name
        if not path.is_file():
            issues.append(f'{name}: missing')
            continue
        raw = path.read_bytes()
        sizes[name] = len(raw)
        text = raw.decode('utf-8')
        if limit and len(raw) > limit:
            issues.append(f'{name}: exceeds by {len(raw) - limit} bytes (limit {limit})')
        if re.search(r'^#{1,6}\s+.*(?:変更履歴|作業履歴|進捗履歴)', text, re.M):
            issues.append(f'{name}: history heading in entry')
        for n, line in enumerate(text.splitlines(), 1):
            for a, b in re.findall(r'`([^`\n]+)`|\]\(([^)\s]+)\)', line):
                ref = (a or b).split('#')[0]
                if (not ref or re.match(r'(?:https?:|mailto:|~|/|\.\.)', ref) or any(c in ref for c in '*<>{}$=:| ')
                        or not LOCAL_REF.match(ref) or any(p.search(ref) for p in ignore)):
                    continue
                if not (path.parent / ref).exists() and not (root / ref).exists():
                    issues.append(f'{name}:{n}: missing reference {ref}')
            for pat, why in STALE:
                if pat.search(line) and not LABELED.search(line):
                    issues.append(f'{name}:{n}: stale instruction: {why}')
            if cross_repo:
                for repo, rel in BLOB.findall(line):
                    rel = unquote(rel)
                    if repo not in LOCAL_CLONES:
                        issues.append(f'{name}:{n}: cross-repo target not configured: {repo}')
                        continue
                    clone = cross_repo / LOCAL_CLONES[repo]
                    if not (clone / '.git').exists():
                        issues.append(f'{name}:{n}: cross-repo clone unavailable: {clone} ({repo})')
                        continue
                    cross_checked += 1
                    if not local_has(cross_repo, repo, rel):
                        issues.append(f'{name}:{n}: cross-repo link missing on {repo} origin/main: {rel}')
    return {
        'ok': not issues,
        'sizes_bytes': sizes,
        'issues': sorted(set(issues)),
        'cross_repo_links_checked': cross_checked if cross_repo else 'skipped (use --cross-repo ~/IP)',
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--cross-repo', type=Path, help='local ~/IP root')
    args = ap.parse_args()
    report = check(args.root.resolve(), args.cross_repo.expanduser().resolve() if args.cross_repo else None)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
