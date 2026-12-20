"""Preview and update only the VAS block in an agent instructions file."""
import difflib
import hashlib
import os
from pathlib import Path
import stat
import tempfile

BEGIN = b"<!-- VAS MEMORY BEGIN -->"
END = b"<!-- VAS MEMORY END -->"
TARGETS = {"codex": "AGENTS.md", "claude": "CLAUDE.md"}


def read(path):
    """Read regular files only, without following a symlink at the leaf."""
    if path.is_symlink():
        raise ValueError(f"Refusing symlink: {path.name}")
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except FileNotFoundError:
        return None
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError(f"Expected a regular file: {path.name}")
        return stream.read()


def write(path, data, mode=0o600, *, expected=None):
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.chmod(temp, mode)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if read(path) != expected:
            raise ValueError(f"{path.name} changed before write")
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def replace_block(before, content):
    original = before or b""
    block = BEGIN + b"\n" + content + END
    if BEGIN not in original and END not in original:
        separator = b"" if not original or original.endswith(b"\n") else b"\n"
        return original + separator + block + b"\n"
    if original.count(BEGIN) != 1 or original.count(END) != 1:
        raise ValueError("Malformed VAS Memory markers")
    start, end = original.index(BEGIN), original.index(END)
    if start >= end or (start and original[start-1:start] != b"\n"):
        raise ValueError("Malformed VAS Memory block")
    suffix = original[end + len(END):]
    if suffix and not suffix.startswith((b"\n", b"\r\n")):
        raise ValueError("Malformed VAS Memory end marker")
    return original[:start] + block + suffix


def fingerprint(*parts):
    sha = hashlib.sha256()
    for part in parts:
        sha.update(b"-" if part is None else str(len(part)).encode() + b":" + part)
    return sha.hexdigest()


def diff(before, after, name):
    return "".join(difflib.unified_diff(
        (before or b"").decode().splitlines(keepends=True),
        after.decode().splitlines(keepends=True), name, name + " (proposed)",
    ))
