"""Static VAS Remix gallery and bilingual, reusable workflow pages."""
from hashlib import sha256
from html import escape

from .config import PRIMARY_ORIGIN
from .flagship_skills import SKILL_AGENT_TARGETS


WORKFLOWS = {
    "manim": {
        "name": "Manim",
        "format": "Python · Manim CE",
        "blog": "tao-video-khoa-hoc-manim-3b1b",
        "files": ("sine.py",),
        "demo": "sine.html",
        "skills": ("manim-composer", "manimce-best-practices", "manim"),
        "vi": {
            "title": "Từ đường tròn đến sóng sin",
            "intro": "Kéo thanh góc để thấy độ cao của điểm trên đường tròn vẽ nên sóng sin. Tải mã Python để dựng cảnh với Manim Community.",
            "caption": "Mô phỏng trên trình duyệt. Kéo θ từ 0° đến 360° và quan sát hai chấm vàng.",
            "input": "Cần Python và Manim Community. Lưu sine.py rồi chạy manim -ql sine.py SineWave để xem bản nháp.",
            "steps": ("Chia cảnh thành ba phần gồm bán kính quay, đường chiếu và đường cong.",
                      "Dùng cùng một góc cho hai điểm để đường chiếu luôn nằm ngang.",
                      "Render bản nháp, kiểm tra tung độ ở 0°, 90°, 180°, 270° và 360°."),
            "prompt": "Dùng manim-composer, manimce-best-practices và manim để giải thích y = sin(θ) cho học sinh lớp 10. Lập dàn cảnh rồi tạo sine.py với lớp SineWave cho Manim Community. Cho điểm quay một vòng trong 8 giây. Nối ngang điểm đó với đồ thị đang vẽ, dùng màu khác nhau cho quỹ đạo và đường chiếu. Dùng Text để tránh phụ thuộc LaTeX. Render bằng manim -ql sine.py SineWave và kiểm tra 5 mốc cách nhau 90°. Trả đường dẫn MP4, lệnh đã chạy và lỗi còn lại.",
        },
        "en": {
            "title": "From a circle to a sine wave",
            "intro": "Drag the angle to see a rotating point trace a sine wave. Download the Python scene and render your own version in Manim Community.",
            "caption": "Browser simulation. Drag θ from 0° to 360° and follow the two gold dots.",
            "input": "Requires Python and Manim Community. Save sine.py and run manim -ql sine.py SineWave for a draft.",
            "steps": ("Plan three beats for the spinning radius, projection and curve.",
                      "Drive both points with one angle to keep the projection horizontal.",
                      "Render a draft and check the height at 0°, 90°, 180°, 270° and 360°."),
            "prompt": "Use manim-composer, manimce-best-practices and manim to explain y = sin(θ) to high school students. Storyboard the scene, then write sine.py with a SineWave class for Manim Community. Rotate a point once in 8 seconds. Connect it horizontally to the emerging graph. Use distinct colours for the curve and projection. Use Text to avoid a LaTeX dependency. Render with manim -ql sine.py SineWave and verify the five quarter-turn positions. Return the MP4 path, command and any errors.",
        },
    },
    "frontend": {
        "name": "Frontend",
        "format": "HTML · CSS · Canvas",
        "blog": "tu-prompt-den-landing-page-voi-codex-va-claude-code",
        "files": ("forma.html",),
        "demo": "forma.html",
        "skills": ("html-wireframe", "frontend-design", "web-design-guidelines"),
        "vi": {
            "title": "Landing page cho studio thiết kế",
            "intro": "Xem cách Forma giới thiệu ba tác phẩm đồ họa tạo bằng Canvas. Đổi tên studio, bảng màu và lời mời hành động để làm trang của bạn.",
            "caption": "Bấm Next project để đổi tác phẩm. Mở Studio để thử hộp thoại giới thiệu.",
            "input": "Tải forma.html và mở bằng trình duyệt. Tất cả mã và hình vẽ nằm trong một tệp.",
            "steps": ("Phác bố cục cho màn hình hẹp và rộng, ưu tiên tên studio và tác phẩm.",
                      "Tạo hình bằng Canvas, thêm nút đổi tác phẩm và hộp thoại giới thiệu.",
                      "Dùng bàn phím thử nút và hộp thoại, kiểm tra tràn ngang ở 320 px."),
            "prompt": "Dùng html-wireframe, frontend-design và web-design-guidelines để dựng landing page cho studio Forma. Phác bố cục điện thoại và desktop, rồi tạo một tệp forma.html chạy offline với CSS và JS nội tuyến. Dùng nền kem, tiêu đề lớn và ba tác phẩm Canvas đổi được bằng nút Next project. Thêm hộp thoại Studio có thể đóng bằng Escape. Kiểm tra ở 320, 390 và 1440 px, thử Tab và Enter. Trả tệp HTML và báo rõ các bước đã kiểm tra.",
        },
        "en": {
            "title": "A design studio landing page",
            "intro": "Explore three generative Canvas studies in the Forma portfolio. Adapt the studio name, palette and call to action for your own site.",
            "caption": "Use Next project to change artwork. Open Studio to try the introduction dialog.",
            "input": "Download forma.html and open it in a browser. All code and graphics live in one file.",
            "steps": ("Sketch narrow and wide layouts that put the name and artwork first.",
                      "Draw the studies on Canvas and add project switching and a studio dialog.",
                      "Test keyboard navigation and check for horizontal overflow at 320 px."),
            "prompt": "Use html-wireframe, frontend-design and web-design-guidelines to build a landing page for Forma studio. Sketch mobile and desktop layouts, then deliver one offline forma.html with inline CSS and JS. Use a cream background, large type and three Canvas studies with a Next project button. Add a Studio dialog that closes with Escape. Test at 320, 390 and 1440 px and try Tab and Enter. Return the HTML file and report which checks ran.",
        },
    },
    "video-creator": {
        "name": "Video Creator",
        "format": "MP4 · SRT · 12 s",
        "blog": "bo-skill-dung-video",
        "files": ("dalat.mp4", "dalat.srt"),
        "skills": ("watch", "ffmpeg-skill", "editonny"),
        "vi": {
            "title": "Đà Lạt trong ba cảnh quay",
            "intro": "Dựng video du lịch 12 giây từ ba đoạn phim. Xem bản hoạt họa mẫu, tải MP4 và dùng lại mốc thời gian trong tệp phụ đề SRT.",
            "caption": "Hoạt họa minh họa · 960 × 540 · 24 fps · không âm thanh. Chuyển cảnh ở giây 4 và 8.",
            "input": "Chuẩn bị ba clip trong footage/, FFmpeg và ffprobe. Kiểm tra môi trường editonny trước khi dựng. Giữ nguyên video gốc.",
            "steps": ("Xem khung hình trên máy, chọn ba đoạn dài bốn giây và ghi mốc cắt.",
                      "Cắt trên bản sao, chuẩn hóa khung hình 16:9 và tốc độ 24 fps.",
                      "Ghép bản nháp, căn phụ đề SRT và kiểm tra thời lượng bằng ffprobe."),
            "prompt": "Dùng watch ở chế độ local, ffmpeg-skill và editonny để dựng video Đà Lạt 12 giây từ các clip của tôi trong footage/. Kiểm tra công cụ và hỏi nếu thiếu đầu vào. Không tải dữ liệu lên mạng hoặc ghi đè tệp gốc. Chọn ba đoạn 4 giây, ghi tên tệp và mốc cắt. Ghép thành video 16:9 ở 24 fps, xuất draft.mp4 và draft.srt bằng tiếng Việt. Kiểm tra tổng thời lượng bằng ffprobe, xem lại giây 4 và 8 và báo lỗi còn lại.",
        },
        "en": {
            "title": "Đà Lạt in three shots",
            "intro": "Cut a 12-second travel film from three clips. Preview the animated example, download the MP4 and reuse the timing in the SRT file.",
            "caption": "Silent animation · 960 × 540 · 24 fps. Cuts at 4 and 8 seconds.",
            "input": "Prepare three clips in footage/, FFmpeg and ffprobe. Check the editonny setup before editing. Preserve the originals.",
            "steps": ("Inspect frames locally, choose three four-second segments and record timecodes.",
                      "Trim copies, match their aspect ratio to 16:9 and set 24 fps.",
                      "Assemble a draft, time the SRT captions and verify duration with ffprobe."),
            "prompt": "Use watch in local mode, ffmpeg-skill and editonny to cut a 12-second Đà Lạt travel film from my clips in footage/. Check tools and ask for missing inputs. Keep data local and preserve the originals. Pick three four-second segments, documenting filenames and timecodes. Assemble a 16:9 film at 24 fps. Export draft.mp4 and English captions in draft.srt. Verify the duration with ffprobe, review cuts at 4 and 8 seconds and report remaining issues.",
        },
    },
}


GALLERY = {
    "vi": {"title": "VAS Remix · Ba quy trình sáng tạo với AI",
           "intro": "Chọn một mẫu, thử trực tiếp rồi chỉnh prompt cho dự án của bạn. Mỗi mẫu đi kèm tệp tải về và ba skill để bắt đầu."},
    "en": {"title": "VAS Remix · Three creative AI workflows",
           "intro": "Pick a project, try the demo and adapt the prompt to your brief. Each example comes with downloadable files and three skills."},
}


def gallery(lang, assets):
    cards = []
    for slug, workflow in WORKFLOWS.items():
        text = workflow[lang]
        cards.append(f'''<a class="remix-card" href="./{slug}/" data-guide-link>
        <img src="{assets}{slug}.jpg" alt="" width="960" height="540">
        <div><span class="remix-label">{workflow["name"]}</span>
        <h2>{escape(text["title"])}</h2><p>{escape(text["intro"])}</p></div>
        <footer><span>{workflow["format"]}</span><b>{"Try it" if lang == "en" else "Thử mẫu"} ↗</b></footer></a>''')
    return f'''<section class="remix" data-remix>
      <h1>VAS Remix</h1><p class="remix-intro">{GALLERY[lang]["intro"]}</p>
      <div class="remix-grid">{"".join(cards)}</div></section>'''


def studio(slug, lang, prefix, assets):
    workflow = WORKFLOWS[slug]
    text = workflow[lang]
    en = lang == "en"
    guide = prefix + ("en/" if en else "") + "blog/" + workflow["blog"] + "/"
    options = "".join(
        f'<option value="{key}"{" selected" if key == "antigravity" else ""}>{name}</option>'
        for name, key, _ in SKILL_AGENT_TARGETS
    )
    steps = "".join(
        f'<li><a data-catalog-skill="{sid}" href="{prefix}?lang={lang}&amp;skill={sid}">{sid}</a>'
        f'<p>{escape(step)}</p></li>' for sid, step in zip(workflow["skills"], text["steps"])
    )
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
      <h1>{escape(text["title"])}</h1>
      <div class="remix-workbench">
        <div>
          <figure class="remix-preview {slug}">{preview}<figcaption>{escape(text["caption"])}</figcaption></figure>
          <div class="remix-files">{downloads}</div>
        </div>
        <section class="remix-panel">
          <h2>{"Make it yours" if en else "Tạo phiên bản của bạn"}</h2>
          <noscript>{"Use the CLI command and copy the editable text manually." if en else "Dùng lệnh CLI và sao chép thủ công nội dung bên dưới."}</noscript>
          <label for="remix-agent">{"Your agent" if en else "Agent đang dùng"}</label>
          <select id="remix-agent">{options}<option value="all">{"All seven agents" if en else "Cả 7 agent"}</option></select>
          <button class="button secondary" type="button" id="remix-install" disabled>{"Copy install prompt for 3 skills" if en else "Sao chép prompt cài 3 skill"}</button>
          <details><summary>{"Install via CLI" if en else "Cài bằng CLI"}</summary>
          <p>{"Run from the VAS clone to install in that workspace. For another project, select one agent and add --dest with its skill folder." if en else "Chạy tại kho VAS để cài vào workspace đó. Với dự án khác, chọn một agent rồi thêm --dest kèm đường dẫn tới thư mục skill của agent."}</p>
          <code id="remix-cli">./vas install {" ".join(workflow["skills"])} --target antigravity --mode link</code></details>
          <label for="remix-prompt">{"Edit your prompt" if en else "Chỉnh prompt theo ý bạn"}</label>
          <textarea id="remix-prompt" rows="7">{escape(text["prompt"])}</textarea>
          <button class="button primary" id="remix-copy" type="button" disabled>{"Copy project prompt" if en else "Sao chép prompt thực hiện"}</button>
          <p role="status" id="remix-status"></p>
          <textarea id="remix-manual" rows="5" readonly hidden aria-label="{"Manual copy" if en else "Sao chép thủ công"}"></textarea>
          <p>{"Paste the install prompt into your agent first. Once the skills are loaded, paste your project prompt." if en else "Dán prompt cài đặt vào agent trước. Khi agent đã nhận skill, dán prompt thực hiện."}</p>
        </section>
        <section class="remix-steps"><h2>{"How to recreate it" if en else "Cách làm lại mẫu"}</h2>
        <p>{escape(text["input"])}</p><ol>{steps}</ol>
        <a href="{guide}" data-guide-link>{"Read the full guide" if en else "Đọc hướng dẫn chi tiết"} →</a></section>
      </div></section>'''


def generate_remix(output, by_id, total, versions, analytics, shell):
    if not (output / "remix.js").is_file():
        return []
    scripts = ("i18n.js", "runbook.js", "catalog.js", "remix.js")
    versions = dict(versions)
    for asset in (*scripts, "remix.css"):
        versions[asset] = sha256((output / asset).read_bytes()).hexdigest()[:12]
    routes = []
    for slug, item in [("", GALLERY), *WORKFLOWS.items()]:
        path = f"remix/{slug}/" if slug else "remix/"
        if slug:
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
            body = studio(slug, lang, prefix, assets) if slug else gallery(lang, assets)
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
            page = output / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(shell(
                depth=depth, route=route, title_vi=item["vi"]["title"] + suffix, title_en=item["en"]["title"] + suffix,
                desc_vi=item["vi"]["intro"], desc_en=item["en"]["intro"],
                og_path=f"assets/remix/{slug}.jpg" if slug else "assets/social-preview.png",
                og_size=(960, 540) if slug else (1280, 640),
                json_ld_list=[schema], body_html=body, total=total, versions=versions, analytics=analytics,
                lang=lang, hreflang_pair=(PRIMARY_ORIGIN + path, PRIMARY_ORIGIN + "en/" + path),
                alt_lang_href=prefix + ("" if lang == "en" else "en/") + path,
                extra_scripts=scripts if slug else (), extra_styles=("remix.css",),
            ), encoding="utf-8")
            routes.append(route)
    return routes
