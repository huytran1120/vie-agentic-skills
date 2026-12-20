"""Local, explicitly approved project and personal rules."""
import base64
from datetime import date
import json
from pathlib import Path
import re

from . import memory_sync as sync
from .transactions import destination_lock
from .workflow_format import TARGETS, validate

RULE_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")


def register(subparsers):
    parser = subparsers.add_parser("memory", help="Manage approved local context")
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("list", "add", "disable", "preview", "export", "sync", "undo", "import", "signals"):
        cmd = actions.add_parser(name)
        cmd.add_argument("--project", default=".")
        cmd.add_argument("--store", type=Path)
        if name in ("add", "disable"):
            cmd.add_argument("id")
            cmd.add_argument("--personal", action="store_true")
        if name == "add":
            cmd.add_argument("--text", required=True)
            cmd.add_argument("--source", required=True, help="Short label, such as team-review")
            cmd.add_argument("--task")
            cmd.add_argument("--expires", type=date.fromisoformat)
            cmd.add_argument("--priority", type=int, default=0)
        if name in ("preview", "export", "sync", "undo"):
            cmd.add_argument("--target", default="codex",
                             choices=tuple(sync.TARGETS) if name in ("sync", "undo") else TARGETS)
            if name != "undo":
                cmd.add_argument("--workflow", type=Path)
                cmd.add_argument("--task")
                cmd.add_argument("--select", action="append", default=[])
                cmd.add_argument("--omit", action="append", default=[])
        if name == "export":
            cmd.add_argument("--output", required=True, type=Path)
            cmd.add_argument("--format", choices=("markdown", "json"), default="markdown")
        if name == "sync":
            choice = cmd.add_mutually_exclusive_group()
            choice.add_argument("--dry-run", action="store_true")
            choice.add_argument("--apply", metavar="PREVIEW_TOKEN")
        if name == "import":
            cmd.add_argument("input", type=Path)
            cmd.add_argument("--approve", action="append", default=[])
            cmd.add_argument("--token")
        cmd.set_defaults(func=run)


def checked_rule(rule):
    fields = {"id", "text", "source", "task", "approved", "expires", "priority", "active"}
    if not isinstance(rule, dict) or set(rule) != fields:
        raise ValueError("Invalid rule fields")
    for key, pattern in (("id", RULE_ID), ("source", RULE_ID), ("task", re.compile(r"[a-z0-9][a-z0-9-]*(?:/[a-z0-9][a-z0-9-]*)*"))):
        value = rule[key]
        if key == "task" and value is None:
            continue
        if not isinstance(value, str) or not pattern.fullmatch(value):
            raise ValueError(f"Invalid rule {key}")
    text = rule["text"]
    if (not isinstance(text, str) or not text.strip() or len(text) > 4000
            or any(ord(c) < 32 and c not in "\n\t" for c in text)
            or sync.BEGIN.decode() in text or sync.END.decode() in text):
        raise ValueError("Invalid rule text")
    if type(rule["active"]) is not bool or type(rule["priority"]) is not int:
        raise ValueError("Invalid rule state")
    date.fromisoformat(str(rule["approved"]))
    if rule["expires"] is not None:
        date.fromisoformat(str(rule["expires"]))
    return rule


def select_rules(personal, project, tasks, selected, omitted, today):
    grouped = {}
    for scope, rules in (("project", project), ("personal", personal)):
        for rule in rules.values():
            if not rule["active"] or (rule["expires"] and rule["expires"] < today):
                continue
            if rule["task"] and rule["task"] not in tasks:
                continue
            key = f"{scope}:{rule['id']}"
            if key not in omitted:
                grouped.setdefault(rule["id"], []).append((key, rule))
    available = {key for group in grouped.values() for key, _ in group}
    if set(selected) - available:
        raise ValueError("Selection contains an unavailable rule")
    chosen = []
    for group in grouped.values():
        if selected:
            group = [item for item in group if item[0] in selected]
        if not group:
            continue
        if len({rule["text"] for _, rule in group}) > 1:
            details = "\n".join(f"  {key} ({rule['source']}): {rule['text']}" for key, rule in group)
            raise ValueError("Conflicting rules. Use --select or --omit:\n" + details)
        chosen.append(group[0])
    chosen.sort(key=lambda item: (not item[0].startswith("project:"), not bool(item[1]["task"]),
                                  -item[1]["priority"], item[0]))
    return chosen if selected else chosen[:5]


def catalog():
    index = Path(__file__).resolve().parents[1] / "skills_index.json"
    return {row["id"] for row in json.loads(index.read_bytes())}


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def refresh(args, state, project_key, today):
    project = state["projects"].get(project_key, {})
    tasks = {args.task}
    if args.workflow:
        flow = validate(json.loads(sync.read(args.workflow) or b"null"), catalog())
        tasks.update(step["skill"] for step in flow["steps"])
    return select_rules(state["personal"], project, tasks, args.select, args.omit, today)


def markdown(items):
    return "".join(f"- **{key}** ({rule['source']})\n"
                   + "".join(f"  {line}\n" for line in rule["text"].splitlines())
                   for key, rule in items).encode()


def run(args):
    project = Path(args.project).resolve(strict=True)
    if not project.is_dir():
        raise ValueError("--project must point to a directory")
    store = (args.store or Path.home() / ".local/share/vas/memory.json").expanduser().absolute()
    today = date.today().isoformat()
    changes = args.action in ("add", "disable") or (args.action == "import" and args.approve)
    writes = changes or args.action == "undo" or (args.action == "sync" and args.apply)
    if writes:
        if store.resolve().is_relative_to(project):
            raise ValueError("Use a memory store outside the project")
        store.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with destination_lock(store.parent):
            execute(args, project, store, today)
    else:
        execute(args, project, store, today)


def execute(args, project, store, today):
    if args.action == "signals":
        from .doctor import detect
        issues = []
        for (label, skill, _), evidence in detect(project, issues).items():
            print(f"{label} [{skill}]: {', '.join(evidence)}")
        for issue in issues:
            print(issue)
        return
    previous = sync.read(store)
    state = json.loads(previous) if previous is not None else {
        "version": 1, "personal": {}, "projects": {}, "undo": {},
    }
    if not isinstance(state, dict) or state.get("version") != 1:
        raise ValueError("Unsupported memory store")
    project_key = str(project)
    rules = state["projects"].get(project_key, {})
    action = args.action
    if action == "list":
        for scope, entries in (("project", rules), ("personal", state["personal"])):
            for rule in entries.values():
                print(f"{scope}:{rule['id']} [{rule['source']}] "
                      f"{'active' if rule['active'] else 'disabled'} "
                      f"expires={rule['expires'] or '-'}: {rule['text']}")
        return
    if action in ("add", "disable", "import"):
        update_rules(args, state, project_key, today)
        if action != "import" or args.approve:
            sync.write(store, encode(state), expected=previous)
        return
    if action == "undo":
        restore(args, state, project, store, previous)
        return
    items = refresh(args, state, project_key, today)
    content = markdown(items)
    if action == "preview":
        for key, rule in items:
            reason = f"task {rule['task']}" if rule["task"] else "all tasks"
            print(f"{key} | {reason} | priority {rule['priority']} | {rule['source']}")
        print(content.decode(), end="")
    elif action == "export":
        if args.output.resolve() == store.resolve():
            raise ValueError("Output must differ from memory store")
        data = content if args.format == "markdown" else encode(
            {"schema": "vas-context", "version": 1, "rules": [rule for _, rule in items]})
        sync.write(args.output, data)
    else:
        synchronize(args, state, project, store, previous, content)


def update_rules(args, state, project_key, today):
    action = args.action
    if action == "import":
        raw = sync.read(args.input)
        packet = json.loads(raw or b"null")
        if (not isinstance(packet, dict) or packet.get("schema") != "vas-context"
                or packet.get("version") != 1 or not isinstance(packet.get("rules"), list)):
            raise ValueError("Invalid context bundle")
        proposals = {}
        for item in packet["rules"]:
            rule = checked_rule(item)
            if rule["id"] in proposals:
                raise ValueError("Duplicate imported rule ID")
            proposals[rule["id"]] = rule
        rules = state["projects"].setdefault(project_key, {})
        token = sync.fingerprint(project_key.encode(), raw, encode(rules))
        if not args.approve:
            for rid, rule in proposals.items():
                print(sync.diff(encode(rules[rid]) if rid in rules else None, encode(rule), rid))
            print(f"Review token: {token}")
            return
        if args.token != token or set(args.approve) - proposals.keys():
            raise ValueError("Preview again and approve the desired rule IDs with --token")
        for rid in args.approve:
            rules[rid] = {**proposals[rid], "approved": today}
        return
    rules = state["personal"] if args.personal else state["projects"].setdefault(project_key, {})
    if action == "disable":
        if args.id not in rules:
            raise ValueError("Unknown rule ID")
        rules[args.id]["active"] = False
        return
    rule = checked_rule({"id": args.id, "text": args.text, "source": args.source,
                         "task": args.task, "priority": args.priority, "active": True,
                         "approved": today, "expires": args.expires.isoformat() if args.expires else None})
    rules[args.id] = rule


def synchronize(args, state, project, store, previous, content):
    dest = project / sync.TARGETS[args.target]
    if dest.resolve() == store.resolve():
        raise ValueError("Agent file and memory store must be different")
    before = sync.read(dest)
    if not content and (before is None or sync.BEGIN not in before):
        print("No change")
        return
    after = sync.replace_block(before, content)
    if after == before:
        print("No change")
        return
    token = sync.fingerprint(str(dest).encode(), before, after)
    if not args.apply:
        print(sync.diff(before, after, dest.name), end="")
        print(f"Preview token: {token}")
        return
    if token != args.apply:
        raise ValueError("Preview no longer matches. Run memory sync again.")
    mode = dest.stat().st_mode & 0o777 if before is not None else 0o600
    state["undo"].setdefault(str(project), {})[args.target] = {
        "before": base64.b64encode(before).decode() if before is not None else None,
        "after": sync.fingerprint(after), "mode": mode,
    }
    saved = encode(state)
    sync.write(store, saved, expected=previous)
    try:
        sync.write(dest, after, mode, expected=before)
    except (OSError, ValueError):
        if previous is None:
            if sync.read(store) == saved:
                store.unlink()
        else:
            sync.write(store, previous, expected=saved)
        raise
    print(f"Updated {dest.name}")


def restore(args, state, project, store, previous):
    history = state["undo"].get(str(project), {})
    record = history.get(args.target)
    if not record:
        raise ValueError("No backup for this project and target")
    dest = project / sync.TARGETS[args.target]
    current = sync.read(dest)
    if current is None or sync.fingerprint(current) != record["after"]:
        raise ValueError("Agent file changed since sync. Backup retained.")
    if record["before"] is None:
        if sync.read(dest) != current:
            raise ValueError("Agent file changed before undo")
        dest.unlink()
    else:
        sync.write(dest, base64.b64decode(record["before"]), record["mode"], expected=current)
    del history[args.target]
    sync.write(store, encode(state), expected=previous)
    print(f"Restored {dest.name}")
