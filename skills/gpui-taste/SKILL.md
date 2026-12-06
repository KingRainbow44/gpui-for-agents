---
name: gpui-taste
description: Design systems for GPUI and GPUI Kit (gpui-kit 0.12) desktop apps. Use whenever a task designs, styles, themes, restyles, polishes or reviews the look of a GPUI Kit interface, writes or edits a Kit theme.json (ThemeSet), picks colours, type, radius, density or spacing, adds empty, loading, error, focus or selected states, or when a user says a GPUI app looks generic, templated or "AI-made". Ships two systems, Simple (native, system-like) and Tasteful (dealt variance, the default), a theme dealer and checker, layout archetypes, and the OFL fonts of every type pairing, and recipes the checks crate compiles.
---

# gpui-taste

Layers on top of the Kit Design Guides (skill `gpui-kit-design-guides`). It departs from them only
in the exceptions a system's DESIGN.md states by name (Tasteful's bundled faces and mono labels,
the 30 px display line).
The Design Guides decide hierarchy, components, states, copy and overlays. This skill decides
what the product looks like inside those rules: its theme file, its type, its layout archetype,
its one signature, and the bans that keep it from looking generated. The `gpui-guidance` skill's
`a11y-*` rules cover the programmatic half of accessibility; apply both.

`<skill>` is this folder. Scripts are stdlib Python 3. Every Rust recipe assumes
`use gpui_kit::*;` and `use gpui_kit::prelude::*;` (the second brings `.when(..)` into scope).

## Two systems

| System | When | Folder |
| --- | --- | --- |
| **Tasteful** (default) | Any product, unless the user asks for native or plain | `systems/tasteful/` |
| **Simple** | User says native, plain, system-like, "looks like a Mac/Windows app", or an OS utility | `systems/simple/` |

Each folder holds `DESIGN.md` (the rules) and `theme.json` (a Kit `ThemeSet` with one light and
one dark theme). Simple's `theme.json` is the product theme. Tasteful's is only a worked example:
a Tasteful theme always comes from the dealer. A user's own system goes in `systems/<name>/` the
same way (`references/adding-a-system.md`).

## Workflow

1. **Read the Kit Design Guides** (`<skill>/../gpui-kit-design-guides/references/design-guides.md`
   when installed beside this skill) and the "Start from the task" list: primary task, object,
   actions, states, keyboard path. Write them down.
2. **Pick the system.** Tasteful unless the user asked for native or plain. Read its `DESIGN.md`.
3. **Get the theme.**
   Tasteful: deal, do not choose. The kind is one of
   `editor library data utility creative comms personal game`.
   ```bash
   python3 <skill>/scripts/design.py deal --kind <kind> --name "<Product>" --history .gpui-taste/history.json --out themes/theme.json
   ```
   Run it once per product. The seed is random, so two products never share a hand by accident.
   It prints the six dials it dealt (palette, type, radius, density, signature, layout), the
   `design.py fonts` command for its faces, and a `rebuild:` line that reproduces the file byte for byte; paste that
   line into DESIGN.md. Keep the deal; re-deal only when the palette collides with the product's
   brand colour or a photograph-heavy UI, or the layout cannot hold the task, and say so in
   DESIGN.md. Never copy `systems/tasteful/theme.json`.
   Then copy the fonts the theme names. They ship with this skill (`fonts/`, all OFL), so nothing
   is downloaded:
   ```bash
   python3 <skill>/scripts/design.py fonts --theme themes/theme.json --out assets/fonts
   ```
   It copies each family and its `OFL.txt` to `assets/fonts/<slug>/` and prints the `add_fonts`
   call for step 5. Keep the licence files and ship them with the app. A product that must use
   the platform face rebuilds with `--type system`, which needs no files
   (`systems/tasteful/DESIGN.md` "Fonts").
   Simple: copy `systems/simple/theme.json`, or build a tint with
   `design.py strata --accent <steel|teal|iris|graphite> --out themes/theme.json`.
4. **Write the product's DESIGN.md** from `templates/DESIGN.template.md`: the deal, the layout
   with its pane widths, the one signature and where it appears, the type ramp, density, the
   icon stance, the states list, the lexicon, and any exception with its reason. One page.
   Everything later is checked against it.
5. **Load the fonts and the theme** (`templates/load_theme.rs`): paste the printed `add_fonts`
   list into `install_fonts` and call it before `install_theme` (skip both for `.SystemUIFont`);
   embed `theme.json`, register it in `ThemeRegistry`, set both modes, follow the system appearance (a dark-first deal sets
   `START_MODE` instead). Its `main` is the window wiring: `window_options()` with the minimum
   size and the per-OS title bar (`references/platform.md`), then `cx.activate(true)`. Build the high-contrast variant from the `rebuild:` line, never from the
   step 3 command, which would deal a new hand: append
   `--contrast high --name "<Product> Contrast" --out themes/theme-contrast.json`, and offer it
   in Settings.
6. **Build with tokens, on the dealt skeleton.** Every colour is `cx.theme().<role>`, every radius
   `cx.theme().radius` or `radius_lg`, every size a Kit `Size` or a `rem` helper. Start from the
   layout archetype (`references/layouts.md`), then the recipes: `references/hierarchy.md`,
   `references/signatures.md`, `references/states.md`, `references/icons.md`,
   `references/motion.md`, `references/platform.md`. Read `references/examples.md` once: five
   screens as agents usually write them, each beside its fix.
7. **Check.**
   ```bash
   python3 <skill>/scripts/design.py check themes/theme.json --fonts assets/fonts --src src/
   python3 <skill>/scripts/design.py lint src/
   ```
   `--fonts` and `--src` are for a theme that names bundled faces; leave them off for
   `.SystemUIFont`. Without `--fonts` the family names are only held to the skill's own bundle
   and the app's copy is a WARN. The paths are the app's own: for a Cargo example folder keep `themes/` and
   `assets/fonts/` inside it and pass that folder in place of `src/`. Fix every FAIL. A WARN stays only with a one-line reason in DESIGN.md. A line the lint gets
   wrong takes `// taste: allow <rule>`: the one display line of a view takes
   `// taste: allow display-type`. `all-muted` counts explicit `.text_color` calls only, so text
   that inherits `foreground` from the root is not counted; when most of the screen is such text,
   keep the WARN with that reason instead of deleting muted colours.
8. **Look at it.** Run the app, capture light and dark at the default and the minimum window size
   into `.gpui-taste/shots/` with the window frontmost, and answer the eight squint questions in
   `references/examples.md` in DESIGN.md ("The squint test" there has the capture commands). A
   shot you could not take is listed as missing and its questions are answered "not seen", never
   from the code. If the app cannot be run here, say so in the report; do not skip silently.
9. **State checklist** before calling it done: each screen has empty, loading, error, disabled,
   focus-visible, hover, selected and read-only treatments (`references/states.md`), in both
   themes and the high-contrast variant, at two base font sizes, with reduced motion on, and with
   the window inactive.

## Scripts

| Command | Does |
| --- | --- |
| `design.py deal --kind K [--name N] [--history F] [--seed S] [--contrast high] [--out F] [--palette P --type T --radius R --density D --signature S --layout L]` | Deals a Tasteful Kit ThemeSet (light + dark) and six dials from a random seed (`--seed` fixes it). History avoids the last three palettes, pairings, signatures and layouts and the last palette skeleton, unless that leaves only vetoed hands. A hand `library/compat.json` vetoes or the checker fails is redrawn with the reason printed; it is never written. If the pins allow no passing hand the command prints `DEAL: FAIL`, exits 1 and writes nothing. All six dials pinned is a rebuild: same file, no history entry. Three to five pins is a WARN; so is a pin the kind gives no weight (`--type system` excepted). |
| `design.py strata [--accent A] [--contrast high] [--name N] [--out F]` | Builds the Simple system's ThemeSet from `systems/simple/palette.json` with one of its four tints. |
| `design.py check theme.json [--system simple\|tasteful] [--fonts DIR] [--src DIR]` | Validates a Kit ThemeSet: one light and one dark theme, keys exist in `ThemeConfigColors`, hex parses, required keys, WCAG text pairs at 4.5:1 on Kit roles (status labels, error text, hover and pressed primary, secondary text on every fill), 3:1 non-text marks (ring on three grounds, `input.border`, off switch, slider, progress, selected border), visible states (menu hover, Ghost button hover on the window, secondary and sidebar grounds, list hover, secondary hover, selected list and table rows, active sidebar row), chart series that read as one, violet ban (Tasteful, hue 235 to 300), radius sanity. `--fonts` reads the family names out of the app's `.ttf`/`.otf` files and fails a family the theme names but no file has, or a bundled family without the file of the display weight or of weight 400 of the UI or mono face; `--src` fails when no `.rs` file calls `add_fonts(`. Without `--fonts` the names are held to the skill's bundle only. WARN: the app's fonts not checked, a bundled family missing any other weight's file, `font.size` not 16, `shadow: true`, a platform-only mono family, a missing `mode`, stock bright blue, a chart colour under 3:1 or on a status colour. |
| `design.py fonts (--theme theme.json \| --type T) [--out DIR] [--rs-dir DIR]` | Copies the bundled files of the families a ThemeSet names (or a pairing uses) to `DIR/<slug>/` (default `assets/fonts`), each with its `OFL.txt`, and prints the `add_fonts` call with one `include_bytes!` line per file, its path relative to `--rs-dir` (default `src`). Leaves out the two files GPUI cannot reach by weight. Copies nothing for `.SystemUIFont`. FAIL on a family the skill does not bundle. Last line `FONTS: PASS\|FAIL`. |
| `design.py check-library` | Every palette in `library/` at normal and high contrast, accent against danger, a tinted skeleton's light ground at 1.15:1 or more from white, and `compat.json` ids. Every font file against the SHA-256 of its upstream in `source.json`, an `OFL.txt` per family, and every family and weight `type.json` needs against the files. Reports how many palettes veto `inverted-sidebar`. |
| `design.py lint <paths>` | `.rs` files. FAIL: emoji, dingbats and U+26xx pictographs as icons (`emoji-as-icon`), arrows, geometric shapes, `⋮`, `⋯` and `ℹ` standing in for an icon (`glyph-as-icon`; a key label such as `⌘K` or `Ctrl+↑`, or a line that builds a `Kbd`, is exempt), slop copy (`Oops`, a bare `Something went wrong`, `Unlock the power of`), placeholder text, raw colours (six or eight digit hex literals, `Hsla::parse_hex`, `Hsla { .. }`, `rgb`/`hsl`/`oklch(`, `opaque_grey(`, Tailwind helpers and names), stock radius tiers `rounded_xs()` to `rounded_3xl()` on any corner. WARN: px font sizes, text above `text_xl()`, stock or blurred shadows, gradients, translucent windows, thick one-edge borders, `rounded_full()`, pointer cursors, radius drift, more than one `.primary()` in a fn, more than four Tag colours, mostly-muted text, card suits, notes, chess and dice glyphs (data, never icons), `...`, `!`. Test code is skipped: `#[cfg(test)]` blocks, `tests/` and `benches/` folders, `tests.rs`, `*_test.rs`, `*_tests.rs`, `test_*.rs`; so is anything under a cargo build directory below the given path. Element ids are skipped; so are strings in logs, panics, asserts, `.expect(` and block comments. `format!` and `t!` strings are linted. A file named `theme.rs` or `tokens.rs`, or one with the marker `gpui-taste: tokens` in its first five lines, is exempt from the colour rules. `// taste: allow <rule>` suppresses one rule on its line or the next. |
| `design.py selftest` | Asserts the lint rules, the colour maths and the font copy and check on fixed probes. |

Exit code 1 on any FAIL, 2 on a path that does not exist; linting zero files is a FAIL. Last line
is `CHECK: PASS|FAIL`, `FONTS: ...`, `LIBRARY: ...`, `LINT: ...`.

## Hard rules (both systems)

- Tokens before values: no hex, `rgb`, `hsl`, `oklch`, Tailwind colour helpers or stock
  `rounded_xs()` to `rounded_3xl()` in application UI (lint FAIL); `rounded_full()` is a WARN, use
  `rounded_full_style(cx)`.
- One accent, one grey family, one radius scale, one icon set (Lucide through Kit, `icons.md`),
  one UI face, one mono face, one layout archetype per window. No emoji or text glyphs as icons.
  No purple or violet accent in Tasteful. No gradients (lint WARN), glass, blur or glow (review)
  without a brand reason written in DESIGN.md.
- Button for application actions, Link only for URLs and mail. One primary button per decision
  area. Selected state on the item's own surface, never a side bar. Escape closes the topmost
  overlay.
- Every interactive thing shows rest, hover, pressed, focus-visible, selected, disabled, loading
  and error distinctly, and never by colour alone. Error text is `danger`, never
  `danger_foreground`.
- Pointer targets are 24 by 24 px or larger in every density.
- Honour reduced motion; motion durations come from `cx.theme().motion_tokens()`.
- Copy: sentence case (title case only in the native macOS menu bar), no final period on labels, `…` on every Button or MenuItem that opens a
  dialog, sheet or window or needs more input, errors say what happened and what to do
  (`references/copy.md`).

## Files

- `systems/simple/` Strata: `DESIGN.md`, `palette.json` (tones and tints), `theme.json`.
  `systems/tasteful/` the dealt system and its worked example.
- `references/` layouts, hierarchy, signatures, icons, examples (slop beside fix, the squint
  test), states, anti-slop, platform, motion, copy, accessibility-design, adding-a-system.
- `templates/` `DESIGN.template.md`, `load_theme.rs`.
- `library/` palettes, type pairings and `compat.json` vetoes the dealer draws from.
- `fonts/<slug>/` the 33 families of the type pairings: upstream's static `.ttf` files unmodified,
  `OFL.txt`, and `source.json` with each file's URL and SHA-256. 18 MB, SIL OFL 1.1.
- `checks/` the maintainers' cargo crate: it loads both theme files through `ThemeRegistry`,
  compiles every `rust` block in this skill, and adds every bundled font to the OS text system
  to prove each family and weight in `type.json` resolves (`fonts.rs`; run on macOS only). Not
  needed to use the skill. `checks/check.sh` needs the pinned toolchain and a full
  Kit build: several minutes and a few GB the first time.

## Report

End with: the system, the deal (palette, pairing, radius, density, signature, layout) and its
`rebuild:` line, or "Simple" and the tint, the `CHECK:` and `LINT:` lines, any WARN kept and why,
the states covered, the squint answers or why no screenshot was taken, and what was not verified
(fonts not checked with `--fonts`, a weight the pairing lacks, a platform not run).
