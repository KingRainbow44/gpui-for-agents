# Tasteful: the dealt system

A generated UI looks generated because every build makes the same safe choices: neutral grey,
Inter, 8 px radius, blue or violet accent, shadowed cards, an icon on everything, and a sidebar,
header and card grid whatever the task. Tasteful removes the choosing. Six dials are dealt per
product from a curated library, the result is written down, and the build follows it. The seed is
random, so two products of the same kind get two hands. Within a product there is exactly one
system.

The Kit Design Guides still govern hierarchy, components, states, overlays and copy. Tasteful
decides the six dials and bans the generated look. It departs from the guides in three named
places, listed under "Exceptions to the Kit Design Guides".

## The deal

```bash
python3 <skill>/scripts/design.py deal --kind <kind> --name "<Product>" --history .gpui-taste/history.json --out themes/theme.json
```

| Dial | Options | What it sets |
| --- | --- | --- |
| **palette** | 18 in `library/palettes.json`, weighted by kind, in seven value skeletons | every `colors` key the dealer writes, both modes (table below) |
| **type** | 15 pairings in `library/type.json`: a UI face, a display face, a mono face, a display weight | `font.family`, `mono_font.family`, the display line |
| **radius** | `sharp` 2/4, `soft` 6/10, `round` 10/16 (`radius`, `radius.lg`; Kit derives sm and xl) | corner scale; `shadow` is always off (it only toggles the Button's shadow) |
| **density** | `compact`, `regular`, `airy` | which Kit `Size` the toolbars, lists and forms use, and the spacing row in `layouts.md`; never `font.size` |
| **signature** | 11 in `references/signatures.md` | the one move that makes the product recognisable |
| **layout** | 8 archetypes in `references/layouts.md` | the window's skeleton: panes, widths, what scrolls, where the primary action lives |

Kinds: `editor` (code, text, documents), `library` (media, notes, reading), `data` (tables,
dashboards, admin), `utility` (settings, launchers, small tools), `creative` (design, audio,
video), `comms` (chat, mail), `personal` (finance, health, habits), `game` (launchers, companions).

**The theme always comes from the dealer.** There is no ready Tasteful theme to copy:
`theme.json` in this folder is a worked example and the checks' fixture, not a default.

Take the deal. Re-deal only when the palette collides with a brand colour or photograph-heavy
content, the pairing fails a readability need (CJK text needs a face that has it), or the layout
cannot hold the task. Write the reason on the Deal line of DESIGN.md
(`templates/DESIGN.template.md`). Pin a dial with `--palette`, `--type`, `--radius`, `--density`,
`--signature`, `--layout` when the product owns that choice (a brand accent); the rest still
deals. Three to five pins prints a WARN: that is choosing, not dealing, and DESIGN.md says why.
All six pinned is the `rebuild:` line, which only reproduces a hand already dealt.

What the dealer guarantees:

- **A new hand per deal.** The seed is random and printed; nothing about the product's
  description feeds it, so the same request made twice gets two hands. Deal once per product.
- **One line rebuilds it.** The `rebuild:` line pins all six dials (and `--contrast high` when
  set). Run again it writes the same bytes, prints no pin warning and never touches the history.
  The contrast variant and the `--type system` fallback both start from it.
- **History.** Consecutive deals avoid the last three palettes, pairings, signatures and layouts,
  and the value skeleton of the last palette. History is a preference: when it leaves only vetoed
  hands (a kind with four signatures has one left), the dealer says so and repeats a recent dial.
- **Vetoes.** `library/compat.json` lists hands that cancel themselves out: a cool grey palette
  with a neutral grotesk and a soft radius (the stock SaaS hand), ink-rule on a palette that
  already rules in ink, a serif display with mono labels (three voices), a hard shadow on a round
  radius or a dark ground, a rail signature on a layout with no rail, a text-only navigation
  signature on the icon-only rail of `rail-list-detail`. The dealer redraws and prints why.
- **No failing file.** A hand that is vetoed or fails `design.py check` is never written. The
  dealer redraws; if the pins leave no passing hand it prints `DEAL: FAIL` with the reasons,
  exits 1 and writes nothing. Secondary text is lifted to 4.5:1 on every ground, and a signature
  whose rail would hide the focus ring is redealt.

## Palette roles to Kit keys

Each palette has eight roles per mode. The dealer maps them onto Kit's `ThemeConfigColors`:

| Role | Kit keys |
| --- | --- |
| `bg` | `background`, `list.background`, `table.background`, `accordion.background`, `title_bar.*`, `status_bar.*` |
| `surface` | `secondary.background`, `muted.background`, `group_box.background`, `sidebar.background`, `tab_bar.*`, `list.head.background`, `skeleton.background`, `description_list.label.background` |
| `raised` | `popover.background`, `tab.active.background`, `switch.thumb.background`, `slider.thumb.background` |
| `ink` | `foreground` and every `*.foreground` on a neutral fill, `caret`, hover, pressed and even-row tints (mixed into the ground until the step shows), the scrollbar thumb (25 %, 38 % on hover); as a translucent wash it is `accent.background`, which Kit paints under hovered menu rows and under Ghost buttons on every ground |
| `muted` | `muted.foreground`, `tab.foreground`, `table.head.foreground` |
| `border` | `border`, `sidebar.border`, `table.row.border`, `window.border`, `chart.grid`: dividers only |
| stroke (derived: `border` mixed toward ink until 3:1) | `input.border`, `switch.background`: the edge of inputs, checkboxes, radios and off switches |
| `accent` | `primary.*`, `ring`, `selection.background` (30 %), `list.active.*`, `slider.background`, `progress.bar.background`, `drag.border`, `chart.1` |
| `accent_ink` | `primary.foreground`, `sidebar.primary.foreground` |

An accent that cannot reach 3:1 against the ground (lemon-print's yellow) is a highlighter, not a
button: the primary button becomes ink, and the ring, slider, progress bar, selected border and
`chart.1` take the palette's `accent_text`. The yellow keeps the text selection and the drop
target. A selected row is the only cue Kit's `ListItem` draws, so its fill is the accent darkened
until an 18 % wash shows on the list ground (1.2:1). Primary hover and pressed states move away
from the label colour, so the label never loses contrast.

Status colours (`danger`, `success`, `warning`, `info`) are shared unless a palette overrides
them. Palettes with a warm accent move danger to crimson; palettes whose brand is red
(porcelain-red, rosewood, newsprint) make danger the ink, so a destructive button is black or
white with an icon and never the brand colour. `check-library` fails a palette whose accent and
danger read as one colour.

Charts: `chart.1` is the accent. `chart.2` to `chart.5` are four more hues at a fixed, moderate
saturation in two lightness tiers, each turned until it is clear of the four status colours and
of the series before it. A palette with no hue (carbon-mono) gets five greys spaced evenly in
contrast instead. All hold 3:1 against the ground; a palette may set its own `chart` list.
`base.*` are fixed hues, never the palette's status overrides: Kit paints Rating stars with
`base.yellow` and match highlights with `base.blue`.

Skeletons: `airy-light` (off-white ground, white cards), `tinted-paper` (a ground visibly tinted
warm, rose or green), `deep-paper` (cards lighter than the window: kraft, mint-ledger),
`coloured-ground` (blueprint: navy in dark, cyanotype blue in light), `dark-first`, `ink-only`
(no hue), `ink-ruled` (newsprint's full-ink hairlines). `check-library` holds every tinted, deep,
coloured and ruled light ground to 1.15:1 or more from white; eight of the 18 light themes meet
it. The other ten (`airy-light`, `ink-only`, and the light side of the two `dark-first`
palettes) are near-white in light mode by design, and there the signature, layout and type carry
the difference. `dark-first` and `coloured-ground` open in dark (`START_MODE` in
`templates/load_theme.rs`). These are measured values; no rendered screenshot backs them.

## The worked example

`theme.json` is the hand `kraft / editorial / sharp / regular / ink-rule / sidebar-document` for a
`library` kind, named Almanac: a brown-paper ground with lighter sheets, bottle green, Newsreader
titles over Source Sans 3, square corners, section rules in ink, a text sidebar and a capped
document column. It exists so the loader template and the checks have something real. Do not
copy it into a product; deal.

## Fonts

The dealt file names the pairing's families (`font.family`, `mono_font.family`). GPUI resolves a
family name as-is; one that is neither installed nor embedded logs `failed to load font` and
renders in the fallback face, with no error. So the skill ships the fonts: every family in
`library/type.json` is under `<skill>/fonts/<slug>/` as upstream's unmodified static `.ttf`
files, with its `OFL.txt` and a `source.json` (upstream URL and SHA-256 per file). All are SIL
Open Font License 1.1. Copy the ones the theme names into the app, register them before the
first window, and prove it:

```bash
python3 <skill>/scripts/design.py fonts --theme themes/theme.json --out assets/fonts
python3 <skill>/scripts/design.py check themes/theme.json --fonts assets/fonts --src src/
```

`fonts` copies each family to `assets/fonts/<slug>/` with its `OFL.txt` (the licence must travel
with the files; keep it there and ship it with the app) and prints the `add_fonts` call with one
`include_bytes!` line per file, relative to `src/` (`--rs-dir <dir>` when the `.rs` file that
calls `add_fonts` lives elsewhere). `--type <pairing>` does the same without a theme file. Paste the
list into `install_fonts` (`templates/load_theme.rs`) and call it before `install_theme`. The
printed list has every file of each family; it is shortened here:

```rust
use std::borrow::Cow;

fn install_fonts(cx: &mut App) {
    cx.text_system()
        .add_fonts(vec![
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Regular.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Medium.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Semibold.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/newsreader/Newsreader16pt-Medium.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-code-pro/SourceCodePro-Regular.ttf")),
        ])
        .expect("bundled fonts load");
}
```

`check --fonts` reads the family names out of the app's font files and fails any family the theme
or the display line names that no file carries. For a bundled family it also fails when the file
of the display weight, or of weight 400 of the UI or mono face, is missing, and warns for any
other weight's file. `--src` fails when nothing calls `add_fonts(`. Without `--fonts`, `check` only
holds the names to the skill's own bundle and warns that the app's copy was not looked at.

### What GPUI does with the files

Read from `gpui-pre` 0.3.15 and `zed-font-kit`, and run by `checks/fonts.rs` on macOS; Windows and
Linux were not run. The variable-font line was also probed once with Space Grotesk's variable
file: weights 300 to 700 all drew the same face.

- `add_fonts` keeps each file as one face under the family name the file reports. A request picks
  the family by exact name, then the nearest weight among its faces. A missing weight is never
  synthesised: GPUI draws the nearest file and says nothing.
- **One file is one weight.** GPUI sets no variation axis, so a variable font gives its default
  instance for every weight asked. That is why the bundle is static files only, and why the
  variable builds of Newsreader, Fraunces and Space Grotesk are not in it.
- The family name is the file's, not the marketing name. The static Newsreader and Fraunces exist
  only per optical size, so the bundled cuts are `Newsreader 16pt` and `Fraunces 9pt`, and
  `type.json` asks for exactly those names.

Every weight a pairing needs (400, 500 and 600 for the UI face, the display weight, 400 for the
mono) has its own file, and the checks resolve each one through GPUI. The exceptions, all
upstream's:

| Family | Has | Effect |
| --- | --- | --- |
| iA Writer Quattro S (UI face of `humanist-mono`) | 400 only: its Bold file reports weight 400, so GPUI cannot tell it from Regular and `fonts` leaves it out | Every UI weight draws Regular. Rank comes from size, colour and the Duo S title; say so in DESIGN.md "Type" |
| iA Writer Duo S, iA Writer Mono S, Space Mono | 400, 700 | 500 and 600 draw Regular |
| Red Hat Mono | 400, 600, 700: its Medium file reports 565 and is left out | 500 draws Regular |
| Space Grotesk | 400, 500, 700 | The `space` display weight is 700, not 600 |
| Fraunces 9pt | 400, 600, 700 | None: the display weight is 600 |
| Instrument Serif | 400 | None: the display weight is 400 |

The `numeral-display` figure asks the mono face for 500, so under Space Mono, Red Hat Mono and
iA Writer Mono S it draws Regular. iA Writer, Plex (IBM Plex Sans and Mono) and Source (Source Sans 3 and
Source Code Pro) are Reserved Font Names: a subset or edited copy must be renamed, so ship the
files as they are.

### Without the bundle

`--type system` is the no-bundle option: it names `.SystemUIFont`, leaves the mono to Kit, needs no
files and no `add_fonts`, and leans on palette, signature and layout. Use it when the product
needs the platform face (an OS utility, a mostly non-Latin audience) or cannot carry what a pairing adds to the binary (about 0.5 to 3.1 MB). Run the `rebuild:` line with `--type system` and say
so in the report. `compat.json` vetoes the system face with the three cosmetic signatures, so if
the dealer answers `DEAL: FAIL`, drop `--signature` from the line so that dial is dealt again; the
pin WARN this prints is answered by the font reason. A rebuild writes no history, so change `type`
(and `signature`, if it was dealt again) in the last entry of `.gpui-taste/history.json` to what
you shipped. Do not add `--history` to the line: it would append a second entry for the same
product.

A face of your own (a brand font) goes under `assets/fonts/` the same way; `check --fonts` then
reads its family name from the file, and its licence is yours to check.

The UI and mono faces come from the theme. The display face is used by code, in one helper, with
the constants the dealer prints on its `type consts:` line:

```rust
use gpui_kit::component::ActiveTheme as _;

const DISPLAY: &str = "Newsreader 16pt";
const DISPLAY_WEIGHT: FontWeight = FontWeight(500.);

/// The one display line of a view: its title or its key figure.
fn display(text: SharedString, cx: &App) -> impl IntoElement {
    div()
        // taste: allow display-type
        .text_3xl()
        .line_height(relative(1.1))
        .font_family(DISPLAY)
        .font_weight(DISPLAY_WEIGHT)
        .text_color(cx.theme().foreground)
        .child(text)
}
```

## Exceptions to the Kit Design Guides

The guides say: platform UI font for interface text, monospace only for code, identifiers,
shortcuts and aligned numbers, text between 12 and 20 px. Tasteful breaks that in three places and
nowhere else:

- **A bundled UI face.** The platform face is what every other app on that OS already wears, so
  the pairing is one of the six dials. The cost is real: the fonts ship inside the binary, and
  CJK, Arabic and other scripts fall back to the platform face. A product that needs the
  platform face (an OS utility, a mostly non-Latin audience) rebuilds with `--type system`,
  which is the guide's rule again.
- **Mono outside code**, only where the deal says so: section labels and metadata under
  `mono-labels`, status Tags under `stamp-badges`, and the one view title under the `mono-first`
  and `humanist-mono` pairings. Body text, controls, menus and list rows stay in the UI face
  under every deal. No uppercase or letter spacing on text that may be CJK.
- **One display line at 30 px** per view (a title or a key figure), as in Simple.

## Type and spacing

Ramp: caption `text_xs` (12), body `text_sm` (14), subtitle `text_base` (16) at 500, title
`text_xl` (20) at 600, display `text_3xl` (30) in the display face and weight. Line height 1.25
for UI text, 1.45 for prose, 1.1 for the display line. At most three text colours (`foreground`,
`muted_foreground`, the accent as a link) and three weights per view. Aligned figures use the
mono face. Prose is capped at 68 characters. One emphasis per row.

Spacing: 4 or 8 px inside a group, 16 between groups, 24 to 32 between sections. Reach for a
bigger gap before a divider, and for a divider before a box. Recipes for the list row, detail
header, form group, key and value block and toolbar: `references/hierarchy.md`.

## Density

`font.size` is Kit's rem root and stays 16. Density is a `Size` policy for a whole region:

| Density | Toolbars, tables, trees | Forms, dialogs | Rows | Content padding | Toolbar |
| --- | --- | --- | --- | --- | --- |
| compact | `.small()` | medium | 28 px | 12 px | 36 px |
| regular | medium | medium | 32 px | 16 px | 40 px |
| airy | medium | `.large()` on the primary form | 40 px | 24 px | 40 px |

Change density per region, never per control. Interactive targets stay 24 by 24 px or larger in
every density: compact means `.small()`, never `.xsmall()`.

## What makes it not cookie-cutter

- **The deal differs per product** and is recorded, so a reviewer can tell intent from accident.
- **The skeleton differs, not just the hue.** The layout archetype changes the window's shape in
  every deal. The palette skeleton changes its values in dark mode and in half the light themes;
  the airy and ink-only light themes are near-white and lean on the other dials.
- **One signature, everywhere it applies.** A signature used once is a glitch; used on every
  surface of its kind it is identity.
- **The accent is scarce.** Primary button, ring, selection, progress. Count the accent fills on a
  screen: one per decision area.
- **Type does the talking.** The display face appears in one place per view (title or key figure);
  body stays in the UI face. Hierarchy from size and weight before colour.
- **Icons are placed by rule**, and several signatures run navigation without any
  (`references/icons.md`).
- **No decoration without a job.** No glass, glow, gradient, blurred backdrop, icon tiles,
  oversized empty-state illustration or badge rows (`references/anti-slop.md`,
  `references/examples.md`).

## Required states

Every screen ships empty, loading, error, offline or read-only where it applies, disabled,
focus-visible, hover, pressed and selected, in both themes and in the high-contrast variant
(`references/states.md`, `references/accessibility-design.md`). The dealer cannot check this; the
checklist in SKILL.md does.

## Checklist

- The Deal line of DESIGN.md is the deal; the build matches it, layout included.
- The fonts the theme names were copied with `design.py fonts`, their `OFL.txt` files kept, and
  registered before the theme; `check --fonts --src` passes. Or the hand was rebuilt with
  `--type system`.
- One accent, one grey family, one radius scale, one icon set, one UI face, one mono face.
- The signature appears on every surface of its kind and nowhere else.
- No violet, no gradient, no glass, no emoji icons, no stock shadow on cards.
- The squint test in `references/examples.md` is answered in DESIGN.md.
- `design.py check themes/theme.json` and `design.py lint src/` pass; kept WARNs have reasons.
