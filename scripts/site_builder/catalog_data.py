"""Separate the fields needed by search from full runbook provenance."""
import json


def publish_catalog_data(output):
    source = output / "skills.meta.json"
    if not source.exists():
        return
    metadata = json.loads(source.read_text(encoding="utf-8"))
    summaries = json.loads((output / "skills.min.json").read_text(encoding="utf-8"))
    if {s["id"] for s in summaries} != set(metadata):
        raise ValueError("Mismatched catalog data")
    directory = output / "catalog-data"
    directory.mkdir()
    search = {}
    # Ordinal striping balances directories with many related skills.
    chunks = [{} for _ in range(64)]
    for index, skill in enumerate(summaries):
        sid = skill["id"]
        row = metadata[sid]
        chunks[index % len(chunks)][sid] = row
        prefix = skill["description"].removesuffix("…")
        tail = row["description"].removeprefix(prefix)
        if prefix + tail != row["description"]:
            raise ValueError(f"Invalid summary for {sid}")
        search[sid] = [tail, row.get("source"), row.get("source_repo"), row.get("author"), row.get("license")]
    for name, rows in [("search", search), *enumerate(chunks)]:
        (directory / f"{name}.json").write_text(
            json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )
