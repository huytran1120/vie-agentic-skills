"""Render a frozen run. Never embed or execute generated source in a page."""
from datetime import datetime
from hashlib import sha256
from html import escape
import json
import math
import shutil
from statistics import median

from .config import PRIMARY_ORIGIN
from .remix_data import WORKFLOWS

PATH = "arena/benchmark/"
NAMES = {"claude": "Claude Code", "codex": "Codex", "antigravity": "Antigravity"}
TITLES = ("VAS Arena Benchmark | 10 đề, 3 cấu hình AI",
          "VAS Arena Benchmark | 10 tasks, 3 AI configurations")
DESCS = ("So sánh 30 lượt thử Claude Code, Codex và Antigravity trên 10 đề Remix. Xem mã nguồn, thời gian tạo, lỗi thực tế và điểm theo từng tiêu chí.",
         "Explore 30 trials with Claude Code, Codex and Antigravity on 10 Remix tasks. Inspect source files, generation times, failures and individual checks.")


def validate(folder, report, criteria):
    def check(ok, message):
        if not ok:
            raise ValueError(f"Arena Benchmark: {message}")

    def verify(filename, digest):
        path = folder / filename
        check(not path.is_symlink() and path.is_file() and path.stat().st_size <= 2_000_000, filename)
        check(sha256(path.read_bytes()).hexdigest() == digest, filename)

    check(report["schema"] == 1 and set(report["agents"]) == set(NAMES), "invalid agents")
    check(report["limit"] == 240 and report["language"] == "en" and report["attempts"] == 1, "protocol")
    check(set(report["tasks"]) == set(WORKFLOWS), "workflow coverage")
    for slug, task in report["tasks"].items():
        verify(f"{slug}.txt", task["prompt_sha256"])
        check(task["skills"] == list(WORKFLOWS[slug]["skills"]), slug + " skills")
        check(task["criteria"] == [list(pair) for pair in criteria[slug]], slug + " rubric")
        check(set(task["runs"]) == set(NAMES), slug + " participants")
        for agent, run in task["runs"].items():
            key = f"{slug}-{agent}"
            check(datetime.fromisoformat(run["started"]).tzinfo is not None, key)
            check(type(run["seconds"]) in (float, int) and math.isfinite(run["seconds"]) and run["seconds"] > 0, key)
            check(run["prompt_sha256"] == task["prompt_sha256"], key + " prompt")
            check(all(run[lang].strip() for lang in ("vi", "en")), key + " observation")
            if run["status"] == "timeout":
                check(run["checks"] is None and run["seconds"] >= report["limit"] and
                      not run.get("source") and not run.get("preview"), key + " timeout")
                continue
            check(run["status"] == "scored" and len(run["checks"]) == 4 and
                  all(type(v) is int and v in (0, 1) for v in run["checks"]), key + " checks")
            verify(key + ".txt", run["source"])
            if run.get("preview"):
                verify(key + ".jpg", run["preview"])


def totals(report):
    complete = [t["runs"] for t in report["tasks"].values()
                if all(r["checks"] is not None for r in t["runs"].values())]
    return len(complete), {
        agent: (sum(sum(t[agent]["checks"]) for t in complete),
                median([t[agent]["seconds"] for t in complete]) if complete else None)
        for agent in NAMES
    }


def render(report, lang, prefix):
    en = lang == "en"
    def tr(vi, english):
        return english if en else vi
    def file(name):
        return prefix + PATH + "files/" + name

    count, scores = totals(report)
    leaders, articles, nav = [], [], []
    for agent, name in NAMES.items():
        score, elapsed = scores[agent]
        metadata = report["agents"][agent]
        completed = sum(t["runs"][agent]["status"] == "scored" for t in report["tasks"].values())
        label = f"{score} / {count * 4}" if count else "—"
        speed = f'{elapsed:.1f} s' if elapsed is not None else '—'
        leaders.append(f'''<div><h2>{name}</h2><span>{escape(metadata["model"])}</span>
            <strong>{label}</strong><small>{tr("Trung vị", "Median")} · {speed}</small>
            <small>{completed}/10 {tr("lượt có phản hồi", "answers received")}</small></div>''')
    for index, slug in enumerate(WORKFLOWS, 1):
        task = report["tasks"][slug]
        name = escape(WORKFLOWS[slug]["name"])
        nav.append(f'<a href="#{slug}">{name}</a>')
        cards = []
        for agent, display in NAMES.items():
            run = task["runs"][agent]
            key = slug + "-" + agent
            src = file(key)
            media = (f'<a href="{src}.jpg"><img loading="lazy" src="{src}.jpg" alt="{display} · {name}" width="480" height="300"></a>'
                     if run.get("preview") else
                     f'<div class="bench-empty">{tr("Quá thời gian", "Timed out") if run["status"]=="timeout" else tr("Không có ảnh kết quả", "No rendered preview")}</div>')
            rated = run["checks"] is not None
            points = f'{sum(run["checks"])}/4' if rated else '—'
            checks = []
            for i, pair in enumerate(task["criteria"]):
                outcome = run["checks"][i] if rated else None
                word = (tr("Đạt", "Pass") if outcome else tr("Trượt", "Fail")) if rated else tr("Chưa chấm", "Unrated")
                checks.append(f'<li><b class="bench-{outcome}">{word}</b> {escape(pair[int(en)])}</li>')
            link = f'<a download href="{src}.txt">{tr("Mã nguồn", "Source")} ↓</a>' if rated else ''
            cards.append(f'''<article><h3>{display} <strong>{points}</strong></h3>{media}
                <div class="bench-meta"><span>{run["seconds"]:.2f} s</span>{link}</div>
                <p>{escape(run[lang])}</p><ul>{"".join(checks)}</ul></article>''')
        articles.append(f'''<section class="bench-task" id="{slug}">
          <div class="bench-meta"><h2>{index:02d} · {name}</h2>
          <div><a href="{file(slug+'.txt')}" download>{tr("Tải đề", "Prompt")} ↓</a>
          <a data-guide-link href="../{slug}/">{tr("Tự chấm", "Try it")} ↗</a></div></div>
          <div class="bench-grid">{"".join(cards)}</div></section>''')
    versions = " · ".join(f'{name} {report["agents"][key]["version"]}' for key, name in NAMES.items())
    if en:
        intro = (f"One first answer per setup on ten English Remix briefs. Scores and median generation times below "
                 f"cover the {count} tasks with all three answers. Open each task to inspect the evidence.")
        caveat = "Claude Code ran a local Qwen model, not an Anthropic model. These results describe three configurations on this run only."
        method = ("Each CLI received the same brief, three skill descriptions and a source-only contract. "
                  "No follow-up, full runbooks or agent-led testing. Each answer had 240 seconds. Separate CLI processes ran concurrently. "
                  "Wall time includes startup and generation, excludes evaluation and can vary with hardware and service load. "
                  "Timeouts are unscored. We kept the first answer and removed outer code fences and surrounding whitespace only. "
                  "Four manual pass/fail checks per task, one point each. A failed render earns no credit for unobservable behavior. "
                  "Chrome ran offline with keyboard and interaction checks. Frontend overflow was checked at 320, 390 and 1440 px. "
                  "Manim CE rendered SineWave at low quality. FFmpeg used three four-second segments from the Remix Đà Lạt clip. "
                  "Source downloads are untrusted text. Review before running.")
    else:
        intro = (f"Mỗi cấu hình trả lời một lần cho 10 đề Remix tiếng Anh. Tổng điểm và thời gian tạo trung vị "
                 f"chỉ tính {count} đề có đủ ba câu trả lời. Mở từng đề để xem bằng chứng.")
        caveat = "Claude Code dùng Qwen chạy trên máy. Kết quả chỉ mô tả ba cấu hình trong lần thử này và không đại diện cho model Claude của Anthropic."
        method = ("Mỗi CLI nhận cùng đề, mô tả ba skill và yêu cầu trả mã nguồn. Không nạp toàn bộ hướng dẫn, không hỏi lại hay tự chạy kiểm thử. "
                  "Mỗi lượt có 240 giây. Các CLI chạy song song. Thời gian tính từ lúc mở CLI đến khi nhận kết quả, chưa tính khâu chấm và có thể thay đổi theo máy, tải dịch vụ. "
                  "Lượt quá hạn để trống điểm. Giữ câu trả lời đầu tiên, chỉ bỏ khung Markdown bao ngoài và khoảng trắng ở hai đầu. "
                  "Chấm thủ công bốn tiêu chí đạt hoặc trượt, mỗi mục đạt được một điểm. Không cộng điểm cho hành vi không quan sát được khi render lỗi. "
                  "Dùng Chrome ngoại tuyến để kiểm tra bàn phím và tương tác. Riêng Frontend đo tràn ngang ở 320, 390 và 1440 px. "
                  "Dùng Manim CE render SineWave ở chất lượng thấp. FFmpeg ghép ba đoạn dài bốn giây cắt từ video Đà Lạt của Remix. "
                  "Hãy đọc kỹ mã nguồn tải về trước khi chạy.")
    return f'''<section class="arena benchmark" data-arena-report>
      <a data-guide-link href="../">← VAS Arena</a>
      <div class="arena-tag">20.12.2026 · 30 {tr("lượt thử", "trials")}</div>
      <h1>VAS Arena Benchmark</h1><p>{intro}</p><p><strong>{caveat}</strong></p>
      <div class="bench-grid bench-summary">{"".join(leaders)}</div>
      <details class="arena-method"><summary>{tr("Cách chạy và chấm điểm", "Method and scoring")}</summary>
      <p>{method}</p><p>{escape(versions)}</p><p>{escape(report["tools"])}</p></details>
      <a download href="{file('results.json')}">{tr("Tải dữ liệu JSON", "Download JSON")} ↓</a>
      <nav aria-label="{tr("Chọn đề","Tasks")}">{"".join(nav)}</nav>{"".join(articles)}</section>'''


def generate_benchmark(root, output, total, versions, analytics, shell, criteria):
    folder = root / "data/arena-benchmark"
    report = json.loads((folder / "results.json").read_text())
    validate(folder, report, criteria)
    public = output / PATH / "files"
    public.mkdir(parents=True, exist_ok=True)
    # Only publish verified artifacts, never CLI logs or unchecked files.
    shutil.copyfile(folder / "results.json", public / "results.json")
    for slug, task in report["tasks"].items():
        shutil.copyfile(folder / f"{slug}.txt", public / f"{slug}.txt")
        for agent, run in task["runs"].items():
            for field, ext in (("source", "txt"), ("preview", "jpg")):
                if run.get(field):
                    filename = f"{slug}-{agent}.{ext}"
                    shutil.copyfile(folder / filename, public / filename)
    routes = (PATH, "en/" + PATH)
    pair = tuple(PRIMARY_ORIGIN + r for r in routes)
    for i, lang in enumerate(("vi", "en")):
        route = routes[i]
        prefix = "../" * route.count("/")
        page = output / route / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        schema = {"@context": "https://schema.org", "@type": "WebPage", "name": TITLES[i],
                  "url": pair[i], "inLanguage": lang, "description": DESCS[i]}
        dataset_schema = {
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": TITLES[i],
            "description": DESCS[i],
            "url": pair[i],
            "inLanguage": lang,
            "isAccessibleForFree": True,
            "datePublished": "2026-12-20",
            "license": "https://opensource.org/licenses/MIT",
            "creator": {
                "@type": "Person",
                "name": "Huy Tran",
                "url": PRIMARY_ORIGIN + ("en/" if i else "") + "blog/gioi-thieu-du-an-vas-va-tac-gia-huy-tran/",
            },
            "distribution": [
                {
                    "@type": "DataDownload",
                    "encodingFormat": "application/json",
                    "contentUrl": PRIMARY_ORIGIN + PATH + "files/results.json",
                }
            ],
        }
        faqs = (
            (
                ("Does the Claude Code column measure an Anthropic Claude model?",
                 "No. In this zero-API-key benchmark run, Claude Code 2.1.353 connected to a local Qwen2.5 Coder 3B Instruct (Q4_K_M) server via llama.cpp on localhost. Do not use these scores to rank Anthropic Claude models."),
                ("Why do the summary totals cover 8 of 10 tasks?",
                 "Each trial had a 240-second deadline for a first source-only response. Totals and median times cover only the 8 tasks where all three setups returned an answer before timeout; all 30 trials remain inspectable below."),
            )
            if i else
            (
                ("Cột Claude Code trong thử nghiệm này có đo model Claude của Anthropic không?",
                 "Không. Trong lần chạy không dùng API key trả phí này, Claude Code 2.1.353 kết nối với model Qwen2.5 Coder 3B Instruct (Q4_K_M) chạy cục bộ qua llama.cpp. Không dùng số liệu này để xếp hạng model Claude của Anthropic."),
                ("Vì sao bảng tổng kết chỉ cộng điểm trên 8/10 đề?",
                 "Mỗi lượt có tối đa 240 giây để trả mã nguồn lần đầu. Tổng điểm và trung vị thời gian chỉ tính 8 đề có đủ cả ba câu trả lời trước khi hết giờ; toàn bộ 30 lượt thử vẫn hiển thị đầy đủ bên dưới."),
            )
        )
        faq_schema = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in faqs
            ],
        }
        page.write_text(shell(
            depth=route.count("/"), route=route, title_vi=TITLES[0], title_en=TITLES[1],
            desc_vi=DESCS[0], desc_en=DESCS[1], lang=lang, og_path="assets/social-preview.png",
            og_size=(1280, 640), json_ld_list=[schema, dataset_schema, faq_schema], body_html=render(report, lang, prefix),
            total=total, versions=versions, analytics=analytics, hreflang_pair=pair,
            alt_lang_href=prefix + routes[1-i], extra_styles=("arena.css",),
        ), encoding="utf-8")
    return list(routes)
