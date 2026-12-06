# <Product> design

System: Tasteful | Simple (Strata)
Deal: palette=<id> type=<id> radius=<sharp|soft|round> density=<compact|regular|airy> signature=<id> layout=<id>. <One sentence on why it fits, or "as dealt".>
Rebuild: `<the rebuild: line the dealer printed>`
Simple instead: tint=<steel|teal|iris|graphite>, layout=<id> chosen because <task reason>.
Theme file: `themes/theme.json` (`<Name> Light`, `<Name> Dark`), loaded by `src/theme.rs`. High contrast: `themes/theme-contrast.json`.
Fonts: <copied to assets/fonts with `design.py fonts`, OFL.txt kept, `check --fonts --src` passes | rebuilt with --type system because ...>. Weights the pairing lacks: <none | from the table in systems/tasteful/DESIGN.md "Fonts">.

## Task

- Primary task:
- Object being viewed or changed:
- Actions that stay visible:
- Information needed to decide:
- Keyboard path:

## Shell

Layout: <rail-list-detail | sidebar-document | inspector-right | command-first | table-with-drawer | stacked-utility | timeline | board> (`references/layouts.md`).
Panes and their min / default / max widths in rem, and which pane takes the surplus:
The one region that scrolls:
Where the primary action lives:
What collapses at the minimum window size:

## Signature

Where `<signature>` appears (every surface of its kind):
Where it must not appear:

## Type

UI face: <family or .SystemUIFont>. Display face: <family>, weight <n>, used for: <one place per view>.
Mono face: <family>, used for: code, identifiers, shortcuts, aligned numbers.
Ramp: caption `text_xs`, body `text_sm`, subtitle `text_base`, title `text_xl`, display `text_3xl`.
Text colours used (three at most): Weights used (three at most):

## Icons

Navigation icons: <all items | none>. Icon-only buttons and their tooltips:
Glyphs outside the 106 defaults, and how they are shipped (`AllAssets` or own `AssetSource`):

## Density

<compact | regular | airy>: which regions use `.small()` / medium / `.large()`.

## Colour budget

Accent fills per screen (one per decision area):
Status colours and what each means here:
Exceptions (a raw colour that is data, a brand mark) and why:

## States

| Surface | Empty | Loading | Error | Read-only / offline | Disabled |
| --- | --- | --- | --- | --- | --- |
| <list> | | | | | |
| <detail> | | | | | |
| <form> | | | | | |

## Lexicon

| Object or command | Term | Never |
| --- | --- | --- |
| | | |

## Platform notes

Modifier display, title bar content, menus, inactive-window treatment, anything that differs per OS.
Run on: <macOS | Windows | Linux>. Not verified on:

## Squint test

Shots: `.gpui-taste/shots/` (light, dark; default and minimum size; window frontmost). Missing shots and why:
1. Eye lands first on:
2. Accent fills on screen:
3. Distinct greys:
4. Signature visible at:
5. Layout recognisable without colour:
6. Could it be the previous deal or an admin template:
7. Dark keeps the hierarchy:
8. At minimum size:

## Kept warnings

`design.py check` / `lint` WARNs kept, one line each with the reason.
