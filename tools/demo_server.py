"""Serve the panel with synthetic data (for screenshots and UI work). Nothing on disk is touched.

    python tools/demo_server.py [port]
"""
import os
import sys
import time
from http.server import ThreadingHTTPServer
from importlib import resources

sys.path.insert(0, __file__.rsplit("tools", 1)[0])
from envopt import server  # noqa: E402
from envopt.core import Item  # noqa: E402

GB, MB = 1 << 30, 1 << 20
DAY = 86400
NOW = time.time()
U = r"C:\Users\dev"
UV = U + r"\AppData\Roaming\uv\python"


def demo_items():
    rm = ["<rmtree>"]
    return [
        Item("runtime", "python", rf"{UV}\cpython-3.13.13-windows-x86_64-none", "3.13.13", "uv", 64 * MB, users=4, note="used by 4 venv(s), remove by hand"),
        Item("runtime", "python", rf"{UV}\cpython-3.13.11-windows-x86_64-none", "3.13.11", "uv", 61 * MB, "redundant", "superseded by 3.13.13 (uv)", ["uv", "python", "uninstall", "cpython-3.13.11-windows-x86_64-none"]),
        Item("runtime", "python", rf"{UV}\cpython-3.12.9-windows-x86_64-none", "3.12.9", "uv", 60 * MB, users=1),
        Item("runtime", "python", r"C:\ProgramData\miniconda3", "3.12.7", "conda-base", int(3.1 * GB), "overlap", "same series as 3.12.9 (uv)", hint="conda base: keep, or uninstall Miniconda"),
        Item("runtime", "python", U + r"\AppData\Local\Programs\Python\Python311", "", "leftover", 212 * MB, "orphan", "no interpreter left (uninstalled)", rm),
        Item("runtime", "node", r"C:\Program Files\nodejs", "22.12.0", "path", 98 * MB, active=True),
        Item("runtime", "node", U + r"\AppData\Roaming\nvm\v20.11.1", "20.11.1", "nvm", 92 * MB, "redundant", "superseded by 20.18.0 (nvm)", ["nvm", "uninstall", "20.11.1"]),
        Item("runtime", "node", U + r"\AppData\Roaming\nvm\v20.18.0", "20.18.0", "nvm", 95 * MB, "overlap", "same series as 22.12.0 (path)"),
        Item("runtime", "go", r"C:\Program Files\Go", "1.23.4", "path", 260 * MB, active=True),
        Item("runtime", "go", U + r"\sdk\go1.21.6", "1.21.6", "golang.org/dl", 238 * MB, hint=rf"delete {U}\sdk\go1.21.6"),
        Item("runtime", "rust", U + r"\.rustup\toolchains\stable-x86_64-pc-windows-msvc", "stable-x86_64-pc-windows-msvc", "rustup", 640 * MB),
        Item("runtime", "rust", U + r"\.rustup\toolchains\nightly-2024-06-01-x86_64-pc-windows-msvc", "nightly-2024-06-01-x86_64-pc-windows-msvc", "rustup", 702 * MB, hint="rustup toolchain uninstall nightly-2024-06-01-x86_64-pc-windows-msvc"),
        Item("env", "conda-env", U + r"\.conda\envs\ml", "3.11.9", "conda", int(7.4 * GB), mtime=NOW - 40 * DAY, hint=rf'conda env remove -p "{U}\.conda\envs\ml"'),
        Item("env", "conda-env", U + r"\.conda\envs\old-scraper", "3.8.18", "conda", int(1.2 * GB), mtime=NOW - 610 * DAY, hint=rf'conda env remove -p "{U}\.conda\envs\old-scraper"'),
        Item("cache", "uv", r"D:\cache\uv", source="active", size=int(6.2 * GB), fix=["uv", "cache", "clean"]),
        Item("cache", "uv", U + r"\AppData\Local\uv\cache", source="leftover", size=int(4.6 * GB), status="orphan", note=r"uv now caches in D:\cache\uv", fix=rm),
        Item("cache", "npm", U + r"\AppData\Local\npm-cache", source="leftover", size=int(3.8 * GB), status="orphan", note=r"npm now caches in D:\cache\npm", fix=rm),
        Item("cache", "npm", r"D:\cache\npm", source="active", size=int(2.2 * GB), fix=["npm", "cache", "clean", "--force"]),
        Item("cache", "pip", U + r"\AppData\Local\pip\cache", source="active", size=int(1.9 * GB), fix=rm),
        Item("cache", "conda-pkgs", r"C:\ProgramData\miniconda3\pkgs", source="active", size=int(5.1 * GB), fix=["conda", "clean", "--all", "-y"], note="conda clean only drops packages no env uses"),
        Item("cache", "go-build", U + r"\AppData\Local\go-build", source="active", size=int(3.4 * GB), fix=["go", "clean", "-cache"]),
        Item("cache", "go-mod", U + r"\go\pkg\mod", source="active", size=int(1.6 * GB), fix=["go", "clean", "-modcache"]),
        Item("cache", "cargo-registry", U + r"\.cargo\registry", source="active", size=int(1.1 * GB), fix=rm),
        Item("cache", "pnpm", U + r"\AppData\Local\pnpm\store", source="active", size=int(2.7 * GB), fix=["pnpm", "store", "prune"]),
        Item("cache", "nuget", U + r"\.nuget\packages", source="active", size=int(1.3 * GB), fix=["dotnet", "nuget", "locals", "all", "--clear"]),
        Item("cache", "gradle", U + r"\.gradle\caches", source="active", size=int(.9 * GB), fix=rm),
        Item("artifact", "node_modules", r"D:\code\storefront\node_modules", source="storefront", size=int(1.4 * GB), mtime=NOW - 3 * DAY),
        Item("artifact", "node_modules", r"D:\code\hackathon-2023\node_modules", source="hackathon-2023", size=int(.86 * GB), status="stale", mtime=NOW - 420 * DAY, fix=rm),
        Item("artifact", "node_modules", r"D:\code\portfolio-v1\node_modules", source="portfolio-v1", size=512 * MB, status="stale", mtime=NOW - 260 * DAY, fix=rm),
        Item("artifact", "venv", r"D:\code\invoice-ocr\.venv", source="invoice-ocr", size=int(2.3 * GB), status="stale", mtime=NOW - 190 * DAY, fix=rm),
        Item("artifact", "venv", r"D:\code\api\.venv", source="api", size=310 * MB, mtime=NOW - 1 * DAY),
        Item("artifact", "cargo-target", r"D:\code\tiny-db\target", source="tiny-db", size=int(3.2 * GB), status="stale", mtime=NOW - 133 * DAY, fix=rm),
        Item("artifact", "cargo-target", r"D:\code\cli-tool\target", source="cli-tool", size=int(1.1 * GB), mtime=NOW - 9 * DAY),
    ]


def fake_scan(roots, stale_days, log, progress):
    items = demo_items()
    for n in range(1, len(items) + 1):
        time.sleep(0.04)
        progress(n, len(items), "")
    log("Demo data: nothing on this machine was scanned.")
    return items


def fake_execute(sel, log, hook):
    """Pretend to remove things at a visible pace, with live progress like the real thing."""
    for n, i in enumerate(sel, 1):
        hook("start", i, i.fix)
        log(f"> [{n}/{len(sel)}] {'delete ' + i.path if i.fix == ['<rmtree>'] else ' '.join(i.fix)}")
        steps = 12
        for k in range(1, steps + 1):
            time.sleep(float(os.environ.get("ENVOPT_DEMO_STEP", "0.25")))  # faster for recordings
            if i.fix == ["<rmtree>"]:
                hook("bytes", i, i.size * k // steps)
            elif k % 4 == 0:
                log(f"  removing entries ({k * 8}%)")
        hook("done", i, True)
    log("Demo: nothing was deleted.")
    return sum(i.size for i in sel), []


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    app = server.App([r"D:\code"], 90, fake_scan, fake_execute)
    app.token = "demo"
    app.host, app.demo = "devbox", True
    page = resources.files("envopt").joinpath("ui.html").read_bytes  # re-read per request while editing
    httpd = ThreadingHTTPServer(("127.0.0.1", port), server.make_handler(app, page))
    app.start_scan(app.roots, 90)
    print(f"http://127.0.0.1:{port}/#t=demo")
    httpd.serve_forever()
