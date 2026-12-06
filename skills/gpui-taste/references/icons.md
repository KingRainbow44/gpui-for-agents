# Icons

An icon in front of every sidebar item, every button, every section title and every empty state is
the stock generated look, and Lucide at its default stroke is the icon set of that look. The fix
is not another icon set. It is fewer icons, placed by rule.

## Where icons go

| Place | Rule |
| --- | --- |
| Toolbar actions | Yes. Icon-only when the glyph is conventional (undo, search, close), icon plus label otherwise. |
| Navigation items | All siblings have one, or none do. Decide per product and write it in DESIGN.md. |
| Status | Yes, always with words: the icon is the second cue beside the colour. |
| Menu items | None, unless every item in the menu has one. |
| Section titles, card titles, form labels | Never. |
| Empty states | One `EmptyMedia` icon at most, in the default variant; `EmptyMediaVariant::Icon` draws a muted rounded tile around it, so leave it off. |
| Buttons with a clear verb | No icon: `Save`, `Cancel`, `Delete` read faster alone. |

An icon never repeats what the label beside it already says unless the whole group is iconed.

## Sizes

Kit sizes icons from the control's `Size`: 14 px in `.small()` controls, 16 px at medium. Leave
them there. Nothing above 20 px outside `EmptyMedia`. Gap between icon and label: 0.375 to 0.5 rem
(`gap_1p5` or `gap_2`); Kit Buttons already set it. A free-standing icon beside text aligns to the
text's centre line with `items_center`, never by a pixel offset.

## Icon-only buttons

Every icon-only Button has an accessible name: `.accessibility_label("Undo")`. A tooltip is not a
name (the `gpui-guidance` skill's `a11y-name-everything` rule; its `a11y-*` rules also cover the
keyboard path).

The tooltip is a separate design decision, and this page owns it. It follows the Kit Design
Guides: add `.tooltip(..)` when the icon's meaning, scope or shortcut needs explaining, and leave
it off a glyph nobody misreads (close, search, copy). That gives three cases:

- Navigation rail items and any icon specific to the product: always a tooltip.
- A pair that is easy to swap (undo and redo) or an action with a shortcut worth teaching: a tooltip.
- Close, search, copy, add: the name alone.

A tooltip uses the same word as the name. The target stays 24 by 24 px or larger
(`accessibility-design.md`).

## The set

One family. `gpui_kit::component::IconName` is the 106 default icons that `gpui_kit::assets::Assets`
embeds: `Folder`, `Inbox`, `Search`, `Settings`, `Plus`, `Check`, `Delete`, `Copy` and the rest of
`default-icons.txt` in `gpui-kit-assets`. `Delete` is Lucide's backspace key, not a bin: removing
an object is `gpui_kit::assets::IconName::Trash` or, better, the worded button `Delete`. The
defaults have no clock either (`assets::IconName::Clock`; Lucide here has no `history`). Every other Lucide icon (`trash`, `archive`,
`square-check`, `list-todo`, 1,830 in all) is `gpui_kit::assets::IconName`, available once the app
registers `gpui_kit::assets::AllAssets` (about 1 MiB more) or its own `AssetSource` with the files
it needs; `Icon::new` takes either enum. Compile the name before writing it in DESIGN.md.

When the glyph you want is not in the set you ship: use the text label. Do not substitute a
near-miss icon (`Folder` for archive), and do not add a second family for one glyph.

## Stance per signature

| Signature | Navigation icons |
| --- | --- |
| `ledger-lines`, `mono-labels`, `margin-notes`, `folio-header` | None. Text-only navigation; the folio numeral or the mono label does the work. `compat.json` keeps these off `rail-list-detail`, whose rail is icons only. |
| `inverted-sidebar` | All items, since the rail may be collapsed to icons. |
| the rest | Either, decided once per product. |

Removing navigation icons alone takes away much of the stock look. Simple (Strata) follows the
platform: icons on sidebar items, as Finder, Settings and Files do.

## Never

Emoji or text glyphs (`✓`, `➜`, `▶`, `⋮`, `Next →`) as icons (`lint` FAIL). An icon in a tinted rounded square. Icons
in two stroke weights. An icon as the only cue to a state. A decorative icon beside a view title.
