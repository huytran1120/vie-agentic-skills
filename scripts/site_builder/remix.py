"""Static VAS Remix gallery and bilingual, reusable workflow pages."""
from hashlib import sha256
from html import escape
import json

from .config import PRIMARY_ORIGIN
from .flagship_skills import SKILL_AGENT_TARGETS
from .remix_data import COMPARISONS, WORKFLOWS
from .trust import badge
from .arena import CRITERIA


GALLERY = {
    "vi": {"title": "VAS Remix · 10 quy trình sáng tạo với AI",
           "intro": "Chọn một mẫu, thử trực tiếp rồi chỉnh prompt cho dự án của bạn. Mỗi mẫu đi kèm tệp tải về và ba skill để bắt đầu."},
    "en": {"title": "VAS Remix · 10 creative AI workflows",
           "intro": "Pick a project, try the demo and adapt the prompt to your brief. Each example comes with downloadable files and three skills."},
}


def save_button(slug, lang):
    label = ("Save" if lang == "en" else "Lưu") + " " + WORKFLOWS[slug]["name"]
    return f'''<button type="button" class="remix-save" data-save="{slug}" aria-label="{escape(label)}"
        title="{escape(label)}" aria-pressed="false" hidden>
        <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor"
             stroke-width="1.8" stroke-linejoin="round" aria-hidden="true">
          <path d="M6 3h12v18l-6-4-6 4z"/>
        </svg></button>'''


def gallery(lang, assets):
    en = lang == "en"
    cards = []
    for slug, workflow in WORKFLOWS.items():
        text = workflow[lang]
        loading = "lazy" if cards else "eager"
        cards.append(f'''<article class="remix-tile" data-item="{slug}">
        <a class="remix-card" href="./{slug}/" data-guide-link>
        <img src="{assets}{slug}.jpg" alt="" loading="{loading}" width="1200" height="675">
        <div><span class="remix-label">{workflow["name"]}</span>
        <h2>{escape(text["title"])}</h2><p>{escape(text["intro"])}</p></div>
        <footer><span>{workflow["format"]}</span><b>{"Try it" if en else "Thử mẫu"} ↗</b></footer></a>
        {save_button(slug, lang)}</article>''')
    return f'''<section class="remix" data-remix>
      <h1>VAS Remix</h1><p class="remix-intro">{GALLERY[lang]["intro"]}</p>
      <div class="remix-bar" hidden>
        <div class="remix-switch">
          <button id="remix-all" aria-pressed="true">{"All" if en else "Tất cả"} · {len(cards)}</button>
          <button id="remix-saved" aria-pressed="false">{"Saved" if en else "Đã lưu"} · <span>0</span></button>
        </div>
        <a href="../arena/" data-guide-link class="text-link">{"Compare agents" if en else "So sánh agent"} · VAS Arena ↗</a>
        <small>{"Saved in this browser" if en else "Lưu trên trình duyệt này"}</small>
      </div>
      <p id="remix-notice" role="status"></p>
      <p id="remix-empty" hidden>{"Use the bookmark on any example to save it here." if en else "Nhấn biểu tượng đánh dấu trên mẫu bạn thích để lưu vào đây."}</p>
      <div class="remix-grid">{"".join(cards)}</div></section>'''


def related_links(slug, lang, assets):
    links = []
    for key in COMPARISONS[slug][0]:
        other = WORKFLOWS[key]
        links.append(f'''<a data-related="{key}" href="../{key}/" data-guide-link>
          <img src="{assets}{key}.jpg" width="160" height="90" loading="lazy" alt="">
          <span><span class="remix-label">{other["name"]}</span><br>{escape(other[lang]["title"])} ↗</span></a>''')
    return f'''<section class="remix-related"><h2>{"Related projects" if lang == "en" else "Mẫu liên quan"}</h2>
      <div>{"".join(links)}</div></section>'''


def draft_preview(slug, lang):
    """Render simple static alternatives with the same subject and sample data."""
    en = lang == "en"
    if slug in ("dashboard", "manim"):
        rows = (("Month", "Jan", "Feb", "Mar", "Apr", "May", "Jun"),
                ("USD × 1k", 12, 18, 15, 21, 24, 30)) if slug == "dashboard" else (
                    ("θ", "0°", "90°", "180°", "270°", "360°"), ("sin θ", 0, 1, 0, "−1", 0))
        cells = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows)
        return f"<table>{cells}</table>"
    if slug == "motion-graphics":
        return '<strong class="draft-logo">◎ Orbit</strong>'
    if slug == "app-screenshot":
        return '<div class="draft-phones"><span>◷<br>25:00</span><span>▦<br>April</span><span>▥<br>Stats</span></div>'
    drafts = {
        "frontend": ("Forma Studio", ("01. Orbit", "02. Ripple", "03. Bloom")),
        "portfolio": ("Linh / Selected work", ("Tide — Poster", "Peak — Identity")),
        "video-creator": ("Đà Lạt", ("▷ 04:50 · Đà Lạt", "▷ 05:15 · Langbiang", "▷ 05:40 · Sunrise")),
        "presentation": ("Loop", ("An idle drill sits in a box.", "Borrow tools from a local library.",
                                   "Join the pilot with 20 households.")),
        "seo": ("example.com", ("/shop · robots=noindex", "/tea · canonical=/", "/about · description=∅")),
        "data-visualization": (("100 trips", ("Bike: 42", "Bus: 28", "Walk: 18", "Car: 12")) if en else
                               ("100 chuyến đi", ("Xe đạp: 42", "Xe buýt: 28", "Đi bộ: 18", "Ô tô: 12"))),
    }
    title, lines = drafts[slug]
    return f"<div><strong>{escape(title)}</strong>" + "".join(f"<p>{escape(line)}</p>" for line in lines) + "</div>"


def studio(slug, lang, prefix, assets, scans=None):
    workflow = WORKFLOWS[slug]
    text = workflow[lang]
    en = lang == "en"
    draft = COMPARISONS[slug][2 if en else 1]
    guide = prefix + ("en/" if en else "") + "blog/" + workflow["blog"] + "/"
    options = "".join(
        f'<option value="{key}"{" selected" if key == "antigravity" else ""}>{name}</option>'
        for name, key, _ in SKILL_AGENT_TARGETS
    )
    steps = "".join(
        f'<li><a data-catalog-skill="{sid}" data-clean-guide-link href="{prefix}skill/{sid}/">{sid}</a>'
        f' {badge(sid, scans or {}, prefix, en)}<p>{escape(step)}</p></li>' for sid, step in zip(workflow["skills"], text["steps"])
    )
    held = [sid for sid in workflow["skills"] if (scans or {}).get(sid, {}).get("status") == "hold"]
    warning = ""
    if held:
        link = prefix + ("en/" if en else "") + "trust/#skill-" + held[0]
        label = ("Scanner advises against installing" if en else "Công cụ khuyến cáo không cài")
        warning = f'<p><a class="trust-badge" data-status="hold" href="{link}">VAS Trust · {label} {escape(", ".join(held))} ↗</a></p>'
    downloads = "".join(
        f'<a href="{assets}{file}" download>↓ {file}</a>' for file in workflow["files"]
    )
    if "demo" in workflow:
        preview = (f'<iframe title="{escape(text["title"])}" sandbox="allow-scripts" '
                   f'src="{assets}{workflow["demo"]}"></iframe>')
        downloads += f'<a href="{assets}{workflow["demo"]}" target="_blank" rel="noopener">{"Open demo" if en else "Mở demo"} ↗</a>'
    else:
        preview = (f'<video controls playsinline preload="none" poster="{assets}{slug}.jpg" '
                   f'src="{assets}dalat.mp4" aria-label="{escape(text["title"])}"></video>')
    return f'''<section class="remix" data-remix id="remix-studio" data-root="{prefix}">
      <div class="remix-path"><a href="../" data-guide-link>← VAS Remix</a> / {workflow["name"]}</div>
      <div class="remix-title"><h1>{escape(text["title"])}</h1>
        <div class="remix-actions"><a class="text-link" data-guide-link href="../../arena/{slug}/">VAS Arena ↗</a>{save_button(slug, lang)}
          <button id="remix-share" hidden>{"Share" if en else "Chia sẻ"} ↗</button>
        </div>
      </div>
      <p id="remix-notice" role="status"></p>
      <input id="remix-url" readonly hidden aria-label="URL">
      <p class="remix-summary">{escape(text["intro"])}</p>
      <div class="remix-workbench">
        <div>
          <div class="remix-switch" hidden>
            <button aria-controls="remix-before" aria-pressed="false">{"Before · Draft" if en else "Trước · Bản thô"}</button>
            <button aria-controls="remix-after" aria-pressed="true">{"After · Remix" if en else "Sau · Remix"}</button>
          </div>
          <p class="remix-note">{"Illustrative drafts with and without skills. No A/B benchmark was run." if en else "Minh họa trước và sau khi áp dụng skill. Hai mẫu được dựng sẵn, chưa chạy thử nghiệm A/B."}</p>
          <figure id="remix-before" hidden>
            <div class="remix-draft">{draft_preview(slug, lang)}</div>
            <figcaption>{escape(draft)}</figcaption>
          </figure>
          <figure id="remix-after" class="remix-preview {slug}">{preview}<figcaption>{escape(text["caption"])}</figcaption></figure>
          <div class="remix-files">{downloads}</div>
        </div>
        <section class="remix-panel">
          <h2>{"Make it yours" if en else "Tạo phiên bản của bạn"}</h2>
          {warning}
          <noscript>{"Use the CLI command and copy the editable text manually." if en else "Dùng lệnh CLI và sao chép thủ công nội dung bên dưới."}</noscript>
          <label for="remix-agent">{"Your agent" if en else "Agent đang dùng"}</label>
          <select id="remix-agent">{options}<option value="all">{"All seven agents" if en else "Cả 7 agent"}</option></select>
          <label for="remix-prompt">{"Edit your prompt" if en else "Chỉnh prompt theo ý bạn"}</label>
          <textarea id="remix-prompt" rows="7">{escape(text["prompt"])}</textarea>
          <button class="button primary" id="remix-combined" type="button" disabled>{"Remix this" if en else "Remix mẫu này"}</button>
          <p>{"Copy setup for all three skills and your edited prompt together. Paste into your agent to begin." if en else "Sao chép hướng dẫn cài 3 skill và prompt vừa chỉnh trong một lần. Dán vào agent để bắt đầu."}</p>
          <p role="status" id="remix-status"></p>
          <textarea id="remix-manual" rows="5" readonly hidden aria-label="{"Manual copy" if en else "Sao chép thủ công"}"></textarea>
          <div class="remix-separate">
            <button id="remix-install" type="button" disabled>{"Copy setup only" if en else "Chỉ chép cài đặt"}</button>
            <button id="remix-copy" type="button" disabled>{"Copy prompt only" if en else "Chỉ chép prompt"}</button>
          </div>
          <a class="text-link" id="remix-to-studio" href="{prefix}studio/?remix={slug}&amp;lang={lang}">{"Open in Studio" if en else "Mở trong Studio"} →</a>
          <details><summary>{"Install via CLI" if en else "Cài bằng CLI"}</summary>
          <p>{"Run from the VAS clone to install in that workspace. For another project, select one agent and add --dest with its skill folder." if en else "Chạy tại kho VAS để cài vào workspace đó. Với dự án khác, chọn một agent rồi thêm --dest kèm đường dẫn tới thư mục skill của agent."}</p>
          <code id="remix-cli">./vas install {" ".join(workflow["skills"])} --target antigravity --mode link</code></details>
        </section>
        <section class="remix-steps"><h2>{"How to recreate it" if en else "Cách làm lại mẫu"}</h2>
        <p>{escape(text["input"])}</p><ol>{steps}</ol>
        <a href="{guide}" data-guide-link>{"Related guide" if en else "Đọc hướng dẫn liên quan"} →</a></section>
      </div>{related_links(slug, lang, assets)}</section>'''


def generate_remix(output, by_id, total, versions, analytics, shell, scans=None):
    if not (output / "remix.js").is_file():
        return []
    scripts = ("i18n.js", "runbook.js", "catalog.js", "workspace-store.js", "remix.js")
    versions = dict(versions)
    for asset in (*scripts, "remix.css"):
        versions[asset] = sha256((output / asset).read_bytes()).hexdigest()[:12]
    if (output / "studio/index.html").is_file():
        rubrics = {",".join(item["skills"]): {"slug":slug, "criteria":CRITERIA[slug],
                   "held":[sid for sid in item["skills"] if (scans or {}).get(sid, {}).get("status") == "hold"]}
                   for slug, item in WORKFLOWS.items()}
        if len(rubrics) != len(WORKFLOWS):
            raise ValueError("Ambiguous Studio verification rubric")
        (output / "studio/checks.json").write_text(json.dumps(rubrics, ensure_ascii=False), encoding="utf-8")
        templates = {
            slug: {
                lang: {
                    "goal": workflow[lang]["prompt"],
                    "flow": {
                        "schema": "vas-workflow", "version": 1,
                        "title": workflow[lang]["title"], "language": lang, "target": "antigravity",
                        "steps": [{"skill": skill, "task": task} for skill, task in
                                  zip(workflow["skills"], workflow[lang]["steps"])],
                    },
                }
                for lang in ("vi", "en")
            }
            for slug, workflow in WORKFLOWS.items()
        }
        (output / "studio/remix-workflows.json").write_text(
            json.dumps(templates, ensure_ascii=False), encoding="utf-8")
    routes = []
    for slug, item in [("", GALLERY), *WORKFLOWS.items()]:
        path = f"remix/{slug}/" if slug else "remix/"
        if slug:
            related, vi_draft, en_draft = COMPARISONS[slug]
            if (len(set(related)) != 2 or slug in related or not set(related) <= WORKFLOWS.keys()
                    or not vi_draft or not en_draft):
                raise ValueError(f"Invalid Remix comparison or related links: {slug}")
            if (len(item["skills"]) != 3 or len(set(item["skills"])) != 3
                    or any(len(item[lang]["steps"]) != 3 for lang in ("vi", "en"))):
                raise ValueError(f"Expected three Remix skills and steps: {slug}")
            if not (output / "blog" / item["blog"] / "index.html").is_file():
                raise ValueError(f"Missing Remix guide: {slug}")
            for sid in item["skills"]:
                if sid not in by_id or by_id[sid]["path"] != f"skills/{sid}":
                    raise ValueError(f"Unknown Remix skill: {sid}")
            files = [slug + ".jpg", *item["files"]]
            if item.get("demo"):
                files.append(item["demo"])
            for filename in files:
                if not (output / "assets/remix" / filename).is_file():
                    raise ValueError(f"Missing Remix file: {filename}")
        for lang in ("vi", "en"):
            route = ("en/" if lang == "en" else "") + path
            depth = route.count("/")
            prefix = "../" * depth
            assets = prefix + "assets/remix/"
            body = studio(slug, lang, prefix, assets, scans) if slug else gallery(lang, assets)
            url = PRIMARY_ORIGIN + route
            schema = {"@context": "https://schema.org", "@type": "HowTo" if slug else "CollectionPage",
                      "name": item[lang]["title"], "url": url, "description": item[lang]["intro"], "inLanguage": lang}
            if slug:
                schema["image"] = PRIMARY_ORIGIN + f"assets/remix/{slug}.jpg"
                schema["step"] = [{"@type": "HowToStep", "text": s} for s in item[lang]["steps"]]
            else:
                schema["hasPart"] = [{"@type": "WebPage", "url": url + key + "/", "name": w[lang]["title"]}
                                     for key, w in WORKFLOWS.items()]
            suffix = " — VAS Remix" if slug else ""
            desc_vi = item["vi"]["intro"]
            desc_en = item["en"]["intro"]
            if slug and len(desc_vi) < 115:
                desc_vi = f"{desc_vi} Thử demo và chép 3 skill VAS cho AI agent."
            if slug and len(desc_en) < 115:
                desc_en = f"{desc_en} Try the demo and copy 3 VAS skills for your agent."
            page = output / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(shell(
                depth=depth, route=route, title_vi=item["vi"]["title"] + suffix, title_en=item["en"]["title"] + suffix,
                desc_vi=desc_vi, desc_en=desc_en,
                og_path=f"assets/remix/{slug}.jpg" if slug else "assets/social-preview.png",
                og_size=(1200, 675) if slug else (1280, 640),
                json_ld_list=[schema], body_html=body, total=total, versions=versions, analytics=analytics,
                lang=lang, hreflang_pair=(PRIMARY_ORIGIN + path, PRIMARY_ORIGIN + "en/" + path),
                alt_lang_href=prefix + ("" if lang == "en" else "en/") + path,
                extra_scripts=scripts if slug else ("workspace-store.js", "remix.js"), extra_styles=("remix.css",),
            ), encoding="utf-8")
            routes.append(route)
    return routes
