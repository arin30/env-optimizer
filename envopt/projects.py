"""Per-project dependency folders: node_modules, Python venvs, Rust target/."""
import os

from .core import Item, is_link
from .runtimes import venv_home

SKIP = {"AppData", "Library", "Windows", "Program Files", "Program Files (x86)", "ProgramData",
        "$RECYCLE.BIN", "System Volume Information", "site-packages", "__pycache__"}
ARTIFACT_NAMES = {"node_modules", "target", ".venv", "venv", "env"}


def kind_of(entry, siblings):
    if entry.name == "node_modules":
        return "node_modules"
    if entry.name == "target" and "Cargo.toml" in siblings:
        return "cargo-target"
    if os.path.isfile(os.path.join(entry.path, "pyvenv.cfg")):
        return "venv"
    return None


def project_mtime(project, entries):
    # shortcut: newest top-level entry or git index, not a full walk; good enough to spot abandoned projects
    times = []
    for e in entries:
        if e.name not in ARTIFACT_NAMES and e.name != ".git":
            try:
                times.append(e.stat(follow_symlinks=False).st_mtime)
            except OSError:
                pass
    for f in ("index", "HEAD", "FETCH_HEAD"):
        try:
            times.append(os.path.getmtime(os.path.join(project, ".git", f)))
        except OSError:
            pass
    return max(times, default=0.0)


def find_artifacts(roots, max_depth=8):
    out, stack = [], [(r, 0) for r in roots]
    while stack:
        d, depth = stack.pop()
        try:
            with os.scandir(d) as it:
                entries = list(it)
        except OSError:
            continue
        names = {e.name for e in entries}
        mtime = None
        for e in entries:
            try:
                if not e.is_dir(follow_symlinks=False) or is_link(e):
                    continue
            except OSError:
                continue
            kind = kind_of(e, names)
            if kind:
                mtime = project_mtime(d, entries) if mtime is None else mtime
                it = Item("artifact", kind, e.path, source=os.path.basename(d), mtime=mtime, hint="delete")
                if kind == "venv":
                    it.link = venv_home(e.path)
                    it.note = "re-create with: uv sync / pip install -r ..."
                elif kind == "node_modules":
                    it.note = "re-create with: npm/pnpm/yarn install"
                else:
                    it.note = "re-create with: cargo build"
                out.append(it)
            elif depth < max_depth and e.name not in SKIP and not e.name.startswith("."):
                stack.append((e.path, depth + 1))
    return out
