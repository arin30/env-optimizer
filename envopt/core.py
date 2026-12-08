import os
import re
import shutil
import stat
import subprocess
import time
from dataclasses import dataclass

HOME = os.path.expanduser("~")
WIN = os.name == "nt"
LOCAL = os.environ.get("LOCALAPPDATA") or os.path.join(HOME, "AppData", "Local")
ROAMING = os.environ.get("APPDATA") or os.path.join(HOME, "AppData", "Roaming")
REPARSE = 0x400  # FILE_ATTRIBUTE_REPARSE_POINT: symlinks and junctions on Windows


@dataclass
class Item:
    kind: str  # runtime | env | cache | artifact
    tool: str
    path: str
    version: str = ""
    source: str = ""
    size: int = 0
    status: str = "ok"  # ok | redundant | overlap | orphan | stale | system
    note: str = ""
    fix: list = None  # argv to run, ["<rmtree>"], or None = manual only
    hint: str = ""
    mtime: float = 0.0
    users: int = 0
    active: bool = False
    link: str = ""  # venv: the base interpreter dir from pyvenv.cfg


def key(p):
    return os.path.normcase(os.path.realpath(p))


def inside(child, parent):
    c, p = key(child), key(parent)
    return c == p or c.startswith(p.rstrip(os.sep) + os.sep)


def is_link(path_or_entry):
    try:
        if isinstance(path_or_entry, os.DirEntry):
            st = path_or_entry.stat(follow_symlinks=False)
        else:
            st = os.lstat(path_or_entry)
    except OSError:
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_file_attributes", 0) & REPARSE)


def foreign(exe):
    """Under WSL the Windows PATH is visible; its tools report Windows paths, so ignore them."""
    return not WIN and exe.startswith("/mnt/")


def which(name):
    exe = shutil.which(name)
    return exe if exe and not foreign(exe) else None


def run(argv, timeout=60):
    """Run a tool; return stripped stdout, or None if missing/failed."""
    exe = which(argv[0])
    if not exe:
        return None
    try:
        r = subprocess.run([exe, *argv[1:]], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def on_path(name):
    out = []
    for d in os.environ.get("PATH", "").split(os.pathsep):
        f = os.path.join(d, name + (".exe" if WIN else ""))
        # WindowsApps holds Store stubs that only open the Store
        if d and os.path.isfile(f) and "WindowsApps" not in f and not foreign(f) and f not in out:
            out.append(f)
    return out


def vt(version):
    return tuple(int(x) for x in re.findall(r"\d+", version)[:3])


def dir_size(path):
    """Bytes under path; does not follow symlinks/junctions. Hard links are counted per link."""
    total, stack = 0, [path]
    while stack:
        try:
            it = os.scandir(stack.pop())
        except OSError:
            continue
        with it:
            for e in it:
                try:
                    st = e.stat(follow_symlinks=False)
                except OSError:
                    continue
                if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & REPARSE:
                    continue
                if stat.S_ISDIR(st.st_mode):
                    stack.append(e.path)
                else:
                    total += st.st_size
    return total


def _force(fn, target):
    try:
        fn(target)
    except PermissionError:  # read-only files (go modcache, git objects)
        os.chmod(target, stat.S_IWRITE)
        fn(target)


def _unlink_link(path):
    """Remove a symlink or junction itself, never what it points to."""
    try:
        os.unlink(path)
    except OSError:
        os.rmdir(path)  # directory symlinks and junctions on Windows


def rmtree(path, progress=None):
    """Delete a folder; progress(bytes_deleted) is called while it runs."""
    p = os.path.abspath(path)
    parts = [x for x in p.replace("\\", "/").split("/") if x]
    if len(parts) < 3 or key(p) in {key(HOME), key(LOCAL), key(ROAMING)}:
        raise ValueError(f"refusing to delete shallow path {p}")
    if is_link(p):
        raise ValueError(f"refusing to delete through a link: {p}")
    done, last = 0, time.monotonic()
    stack = [(p, False)]
    while stack:
        d, emptied = stack.pop()
        if emptied:
            _force(os.rmdir, d)
            continue
        stack.append((d, True))
        with os.scandir(d) as it:
            entries = list(it)
        for e in entries:
            st = e.stat(follow_symlinks=False)
            if is_link(e):
                _unlink_link(e.path)
            elif stat.S_ISDIR(st.st_mode):
                stack.append((e.path, False))
            else:
                _force(os.unlink, e.path)
                done += st.st_size
                if progress and time.monotonic() - last > 0.2:
                    progress(done)
                    last = time.monotonic()
    if progress:
        progress(done)
    return done


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"
