"""Publish a light reader while retaining immutable installation sources."""
import hashlib
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit
from .config import EXCLUDED, REPOSITORY

MEDIA = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.mp3', '.mp4', '.webm', '.mov', '.wav', '.pdf'}
MEDIA_LIMIT = 50_000

# Only prune known installer payloads. Keep guides, notices, examples and
# unfamiliar file types local by default.
INSTALL_DIRS = {'assets', 'canvas-fonts', 'scripts', 'data', 'tests', 'evals'}
INSTALL_TYPES = {
    '.py', '.sh', '.bash', '.mjs', '.js', '.ts', '.tsx', '.jsx', '.ps1', '.rb',
    '.json', '.jsonl', '.csv', '.yaml', '.yml', '.ttf', '.otf', '.woff', '.woff2',
    '.webp', '.png', '.jpg', '.jpeg', '.gif', '.wav', '.mp3', '.onnx',
}
NOTICE_PREFIXES = ('license', 'licence', 'notice', 'copyright', 'copying', 'ofl',
                   'readme', 'authors', 'credits', 'third_party', 'third-party')
# Used by editonny's Python helpers, outside its interactive project template.
LOCAL_MODELS = {
    'skills/editonny/engine/assets/models/selfie_multiclass_256x256.onnx',
    'skills/editonny/engine/assets/models/face_detection_yunet_2023mar.onnx',
}
WEB_TYPES = {'.html', '.htm', '.xhtml', '.css'}
READER_TYPES = WEB_TYPES | {'.md', '.js', '.mjs', '.jsx', '.ts', '.tsx'}
LINKS = re.compile(
    r"""(?:\][(:]\s*|(?:href|src)\s*=\s*|(?:url|fetch)\(\s*)"""
    r"""(?:<([^>\n]+)>|"([^"\n]+)"|'([^'\n]+)'|([^\s)<>]+))""", re.I)


def install_payload(manifest, rel, record):
    revision = manifest.get('revision', '')
    if (not re.fullmatch('[0-9a-f]{40}', revision)
            or not re.fullmatch('[0-9a-f]{64}', record.get('sha256', ''))
            or rel.suffix.lower() not in INSTALL_TYPES
            or rel.name.lower().startswith(NOTICE_PREFIXES)
            or (record['path'].partition('/')[0] not in INSTALL_DIRS and rel.as_posix() not in LOCAL_MODELS)
            or {'examples', 'preview', 'demos', 'demo'}.intersection(rel.parts)):
        return False
    expected = f'https://raw.githubusercontent.com/{REPOSITORY}/{revision}/{quote(rel.as_posix())}'
    return record.get('url') == expected


def preserve_reader_files(root, pages, candidates):
    # Resolve docs against their published paths, including cross-skill links.
    for page in pages:
        base = page.relative_to(root if page.is_relative_to(root / 'skills') else root / 'docs')
        text = page.read_text(errors='replace')
        if page.suffix.lower() == '.md' and not any(marker in text for marker in ('](', ']:', 'href', 'src', 'url(', 'fetch(')):
            continue
        for match in LINKS.finditer(text):
            ref = next(value for value in match.groups() if value)
            if ref.startswith(('#', 'data:')):
                continue
            try:
                path = urlsplit(urljoin('/' + base.as_posix(), ref)).path
            except ValueError:
                continue
            candidates.discard(unquote(path).lstrip('/'))


def publish_skills(root, output, manifests):
    # Only drop files covered by a published, verified installation record.
    remote = {}
    install_only = set()
    for manifest in manifests.values():
        # These packs expose previews or helper scripts directly beside the runbook.
        if manifest['source_path'] in {'skills/hallmark', 'skills/heydamir-unslop', 'skills/play-policy-insights'}:
            continue
        if not manifest['available']:
            continue
        for record in manifest['files']:
            rel = Path(manifest['source_path']) / record['path']
            if record['bytes'] > MEDIA_LIMIT and rel.suffix.lower() in MEDIA:
                remote[rel.as_posix()] = record['url']
            elif install_payload(manifest, rel, record):
                install_only.add(rel.as_posix())

    # Preserve complete interactive demos, including files referenced from JS/CSS.
    references = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']|url\(\s*["']?([^)"']+)""", re.I)
    demo_roots = set()
    interactive = set()
    pages = []
    for page in (root / 'skills').rglob('*'):
        suffix = page.suffix.lower()
        if suffix in WEB_TYPES or 'demo' in page.parts:
            # Dynamic script and asset names cannot be recovered from static links.
            interactive.add(page.relative_to(root / 'skills').parts[0])
        if install_only and suffix in READER_TYPES and page.is_file():
            pages.append(page)
        if suffix not in {'.html', '.css'} or not page.is_file():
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

    if install_only:
        pages.extend(p for p in (root / 'docs').rglob('*')
                     if p.suffix.lower() in READER_TYPES and 'plans' not in p.parts and p.is_file())
        install_only = {p for p in install_only if p in LOCAL_MODELS or p.split('/', 2)[1] not in interactive}
        preserve_reader_files(root, pages, install_only)
    omitted = install_only.union(remote)

    def ignore(directory, names):
        prefix = Path(directory).relative_to(root)
        return [name for name in names if name in EXCLUDED or (prefix / name).as_posix() in omitted]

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
