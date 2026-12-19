"""Parse runbook frontmatter and merge curated catalog metadata."""
import re


def quoted_description(lines, start, value):
    """Read a YAML flow-quoted description without adding a YAML dependency."""
    quote, raw, index = value[0], [], start
    line, position = value[1:], 0
    while True:
        join_next = False
        while position < len(line):
            char = line[position]
            if char == quote:
                if quote == "'" and line[position:position + 2] == "''":
                    raw.append("''")
                    position += 2
                    continue
                text = re.sub(r"[ \t]*\n(?:[ \t]*\n)*[ \t]*",
                              lambda match: " " if match[0].count("\n") == 1 else "\n" * (match[0].count("\n") - 1),
                              "".join(raw))
                if quote == "'":
                    return text.replace("''", "'").strip(), index
                escapes = {"0": "\0", "a": "\a", "b": "\b", "t": "\t", "n": "\n", "v": "\v",
                           "f": "\f", "r": "\r", "e": "\x1b", " ": " ", '"': '"', "/": "/",
                           "\\": "\\", "N": "\x85", "_": "\xa0", "L": "\u2028", "P": "\u2029"}

                def unescape(match):
                    code = match[0][1:]
                    if code[0] in "xuU":
                        return chr(int(code[1:], 16))
                    if code not in escapes:
                        raise ValueError(f"Invalid quoted description escape: {match[0]}")
                    return escapes[code]

                return re.sub(r'\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|.)',
                              unescape, text).strip(), index
            if quote == '"' and char == "\\":
                if position + 1 == len(line):
                    join_next = True
                    position += 1
                else:
                    raw.append(line[position:position + 2])
                    position += 2
            else:
                raw.append(char)
                position += 1
        index += 1
        if index >= len(lines) or (lines[index] and not lines[index][0].isspace() and not lines[index].startswith(quote)):
            raise ValueError("Unterminated quoted description")
        if not join_next:
            raw.append("\n")
        line, position = lines[index].strip(), 0


def parse_skill(skill_md_path, skill_id, catalog_by_key, overrides, root):
    base_id = skill_id.split("/")[-1]
    source_meta = catalog_by_key.get(skill_id) or catalog_by_key.get(base_id) or {}
    rel_path = str(skill_md_path.parent.relative_to(root))

    name = skill_id
    description = source_meta.get("description", "")
    category = "general"
    tags = list(source_meta.get("tags", []))
    risk = source_meta.get("risk")
    canonical_id = source_meta.get("canonical_id", base_id)
    provenance_fields = (
        "source", "source_repo", "author", "license", "license_source",
        "source_revision", "source_path",
    )
    provenance = {
        key: source_meta[key]
        for key in provenance_fields
        if isinstance(source_meta.get(key), str) and source_meta[key]
    }

    fm_cat = None
    try:
        with open(skill_md_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read(8192)

        match = re.search(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
        if match:
            fm_text = match.group(1)
            lines = fm_text.splitlines()
            i = 0
            while i < len(lines):
                line = lines[i]
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    i += 1
                    continue

                if line.startswith("name:"):
                    name = line.split(":", 1)[1].strip().strip('"\'')
                elif line.startswith("category:"):
                    fm_cat = line.split(":", 1)[1].strip().strip('"\'')
                elif line.startswith("risk:"):
                    risk = line.split(":", 1)[1].strip().strip('"\'')
                elif line.partition(":")[0] in provenance_fields:
                    key, _, value = line.partition(":")
                    provenance[key] = value.strip().strip('"\'')
                elif line.startswith("description:"):
                    val = line.split(":", 1)[1].strip()
                    if val in (">-", ">", "|", "|-") or not val:
                        desc_lines = []
                        i += 1
                        while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                            if lines[i].strip():
                                desc_lines.append(lines[i].strip())
                            i += 1
                        description = " ".join(desc_lines)
                        continue
                    elif val.startswith(("'", '"')):
                        parsed, last = quoted_description(lines, i, val)
                        # Preserve existing single-line metadata while fixing flow folding.
                        description = parsed if last > i else val.strip('"\'')
                        i = last
                    else:
                        description = val.strip('"\'')
                elif line.startswith("tags:"):
                    val = line.split(":", 1)[1].strip()
                    if val.startswith("[") and val.endswith("]"):
                        tags = [t.strip().strip('"\'') for t in val[1:-1].split(",") if t.strip()]
                    else:
                        tag_lines = []
                        i += 1
                        while i < len(lines) and lines[i].startswith("  "):
                            t_stripped = lines[i].strip()
                            if t_stripped.startswith("- "):
                                tag_lines.append(t_stripped[2:].strip().strip('"\''))
                            i += 1
                        tags = tag_lines
                        continue
                i += 1
    except Exception:
        pass

    if not isinstance(risk, str) or not risk.strip():
        risk = "unknown"
    directory = skill_md_path.parent
    if (directory / "scripts").is_dir():
        provenance["has_scripts"] = True
    # Point to local evidence, without inferring rights from the repo license.
    if not provenance.get("license"):
        for filename in ("LICENSE", "LICENSE.txt", "LICENSE.md"):
            path = directory / filename
            if path.is_file() and not path.is_symlink():
                provenance["license_source"] = f"{rel_path}/{filename}"
                break

    # Category hierarchy:
    # 1. Maintainer override
    # 2. Curated catalog.json
    # 3. Explicit frontmatter (not default "general")
    # 4. Fallback to "general"
    final_cat = (
        overrides.get(skill_id)
        or overrides.get(base_id)
        or (source_meta.get("category") if source_meta.get("category") else None)
        or (fm_cat if fm_cat and fm_cat != "general" else None)
        or "general"
    )

    return {
        "id": skill_id,
        "canonical_id": canonical_id,
        "name": name or skill_id,
        "path": rel_path,
        "description": description or "No description available",
        "category": final_cat,
        "tags": tags,
        "risk": risk,
        **provenance,
    }
