import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts.site_builder.assets import publish_skills
from scripts.site_builder.manifests import installation_manifests


class AssetTests(TestCase):
    def test_pinned_media_only_and_local_demo_dependencies(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'skills/example'
            source.mkdir(parents=True)
            demo = source / 'demo'
            demo.mkdir()
            (demo / 'index.html').write_text('<script src="app.js"></script>')
            (source / 'example.html').write_text('<a href="print%20me.pdf#page=1">Print</a>')
            (source / 'style.css').write_text('body{background:url("hero.jpg")}')
            (source / 'SKILL.md').write_text('[Music](song.mp3)')
            names = ['print me.pdf', 'hero.jpg', 'song.mp3', 'demo/asset.png']
            for name in names:
                (source / name).write_bytes(b'x' * 60000)
            files = [{'path': n, 'bytes': 60000, 'url': 'https://example.invalid/' + n,
                      'sha256': sha256((source / n).read_bytes()).hexdigest()} for n in names]
            for available in (False, True):
                out = root / str(available)
                out.mkdir()
                manifest = dict(available=available, source_path='skills/example', files=files)
                remote = publish_skills(root, out, {'example': manifest})
                self.assertEqual(set(remote), {'skills/example/song.mp3'} if available else set())
                for name in names + ['SKILL.md']:
                    if available and name == 'song.mp3':
                        self.assertFalse((out / 'skills/example' / name).exists())
                    else:
                        self.assertEqual((out / 'skills/example' / name).read_bytes(), (source / name).read_bytes())

    def test_install_only_files_require_a_pinned_manifest_and_no_reader_dependency(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'skills/example'
            source.mkdir(parents=True)
            (root / 'skills_index.json').write_text('[{"id":"example","path":"skills/example"}]')
            (source / 'SKILL.md').write_text(
                '[run](scripts/keep.py?raw=1#run)\n![image][id]\n[id]: <assets/my%20image.png>\n')
            (source / 'guide.md').write_text('[data](data/linked.csv)')
            removable = {'scripts/build.py', 'assets/private.webp', 'canvas-fonts/sample.ttf',
                         'tests/check.js', 'evals/task.json', 'data/names.csv'}
            kept = {'scripts/keep.py', 'assets/my image.png', 'data/linked.csv',
                    'assets/NOTICE.json', 'assets/guide.md', 'examples/demo.py',
                    'scripts/bad.py', 'scripts/site.py', 'scripts/missing.py'}
            for name in kept | removable:
                (source / name).parent.mkdir(exist_ok=True)
                (source / name).write_bytes(b'a' * 8192)
            (root / 'docs').mkdir()
            (root / 'docs/index.html').write_text('<a href="/skills/example/scripts/site.py">')
            manifests = installation_manifests(root, 'a' * 40)
            for item in manifests['example']['files']:
                if item['path'] == 'scripts/bad.py':
                    item['url'] = item['url'].replace('a' * 40, 'main')
                if item['path'] == 'scripts/missing.py':
                    del item['sha256']
            (source / 'scripts/untracked.py').write_bytes(b'x' * 8192)
            kept.add('scripts/untracked.py')
            for mode in ('pinned', 'unpublished', 'interactive'):
                manifests['example']['available'] = mode != 'unpublished'
                if mode == 'interactive':
                    (source / 'preview.html').write_text('<script>loadDynamically()</script>')
                before = json.dumps(manifests)
                out = root / mode
                out.mkdir()
                self.assertEqual(publish_skills(root, out, manifests), {})
                self.assertEqual(json.dumps(manifests), before)
                self.assertFalse((out / 'media-links.json').exists())
                for name in kept | removable | {'SKILL.md', 'guide.md'}:
                    target = out / 'skills/example' / name
                    if mode == 'pinned' and name in removable:
                        self.assertFalse(target.exists(), name)
                    else:
                        self.assertEqual(target.read_bytes(), (source / name).read_bytes())

    def test_editonny_python_models_remain_installable_alongside_the_web_demo(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / 'skills/editonny'
            models = source / 'engine/assets/models'
            models.mkdir(parents=True)
            (source / 'index.html').write_text('<script src="app.js"></script>')
            (source / 'SKILL.md').write_text('Video editor')
            (root / 'skills_index.json').write_text('[{"id":"editonny","path":"skills/editonny"}]')
            model = models / 'selfie_multiclass_256x256.onnx'
            model.write_bytes(b'onnx')
            (models / 'other.onnx').write_bytes(b'other')
            (models / 'SELFIE_MULTICLASS_LICENSE.txt').write_text('License')
            manifests = installation_manifests(root, 'b' * 40)
            for linked in (False, True):
                out = root / str(linked)
                if linked:
                    (source / 'index.html').write_text(f'<a href="engine/assets/models/{model.name}">')
                publish_skills(root, out, manifests)
                self.assertEqual((out / model.relative_to(root)).exists(), linked)
                self.assertEqual(model.read_bytes(), b'onnx')
                self.assertTrue((out / models.relative_to(root) / 'other.onnx').exists())
                self.assertTrue((out / models.relative_to(root) / 'SELFIE_MULTICLASS_LICENSE.txt').exists())
