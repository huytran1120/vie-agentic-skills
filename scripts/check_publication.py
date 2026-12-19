"""Check documentation figures and reject newly added or enlarged heavy media."""
import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MEDIA = {'.mp4', '.mov', '.avi', '.webm', '.gif', '.png', '.jpg', '.jpeg',
         '.webp', '.tiff', '.psd', '.raw', '.heic', '.wav', '.mp3', '.mkv', '.avif'}
LIMIT = 2_000_000


def sync_counts(write=False):
    skills = json.loads((ROOT / 'skills_index.json').read_text())
    articles = len(list((ROOT / 'docs/blog').glob('*/index.html')))
    rules = [
        ('README.md', r'[\d.]+(?= skill\*\*)', f'{len(skills):,}'.replace(',', '.')),
        ('README.md', r'\d+\+?(?= bài (?:viết song ngữ|blog song ngữ))', str(articles)),
        ('AGENTS.md', r'[\d,]+\+?(?= modular, agentic skills)', f'{len(skills):,}'),
    ]
    for filename, pattern, replacement in rules:
        page = ROOT / filename
        original = page.read_text()
        updated, matches = re.subn(pattern, replacement, original)
        if not matches:
            raise SystemExit(f'Count marker missing in {filename}: {pattern}')
        if updated != original:
            if not write:
                raise SystemExit(f'Stale {filename}. Run python3 scripts/check_publication.py --write')
            page.write_text(updated)


def check_media(base):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT)
    # Check even an asset that was added then removed within the same push.
    commits = git('rev-list', f'{base}..HEAD').decode().splitlines()
    for commit in commits:
        paths = git('diff-tree', '--root', '-m', '--no-commit-id', '-r', '--no-renames',
                    '--name-only', '--diff-filter=AM', '-z', commit)
        for raw in set(paths.split(b'\0')):
            if not raw or Path(raw.decode()).suffix.lower() not in MEDIA:
                continue
            obj = f'{commit}:{raw.decode()}'
            if int(git('cat-file', '-s', obj)) > LIMIT:
                raise SystemExit(f'{obj} exceeds {LIMIT} bytes. Compress or host separately.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    parser.add_argument('--base')
    args = parser.parse_args()
    sync_counts(args.write)
    if args.base and args.base.strip('0'):
        if not re.fullmatch('[a-f0-9]{40}', args.base):
            parser.error('Expected full base SHA')
        check_media(args.base)
