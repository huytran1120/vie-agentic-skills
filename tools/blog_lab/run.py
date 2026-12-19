"""Run the pinned Google Harness² engine against the VAS blog checker locally."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PIN = "6868817518876de8fd170c6a8354daca273b6191"


def offline(event, args):
    if event.startswith(("socket.connect", "socket.getaddrinfo", "socket.sendto",
                         "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn")):
        raise RuntimeError(f"Local benchmark blocked {event}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New directory outside VAS")
    args = parser.parse_args()
    if sys.version_info[:2] not in ((3, 12), (3, 13)) or not sys.flags.isolated:
        parser.error("Use python3.12 or python3.13 with -I -B")
    here = Path(__file__).resolve().parent
    output = args.output.resolve()
    if output.is_relative_to(here.parents[1]) or output.exists():
        parser.error("Choose a new directory outside the project")
    # Read tracked files from the exact Git object, never import working-tree overrides.
    os.environ.clear()
    os.environ.update(PATH=os.defpath, LANG="en_US.UTF-8", GIT_NO_LAZY_FETCH="1")
    git = ["git", "-C", str(args.upstream.resolve())]
    if subprocess.check_output(git + ["rev-parse", "HEAD"], text=True).strip() != PIN:
        parser.error(f"Expected Harness² revision {PIN}")
    with tempfile.TemporaryDirectory() as tmp:
        import tarfile
        archive = Path(tmp) / "engine.tar"
        subprocess.run(git + ["archive", "-o", str(archive), PIN, "harness2"], check=True)
        with tarfile.open(archive) as source:
            source.extractall(tmp, filter="data")
        os.environ["HOME"] = tmp
        sys.addaudithook(offline)
        sys.path[:0] = [str(here), tmp]
        from experiment import run
        from cases import SKILL
        output.mkdir(parents=True)
        result, candidate = run(output)
        original = (SKILL / "SKILL.md").read_text()
        result.update(harness2=PIN, python=sys.version.split()[0],
                      checker_sha256=hashlib.sha256((SKILL / "scripts/check_article.py").read_bytes()).hexdigest())
        patch = difflib.unified_diff(original.splitlines(True), candidate.splitlines(True),
                                     fromfile="original/SKILL.md", tofile="candidate/SKILL.md")
        (output / "candidate.diff").write_text("".join(patch))
        (output / "report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
        print(output / "report.json")


if __name__ == "__main__":
    main()
