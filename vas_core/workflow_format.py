"""Validate the same portable workflow data as docs/workflow-format.js. No I/O."""
import re

TARGETS = ("antigravity", "codex", "claude", "cursor", "windsurf", "cline", "copilot", "all")


def _text(value, limit):
    return isinstance(value, str) and value.strip() and "\0" not in value and len(value) <= limit


def validate(flow, skills):
    """Pass a set of canonical catalog IDs, never IDs taken from an import."""
    if (not isinstance(flow, dict)
            or set(flow) != {"schema", "version", "title", "language", "target", "steps"}
            or flow["schema"] != "vas-workflow" or isinstance(flow["version"], bool)
            or flow["version"] != 1 or not _text(flow["title"], 160)
            or flow["language"] not in ("vi", "en") or flow["target"] not in TARGETS
            or not isinstance(flow["steps"], list) or not 1 <= len(flow["steps"]) <= 24):
        raise ValueError("Invalid workflow")
    used = set()
    for step in flow["steps"]:
        if (not isinstance(step, dict) or set(step) != {"skill", "task"}
                or not _text(step["task"], 1200) or not isinstance(step["skill"], str)
                or not re.fullmatch(r"\w[\w.-]*(?:/\w[\w.-]*)*", step["skill"], re.ASCII)
                or step["skill"] not in skills or step["skill"] in used):
            raise ValueError("Invalid workflow step")
        used.add(step["skill"])
    return flow
