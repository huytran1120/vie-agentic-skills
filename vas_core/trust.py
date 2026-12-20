"""Shared Trust report identity. URL and publication SHA changes do not change a skill."""
from hashlib import sha256
from pathlib import Path
import json

VERSION = "2.14.0"


def digest(files):
    entries = sorted((f["path"], f["sha256"], f["executable"]) for f in files)
    return sha256(json.dumps(entries, separators=(",", ":")).encode()).hexdigest()


def load(root):
    path = root / "data/trust.json"
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or data.get("scanner") != VERSION:
        raise ValueError("Unsupported Trust report")
    return data["skills"]


def status(item):
    if item["recommendation"] == "DO_NOT_INSTALL":
        return "hold"
    if item["coverage"] not in ("complete", "complete_with_caveats"):
        return "partial"
    if item["findings"] or item["recommendation"] != "SAFE":
        return "review"
    return "caveats" if item["coverage"] != "complete" or item["limits"] else "scanned"


def current(item, fingerprint):
    if not item:
        return {"status": "unscanned"}
    if fingerprint != item["digest"]:
        return {"status": "stale"}
    return {**item, "status": status(item)}


def installed_digest(folder):
    files = []
    for path in folder.rglob("*"):
        if path.is_symlink():
            return None
        if path.is_dir():
            continue
        if not path.is_file():
            return None
        with path.open("rb") as source:
            checksum = sha256()
            for block in iter(lambda: source.read(1024 * 1024), b""):
                checksum.update(block)
        files.append({"path": path.relative_to(folder).as_posix(), "sha256": checksum.hexdigest(),
                      "executable": bool(path.stat().st_mode & 0o111)})
    return digest(files)


LABELS = {
    "hold": ("Scanner advises against installation", "Công cụ khuyến cáo không cài"),
    "partial": ("Incomplete scan", "Quét chưa đủ"),
    "review": ("Review findings", "Cần xem xét"),
    "caveats": ("Scanned with limitations", "Đã quét, có giới hạn"),
    "scanned": ("Static scan", "Đã quét tĩnh"),
    "stale": ("Rescan needed", "Cần quét lại"),
    "unscanned": ("Not scanned", "Chưa quét"),
}
