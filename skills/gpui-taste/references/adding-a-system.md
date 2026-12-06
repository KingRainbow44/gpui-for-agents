# Adding a system

A system is a folder under `systems/` with two files. Add one when a product or a team wants its
own default instead of Tasteful or Simple.

```
systems/<name>/
  DESIGN.md     the rules: principles, roles, type, radius, density, states, platform notes
  theme.json    a Kit ThemeSet: "<Name> Light" and "<Name> Dark"
```

## theme.json

A Kit `ThemeSet` (`gpui-component` `theme/schema.rs`), partial: `check` needs the keys the checker
requires, listed below:

```json
{
  "$schema": "https://github.com/longbridge/gpui-kit/raw/refs/heads/main/.theme-schema.json",
  "name": "<Name>",
  "author": "<you>",
  "_gpui_taste": { "system": "<name>" },
  "themes": [
    { "name": "<Name> Light", "mode": "light", "radius": 6, "radius.lg": 10, "shadow": false,
      "font.family": ".SystemUIFont", "colors": { "background": "#F6F6F4", "foreground": "#1B1B1A" } },
    { "name": "<Name> Dark", "mode": "dark", "radius": 6, "radius.lg": 10, "shadow": false,
      "font.family": ".SystemUIFont", "colors": { "background": "#161615", "foreground": "#ECECE8" } }
  ]
}
```

Rules the checker enforces:

- Every `colors` key is one of `ThemeConfigColors`' keys (`design.py` carries the list; the
  source of truth is `schema.rs`). Unknown keys are ignored by Kit, so a typo silently falls back.
- Values are hex (`#RRGGBB` or `#RRGGBBAA`). Kit also accepts Tailwind names and gradients; the
  checker refuses them because it cannot measure contrast on them.
- The checker requires (Kit itself falls back silently): `background`, `foreground`, `border`,
  `muted.foreground`, `primary.background`, `primary.foreground`, `ring`, `danger.background`,
  `success.background`, `warning.background`. Everything else falls back the way Kit falls back
  (popover to background, sidebar to a border tint, and so on), and pairs are checked after that
  fallback.
- One `light` and one `dark` theme; a set missing either is a FAIL (`load_theme.rs` looks both up
  by name).
- Contrast pairs and fill visibility as in `accessibility-design.md`, including the 3:1
  `input.border` and `switch.background` strokes.
- `radius <= radius.lg`, integers. `font.size` is the rem root: anything but 16 is a WARN, as are
  `shadow: true`, a platform-only `mono_font.family` and a missing `mode`.
- Violet accents fail unless `_gpui_taste.system` is `simple` or the theme sets
  `"allow_violet": true` (then the reason goes in DESIGN.md).

Keys you most likely want to set beyond the required ones: `muted.background`,
`secondary.background`, `accent.background` (menu hover, and Ghost button hover on every ground, so
make it a translucent ink wash), `popover.background`,
`sidebar.*`, `title_bar.*`, `list.active.*`, `selection.background`, `tab.*`, `table.*`,
`scrollbar.thumb.*`, `chart.1..5`, `base.*` (real hues: Kit paints Rating stars with `base.yellow` and match highlights with `base.blue`).
`systems/simple/theme.json` is a complete example.

Generate a first draft from a palette instead of typing keys: add the palette to
`library/palettes.json` (eight roles per mode, kind weights, a `skeleton` tag, a note; optional
`status`, `chart`, `accent_text`, `prefer`), run `design.py check-library`, then

```bash
python3 scripts/design.py deal --kind utility --palette <id> --type system --radius soft --density regular --signature ink-rule --layout stacked-utility --name "<Name>" --out systems/<name>/theme.json
```

and edit `_gpui_taste.system` to `<name>`. The dealer's role-to-key mapping is in
`systems/tasteful/DESIGN.md`.

## DESIGN.md

Start from `templates/DESIGN.template.md` but write it as a system, not a product: principles,
the role table with light and dark values, the type ramp and faces, radius and density, elevation,
states, platform adaptations, a checklist. `systems/simple/DESIGN.md` is the model. Keep it to
one page; detail belongs in references.

## Registering

Nothing to register. `SKILL.md` step 2 picks a system by folder; name yours there if it should be
offered by default. `design.py check systems/<name>/theme.json` reads `_gpui_taste.system`; pass
`--system simple` to skip the violet ban for a system without that marker.

Fonts other than `.SystemUIFont` must be embedded and registered with `add_fonts` before the first
window. A family from `library/type.json` is already in `<skill>/fonts/`: `design.py fonts --theme`
copies it. Use static files, one per weight: GPUI does not read a variable font's weight axis
(`systems/tasteful/DESIGN.md` "Fonts").

## Checks

`design.py check` is the check a system needs. `checks/` is the skill maintainers' crate: it
loads the shipped theme files through `ThemeRegistry` and compiles every `rust` block in the
skill. Running `checks/check.sh` needs the pinned Rust toolchain and a full Kit build (several
minutes and a few GB the first time; set `CARGO_TARGET_DIR` to share a cache). If you maintain a
system inside the skill, add its theme file to `SYSTEMS` in `checks/lib.rs`; a `rust` block in
your DESIGN.md is compiled by the same script, and `rust,ignore` marks one that needs a file the
skill does not have.
