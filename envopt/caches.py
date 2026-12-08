"""Package caches: where each tool caches now, and leftovers at locations it no longer uses."""
import os

from .core import HOME, LOCAL, Item, inside, run

J = os.path.join
RMTREE = ["<rmtree>"]


def specs(conda):
    """(name, active dir or None if unknown, default dirs, clean argv or None = delete the dir)."""
    cargo = os.environ.get("CARGO_HOME") or J(HOME, ".cargo")
    xdg = os.environ.get("XDG_CACHE_HOME") or J(HOME, ".cache")
    lib = J(HOME, "Library", "Caches")
    go = (run(["go", "env", "GOMODCACHE", "GOCACHE"]) or "").splitlines()
    go += [None, None]
    gradle = os.environ.get("GRADLE_USER_HOME") or J(HOME, ".gradle")
    rustup = os.environ.get("RUSTUP_HOME") or J(HOME, ".rustup")
    hf = os.environ.get("HF_HUB_CACHE") or (os.environ.get("HF_HOME") and J(os.environ["HF_HOME"], "hub"))
    poetry = run(["poetry", "config", "cache-dir"])
    pdefaults = [J(LOCAL, "pypoetry", "Cache"), J(xdg, "pypoetry"), J(lib, "pypoetry")]
    out = [
        ("uv", run(["uv", "cache", "dir"]), [J(LOCAL, "uv", "cache"), J(xdg, "uv"), J(lib, "uv")], ["uv", "cache", "clean"]),
        ("pip", os.environ.get("PIP_CACHE_DIR") or run(["pip", "cache", "dir"]), [J(LOCAL, "pip", "cache"), J(xdg, "pip"), J(lib, "pip")], None),
        ("npm", run(["npm", "config", "get", "cache"]), [J(LOCAL, "npm-cache"), J(HOME, ".npm")], ["npm", "cache", "clean", "--force"]),
        ("yarn", run(["yarn", "cache", "dir"]), [J(LOCAL, "Yarn", "Cache"), J(xdg, "yarn"), J(lib, "Yarn")], ["yarn", "cache", "clean"]),
        ("pnpm", run(["pnpm", "store", "path"]), [J(LOCAL, "pnpm", "store"), J(HOME, ".local", "share", "pnpm", "store"),
                                                  J(HOME, "Library", "pnpm", "store")], ["pnpm", "store", "prune"]),
        # poetry's cache dir also holds its virtualenvs, so only these two subfolders are cache
        ("poetry-artifacts", poetry and J(poetry, "artifacts"), [J(d, "artifacts") for d in pdefaults], None),
        ("poetry-cache", poetry and J(poetry, "cache"), [J(d, "cache") for d in pdefaults], None),
        ("deno", os.environ.get("DENO_DIR"), [J(LOCAL, "deno"), J(xdg, "deno"), J(lib, "deno")], None),
        ("bun", os.environ.get("BUN_INSTALL_CACHE_DIR"), [J(HOME, ".bun", "install", "cache")], ["bun", "pm", "cache", "rm"]),
        ("go-mod", go[0], [J(HOME, "go", "pkg", "mod")], ["go", "clean", "-modcache"]),
        ("go-build", go[1], [J(LOCAL, "go-build"), J(xdg, "go-build"), J(lib, "go-build")], ["go", "clean", "-cache"]),
        ("cargo-registry", J(cargo, "registry"), [J(HOME, ".cargo", "registry")], None),
        ("cargo-git", J(cargo, "git"), [J(HOME, ".cargo", "git")], None),
        ("nuget", os.environ.get("NUGET_PACKAGES"), [J(HOME, ".nuget", "packages")], ["dotnet", "nuget", "locals", "all", "--clear"]),
        ("maven", None, [J(HOME, ".m2", "repository")], None),
        ("gradle", None, [J(gradle, "caches")], None),
        ("gradle-wrapper", None, [J(gradle, "wrapper", "dists")], None),
        ("coursier", os.environ.get("COURSIER_CACHE"), [J(LOCAL, "Coursier", "cache"), J(xdg, "coursier"), J(lib, "Coursier")], None),
        ("ivy", None, [J(HOME, ".ivy2", "cache")], None),
        ("nuget-http", None, [J(LOCAL, "NuGet", "v3-cache"), J(HOME, ".local", "share", "NuGet", "v3-cache")], None),
        ("rustup-downloads", None, [J(rustup, "downloads"), J(rustup, "tmp")], None),
        ("composer", run(["composer", "config", "--global", "cache-dir"]),
         [J(LOCAL, "Composer"), J(xdg, "composer"), J(lib, "composer")], ["composer", "clear-cache"]),
        ("bundler", None, [J(HOME, ".bundle", "cache")], None),
        ("dart-pub", os.environ.get("PUB_CACHE"), [J(LOCAL, "Pub", "Cache"), J(HOME, ".pub-cache")],
         ["dart", "pub", "cache", "clean", "--force"]),
        ("cocoapods", None, [J(lib, "CocoaPods")], ["pod", "cache", "clean", "--all"]),
        ("xcode-derived-data", None, [J(HOME, "Library", "Developer", "Xcode", "DerivedData")], None),
        ("playwright", os.environ.get("PLAYWRIGHT_BROWSERS_PATH"), [J(LOCAL, "ms-playwright"), J(xdg, "ms-playwright"), J(lib, "ms-playwright")], None),
        ("puppeteer", os.environ.get("PUPPETEER_CACHE_DIR"), [J(xdg, "puppeteer")], None),
        ("cypress", os.environ.get("CYPRESS_CACHE_FOLDER"), [J(LOCAL, "Cypress", "Cache"), J(xdg, "Cypress"), J(lib, "Cypress")], None),
        ("electron", os.environ.get("ELECTRON_CACHE"), [J(LOCAL, "electron", "Cache"), J(xdg, "electron"), J(lib, "electron")], None),
        ("node-gyp", None, [J(LOCAL, "node-gyp", "Cache"), J(xdg, "node-gyp"), J(lib, "node-gyp")], None),
        ("yarn-berry", None, [J(HOME, ".yarn", "berry", "cache")], None),
        ("huggingface", hf, [J(xdg, "huggingface", "hub")], None),
        ("torch-hub", os.environ.get("TORCH_HOME"), [J(xdg, "torch")], None),
        ("unity", None, [J(LOCAL, "Unity", "cache"), J(HOME, "Library", "Unity", "cache"), J(HOME, ".config", "unity3d", "cache")], None),
    ]
    for d in (conda or {}).get("pkgs_dirs", []):
        out.append(("conda-pkgs", d, [], [conda["exe"], "clean", "--all", "-y"]))
    return out


NOTES = {
    "conda-pkgs": "conda clean only drops packages no env uses",
    "gradle-wrapper": "one Gradle distribution per version a project asked for",
    "playwright": "browser builds, one set per Playwright version",
    "cypress": "one Cypress binary per version",
    "huggingface": "downloaded models and datasets; fetched again on next use",
    "torch-hub": "downloaded model weights; fetched again on next use",
    "xcode-derived-data": "Xcode build products and indexes",
    "unity": "Unity package and asset downloads",
    "dart-pub": "also removes globally activated Dart tools",
}


def find_all(conda):
    items, seen = [], set()
    for name, active, defaults, clean in specs(conda):
        active = active and os.path.normpath(active)  # some tools print forward slashes on Windows
        if active and os.path.isdir(active) and active not in seen:
            seen.add(active)
            note = NOTES.get(name, "")
            items.append(Item("cache", name, active, source="active", fix=clean or RMTREE,
                              hint=" ".join(clean) if clean else "delete (re-downloaded on demand)", note=note))
        for d in defaults:
            if not os.path.isdir(d) or d in seen:
                continue
            seen.add(d)
            if active and not inside(d, active) and not inside(active, d):
                items.append(Item("cache", name, d, source="leftover", status="orphan", fix=RMTREE,
                                  note=f"{name} now caches in {active}", hint="delete"))
            elif not active:  # tool absent and no override: the default dir is the cache in use
                items.append(Item("cache", name, d, source="active", fix=clean or RMTREE,
                                  hint=" ".join(clean) if clean else "delete (re-downloaded on demand)"))
    return items
