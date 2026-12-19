"""Offline mutation cases for the VAS writer's published-HTML check."""
import contextlib
import importlib.util
import io
import re
import tempfile
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / ".agents/skills/vas-blog-writer"
SITE = ROOT / "_site"
TRAIN = {"popost-carousel-ai": "PopostAI/popost",
         "opentv-storyboard-ai": "nexu-io/opentv"}
HOLDOUT = {"cpp-3d-styles-render": "petergpt/cpp-3d-styles",
           "explainer-video-threejs": "doorlessai/explainer-video",
           "nb3-pixel-character-craft": "cayden970207/nb3-pixel-character-craft"}
RULES = {
    "language": "Kiểm tra lang của thẻ html khớp ngôn ngữ của URL đã build.",
    "anchor": "Kiểm tra từng liên kết nội trang có đích id tồn tại trong bản dịch.",
    "alt": "Kiểm tra ảnh bìa của mỗi bản dịch có mô tả alt khác rỗng.",
}
MUTATIONS = {
    "language": (r'(<html lang=")[^"]+', r'\g<1>xx'),
    "anchor": (r'href="#part-\d+"', 'href="#missing-section"'),
    "alt": (r'(<img [^>]*?alt=")[^"]+', r'\g<1>'),
    "og_title": ('property="og:title"', 'property="removed-title"'),
    "canonical": ('rel="canonical"', 'rel="broken"'),
}


def mutate(source, fault):
    if fault == "clean":
        return source
    result = re.sub(*MUTATIONS[fault], source, count=1)
    if result == source:
        raise ValueError(f"Fixture no longer supports {fault}")
    return result


def findings(doc, language):
    errors = set()
    ids = {a["id"] for _, a in doc.nodes if a.get("id")}
    for tag, attrs in doc.nodes:
        if tag == "html" and attrs.get("lang") != language:
            errors.add("language")
        href = attrs.get("href", "")
        if tag == "a" and href.startswith("#") and len(href) > 1 and unquote(href[1:]) not in ids:
            errors.add("anchor")
    if not doc.prose_covers[0]["images"][0][0].get("alt", "").strip():
        errors.add("alt")
    return errors


def load_checker():
    spec = importlib.util.spec_from_file_location("writer_check", SKILL / "scripts/check_article.py")
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    return checker


def prepare(slug, repo, faults):
    """Run the real writer checker once per input, cache its observations for every rollout."""
    checker = load_checker()
    pages = {"vi": Path("blog") / slug, "en": Path("en/blog") / slug}
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        site = checker.SITE = Path(tmp)
        for filename in ("assets", "sitemap.xml", "feed.xml", "en/feed.xml", "skill", "packs",
                         "hub", "en/hub", "en/packs"):
            link = site / filename
            link.parent.mkdir(exist_ok=True, parents=True)
            link.symlink_to(SITE / filename)
        for folder in pages.values():
            (site / folder).mkdir(parents=True)
            for other in (SITE / folder.parent).iterdir():
                if other.name != slug:
                    (site / folder.parent / other.name).symlink_to(other)
        for target, fault in [("both", "clean")] + [(lang, f) for lang in pages for f in faults]:
            extra = set()
            for lang, folder in pages.items():
                source = (SITE / folder / "index.html").read_text()
                if target == lang:
                    source = mutate(source, fault)
                (site / folder / "index.html").write_text(source)
                extra.update(findings(checker.Article(source), lang))
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    checker.audit(slug, "https://github.com/" + repo)
                rejected = False
            except ValueError:
                if fault == "clean":
                    raise
                rejected = True
            results.append((target + "/" + fault, rejected, extra))
    return results


def score(cases, rules):
    missed, false_alarms = [], []
    for key, rejected, extra in cases:
        flag = rejected or bool(extra.intersection(rules))
        if key.endswith("/clean"):
            if flag:
                false_alarms.append(key)
        elif not flag:
            missed.append(key)
    return dict(cases=len(cases), missed=missed, false_alarms=false_alarms,
                passed=len(cases) - len(missed) - len(false_alarms))


def benchmark():
    """Exercise the production preview checks directly, including older article layouts."""
    checker = load_checker()
    slugs = [*TRAIN, *HOLDOUT, *Path(__file__).with_name("archive.txt").read_text().split()]
    if len(set(slugs)) != len(slugs):
        raise ValueError("Duplicate article in benchmark")
    faults = {key: MUTATIONS[key] for key in ("language", "alt")}
    faults["anchor"] = (r'href="#[^"]+"', 'href="#missing-section"')
    for field in ("title", "description", "type", "url", "image"):
        faults["og:" + field] = (f'property="og:{field}"', 'property="removed"')
    report = dict(slugs=slugs, clean=0, detected=dict.fromkeys(faults, 0), missed=[], false_alarms=[])
    for slug in slugs:
        for lang, prefix in (("vi", ""), ("en", "en/")):
            path = f"{prefix}blog/{slug}/"
            source = (SITE / path / "index.html").read_text()
            for fault in ["clean", *faults]:
                html = source if fault == "clean" else re.sub(*faults[fault], source, count=1)
                if fault != "clean" and html == source:
                    raise ValueError(f"{path} cannot mutate {fault}")
                doc = checker.GuideHTML(html)
                try:
                    checker.check_preview(doc, lang, checker.PRIMARY + path)
                except ValueError as exc:
                    if fault == "clean":
                        report["false_alarms"].append([path, str(exc)])
                    else:
                        report["detected"][fault] += 1
                else:
                    if fault == "clean":
                        report["clean"] += 1
                    else:
                        report["missed"].append([path, fault])
    return report
