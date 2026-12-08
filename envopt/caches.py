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
        ("gradle", None, [J(HOME, ".gradle", "caches")], None),
    ]
    for d in (conda or {}).get("pkgs_dirs", []):
        out.append(("conda-pkgs", d, [], [conda["exe"], "clean", "--all", "-y"]))
    return out


def find_all(conda):
    items, seen = [], set()
    for name, active, defaults, clean in specs(conda):
        if active and os.path.isdir(active) and active not in seen:
            seen.add(active)
            note = "conda clean only drops packages no env uses" if name == "conda-pkgs" else ""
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
