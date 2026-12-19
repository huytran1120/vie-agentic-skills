"""Reproduce VAS Showdown 01. Read only SKILL.md, never run skill code."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ("playwright", "playwright-e2e-builder", "playwright-skill")
# One concrete example per criterion in fenced code, regardless of frequency.
CHECKS = {
    "role_selector": r"\.getByRole\(",
    "visibility_assertion": r"\.toBeVisible\(",
    "session_reuse": r"\bstorageState:",
    "failure_trace": r"\btrace:\s*['\"](?:on-first-retry|retain-on-failure)['\"]",
    "screenshot": r"\bscreenshot(?:\(|:|$)",
}


def evaluate(skill):
    lines = (ROOT / "skills" / skill / "SKILL.md").read_text().splitlines()
    fenced = False
    evidence = {}
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif fenced:
            for key, pattern in CHECKS.items():
                if re.search(pattern, line):
                    evidence.setdefault(key, {"line": number, "example": line.strip()})
    return {"skill": skill, "points": len(evidence), "possible": len(CHECKS), "evidence": evidence}


if __name__ == "__main__":
    print(json.dumps([evaluate(skill) for skill in SKILLS], indent=2, ensure_ascii=False))
