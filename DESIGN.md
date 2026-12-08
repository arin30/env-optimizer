---
name: envopt
description: A local disk survey panel that draws toolchains, caches and dependency folders as a cadastral sheet.
colors:
  film: "#ecf0f1"
  sheet: "#f7f9fa"
  field: "#ffffff"
  ink: "#1f2a2a"
  ink-2: "#4f5b57"
  ink-3: "#626d69"
  rule: "#c3cbc4"
  rule-strong: "#8f9a94"
  stamp: "#2b3fbf"
  stamp-deep: "#2234a6"
  stamp-wash: "rgba(43, 63, 191, .16)"
  stamp-ink: "#ffffff"
  fault: "#9c3a24"
  fault-wash: "#fbf1ee"
  py: "#e4d7a2"
  js: "#c7d8b9"
  go: "#bfcedc"
  rs: "#e3c2b4"
  jv: "#d5c6da"
  ot: "#dad6ca"
typography:
  display:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "30px"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    letterSpacing: "-0.01em"
  title:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 700
    letterSpacing: "-0.005em"
  body:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "tnum"
  body-dense:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "13.5px"
    fontWeight: 400
    fontFeature: "tnum"
  label:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "12.5px"
    fontWeight: 400
    fontFeature: "tnum"
  label-small:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "11px"
    fontWeight: 400
  map-block:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "13px"
    fontWeight: 700
    letterSpacing: "0.01em"
  map-parcel:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "12px"
    fontWeight: 600
  map-code:
    fontFamily: "ui-sans-serif, system-ui, Segoe UI, Roboto, Helvetica Neue, Arial, sans-serif"
    fontSize: "10.5px"
    fontWeight: 400
    fontFeature: "tnum"
  mono:
    fontFamily: "ui-monospace, Cascadia Mono, SF Mono, Menlo, Consolas, monospace"
    fontSize: "12.5px"
    fontWeight: 400
rounded:
  none: "0px"
  r: "3px"
spacing:
  xxs: "4px"
  xs: "8px"
  sm: "10px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  page: "24px"
components:
  button:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
    rounded: "{rounded.r}"
    padding: "0 14px"
    height: "32px"
  button-hover:
    backgroundColor: "{colors.field}"
  button-primary:
    backgroundColor: "{colors.stamp}"
    textColor: "{colors.stamp-ink}"
    rounded: "{rounded.r}"
    padding: "0 14px"
    height: "32px"
  button-primary-hover:
    backgroundColor: "{colors.stamp-deep}"
  button-primary-disabled:
    backgroundColor: "{colors.film}"
    textColor: "{colors.ink-2}"
  button-small:
    padding: "0 10px"
    height: "26px"
    typography: "{typography.label}"
  link-action:
    textColor: "{colors.stamp}"
    typography: "{typography.label}"
  input:
    backgroundColor: "{colors.field}"
    textColor: "{colors.ink}"
    rounded: "{rounded.r}"
    padding: "0 10px"
    height: "32px"
  tab:
    textColor: "{colors.ink-2}"
    rounded: "{rounded.r}"
    padding: "8px 12px 9px"
  tab-selected:
    backgroundColor: "{colors.sheet}"
    textColor: "{colors.ink}"
  panel:
    backgroundColor: "{colors.sheet}"
    rounded: "{rounded.none}"
    padding: "16px"
  sheet:
    backgroundColor: "{colors.sheet}"
    rounded: "{rounded.none}"
    padding: "6px"
  register-row-selected:
    backgroundColor: "{colors.stamp-wash}"
  register-row-hot:
    backgroundColor: "{colors.field}"
  error-note:
    backgroundColor: "{colors.fault-wash}"
    textColor: "{colors.fault}"
    padding: "10px 12px"
---

# Design System: envopt

## Overview

**Creative North Star: "The Cadastral Survey Sheet"**

The disk is a land survey. Each language toolchain is a block on the sheet, each install, cache or dependency folder a numbered parcel whose area is its size in bytes. The sheet sits on a pale, cool survey-film ground, is bounded by ink hairlines, and closes with a drawing-office title block. Below it the land register lists the same parcels by the same codes, so map and table read as one document. It is a working instrument, dense and quiet, never a KPI dashboard or a poster.

Colour is spent like a surveyor spends it. Blocks get muted map tints per language; land that can be reclaimed is hatched at 45 degrees in ink; and one registry-stamp ultramarine marks only what the user can select and the action that clears it. Everything else is ink on film: hairline rules, square sheets, tabular figures. Controls stay standard web controls with a 3px corner, so the map metaphor never leaks into how a button behaves.

Calm about deletion is a visual stance too: irreversibility is stated in plain body text inside a bordered confirm box, never in a red banner. The one warm red (fault) is reserved for failures.

**Key Characteristics:**
- Treemap drawn as a survey sheet: ink block outlines (1.5px), parcel hairlines (0.75px), uppercase block names, parcel codes like `PY-01`.
- Parcel codes shared between map and register; hovering or ticking either lights both.
- 45-degree ink hatch is the "reclaimable" mark, on the map and in every legend swatch.
- One ultramarine stamp for selectable state and the Clear action; nothing else is saturated.
- System sans throughout with tabular figures; mono only for paths, commands and the activity log.
- Flat, square paper; depth comes from nested hairline frames, not shadows.

## Colors

Cool grey-green ink and paper, six muted map tints, one ultramarine stamp and one rust fault.

### Primary
- **Registry Stamp Ultramarine** (stamp): the selected parcel ring on the map, selected register rows (as stamp-wash), checkboxes (accent-color), the primary button, link actions, focus outlines and text selection. Its hover deepens to **Stamp Deep** (stamp-deep).
- **Stamp Wash** (stamp-wash): the fill inside a selection ring and behind a selected register row; also `::selection`.

### Secondary
- **Map Tints** (py Straw, js Sage, go Slate Blue, rs Clay, jv Heather, ot Putty): one per language block, filling both the block and its parcels; the tab byte-bars reuse them. They are low-chroma so ink text and hatch stay legible on every one.

### Tertiary
- **Fault Rust** (fault) on **Fault Wash** (fault-wash): failed removals, the error note, and settings validation text. Never used to announce a deletion that is going as planned.

### Neutral
- **Survey Film** (film): the page ground, the progress track, tab hover and disabled-primary fill.
- **Sheet Paper** (sheet): every surface that holds content: header bar, panels, sheet frame, register, sticky table header, cleared parcels.
- **Field White** (field): form inputs, the confirm box, button hover and the hovered register row; the brightest surface means "you are touching this".
- **Ink** (ink): text, block outlines, the inner sheet frame, title-block top rule, hatch and legend swatch borders, the progress fill.
- **Ink 2** (ink-2): secondary text, sizes on the map, parcel codes, table headers, field labels.
- **Ink 3** (ink-3): tertiary notes, title-block keys, cleared rows.
- **Rule** (rule): hairlines between rows, title-block cells and register rows.
- **Rule Strong** (rule-strong): outer borders of panels, sheet, register, buttons and inputs; dotted fill on cleared parcels; scrollbar thumb.

### Named Rules
**The One Stamp Rule.** Ultramarine marks only what can be selected, what is selected, and the action that clears it (plus focus). If it is not interactive in that sense, it is not ultramarine.

**The Map Tint Rule.** Language tints identify a block. They are never used to signal status, success or danger.

## Typography

**Display Font:** system sans (`ui-sans-serif, system-ui, "Segoe UI", Roboto, …`)
**Body Font:** the same system sans
**Label/Mono Font:** system mono (`ui-monospace, "Cascadia Mono", "SF Mono", Menlo, Consolas`)

**Character:** one plain sans with tabular figures set globally on `html`, so every size lines up in columns like a split-flap board. Mono appears only where the content is literally machine text.

### Hierarchy
- **Display** (700, 30px, 1.1, -0.02em): the single reclaimable total in the summary panel.
- **Headline** (700, 17px): the wordmark and the empty/scanning state heading on the sheet.
- **Title** (700, 15px): panel and register headings.
- **Body** (400, 14px, 1.45): base text, buttons, inputs; ledger rows at 13.5px.
- **Label** (400, 12.5px): field labels, status keys, sub-notes, small buttons, table cells for codes; table headers at 12px 600; title-block keys at 11px.
- **Map labels**: block names 13px 700 uppercase +0.01em; parcel names 12px 600; parcel sizes 11.5px in ink-2; parcel codes 10.5px tabular in ink-2.
- **Mono** (12.5px): paths, commands, the roots input; the activity log at 12px.

### Named Rules
**The Tabular Figures Rule.** `font-variant-numeric: tabular-nums` is set at the root; sizes are right-aligned in their columns and never wrap.

**The Machine Text Rule.** Mono is for paths, commands and logs only. Labels, codes and headings stay in the sans.

## Layout

A header bar (sheet paper, 12px 24px padding, rule bottom border) with the brand left and survey meta right-aligned, then an optional settings strip. The main area is a grid of the sheet (fluid) beside a 320px aside, 20px gap, 20px 24px 40px padding, capped at 1600px and centred. The land register spans both columns beneath. At 980px and below the aside drops under the sheet; at 720px and below the header wraps, the path and idle columns hide, status keys keep only their swatch (label visually hidden), and title-block cells wrap three to a row. Parcel codes stay visible at every width.

The treemap is computed to the sheet width: height is about 0.52 of width (clamped 340 to 620px) on wide screens and 1.1 of width below 600px. Blocks get a 22px heading band when larger than 90 by 60px; parcels are inset 3px inside their block. Spacing runs on 4/8/10/12/16/20/24px; panels pad 16px, rows 7 to 8px vertical.

## Elevation & Depth

Flat. There are no drop shadows. Depth is a drawing-office convention: the sheet is a 1px rule-strong frame, 6px of paper, then a 1px ink frame around the map and title block. Panels and the register are single rule-strong frames on film. Hover lifts by brightening to field white, not by shadow.

### Named Rules
**The Nested Frame Rule.** Hierarchy comes from frame weight (rule, rule-strong, ink) and nesting, never from box-shadow. The only box-shadow in the system is an inset double ring that draws the "Re-downloadable" legend swatch.

## Shapes

Paper is square: the sheet, panels, register, confirm box, notes and every map shape have 0 radius. Controls (buttons, inputs, select, tab tops) carry a slight 3px corner (`--r`) so they read as standard controls on the drawing. Line style carries meaning: solid ink for blocks and parcels, dashed for overlapping runtimes (map stroke `4 3` and the dashed swatch), dotted fill and dotted swatch for cleared parcels, 45-degree hatch for reclaimable land. Chevrons are authored SVG masks in currentColor, rotated for state.

## Components

### Buttons
Standard, quiet controls; only the primary carries the stamp.
- **Shape:** slight corner (3px), 32px tall, 0 14px padding, 1px rule-strong border.
- **Default:** sheet paper with ink text; hover brightens to field white with an ink-2 border.
- **Primary:** stamp fill, white 600 text; hover stamp-deep. Disabled primary drops to film with an ink-2 label and normal weight, so an unavailable Clear never looks armed.
- **Small:** 26px tall, 0 10px, 12.5px text (confirm actions).
- **Link action:** unstyled underlined stamp text, 13px (12px in ledger and register); disabled turns ink-3 without underline.
- **Focus:** 2px stamp outline, 2px offset, on everything.

### Inputs / Fields
- **Style:** field white, 1px rule-strong border, 3px corner, 32px tall (select 30px), 0 10px padding. Label text sits above in 12.5px ink-2.
- **Error:** validation text in fault rust beside the submit button.

### Navigation (register tabs)
Acetate tabs, one per language family plus All. Each tab shows the name, the byte total in small ink-3, and a 4px byte bar filled in the family tint in proportion to its share. Unselected tabs are borderless ink-2; hover goes ink on film; the selected tab gains rule-strong borders, sheet paper, ink 600 text and sits 1px down into the register's border.

### Cards / Containers
- **Corner Style:** square (0).
- **Background:** sheet paper on film.
- **Shadow Strategy:** none (see Elevation & Depth).
- **Border:** 1px rule-strong; the selection box inside the summary panel opens with a 1px ink top rule.
- **Internal Padding:** 16px.

### The Survey Sheet (signature)
The squarified treemap inside the nested frame. Blocks: language tint with a 1.5px ink outline and uppercase name plus size in the heading band. Parcels: same tint, 0.75px ink outline, code always, name and size when room allows. Reclaimable parcels are overlaid with an ink hatch (7px pitch, 45 degrees, 0.55 opacity); overlaps are dashed; cleared parcels fill with sheet paper and a dotted rule-strong pattern and read "Cleared · n freed" until rescan. Selection draws a 2.5px stamp ring with stamp-wash fill; hover draws a 2px ink ring and brightens the matching register row.

### Title Block
A strip under the map, ink top rule, cells divided by rule hairlines: 11px ink-3 key over a 12px 600 value. Cells: Sheet (host, with "· demo data" when synthetic), Scale (a hatched square of a round byte size), Surveyed area, Parcels, Hatched, Survey date, Surveyor.

### Ledger and Status Keys
Legend rows of swatch, label with hint, and size. Swatches are 18 by 14px with a 1px ink border (14 by 11px inline in the register): hatch for reclaimable, inset double ring for re-downloadable caches, dashed for review by hand, stamp-bordered wash for selected, dotted for cleared.

### Confirm
An inline field-white box with a rule-strong border, replacing the Clear button in place: a plain sentence stating counts, size and that folders are deleted for good, a scrollable list of codes and paths with sizes, then a primary "Delete n" and a default "Keep them" which receives focus. Escape closes it.

### Loading
While scanning, the sheet shows a faint ruled grid (5 by 4 cells in rule at 0.6 opacity), a 17px heading, and a 6px progress track on film with an ink fill that grows over 0.25s ease-out.

## Do's and Don'ts

### Do:
- **Do** give every parcel a code of family prefix plus size rank (`PY-01`) and show the same code on the map and in the register.
- **Do** mark reclaimable land with the 45-degree ink hatch, and reuse that hatch in every legend and key that refers to it.
- **Do** keep ultramarine for selectable state, selection, the Clear and Delete actions, links and focus.
- **Do** separate surfaces with 1px hairlines in rule, rule-strong or ink; keep paper square and controls at 3px.
- **Do** keep motion to state feedback (0.12 to 0.25s colour, width and chevron rotation) and drop it entirely under `prefers-reduced-motion`.
- **Do** label synthetic data as demo data in the header and the title block.

### Don't:
- **Don't** build KPI cards, donut or pie charts; the map and the register are the inventory.
- **Don't** add drop shadows, gradients-as-decoration or rounded cards to the paper.
- **Don't** use a language tint to signal status, success or danger.
- **Don't** use glyph arrows or icon fonts; chevrons are authored SVG in currentColor.
- **Don't** style the sheet into an editorial poster: no display faces, no oversized headings, controls stay standard.
- **Don't** colour a deletion warning red; state irreversibility plainly in body text. Fault rust is for failures.
