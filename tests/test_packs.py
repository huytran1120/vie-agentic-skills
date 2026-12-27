import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PackTests(unittest.TestCase):
    def test_list_packs_in_both_languages(self):
        packs = json.loads((ROOT / "docs/packs.json").read_text())
        for lang, args in (("en", []), ("vi", ["--lang", "vi"])):
            output = subprocess.check_output(["./vas", "packs", *args], cwd=ROOT, text=True)
            self.assertEqual([line.split(None, 1) for line in output.splitlines()],
                             [[p["id"], p["description_" + lang]] for p in packs])

    def test_vercel_pack_redirect_and_api_cache(self):
        routes = json.loads((ROOT / "vercel.json").read_text())["routes"]
        marker = next(r for r in routes if r.get("transforms"))
        self.assertEqual(marker["has"], [{"type": "query", "key": "lang", "value": "en"}])
        self.assertTrue(marker["continue"])
        header = next(t for t in marker["transforms"] if t["type"] == "request.headers")
        for section in ("packs", "remix", "arena", "trust"):
            redirect = next(r for r in routes if r["src"] == f"^/{section}(?:/(.*))?$")
            self.assertEqual(redirect["has"], [{"type": "header", "key": header["target"]["key"],
                                                "value": header["args"]}])
            self.assertEqual(redirect["status"], 308)
            sample = f"/{section}/manim/" if section != "packs" else "/packs/frontend-ui/"
            for path in (f"/{section}", f"/{section}/", sample):
                self.assertRegex(path, marker["src"])
                suffix = re.fullmatch(redirect["src"], path).group(1) or ""
                self.assertEqual(redirect["headers"]["Location"].replace("$1", suffix),
                                 "/en" + (path if path.endswith("/") else path + "/"))
            self.assertNotRegex(f"/en/{section}/", marker["src"])
        cache = next(r for r in routes if r.get("continue") and re.fullmatch(r["src"], "/api/revisions.json"))
        self.assertTrue(cache["continue"])
        self.assertEqual(cache["headers"]["Cache-Control"],
                         "public, max-age=300, stale-while-revalidate=3600")

    def test_packs_install_exact_canonical_links(self):
        index = {s["id"]: s["path"] for s in json.loads((ROOT / "skills_index.json").read_text())}
        packs = json.loads((ROOT / "docs/packs.json").read_text())
        self.assertEqual(len(packs), 10)
        self.assertEqual(len({p["id"] for p in packs}), len(packs))
        for pack in packs:
            with self.subTest(pack=pack["id"]), tempfile.TemporaryDirectory() as temp:
                self.assertEqual(len(pack["skills"]), 5)
                self.assertEqual(len(set(pack["skills"])), 5)
                for field in ("vi", "en", "description_vi", "description_en"):
                    self.assertTrue(pack[field].strip())
                subprocess.run(["./vas", "install", "--pack", pack["id"], "--dest", temp],
                               cwd=ROOT, check=True, capture_output=True)
                receipt = json.loads((Path(temp) / ".vas-manifest.json").read_text())
                self.assertEqual(set(receipt), set(pack["skills"]))
                for sid in pack["skills"]:
                    link = Path(temp) / receipt[sid]["target_name"]
                    self.assertTrue(link.is_symlink())
                    self.assertEqual(link.resolve(), ROOT / index[sid])

    def test_invalid_or_ambiguous_selection_fails_before_install(self):
        for args in (["missing"], ["frontend-ui", "--tag", "css"], ["frontend-ui", "watch"]):
            with self.subTest(args=args), tempfile.TemporaryDirectory() as temp:
                result = subprocess.run(["./vas", "install", "--pack", *args, "--dest", temp],
                                        cwd=ROOT, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(list(Path(temp).iterdir()))

    def test_pack_pages(self):
        import importlib.util
        import shutil
        spec = importlib.util.spec_from_file_location("pack_builder", ROOT / "scripts/build_pages.py")
        pages = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pages)
        from site_builder.packs import generate_packs
        index = {s["id"]: s for s in json.loads((ROOT / "skills_index.json").read_text())}
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            shutil.copy(ROOT / "docs/packs.json", out)
            versions = dict.fromkeys(("catalog.css", "blog/blog.css", "blog/blog.js"), "v1")
            routes = generate_packs(out, index, len(index), versions, "", pages._seo_page_shell)
            self.assertEqual(len(set(routes)), 22)
            for lang, prefix in (("vi", ""), ("en", "en/")):
                home = (out / prefix / "packs/index.html").read_text()
                self.assertIn(prefix + "packs/", routes)
                for pack in json.loads((out / "packs.json").read_text()):
                    slug = pack["id"]
                    route = f"{prefix}packs/{slug}/"
                    self.assertIn(route, routes)
                    self.assertIn(f'href="./{slug}/"', home)
                    html = (out / route / "index.html").read_text()
                    self.assertIn(f'rel="canonical" href="{pages.PRIMARY_ORIGIN}{route}"', html)
                    self.assertIn(f'data-single-lang="{lang}"', html)
                    for sid in pack["skills"]:
                        self.assertIn(f'data-catalog-skill="{sid}"', html)
                    for agent in ("claude", "codex", "cursor", "antigravity", "windsurf", "cline", "copilot"):
                        self.assertIn(f'./vas install --pack {slug} --target {agent}', html)
