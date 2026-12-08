# Product

<!-- impeccable:product-schema 1 -->

## Platform

web (a local page served by the `envopt ui` command on 127.0.0.1; the same tool is also a CLI)

## Stack

Python standard library only, no runtime dependencies. The panel is one self-contained HTML file with vanilla JS and CSS: no build step, no CDN, no web fonts. Chosen with the user when they picked "CLI + web panel, zero dependencies".

## Users

Developers whose machines have accumulated several language toolchains (Python, Node, Go, Rust, .NET) and their package caches. Two equal jobs: see the full inventory (which tool, how many versions, which cache lives where) and reclaim disk space safely when a drive fills up. Used occasionally, not daily.

## Product Purpose

envopt finds duplicate runtimes, package caches left behind at locations a tool no longer uses, remains of uninstalled runtimes, and dependency folders (node_modules, venvs, Rust target/) of idle projects, then removes the ones the user selects. Success: the user understands where their disk went and frees space without breaking anything they still use.

## Positioning

It asks each tool where its cache lives now (`uv cache dir`, `npm config get cache`, `go env`) and compares that with default locations, so it finds caches orphaned when the user moved them. It links venvs to the interpreters they use and refuses to auto-remove an interpreter a venv still needs. Removal goes through each tool's own uninstall/clean command where one exists.

## Operating Context

Open source, published on GitHub; the panel will be screenshotted for the README. Runs on Windows, macOS and Linux. A scan of a heavy machine takes one to two minutes (folder sizing), so progress must be visible.

## Capabilities and Constraints

- Item kinds: runtime, conda environment, package cache, project dependency folder.
- Statuses: ok, redundant, overlap (same series from another source, review only), orphan (leftover), stale (idle project), system (OS-managed, untouched).
- Only items with a removal action can be selected; overlaps and conda environments show the command to run by hand.
- Sizes count hard-linked files in full, so freed space can be lower; the real freed amount is measured from the disk after cleaning.
- The local server only accepts requests carrying a per-session token and deletes only items from its own last scan.

## Evidence on Hand

No real user data may appear in public screenshots: README images use synthetic, labelled demo data.

## Product Principles

1. Inventory and cleanup weigh the same: show where everything is, then what can go.
2. Never make a dangerous removal easy: anything a venv or an active project still uses stays unselectable or clearly flagged.
3. Calm about deletion: irreversibility is stated plainly, never dramatized.
4. A serious tool, not a toy: no gamification, no decorative motion.
