"""Harness² adapter for deterministic, precomputed validator observations."""
import json
from pathlib import Path

from harness2.core import tree
from harness2.core.proposer import Proposer, Reply
from harness2.core.schedule import run_domain
from harness2.core.spec import BenchPrompts, BenchSpec, ChannelSpec
from harness2.demo import DemoAdapter
from harness2.substrate.opencode import OpencodeSubstrate

from cases import TRAIN, HOLDOUT, MUTATIONS, RULES, SKILL, benchmark, prepare, score

FILE = "skills/vas-blog-writer/SKILL.md"
BASE = (SKILL / "SKILL.md").read_text()


def rules(path):
    text = path.read_text()
    return {name for name, sentence in RULES.items() if "- " + sentence in text.splitlines()}


def render(selected):
    return BASE.rstrip() + "\n\n## Kiểm tra trước khi xuất bản\n\n" + "".join(
        f"- {text}\n" for key, text in RULES.items() if key in selected)


def observation(path):
    return json.loads(path.read_text().strip().splitlines()[-1])


def rank(row):
    return len(row["false_alarms"]), -row["passed"], len(row["rules"])


class Writer(DemoAdapter):
    """Reuse only the local file conventions of Google's demo, never its ledger task."""

    def __init__(self, root):
        self.root = root
        self.substrate = OpencodeSubstrate()
        channel = ChannelSpec("opencode", "local/deterministic")
        self.spec = BenchSpec(name="writer", runs_root=root / "runs",
                              install_mode="workspace_config",
                              prompts=BenchPrompts(work="check bilingual VAS blog pages"),
                              channels={"proposer": channel, "selector": channel})
        surface = self.substrate.surface()
        base = dict.fromkeys(surface.always_on, "")
        base["systemprompt.md"] = "Load vas-blog-writer for bilingual HTML checks.\n"
        base[FILE] = BASE
        tree.write_tree(surface, base, self.base_harness(), stubs=False)
        self.samples = {}
        for i, (slug, repo) in enumerate(TRAIN.items(), 1):
            task = f"{i}-{slug}"
            faults = ["language", "anchor", "canonical"] if i == 1 else [*RULES, "canonical"]
            self.samples[task] = prepare(slug, repo, faults)
            self.task_files(task).mkdir(parents=True)
            (self.task_files(task) / "article.txt").write_text(slug)

    def tasks(self, split="all"):
        return list(self.samples)

    def domain_of(self, task_id):
        return "publication"

    def task_prompt(self, task_id):
        return "Reduce missed HTML defects without rejecting valid VI/EN pages."

    def validate_tree(self, harness):
        if FILE not in harness or not harness[FILE].startswith(BASE.rstrip()):
            raise ValueError("Original writer instructions must be retained")

    def execute(self, task_id, harness_dir, run_id, *, timeout=None):
        policy = rules((harness_dir or self.base_harness()) / FILE)
        row = score(self.samples[task_id], policy)
        answer = json.dumps(dict(row, rules=sorted(policy)))
        folder = self.root / "executions" / run_id
        folder.mkdir(parents=True)
        (folder / "answer.txt").write_text(answer)
        (folder / "trajectory.md").write_text("[ACTION] Replay checker observations\n" + answer)
        return folder


class Editor(Proposer):
    def call(self, mission, context_dir, label, **kwargs):
        ctx = Path(context_dir)
        workspace = None
        if label.startswith("select."):
            choice = min(sorted((ctx / "candidates").glob("*.md")),
                         key=lambda p: rank(observation(p)))
            text = f"<why>Minimize false alarms, then misses and rule count.</why>\n```choice\n{choice.stem}\n```"
        elif label.startswith("experience."):
            selected = rules(ctx / "harness" / FILE)
            base = observation(ctx / "deliverables/base1/answer.txt")
            probes = [observation(path) for path in (ctx / "pool").glob("*/produced.md")]
            adopted = next(row for row in probes if set(row["rules"]) == selected)
            if rank(adopted) >= rank(base):
                text = "NO_ENTRY"
            else:
                contrast = f'{base["passed"]} to {adopted["passed"]} of {base["cases"]}'
                text = (f"<edits>\ncomponent: {FILE}\nchange: add {sorted(selected)}\n"
                        f"observed: {contrast}\nverdict: helped\n</edits>\n"
                        "<experience>\ncue: VAS bilingual review\n"
                        f"lesson: Check {sorted(selected)}.\nevidence: {contrast} correct decisions\n"
                        "confidence: limited to synthetic HTML defects\n</experience>")
        else:
            workspace = ctx / "harness"
            selected = rules(workspace / FILE)
            for prior in (ctx / "library/harnesses").glob("*/harness/" + FILE):
                selected.update(rules(prior))
            if label.startswith(("inv", "dom")):
                candidates = [key for key in RULES if key not in selected]
                if candidates:
                    selected.add(candidates[0 if label.startswith("inv") else -1])
            else:
                base = observation(ctx / "deliverables/base1/answer.txt")
                for path in (ctx / "pool").glob("*/produced.md"):
                    row = observation(path)
                    if rank(row) < rank(base):
                        selected.update(row["rules"])
            (workspace / FILE).write_text(render(selected))
            text = f"<notes>Trial checklist: {sorted(selected)}</notes>"
        reply = Reply(label=label, text=text, ok=True, attempts=1, workspace=workspace)
        self._calls.append(reply)
        return reply


def run(root):
    adapter = Writer(root)
    report = run_domain("publication", adapter.tasks(), 2, adapter=adapter,
                        prop=Editor(adapter.spec.channels["proposer"]),
                        runs_root=adapter.spec.runs_root, library_root=root / "library",
                        modes=("agg", "seq"))
    if report["failed"] or report["done"] != len(TRAIN):
        raise RuntimeError(report)
    policies = {}
    report["training"] = {}
    for mode in ("agg", "seq"):
        report["training"][mode] = {}
        for task in adapter.tasks():
            run = root / "runs" / f"writer-oc-{mode}2" / task
            selection = json.loads((run / "selection" / f"{mode}2/selection.json").read_text())
            if not selection["ok"] or selection["fallback"]:
                raise RuntimeError(selection)
            chosen = observation(Path(selection["chosen_run_dir"]) / "answer.txt")
            base = score(adapter.samples[task], [])
            # A tie gives no evidence for expanding the writer checklist.
            policies[mode] = sorted(chosen["rules"]) if rank(chosen) < rank(dict(base, rules=[])) else []
            report["training"][mode][task] = {
                "base": score(adapter.samples[task], []),
                "selected": score(adapter.samples[task], policies[mode]),
                "rules": policies[mode],
            }
    report["policies"] = policies
    report["executions"] = len(list((root / "executions").rglob("answer.txt")))
    # No held-out article enters the proposer, library or selection process.
    tests = {slug: prepare(slug, repo, MUTATIONS) for slug, repo in HOLDOUT.items()}
    report["holdout"] = {name: {slug: score(samples, keys) for slug, samples in tests.items()}
                         for name, keys in {"base": [], **policies}.items()}
    report["preview"] = benchmark()
    report["candidate_mode"] = "agg"
    return report, render(policies["agg"]) if policies["agg"] else BASE
