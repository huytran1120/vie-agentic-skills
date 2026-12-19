"""Publish a light reader while retaining immutable installation sources."""
import hashlib
import json
import re
import shutil
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from .config import EXCLUDED

MEDIA = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.mp3', '.mp4', '.webm', '.mov', '.wav', '.pdf'}
MEDIA_LIMIT = 50_000


def publish_skills(root, output, manifests):
    # Only drop files covered by a published, verified installation record.
    remote = {}
    for manifest in manifests.values():
        # These reference packs are browsed directly, including preview images.
        if manifest['source_path'] in {'skills/hallmark', 'skills/heydamir-unslop'}:
            continue
        if not manifest['available']:
            continue
        for record in manifest['files']:
            rel = Path(manifest['source_path']) / record['path']
            if record['bytes'] > MEDIA_LIMIT and rel.suffix.lower() in MEDIA:
                remote[rel.as_posix()] = record['url']

    # Preserve complete interactive demos, including files referenced from JS/CSS.
    references = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']|url\(\s*["']?([^)"']+)""", re.I)
    demo_roots = set()
    for page in (root / 'skills').rglob('*'):
        if page.suffix.lower() not in {'.html', '.css'} or not page.is_file():
            continue
        if page.name == 'index.html' or 'demo' in page.parts:
            demo_roots.add(page.parent.relative_to(root).as_posix() + '/')
        source = page.read_text(errors='replace')
        for match in references.finditer(source):
            ref = (match[1] or match[2]).strip()
            if not ref or ref.startswith(('#', 'data:', '//')) or ':' in ref:
                continue
            resolved = urljoin('/' + page.relative_to(root).as_posix(), ref)
            remote.pop(unquote(urlsplit(resolved).path).lstrip('/'), None)
    remote = {key: url for key, url in remote.items() if not key.startswith(tuple(demo_roots))}

    def ignore(directory, names):
        prefix = Path(directory).relative_to(root)
        return [name for name in names if name in EXCLUDED or (prefix / name).as_posix() in remote]

    shutil.copytree(root / 'skills', output / 'skills', ignore=ignore)
    # Reader resolves relative links via this table on demand. Keep SKILL.md byte-identical.
    if remote:
        (output / 'media-links.json').write_text(json.dumps(remote, separators=(',', ':')))
    return remote


def publish_registry(output, skills, manifests):
    api = output / 'api'
    folder = api / 'categories'
    folder.mkdir(parents=True, exist_ok=True)
    groups, revisions = {}, {}
    for skill in skills:
        category = skill['category']
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', category):
            raise ValueError(f'Unsafe category: {category}')
        sid = skill['id']
        entries = manifests[sid]['files']
        revisions[sid] = hashlib.sha256(json.dumps([
            (f['path'], f['sha256'], f['executable']) for f in entries
        ], separators=(',', ':')).encode()).hexdigest()
        groups.setdefault(category, []).append({
            'id': sid, 'name': skill['name'], 'description': skill['description'][:160],
            'tags': skill.get('tags', []), 'manifest': f'/install-manifests/{sid}.json',
        })
    def write(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for key, records in groups.items():
        write(folder / f'{key}.json', records)
    write(api / 'categories.json', [
        {'category': key, 'count': len(groups[key]), 'url': f'/api/categories/{key}.json'}
        for key in sorted(groups)
    ])
    write(api / 'revisions.json', revisions)
