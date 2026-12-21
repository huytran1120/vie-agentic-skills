"""Render static bilingual evidence from the reviewed, content-bound scan snapshot."""
from html import escape
from collections import Counter
import json
from urllib.parse import quote

from vas_core.trust import VERSION, LABELS, current, digest, load
from .config import PRIMARY_ORIGIN


def reports(root, manifests):
    return {sid: current(row, digest(manifests[sid]["files"]))
            for sid, row in load(root).items() if sid in manifests}


def badge(sid, entries, prefix, en):
    if sid not in entries:
        return ""
    row = entries[sid]
    label = LABELS[row["status"]][not en]
    score = f' · {"Risk" if en else "Rủi ro"} {row["score"]}/100' if "score" in row else ""
    href = prefix + ("en/" if en else "") + "trust/#skill-" + quote(sid, safe="")
    return f'<a class="trust-badge" data-status="{row["status"]}" href="{href}">VAS Trust · {label}{score} ↗</a>'


def row_html(sid, row, prefix, en, flagship_set=()):
    def t(vi, english):
        return english if en else vi
    label = LABELS[row["status"]][not en]
    slug = quote(sid, safe="")
    name = escape(sid)
    more = ""
    if "score" in row:
        counts = row["findings"]
        alerts = " · ".join(f'{k} {counts[k]}' for k in ("CRITICAL","HIGH","MEDIUM","LOW","INFO") if k in counts)
        if not alerts:
            alerts = t("Chưa phát hiện cảnh báo", "No findings reported")
        report_slug = quote(sid, safe="/")
        data = f'{prefix}api/trust/{report_slug}.json'
        coverage = {
            "complete": t("Đầy đủ", "Complete"),
            "complete_with_caveats": t("Có giới hạn", "With caveats"),
            "partial": t("Chưa đầy đủ", "Incomplete"),
        }[row["coverage"]]
        more = f"""<p>{t("Rủi ro","Risk")} <strong>{row["score"]}/100</strong> · {alerts}</p>
        <p>{t("Đã kiểm tra đầy đủ","Fully inspected")} {row["inspected"]}/{row["total"]} {t("thành phần","components")}
        · {coverage} · {row["date"]}</p>
        <p>{t("Công cụ phát hiện script thực thi","Executable scripts detected")} · {t("Có","Yes") if row["scripts"] else t("Không","No")}
        · <a href="{data}">{t("Báo cáo JSON","JSON report")}</a></p>"""
        if row["rules"] or row["limits"]:
            more += f'<details><summary>{t("Nhóm cảnh báo và giới hạn","Finding categories and limitations")}</summary>'
            for group in ("categories", "rules", "limits"):
                if row[group]:
                    more += '<p>' + escape(" · ".join(row[group])) + '</p>'
            more += '</details>'
    lang_code = "en" if en else "vi"
    link = (f'<a data-catalog-skill="{name}" data-clean-guide-link href="{prefix}skill/{slug}/">{name}</a>'
            if sid in flagship_set else
            f'<a data-catalog-skill="{name}" href="{prefix}?lang={lang_code}&amp;skill={slug}">{name}</a>')
    return f"""<section id="skill-{slug}" class="trust-entry" data-status="{row["status"]}">
    <h2>{link}</h2>
    <strong>{label}</strong>{more}</section>"""


def publish(output, entries, total, versions, analytics, shell, flagship_set=()):
    if not entries:
        return []
    folder = output / "api/trust"
    folder.mkdir(parents=True, exist_ok=True)
    summary = {}
    for sid, row in entries.items():
        report = {"skill": sid, "scanner": f"SkillSpector {VERSION}", "mode": "static", **row}
        target = folder / (sid + ".json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(report, indent=2) + "\n")
        summary[sid] = [row["status"], row.get("score")]
    (output / "api/trust.json").write_text(json.dumps(summary, separators=(",", ":")))
    paths = ["trust/", "en/trust/"]
    counts = Counter(row["status"] for row in entries.values())
    for en, route in enumerate(paths):
        def t(vi, english):
            return english if en else vi
        prefix = "../" * route.count("/")
        filters = "".join(f'<option value="{key}">{label[not en]} ({counts[key]})</option>'
                          for key, label in LABELS.items() if counts[key])
        body = f"""<header class="guide-heading"><p class="guide-eyebrow">SkillSpector {VERSION} / {len(entries)} skills</p>
        <h1>VAS Trust</h1></header><article class="guide-prose">
        <p class="guide-lead">{t("Điểm càng cao, rủi ro ước tính càng lớn. Đọc cả cảnh báo và phạm vi quét trước khi cài.",
        "Higher scores indicate greater estimated risk. Check findings and coverage before installing.")}</p>
        <p>{t("Quét tĩnh các tệp cài đặt bằng SkillSpector, không chạy skill hay dùng LLM. Cảnh báo có thể nhầm. Quét thiếu hoặc không có cảnh báo đều không bảo đảm an toàn. Kiểm tra quyền truy cập mạng, tệp và lệnh trong runbook.",
        "SkillSpector inspects installation files without running skills or using an LLM. Findings can be false positives. Neither an incomplete scan nor zero findings guarantees safety. Review network, file and command access in the runbook.")}</p>
        <p><a href="{prefix}api/trust.json">{t("Chỉ mục JSON","JSON index")}</a> · <a href="https://github.com/NVIDIA/SkillSpector" rel="noopener noreferrer">NVIDIA SkillSpector ↗</a></p>
        <div class="trust-filters">
        <label>{t("Tìm theo tên skill","Find a skill")}<input type="search" id="trust-search" autocomplete="off"></label>
        <label>{t("Kết quả","Status")}<select id="trust-filter"><option value="">{t("Tất cả","All statuses")}</option>{filters}</select></label></div>
        <p role="status" id="trust-count">{len(entries)} skills</p>"""
        body += "".join(row_html(sid, row, prefix, en, flagship_set=flagship_set) for sid, row in sorted(entries.items()))
        page = output / route / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        title_vi = "VAS Trust — Báo cáo quét rủi ro skill"
        title_en = "VAS Trust — Static skill risk reports"
        desc_vi = "Xem báo cáo quét tĩnh SkillSpector, mức độ cảnh báo và giới hạn phân tích của từng skill trong VAS trước khi cài vào agent."
        desc_en = "Explore static SkillSpector reports for VAS skills, including risk scores, severity, limitations and installation file fingerprints."
        active_title = title_en if en else title_vi
        active_desc = desc_en if en else desc_vi
        canonical_url = PRIMARY_ORIGIN + route
        web_schema = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": active_title,
            "url": canonical_url,
            "inLanguage": t("vi", "en"),
            "description": active_desc,
        }
        dataset_schema = {
            "@context": "https://schema.org",
            "@type": "Dataset",
            "name": active_title,
            "description": active_desc,
            "url": canonical_url,
            "inLanguage": t("vi", "en"),
            "isAccessibleForFree": True,
            "license": "https://opensource.org/licenses/MIT",
            "creator": {
                "@type": "Person",
                "name": "Huy Tran",
                "url": PRIMARY_ORIGIN + ("en/" if en else "") + "blog/gioi-thieu-du-an-vas-va-tac-gia-huy-tran/",
            },
            "distribution": [
                {
                    "@type": "DataDownload",
                    "encodingFormat": "application/json",
                    "contentUrl": PRIMARY_ORIGIN + "api/trust.json",
                }
            ],
        }
        page.write_text(shell(
            depth=route.count("/"), route=route, title_vi=title_vi,
            title_en=title_en, desc_vi=desc_vi, desc_en=desc_en,
            og_path="assets/social-preview.png", json_ld_list=[web_schema, dataset_schema], body_html=body + "</article>",
            total=total, versions=versions, analytics=analytics, lang=t("vi","en"),
            hreflang_pair=tuple(PRIMARY_ORIGIN + p for p in paths), alt_lang_href=prefix + paths[1-en],
        ), encoding="utf-8")
    return paths
