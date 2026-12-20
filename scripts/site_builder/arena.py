"""Bilingual Arena pages. Only CLI installation checks are published by VAS."""
from hashlib import sha256
from html import escape
import json

from .config import PRIMARY_ORIGIN
from .benchmark import generate_benchmark
from .flagship_skills import SKILL_AGENT_TARGETS
from .remix_data import WORKFLOWS

AGENTS = tuple(row for row in SKILL_AGENT_TARGETS if row[1] in {"claude", "codex", "antigravity"})
CRITERIA = {
    "manim": (
        ("Render được lớp SineWave mà không cần LaTeX", "SineWave renders without LaTeX"),
        ("Điểm quay một vòng trong 8 giây", "One rotation takes eight seconds"),
        ("Đường chiếu luôn nằm ngang", "Projection stays horizontal"),
        ("Đúng cả năm mốc cách nhau 90°", "All five quarter-turn heights are correct"),
    ),
    "frontend": (
        ("Một tệp HTML chạy ngoại tuyến", "Single offline HTML file"),
        ("Next project đổi đủ ba tác phẩm", "Next project cycles through three works"),
        ("Mở Studio và đóng bằng Escape", "Studio opens and closes with Escape"),
        ("Không tràn ngang ở 320, 390 và 1440 px", "No overflow at 320, 390 or 1440 px"),
    ),
    "video-creator": (
        ("Giữ nguyên các clip nguồn trên máy", "Source clips stay local and unchanged"),
        ("Ba cảnh nối ở giây 4 và 8", "Three shots cut at 4 and 8 seconds"),
        ("MP4 dài 12 giây, 16:9, 24 fps", "12-second 16:9 MP4 at 24 fps"),
        ("SRT đúng ngôn ngữ và khớp mốc cắt", "SRT matches the requested language and cuts"),
    ),
    "dashboard": (
        ("Đúng sáu giá trị và đơn vị nghìn USD", "All six values in thousands of USD"),
        ("Q1, Q2, H1 lần lượt là 45, 75, 120", "Q1, Q2 and H1 total 45, 75 and 120"),
        ("Tháng cao nhất đổi đúng theo bộ lọc", "Peak month follows each filter"),
        ("Trục giữ nguyên từ 0 đến 30", "Scale stays fixed from 0 to 30"),
    ),
    "presentation": (
        ("Đủ bốn slide về Loop", "Four slides about Loop"),
        ("Nêu vấn đề và quy trình mượn", "Explains the problem and borrowing flow"),
        ("Mời 20 hộ thử, không bịa số tăng trưởng", "Invites 20 households without invented growth"),
        ("Nút, phím mũi tên và số trang đồng bộ", "Buttons, arrow keys and page numbers agree"),
    ),
    "motion-graphics": (
        ("Hiệu ứng Orbit dài 3 giây", "Three-second Orbit reveal"),
        ("Các vòng xoay lệch nhịp và chữ hiện dần", "Staggered rings and fading wordmark"),
        ("Không tự chạy, tua và phát lại được", "No autoplay, scrub and replay work"),
        ("Chỉ thay đổi transform và opacity", "Only transform and opacity animate"),
    ),
    "seo": (
        ("Ghi rõ dữ liệu minh họa", "Fictional data identified"),
        ("Phát hiện noindex ở /shop", "Finds noindex on /shop"),
        ("Nêu sai canonical ở /tea và thiếu mô tả ở /about", "Flags /tea canonical and /about description"),
        ("Lọc được lỗi và có cách sửa, kiểm tra lại", "Filters issues and gives fixes and retests"),
    ),
    "data-visualization": (
        ("Lưới 10 × 10 có đúng 100 chấm", "10 × 10 grid with 100 dots"),
        ("Bốn nhóm đúng 42, 28, 18, 12", "Groups match 42, 28, 18 and 12"),
        ("Có thể chọn từng nhóm bằng bàn phím", "Keyboard selection for each group"),
        ("Đọc được tỷ lệ mà không cần phân biệt màu", "Shares readable without relying on colour"),
    ),
    "portfolio": (
        ("Có cả Tide và Peak", "Both Tide and Peak appear"),
        ("Nút chuyển cả minh họa SVG lẫn nội dung", "Controls switch SVG artwork and text together"),
        ("Nêu rõ vai trò và sản phẩm bàn giao", "Role and deliverables are clear"),
        ("Dùng được bằng bàn phím ở 320 px", "Keyboard usable at 320 px"),
    ),
    "app-screenshot": (
        ("Đánh dấu rõ đây là bản concept", "Clearly labelled concept"),
        ("Có đếm giờ, lịch và thống kê", "Timer, calendar and stats included"),
        ("Chọn và tải riêng được từng ảnh", "Each poster can be selected and saved"),
        ("Ba PNG đều đúng 1080 × 1920", "All three PNGs measure 1080 × 1920"),
    ),
}


def challenge_id(slug, lang):
    task = WORKFLOWS[slug]
    inputs = [slug, lang, task[lang]["prompt"], task["skills"], AGENTS, CRITERIA[slug]]
    return sha256(json.dumps(inputs, ensure_ascii=False).encode()).hexdigest()[:16]


def evidence_matches(report):
    return report == {"mode": "link", "checks": [
        {"workflow": slug, "target": target, "folder": folder, "linked": list(item["skills"])}
        for slug, item in WORKFLOWS.items() for _, target, folder in AGENTS
    ]}


# Original extension icons from the publishers and Google's full-color press icon.
# https://marketplace.visualstudio.com/items?itemName=anthropic.claude-code (2.1.353)
# https://marketplace.visualstudio.com/items?itemName=openai.chatgpt (26.51215.41732)
# https://antigravity.google/assets/image/brand/antigravity-icon__full-color.svg
AGENT_ICONS = {"claude": "claude.png", "codex": "codex.png", "antigravity": "antigravity.svg"}


ACTION_PATHS = {
    "open": "M6 18 18 6M6 6h12v12",
    "copy": "M9 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2ZM3 16V4a2 2 0 0 1 2-2h11",
    "view": "M2 5h20v14H2zM6 10l2 2-2 2m6 0h5",
    "save": "M5 4q0-2 2-2h10q2 0 2 2v18l-7-5-7 5Z",
    "upload": "M12 16V3m-5 5 5-5 5 5M3 15v4q0 2 2 2h14q2 0 2-2v-4",
    "download": "M12 3v13m-5-5 5 5 5-5M3 15v4q0 2 2 2h14q2 0 2-2v-4",
}


def action_icon(name):
    return (f'<svg class="icon arena-action" viewBox="0 0 24 24" aria-hidden="true">'
            f'<path d="{ACTION_PATHS[name]}"/></svg>')


def nameplate(name, target, prefix):
    icon = f'{prefix}assets/brand/{AGENT_ICONS[target]}'
    return (f'<span class="agent-name"><img class="agent-mark {target}" src="{icon}" '
            f'width="25" height="25" alt="">{escape(name)}</span>')


def setup_details(en, href):
    summary = ("How VAS tested 30 installs" if en else "VAS đã kiểm tra 30 lượt cài như thế nào?")
    note = ("In a fresh temporary directory for each task and destination, VAS installed the three skills in link mode. "
            "All 30 checks verified the links, runbooks and receipts. This tests CLI setup only. "
            "VAS did not run the agents or rate their outputs." if en else
            "VAS cài ba skill ở chế độ link trong thư mục tạm riêng cho từng đề và từng agent. "
            "Cả 30 lượt đều đúng liên kết, tệp SKILL.md và biên nhận. Kết quả này chỉ kiểm tra VAS CLI. "
            "VAS chưa chạy ba agent để chấm chất lượng đầu ra.")
    return f'''<details class="arena-method"><summary>{summary}</summary>
      <p>{note}</p><p><a href="{href}setup.json" download>{"Setup report" if en else "Tải báo cáo cài đặt"} {action_icon("download")}</a>
      · <code>python3 scripts/check_arena.py</code></p></details>'''


def gallery(lang, base, prefix):
    en = lang == "en"
    cards = []
    for i, (slug, item) in enumerate(WORKFLOWS.items(), 1):
        version = challenge_id(slug, lang)
        cards.append(f'''<a class="arena-card" href="./{slug}/" data-guide-link data-task="{slug}" data-version="{version}">
            <img src="{prefix}assets/remix/{slug}.jpg" alt="" width="192" height="108" loading="{"eager" if i < 5 else "lazy"}">
            <div><span class="arena-tag">{i:02} / {escape(item["name"])}</span>
            <h3>{escape(item[lang]["title"])}</h3><span class="arena-progress">{"Start comparison" if en else "Bắt đầu so sánh"}</span></div>
            <span aria-hidden="true">{action_icon("open")}</span></a>''')
    totals = "".join(f'<div>{nameplate(name, key, prefix)}<output data-total="{key}">—</output></div>'
                     for name, key, _ in AGENTS)
    return f'''<section class="arena" data-arena>
      <div class="arena-hero"><div>
        <span class="arena-tag">VAS REMIX / 10 {"CHALLENGES" if en else "ĐỀ THỬ"}</span>
        <h1>VAS Arena</h1>
        <p>{"Give Claude Code, Codex and Antigravity the same brief. Compare your outputs side by side and score them against the same four checks." if en else "Giao cùng một đề cho Claude Code, Codex và Antigravity. Đặt các sản phẩm cạnh nhau và chấm theo cùng bốn tiêu chí."}</p>
        <div class="bench-links"><a href="./benchmark/" data-guide-link>{"View 30 trials" if en else "Xem 30 lượt thử"} {action_icon("open")}</a>
        <a href="{base}remix/" data-guide-link>{"Browse Remix examples" if en else "Xem mẫu Remix"} {action_icon("open")}</a></div>
      </div>
      <section class="arena-board"><h2><img src="{prefix}assets/icons/trophy.svg" width="28" height="28" alt="">{"Your scores" if en else "Điểm của bạn"}</h2>
        {totals}
        <p id="board-status">{"Only saved tasks with all three agents count. No public scores." if en else "Chỉ tính đề đã lưu và chấm đủ ba agent. Chưa có điểm công khai."}</p>
      </section></div>
      <noscript>{"Enable JavaScript for local scoring." if en else "Bật JavaScript để chấm điểm trên máy."}</noscript>
      <h2>{"Choose a challenge" if en else "Chọn đề để so sánh"}</h2>
      <div class="arena-grid">{"".join(cards)}</div>
      {setup_details(en, prefix+"arena/")}
    </section>'''


def scorecard(slug, lang, agent, prefix):
    en = lang == "en"
    name, key, folder = agent
    task = WORKFLOWS[slug]
    command = f'./vas install {" ".join(task["skills"])} --target {key} --mode link'
    questions = []
    for idx, pair in enumerate(CRITERIA[slug]):
        questions.append(f'''<label class="arena-check"><span>{escape(pair[int(en)])}</span>
          <select data-check="{idx}"><option value="">{"Unrated" if en else "Chưa chấm"}</option>
          <option value="1">{"Pass" if en else "Đạt"}</option><option value="0">{"Fail" if en else "Chưa đạt"}</option></select></label>''')
    return f'''<section class="arena-agent" data-agent="{key}" aria-label="{name}">
      <h3>{nameplate(name, key, prefix)}<output class="arena-score">—</output></h3>
      <details><summary>{"Install skills" if en else "Cài skill"} · <code>{folder}/</code></summary>
        <code class="arena-cmd">{command}</code>
        <button type="button" class="button secondary" data-copy="cli">{action_icon("copy")}{"Copy CLI command" if en else "Chép lệnh CLI"}</button>
      </details>
      <div class="arena-input">
        <div class="arena-preview"><span>{"No local output" if en else "Chưa chọn sản phẩm"}</span></div>
        <input type="file" id="file-{key}" class="sr-only" accept=".jpg,.jpeg,.png,.webp,.mp4,.webm,.html,.txt,.py,.md,.srt" aria-label="{name} · {"Choose output" if en else "Chọn sản phẩm"}">
        <label class="arena-file" for="file-{key}">{action_icon("upload")}{"Choose file" if en else "Chọn tệp"}</label>
        <button class="arena-remove" type="button" hidden>{"Remove" if en else "Gỡ tệp"}</button>
        <p class="arena-error" role="status"></p>
      </div>
      <label>{"Model / version" if en else "Model / phiên bản"}<input data-model maxlength="100" autocomplete="off"></label>
      <label>{"Evidence or observed failure" if en else "Bằng chứng hoặc lỗi quan sát được"}<textarea data-proof maxlength="1200" rows="3"
        placeholder="{"Record what happened…" if en else "Ghi kết quả kiểm tra…"}"></textarea></label>
      {"".join(questions)}
      <small class="arena-status">{"Not scored" if en else "Chưa chấm điểm"}</small>
    </section>'''


def challenge(slug, lang, base, prefix):
    en = lang == "en"
    task = WORKFLOWS[slug]
    text = task[lang]
    skills = "".join(f'<a data-catalog-skill="{sid}" data-clean-guide-link href="{prefix}skill/{sid}/">{sid}</a>'
                     for sid in task["skills"])
    instructions = ("Use a separate clean VAS checkout per agent at the same commit. Run the setup command for that agent, "
                    "reload skills and paste this exact prompt with identical input files. Use the same time limit and number of attempts."
                    if en else "Dùng ba bản sao VAS sạch tại cùng commit. Chạy lệnh cài riêng cho từng agent, nạp lại skill rồi dán nguyên đề với cùng tệp đầu vào. Giữ cùng thời gian và số lần thử.")
    privacy = ("Attach an image or video, or inspect code as text. Files stay in memory. Save stores your scores, model names and notes in this browser. JSON includes these fields, never the files. Keep secrets out of notes."
               if en else "Chọn ảnh, video hoặc xem mã dưới dạng văn bản. Tệp chỉ xem trong phiên này. Khi lưu, điểm, tên model và ghi chú được giữ trong trình duyệt. JSON chứa các trường này, không chứa tệp. Đừng ghi thông tin nhạy cảm.")
    return f'''<section class="arena" data-arena data-slug="{slug}" data-version="{challenge_id(slug, lang)}">
      <div class="arena-back"><a data-guide-link href="../">← VAS Arena</a> / {task["name"]} · <a href="../benchmark/#{slug}" data-guide-link>{"View benchmark" if en else "Xem kết quả thử nghiệm"} {action_icon("open")}</a></div>
      <div class="arena-brief"><div>
        <h1>{escape(text["title"])}</h1>
        <div class="arena-skills">{skills}</div>
        <p>{instructions}</p>
        <p>{escape(text["input"])}</p>
        <div class="arena-buttons"><button class="button primary" type="button" data-copy="task">{action_icon("copy")}{"Copy shared prompt" if en else "Chép đề chung"}</button>
        <button class="button secondary" type="button" aria-expanded="false" aria-controls="arena-prompt">{action_icon("view")}<span>{"View prompt" if en else "Xem đề"}</span></button></div>
      </div><a class="arena-reference" data-guide-link href="{base}remix/{slug}/">
        <img src="{prefix}assets/remix/{slug}.jpg" width="320" height="180" alt="">
        {"Remix reference · not an agent run" if en else "Mẫu Remix · không tính điểm"} {action_icon("open")}</a></div>
      <pre id="arena-prompt" hidden>{escape(text["prompt"])}</pre>
      <p id="copy-status" role="status"></p>
      <textarea id="arena-manual" readonly hidden rows="4" aria-label="{"Manual copy" if en else "Sao chép thủ công"}"></textarea>
      <h2>{"Compare your runs" if en else "So sánh kết quả của bạn"}</h2>
      <p class="arena-help">{privacy}</p>
      <noscript>{"Enable JavaScript to compare results." if en else "Bật JavaScript để so sánh kết quả."}</noscript>
      <form id="arena-form" autocomplete="off">
        <div class="arena-columns">{"".join(scorecard(slug, lang, agent, prefix) for agent in AGENTS)}</div>
        <section class="arena-result"><h2>{"Your verdict" if en else "Kết quả chấm"}</h2>
          <p id="arena-verdict" role="status"></p>
          <p>{"One point per pass. A score requires model, evidence and all four ratings. The comparison appears once all three are complete." if en else "Mỗi mục đạt được 1 điểm. Nhập model, bằng chứng và chấm cả bốn mục. Chỉ so sánh khi đủ ba kết quả."}</p>
          <div class="arena-buttons">
            <button type="button" class="button primary" id="arena-save">{action_icon("save")}{"Save locally" if en else "Lưu trên máy"}</button>
            <button type="button" class="button secondary" id="arena-export">{action_icon("download")}{"Export JSON" if en else "Xuất JSON"}</button>
            <input class="sr-only" type="file" id="arena-import" accept=".json">
            <label for="arena-import" class="button secondary">{action_icon("upload")}{"Import JSON" if en else "Nhập JSON"}</label>
            <button type="button" class="text-button" id="arena-reset">{"Clear this card" if en else "Xóa phiếu này"}</button>
          </div>
          <p id="arena-status" role="status"></p>
        </section>
      </form>
      {setup_details(en, prefix+"arena/")}
    </section>'''


def generate_arena(root, output, total, versions, analytics, shell):
    if not (output / "arena.js").is_file():
        return []
    report = (root / "data/arena-setup.json").read_text()
    if not evidence_matches(json.loads(report)):
        raise ValueError("Arena setup evidence is stale. Recheck with python3 scripts/check_arena.py --write")
    (output / "arena").mkdir(exist_ok=True)
    (output / "arena/setup.json").write_text(report)
    versions = dict(versions)
    for asset in ("arena.js", "arena.css"):
        versions[asset] = sha256((output / asset).read_bytes()).hexdigest()[:12]
    routes = []
    for slug in ("", *WORKFLOWS):
        path = f"arena/{slug}/" if slug else "arena/"
        topic = WORKFLOWS[slug]["name"] if slug else None
        subject_vi, subject_en = (topic, topic) if topic else ("10 đề Remix", "10 Remix tasks")
        titles = (f"VAS Arena · {subject_vi} | Claude Code, Codex, Antigravity",
                  f"VAS Arena · {subject_en} | Claude Code, Codex, Antigravity")
        descriptions = (
            f"So sánh Claude Code, Codex và Antigravity với {subject_vi}. Dùng chung prompt và skill, chấm bốn tiêu chí, lưu điểm và xuất JSON trên máy.",
            f"Compare Claude Code, Codex and Antigravity on {subject_en}. Use the same prompt and skills, score four criteria and export your results locally.")
        pair = (PRIMARY_ORIGIN + path, PRIMARY_ORIGIN + "en/" + path)
        for index, lang in enumerate(("vi", "en")):
            route = ("en/" if index else "") + path
            prefix = "../" * route.count("/")
            base = prefix + ("en/" if index else "")
            body = challenge(slug, lang, base, prefix) if slug else gallery(lang, base, prefix)
            schema = {"@context": "https://schema.org", "@type": "WebPage" if slug else "CollectionPage",
                      "name": titles[index], "url": pair[index], "inLanguage": lang, "description": descriptions[index]}
            if not slug:
                schema["hasPart"] = [{"@type": "WebPage", "url": pair[index] + key + "/",
                                      "name": task[lang]["title"]} for key, task in WORKFLOWS.items()]
            page = output / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(shell(
                depth=route.count("/"), route=route, title_vi=titles[0], title_en=titles[1],
                desc_vi=descriptions[0], desc_en=descriptions[1], lang=lang,
                og_path=f"assets/remix/{slug}.jpg" if slug else "assets/social-preview.png",
                og_size=(1200, 675) if slug else (1280, 640),
                json_ld_list=[schema], body_html=body, total=total, versions=versions, analytics=analytics,
                hreflang_pair=pair, alt_lang_href=prefix + ("" if index else "en/") + path,
                extra_scripts=("arena.js",), extra_styles=("arena.css",),
            ), encoding="utf-8")
            routes.append(route)
    routes.extend(generate_benchmark(root, output, total, versions, analytics, shell, CRITERIA))
    return routes
