"""Capture a first answer per brief. Never execute or publish the returned code here."""
import argparse
from datetime import datetime, timezone
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import time

from site_builder.remix_data import WORKFLOWS

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ("claude", "codex", "antigravity")
LOCAL = "qwen2.5-coder-3b-instruct"
GOOGLE = "gemini-4-carbon-low"
TIMEOUT = 240


def cases():
    for slug in WORKFLOWS:
        for agent in AGENTS:
            yield slug, agent


@lru_cache(maxsize=1)
def descriptions():
    return {s["id"]: s["description"] for s in json.loads((ROOT / "skills_index.json").read_text())}


def brief(slug):
    task = WORKFLOWS[slug]
    hints = "\n".join(f"- {sid}: {descriptions()[sid]}" for sid in task["skills"])
    contract = "Return a single complete self-contained HTML file with inline CSS and JS."
    if slug == "manim":
        contract = "Return only the Python source for sine.py. Use Manim Community 0.19 or later."
    elif slug == "video-creator":
        contract = ("Return only a bash script render.sh using local ffmpeg and a heredoc for draft.srt. "
                    "Inputs are silent 960x540 24fps MP4s, four seconds each. "
                    "footage/1.mp4 = Da Lat before dawn, footage/2.mp4 = Langbiang pines, "
                    "footage/3.mp4 = sunrise. Use those full clips in order. No downloads.")
    return ("VAS Arena. One-shot source generation. No tools, file access, network or follow-up.\n"
            "Shared skill descriptions (context only):\n" + hints + "\nRemix brief:\n" +
            task["en"]["prompt"] + "\nSubmission contract overrides delivery and testing instructions: " +
            contract + " The evaluator will run tests separately. No claims of testing. "
            "Respond with source only, no prose or markdown. Keep it concise (aim for under 1500 tokens).")


def capture(agent, slug, output):
    out = output / agent / slug
    out.mkdir(parents=True, exist_ok=False)
    prompt = brief(slug)
    (out / "prompt.txt").write_text(prompt)
    env = {k: os.environ[k] for k in ("HOME", "PATH", "TMPDIR", "LANG", "USER") if k in os.environ}
    if agent == "claude":
        env.update(ANTHROPIC_BASE_URL="http://127.0.0.1:18891", ANTHROPIC_AUTH_TOKEN="local-only",
                   CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", DISABLE_AUTOUPDATER="1",
                   NO_PROXY="127.0.0.1,localhost", HTTPS_PROXY="http://127.0.0.1:1",
                   CLAUDE_CONFIG_DIR=str(out / "client"))
        cmd = ["claude", "--bare", "-p", "--model", LOCAL, "--tools", "", "--no-session-persistence",
               "--output-format", "json", prompt]
    elif agent == "codex":
        login = subprocess.run(["codex","login","status"], env=env, capture_output=True, text=True, check=True)
        if "Logged in using ChatGPT" not in login.stderr + login.stdout:
            raise RuntimeError("This runner requires a ChatGPT login")
        cmd = ["codex", "exec", "--ignore-user-config", "--skip-git-repo-check", "--no-subagents",
               "--ephemeral", "--sandbox", "read-only", "--color", "never",
               "-c", 'model_reasoning_effort="low"', "-o", str(out / "answer.txt"), prompt]
    elif agent == "antigravity":
        cmd = ["agy", "--settings", '{"useG1Credits":false}', "--model", GOOGLE, "--mode", "plan",
               "--sandbox", "--output-format", "json", "-p", prompt]
    else:
        raise ValueError("Unknown agent")
    with TemporaryDirectory(prefix="vas-trial-") as cwd:
        started = datetime.now(timezone.utc).isoformat(timespec="seconds")
        start = time.monotonic()
        with (out / "stdout").open("w") as stdout, (out / "stderr").open("w") as stderr:
            try:
                code = subprocess.run(cmd, env=env, cwd=cwd, stdin=subprocess.DEVNULL,
                                      stdout=stdout, stderr=stderr, timeout=TIMEOUT).returncode
            except subprocess.TimeoutExpired:
                code = 124
        elapsed = round(time.monotonic() - start, 2)
    if not code and agent != "codex":
        result = json.loads((out / "stdout").read_text())
        if result.get("is_error") or result.get("status", "SUCCESS") != "SUCCESS":
            code = 1
        else:
            (out / "answer.txt").write_text(result["response" if agent == "antigravity" else "result"])
    receipt = dict(agent=agent, workflow=slug, started=started, seconds=elapsed, exit_code=code,
                   prompt_sha256=sha256(prompt.encode()).hexdigest())
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2))
    print(agent, slug, elapsed, code, flush=True)
    return code


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", choices=AGENTS)
    parser.add_argument("output", type=Path)
    parser.add_argument("tasks", nargs="*")
    args = parser.parse_args()
    dest = args.output.resolve()
    if dest.is_relative_to(ROOT):
        parser.error("Use a new directory outside the repository for private CLI logs")
    timed_out = []
    for task_id in args.tasks or WORKFLOWS:
        if task_id not in WORKFLOWS:
            parser.error("Unknown task")
        status = capture(args.agent, task_id, dest)
        if status == 124:
            timed_out.append(task_id)
        elif status:
            raise SystemExit("Stopped. Inspect the private CLI log before proceeding.")
    if timed_out:
        raise SystemExit("Timed out: " + ", ".join(timed_out))
