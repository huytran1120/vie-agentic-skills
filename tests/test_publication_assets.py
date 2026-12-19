from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from scripts.site_builder.assets import publish_skills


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
