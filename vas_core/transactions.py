"""Receipt validation, atomic writes, destination locks and rollback helpers."""
import errno
import json
import os
import shutil
import stat
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

MANIFEST_NAME = ".vas-manifest.json"
LOCK_NAME = ".vas.lock"


def validate_target_name(name):
    """A receipt may address one immediate child, never a traversable path."""
    if (not isinstance(name, str) or not name or name in (".", "..")
            or name.rstrip(" .").casefold() in (MANIFEST_NAME, LOCK_NAME)
            or "/" in name or "\\" in name or ":" in name
            or any(ord(char) < 32 or ord(char) == 127 for char in name)):
        raise ValueError(f"Invalid manifest target name: {name!r}")
    return name


def manifest_target(skill_id, entry):
    return validate_target_name(entry["target_name"] if "target_name" in entry else skill_id.rsplit("/", 1)[-1])


def validate_manifest(data):
    if not isinstance(data, dict):
        raise ValueError("Invalid VAS manifest: expected an object")
    for skill_id, entry in data.items():
        if not isinstance(skill_id, str) or not skill_id or not isinstance(entry, dict):
            raise ValueError("Invalid VAS manifest entry")
        manifest_target(skill_id, entry)
        if entry.get("mode") not in ("link", "copy"):
            raise ValueError(f"Invalid installation mode in manifest for {skill_id}")
    return data


def check_manifest_file(path):
    try:
        mode = path.lstat().st_mode
    except FileNotFoundError:
        return
    if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
        raise ValueError(f"Refusing non-regular or symlinked VAS manifest: {path}")


def load_manifest(dest_dir):
    """Invalid receipts fail closed instead of being mistaken for an empty ledger."""
    manifest_file = dest_dir / MANIFEST_NAME
    check_manifest_file(manifest_file)
    try:
        descriptor = os.open(manifest_file, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    except FileNotFoundError:
        return {}
    with os.fdopen(descriptor, "r", encoding="utf-8") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError(f"Refusing non-regular VAS manifest: {manifest_file}")
        return validate_manifest(json.load(stream))


def save_manifest(dest_dir, manifest_data):
    """Replace a complete, flushed receipt without following the destination file."""
    validate_manifest(manifest_data)
    manifest_file = dest_dir / MANIFEST_NAME
    check_manifest_file(manifest_file)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=dest_dir,
                                         prefix=".vas-receipt-", suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(manifest_data, stream, indent=2, ensure_ascii=False)
            stream.flush()
            os.fsync(stream.fileno())
        check_manifest_file(manifest_file)
        os.replace(temporary, manifest_file)
        temporary = None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


@contextmanager
def destination_lock(dest_dir):
    path = dest_dir / LOCK_NAME
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Refusing non-regular or symlinked VAS lock: {path}")
    descriptor = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0), 0o600)
    with os.fdopen(descriptor, "r+b", buffering=0) as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError(f"Refusing non-regular VAS lock: {path}")
        if os.name == "nt":
            import msvcrt
            stream.seek(0)
            while True:
                try:
                    msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    time.sleep(0.05)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        yield


def target_owners(manifest, target_name):
    return [key for key, entry in manifest.items() if manifest_target(key, entry) == target_name]


def temporary_slot(dest_dir, target_name, purpose):
    """Reserve a unique sibling; never remove a guessed pre-existing temp path."""
    slot = Path(tempfile.mkdtemp(prefix=f".{purpose}_{target_name}_", dir=dest_dir))
    slot.rmdir()
    return slot


def remove_installation(path):
    # The final child may be a skill symlink. Unlink it, never traverse its source.
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)
