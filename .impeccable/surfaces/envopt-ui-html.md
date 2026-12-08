---
version: 1
slug: "envopt-ui-html"
primary_target: "envopt/ui.html"
related_targets: []
---

Scope: envopt local panel (`envopt ui`), one page. Mode: Operate.
Audience/job: developers checking where their disk went (inventory) and removing spare runtimes, leftover caches and idle-project dependencies (cleanup), equal weight. First screen: the disk map.
Constraints: one self-contained HTML file, vanilla JS/CSS, no fonts/CDN; standard web controls; calm about deletion; never make a venv-used or active item easy to remove.

## Direction contract
FORM: seed:b8d138bce445ecdc, kind pick (cadastral survey sheet).
THESIS: the disk is a cadastral sheet: each tool is a block, each install, cache or dependency folder a numbered parcel sized by bytes. Refuses the KPI-card-plus-donut dashboard.
OWN-WORLD: pale cool survey-film ground, ink hairline boundaries, blocks tinted in muted map colours per tool, reclaimable parcels hatched at 45 degrees in ink, one registry-stamp ultramarine reserved for what can be selected and the Clear action. System sans, tabular figures; mono only for paths and commands.
STORY: open, read the whole sheet and its hatched land, read the land register below, tick parcels, clear them, see freed space measured.
SIGNATURE: the treemap drawn as a survey sheet with block names and parcel numbers; the register rows carry the same parcel numbers and hovering or ticking either lights both.
RAISES: split-flap board: sizes in fixed tabular columns. Convention catalog: map and register are one space via shared parcel codes. Warm consumer surface: saturated colour only on actionable things. Acetate tab board: section tabs carry a bar proportional to their bytes. Gate board: cleared parcels stay in place marked cleared until rescan.
RISK: paper-and-map styling sliding into an editorial poster; controls stay standard.
