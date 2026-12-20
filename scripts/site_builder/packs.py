"""Static starter packs built from the same membership list as the CLI."""
from html import escape
import json
import re

from .config import PRIMARY_ORIGIN, REPOSITORY
from .flagship_skills import SKILL_AGENT_TARGETS
from .trust import badge


# One concrete first task per pack. Keep the deliverable small and reviewable.
EXAMPLES = {
    "frontend-ui": ("Vẽ hai bố cục trang giá Next.js cho màn hình 390 px. Chỉ viết CSS sau khi tôi chọn một bản.",
                    "Sketch two Next.js pricing layouts at 390 px. Wait for my choice before writing CSS."),
    "indie-saas": ("Lên kế hoạch bán gói trả phí đầu tiên. Mô tả hành trình từ đăng ký tới thanh toán thử và cách đo tỷ lệ hoàn tất.",
                   "Plan the first paid tier. Map sign-up through a test payment and define how to measure completion."),
    "seo-content": ("Nhóm các truy vấn về cà phê pha lạnh theo ý định. Đề xuất một bài trụ cột và ba bài bổ trợ kèm liên kết nội bộ.",
                    "Group cold brew queries by intent. Propose one pillar guide and three supporting articles with internal links."),
    "video-creator": ("Xem hai clip trong thư mục footage. Chọn ba đoạn cho video 30 giây, ghi mốc thời gian và bản nháp phụ đề.",
                      "Review two clips in the footage folder. Pick three cuts for a 30-second video with timestamps and draft captions."),
    "devops-cloud": ("Đọc Dockerfile và workflow hiện có. Lập kế hoạch chạy thử trên staging, kèm cách kiểm tra và quay lại bản cũ.",
                     "Read the Dockerfile and CI workflow. Draft a staging rollout with health checks and rollback steps."),
    "security-audit": ("Lập sơ đồ luồng dữ liệu đăng nhập từ tài liệu dự án. Liệt kê dữ liệu nhạy cảm và biện pháp bảo vệ cần kiểm tra.",
                       "Map sign-in data flows from the project docs. List sensitive fields and the controls reviewers should verify."),
    "backend-api": ("Thiết kế API danh sách đơn hàng với phân trang theo con trỏ. Viết hợp đồng phản hồi và ba ca kiểm thử.",
                    "Design a cursor-paginated orders API. Define the response contract and three test cases."),
    "mobile-ios": ("Phác màn hình SwiftUI tra cứu chuyến bay. Mô tả trạng thái đang tải, không có kết quả và lỗi kết nối.",
                   "Sketch a SwiftUI flight search screen and cover loading, empty results and network errors."),
    "data-analytics": ("Kiểm tra cột ngày và đơn vị tiền tệ trong bản sao bảng doanh thu. Báo cáo các dòng thiếu dữ liệu trước khi tổng hợp.",
                       "Check dates and currency units in a copy of the revenue sheet. Report missing rows before aggregation."),
    "ai-research": ("Tìm ba nghiên cứu về đánh giá tác nhân AI. So sánh tập dữ liệu, chỉ số và giới hạn, kèm nguồn cho từng nhận định.",
                    "Find three studies on agent evaluation. Compare datasets, metrics and limitations with citations for each claim."),
}


def _clip_desc(text, limit=155):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def _detail(pack, prefix, en, flagship_set=(), scans=None):
    slug = pack["id"]
    lang = "en" if en else "vi"
    links = "".join(
        f'<li><a data-catalog-skill="{sid}" data-clean-guide-link href="{prefix}skill/{sid}/">{sid}</a> {badge(sid, scans or {}, prefix, en)}</li>'
        if sid in flagship_set else
        f'<li><a data-catalog-skill="{sid}" href="{prefix}?lang={lang}&amp;skill={sid}">{sid}</a> {badge(sid, scans or {}, prefix, en)}</li>'
        for sid in pack["skills"]
    )
    rows = "".join(
        f'<tr><th scope="row">{escape(name)}</th><td><code>./vas install --pack {slug} --target {agent}</code></td></tr>'
        for name, agent, _ in SKILL_AGENT_TARGETS
    )
    note = ("Clone the VAS repository, then run one command from its root. The default mode links the skills into this workspace. "
            "For a different project, add --dest with the path to its skill directory. Review the runbooks before use."
            if en else "Clone kho VAS rồi chạy một lệnh từ thư mục gốc. Mặc định CLI tạo liên kết tới các skill trong workspace hiện tại. "
            "Để cài vào dự án khác, thêm --dest kèm đường dẫn thư mục skill của dự án đó. Đọc hướng dẫn từng skill trước khi dùng.")
    return f'''
    <h2>{"Included skills" if en else "Các skill trong bộ"}</h2><ol>{links}</ol>
    <h2>{"Install all five skills" if en else "Cài cả năm skill"}</h2>
    <p>{note} <a href="https://github.com/{REPOSITORY}">VAS ↗</a></p>
    <div class="guide-table-wrap"><table><thead><tr><th>Agent</th><th>{"Command" if en else "Lệnh cài"}</th></tr></thead>
    <tbody>{rows}</tbody></table></div>
    <h2>{"Try this prompt" if en else "Thử prompt này"}</h2>
    <pre><code>{escape(EXAMPLES[slug][int(en)])}</code></pre>
    <a data-guide-link data-clean-guide-link href="../">← {"All starter packs" if en else "Tất cả bộ skill"}</a>'''


def generate_packs(output, by_id, total, versions, analytics, shell, flagship_set=(), scans=None):
    source = output / "packs.json"
    if not source.is_file():
        return []
    packs = json.loads(source.read_text(encoding="utf-8"))
    if len(packs) != len(EXAMPLES) or {p["id"] for p in packs} != set(EXAMPLES):
        raise ValueError("Each starter pack requires a unique ID and example")
    for pack in packs:
        ids = pack["skills"]
        if (len(ids) != 5 or len(set(ids)) != 5 or
                any(s not in by_id or not re.fullmatch(r"[a-zA-Z0-9_.-]+", s) for s in ids)):
            raise ValueError(f"Invalid starter pack: {pack['id']}")
    routes = []
    for pack in [None, *packs]:
        path = f"packs/{pack['id']}/" if pack else "packs/"
        pair = (PRIMARY_ORIGIN + path, PRIMARY_ORIGIN + "en/" + path)
        titles = {
            "vi": f"5 skill cho {pack['vi']} — VAS" if pack else "10 bộ skill AI theo công việc — VAS",
            "en": f"{pack['en']} — 5 AI Agent Skills (Zero NPX) — VAS" if pack else "10 AI skill starter packs by role — VAS",
        }
        descriptions = {
            "vi": pack["description_vi"] if pack else "Chọn bộ 5 skill AI theo công việc của bạn. Xem prompt mẫu thực tế và cài trọn bộ bằng một lệnh Zero-NPX cho 7 AI coding agent.",
            "en": pack["description_en"] if pack else "Pick a five-skill workflow for your role. Try a sample prompt and install the pack with one Zero-NPX command for seven AI coding agents.",
        }
        seo_descriptions = {
            "vi": _clip_desc(f"{pack['description_vi']} Cài bộ 5 skill ({', '.join(pack['skills'][:2])}…) bằng 1 lệnh Zero-NPX cho 7 AI agent.") if pack else descriptions["vi"],
            "en": _clip_desc(f"{pack['description_en']} Install all 5 skills ({', '.join(pack['skills'][:2])}…) in one Zero-NPX command for 7 AI agents.") if pack else descriptions["en"],
        }
        for lang in ("vi", "en"):
            en = lang == "en"
            route = ("en/" if en else "") + path
            depth = route.count("/")
            prefix = "../" * depth
            heading = pack[lang] if pack else titles[lang].removesuffix(" — VAS")
            body = f'''<header class="guide-heading"><p class="guide-eyebrow">VAS / {"Starter packs" if en else "Bộ skill"}</p>
            <h1>{escape(heading)}</h1></header><article class="guide-prose">
            <p class="guide-lead">{escape(descriptions[lang])}</p>'''
            if pack:
                body += _detail(pack, prefix, en, flagship_set=flagship_set, scans=scans)
                names = pack["skills"]
            else:
                if scans:
                    body += f'<a class="trust-badge" href="../trust/">VAS Trust · {"Static scan reports" if en else "Báo cáo quét tĩnh"} ↗</a>'
                body += "".join(
                    f'<h2><a href="./{p["id"]}/" data-guide-link data-clean-guide-link>{escape(p[lang])}</a></h2>'
                    f'<p>{escape(p["description_" + lang])}</p>' for p in packs
                )
                names = [p[lang] for p in packs]
            schema = {"@context": "https://schema.org", "@type": "ItemList", "name": heading,
                      "itemListElement": [{"@type": "ListItem", "position": n, "name": name}
                                          for n, name in enumerate(names, 1)]}
            page = output / route / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(shell(
                depth=depth, route=route, title_vi=titles["vi"], title_en=titles["en"],
                desc_vi=seo_descriptions["vi"], desc_en=seo_descriptions["en"], og_path="assets/social-preview.png",
                json_ld_list=[schema], body_html=body + "</article>", total=total, versions=versions,
                analytics=analytics, lang=lang, hreflang_pair=pair,
                alt_lang_href=prefix + ("" if en else "en/") + path,
            ), encoding="utf-8")
            routes.append(route)
    return routes
