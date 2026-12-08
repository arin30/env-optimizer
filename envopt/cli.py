import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict

from . import __version__, caches, projects, runtimes
from .core import HOME, WIN, dir_size, human, inside, rmtree, which

RMTREE = ["<rmtree>"]


def scan(roots, stale_days, log=print, progress=None):
    log("Looking for runtimes and caches...")
    conda = runtimes.conda_info()
    items = runtimes.find_all(conda) + caches.find_all(conda)
    if roots:
        log(f"Walking project folders: {', '.join(roots)}")
        items += projects.find_artifacts(roots)

    sized = [i for i in items if i.status != "system"]
    log(f"Measuring {len(sized)} folders...")
    with ThreadPoolExecutor(8) as ex:
        futures = {ex.submit(dir_size, i.path): i for i in sized}
        for n, fut in enumerate(as_completed(futures), 1):
            futures[fut].size = fut.result()
            if progress:
                progress(n, len(sized), futures[fut].path)
    _subtract_nested(sized)
    items = [i for i in items if not (i.kind == "cache" and i.size == 0)]  # empty caches: nothing to show or free

    runtimes.analyze(items)
    homes = [i.link for i in items if i.kind == "artifact" and i.link] + runtimes.tool_venv_homes()
    runtimes.link_venvs(items, homes)

    cutoff = time.time() - stale_days * 86400
    for it in items:
        if it.kind == "artifact" and it.mtime and it.mtime < cutoff:
            it.status, it.fix = "stale", RMTREE
    return items


def _subtract_nested(items):
    """A cache or env inside a runtime dir (conda pkgs/envs in the base) must not be counted twice."""
    for child in items:
        parents = [p for p in items if p is not child and p.path != child.path and inside(child.path, p.path)]
        if parents:
            nearest = max(parents, key=lambda p: len(p.path))
            nearest.size = max(0, nearest.size - child.size)


def execute(sel, log=print, hook=None):
    """Remove the selected items; return (bytes freed measured on disk, failed items).

    hook(event, item, value) reports "start", "bytes" (deleted so far) and "done" (True/False)."""
    hook = hook or (lambda *a: None)
    probes = {}  # one disk_usage probe per filesystem
    for i in sel:
        parent = os.path.dirname(i.path)
        try:
            probes.setdefault(os.stat(parent).st_dev, (parent, shutil.disk_usage(parent).free))
        except OSError:
            pass
    ran, failed = set(), []
    for n, i in enumerate(sel, 1):
        argv = list(i.fix)
        if argv != RMTREE and not which(argv[0]):
            argv = RMTREE  # tool is gone; its cache is plain files
        if argv != RMTREE and tuple(argv) in ran:
            hook("done", i, True)  # the same command already ran for an earlier item
            continue
        hook("start", i, argv)
        log(f"> [{n}/{len(sel)}] {'delete ' + i.path if argv == RMTREE else ' '.join(argv)}")
        try:
            if argv == RMTREE:
                rmtree(i.path, lambda b, i=i: hook("bytes", i, b))
            else:
                ran.add(tuple(argv))
                proc = subprocess.Popen([which(argv[0]), *argv[1:]], stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
                for line in proc.stdout:  # streamed so a long command visibly makes progress
                    if line.strip():
                        log(f"  {line.rstrip()}")
                if proc.wait():
                    raise OSError(f"{argv[0]} exited with code {proc.returncode}")
            hook("done", i, True)
        except PermissionError as e:
            failed.append(i)
            log(f"  failed: permission denied on {e.filename or i.path}. "
                "Run envopt from an administrator (Windows) or sudo (macOS/Linux) terminal to remove it.")
            hook("done", i, False)
        except (OSError, ValueError) as e:
            failed.append(i)
            log(f"  failed: {e}")
            hook("done", i, False)
    freed = max(0, sum(shutil.disk_usage(p).free - before for p, before in probes.values()))
    log(f"Freed {human(freed)} of disk space." + (f" {len(failed)} item(s) failed." if failed else ""))
    return freed, failed


def terminal_hook(event, item, value):
    """One live line per folder being deleted, when stdout is a terminal."""
    if not sys.stdout.isatty():
        return
    if event == "bytes":
        print(f"\r    {human(value)} of {human(item.size)} deleted", end="", flush=True)
    elif event == "done":
        print("\r" + " " * 40 + "\r", end="", flush=True)


# ---- terminal report ----

COLOR = False
PAINT = {"redundant": "33", "orphan": "33", "stale": "33", "overlap": "36", "system": "2", "ok": "32"}


def paint(text, code):
    return f"\033[{code}m{text}\033[0m" if COLOR and code else text


def age(ts):
    return f"{int((time.time() - ts) // 86400)}d" if ts else "-"


def table(title, rows, cols, limit=None):
    if not rows:
        return
    print("\n" + paint(title, "1"))
    shown = rows[:limit] if limit else rows
    widths = [max(len(c), *(len(r[i]) for r in shown)) for i, c in enumerate(cols)]
    widths[-1] = 0  # last column (path/note) is free-form
    print(paint("  ".join(c.ljust(w) for c, w in zip(cols, widths)), "2"))
    for r in shown:
        print("  ".join(paint(v.ljust(w), PAINT.get(v)) for v, w in zip(r, widths)))
    if limit and len(rows) > limit:
        print(paint(f"... and {len(rows) - limit} more (use --json or `envopt ui` for all)", "2"))


def report(items, stale_days):
    def rest(i):
        return i.path + (f"  [{i.note}]" if i.note else "")

    rts = sorted((i for i in items if i.kind == "runtime"), key=lambda i: (i.tool, i.version))
    table("Runtimes", [[i.tool, i.version or "-", i.source + ("*" if i.active else ""), human(i.size), i.status,
                        str(i.users or ""), rest(i)] for i in rts],
          ["TOOL", "VERSION", "SOURCE", "SIZE", "STATUS", "VENVS", "PATH"])
    envs = sorted((i for i in items if i.kind == "env"), key=lambda i: -i.size)
    table("Conda environments", [[i.version, human(i.size), age(i.mtime), i.path] for i in envs],
          ["PYTHON", "SIZE", "CHANGED", "PATH"])
    cs = sorted((i for i in items if i.kind == "cache"), key=lambda i: -i.size)
    table("Package caches", [[i.tool, human(i.size), i.status, rest(i)] for i in cs],
          ["CACHE", "SIZE", "STATUS", "PATH"])
    arts = sorted((i for i in items if i.kind == "artifact"), key=lambda i: -i.size)
    table(f"Project dependency folders (stale = project untouched > {stale_days}d)",
          [[i.tool, human(i.size), age(i.mtime), i.status, i.path] for i in arts],
          ["KIND", "SIZE", "IDLE", "STATUS", "PATH"], limit=30)

    def total(pred):
        sel = [i for i in items if pred(i)]
        return f"{human(sum(i.size for i in sel)):>9}  {paint(f'({len(sel)} item(s))', '2')}"

    print("\n" + paint("Summary", "1"))
    print(f"  Leftovers (old caches, uninstalls) {total(lambda i: i.status == 'orphan')}   envopt clean --orphans")
    print(f"  Redundant runtimes                 {total(lambda i: i.status == 'redundant')}   envopt clean --runtimes")
    print(f"  Stale project dependency folders   {total(lambda i: i.status == 'stale')}   envopt clean --stale")
    print(f"  Active caches (re-downloadable)    {total(lambda i: i.kind == 'cache' and i.status == 'ok')}   envopt clean --caches")
    print(f"  Overlapping runtimes to review     {total(lambda i: i.status == 'overlap')}")
    print(f"  Conda environments to review       {total(lambda i: i.kind == 'env')}")
    print(paint("* = first on PATH. Sizes count hard-linked files in full, so actual savings may be lower.", "2"))


def select(items, a):
    def want(i):
        return i.fix and ((a.orphans and i.status == "orphan")
                          or (a.caches and i.kind == "cache" and i.status == "ok")
                          or (a.runtimes and i.status == "redundant")
                          or (a.stale and i.status == "stale"))
    return [i for i in items if want(i)]


def main(argv=None):
    global COLOR
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
    if COLOR and WIN:
        os.system("")  # turns on ANSI escape handling in the Windows console

    ap = argparse.ArgumentParser(prog="envopt", description="Find duplicate runtimes, leftover caches and "
                                 "stale dependency folders from python/node/go/rust/.NET tooling.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    helps = {"scan": "report what takes space", "clean": "remove selected kinds of items",
             "ui": "open the interactive disk map in your browser"}
    for name, text in helps.items():
        p = sub.add_parser(name, help=text, description=text)
        p.add_argument("--roots", nargs="*", default=[HOME], metavar="DIR",
                       help="folders to search for node_modules/venv/target (default: home; pass none to skip)")
        p.add_argument("--stale-days", type=int, default=90, help="project idle days before its deps are stale")
        if name == "scan":
            p.add_argument("--json", action="store_true", help="print machine-readable JSON")
        elif name == "ui":
            p.add_argument("--port", type=int, default=0, help="port on 127.0.0.1 (default: any free port)")
            p.add_argument("--no-browser", action="store_true", help="print the URL instead of opening it")
        else:
            p.add_argument("--orphans", action="store_true", help="leftover caches at unused locations and remains of uninstalled runtimes")
            p.add_argument("--runtimes", action="store_true", help="redundant runtimes via their manager (uv/nvm/fnm/pyenv/mise/asdf/scoop)")
            p.add_argument("--stale", action="store_true", help="dependency folders of idle projects")
            p.add_argument("--caches", action="store_true", help="active package caches (re-downloaded when needed)")
            p.add_argument("--yes", action="store_true", help="actually do it (default is a dry run)")
    a = ap.parse_args(argv)
    roots = [os.path.abspath(r) for r in a.roots]

    if a.cmd == "ui":
        from .server import serve
        return serve(roots, a.stale_days, a.port, not a.no_browser)

    if a.cmd == "clean" and not (a.orphans or a.runtimes or a.stale or a.caches):
        ap.error("clean: choose at least one of --orphans --runtimes --stale --caches")

    def log(m):
        print(m, file=sys.stderr if getattr(a, "json", False) else sys.stdout)

    def progress(n, total, _path):
        if sys.stderr.isatty():
            print(f"\r  {n}/{total} measured", end="" if n < total else "\n", file=sys.stderr, flush=True)

    items = scan(roots, a.stale_days, log, progress)

    if a.cmd == "scan":
        if a.json:
            print(json.dumps([asdict(i) for i in items], indent=2))
        else:
            report(items, a.stale_days)
        return 0

    sel = select(items, a)
    for i in sel:
        print(f"  {human(i.size):>9}  {i.tool:<14} {i.path}")
    print(f"  {human(sum(i.size for i in sel)):>9}  total in {len(sel)} item(s)")
    if not sel:
        return 0
    if not a.yes:
        print("\nDry run. Re-run with --yes to delete.")
        return 0
    _, failed = execute(sel, hook=terminal_hook)
    return 1 if failed else 0
