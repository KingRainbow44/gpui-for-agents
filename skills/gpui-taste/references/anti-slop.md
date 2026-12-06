# Anti-slop

The marks of generated UI, what replaces each, and which check catches it. Both systems ban all of
them; Tasteful's dealer constrains the first four, and `check` and `lint` catch the rest.

| Slop | Replace with | Caught by |
| --- | --- | --- |
| Violet, purple or indigo accent; stock bright blue | the dealt accent; one of Simple's four tints | `check` (violet ban, hue 235 to 300, Tasteful; WARN on the bright-blue band in a light theme) |
| Gradient fills, glow, glassmorphism, blurred backdrops | flat `background`, `raised` cards, one hairline | `lint` gradient WARN; review |
| Inter, Roboto or system font with no type decision | the dealt pairing, or `.SystemUIFont` on purpose in Simple | DESIGN.md "Type" |
| A shadow on every card | tone plus hairline; the theme's `shadow` is off (it only toggles the Button); Kit popovers, menus, sheets, dialogs and notifications keep their own | `lint` raw-shadow WARN |
| Emoji, dingbats (`✓`, `➜`) or symbol glyphs as icons | `Icon::new(IconName::...)`, one icon family | `lint` emoji-as-icon FAIL (U+26xx pictographs included); glyph-as-icon FAIL for arrows, shapes, `⋮` and `ℹ` outside key labels; glyph-symbol WARN for suits, notes, chess and dice |
| An icon before every item, title and button | icons by rule (`icons.md`) | review |
| Raw hex, `Hsla::parse_hex`, `rgb`/`hsl`/`oklch(`, Tailwind helpers like `red_500()` in UI code | `cx.theme().<role>` | `lint` raw-colour and raw-hex FAIL |
| Stock radius tiers, several radii on one screen | `theme.radius`, `theme.radius_lg`, `rounded_full_style` | `lint` stock-radius FAIL (`rounded_sm()` to `rounded_3xl()`); radius-drift and rounded-full WARN |
| Left-edge bar as the selection marker | fill plus border plus weight on the item's own surface | `lint` edge-bar WARN; Kit Design Guides |
| Font sizes in `px`, display text everywhere | the `text_xs()` to `text_xl()` ramp (it scales with `font.size`); one oversized title only as a dealt signature | `lint` raw-type-size and display-type WARN |
| Pointer cursor on buttons | arrow cursor; pointer only on `Link` | `lint` pointer-cursor WARN |
| A row of multicoloured badges | one neutral badge, or none; hierarchy by grouping | `lint` rainbow-tags WARN; `examples.md` 4 |
| Several primary buttons side by side | one primary per decision area | `lint` many-primaries WARN; `examples.md` 3 |
| Card inside card inside card | one surface, rules and space | `examples.md` 2 |
| Everything in muted grey | primary content in `foreground` | `lint` all-muted WARN; `hierarchy.md` |
| The same sidebar, header and card grid every time | the dealt layout (`layouts.md`) | DESIGN.md "Shell" |
| Dashboard grid of stat tiles as the home screen | the primary task's object, with its one key figure | Kit Design Guides "Start from the task"; `examples.md` 1 |
| Hover-only toolbars | visible primary action plus `DropdownMenu` or `ContextMenu` | Kit Design Guides |
| Oversized empty-state illustration, "Nothing here yet!" | `Empty` with what will appear and the action that creates it | `lint` exclaim WARN; `states.md` |
| "Welcome back", "Seamless", "Supercharge", "AI-powered" | say what the thing does | `lint` slop-copy FAIL |
| Three periods, title case, trailing periods on labels | `…`, sentence case, no period | `lint` ellipsis WARN for `...`; title case (outside the native macOS menu bar) and periods by review (`copy.md`) |
| Lorem ipsum, `TODO:` or placeholder strings shipped | real copy, or the state that explains the absence | `lint` placeholder-copy FAIL |
| Decorative motion: fade-in on every panel, bouncing icons | motion that explains a change, from `motion_tokens()` | review; `motion.md` |
| Text sized by `px(...)` | `text_sm()`, `text_base()`, Kit `Size` | review; Kit Design Guides "Zoom" |

## The one-of-each rule

One accent. One grey family (the palette's `bg`, `surface`, `raised`, `border`, `muted`, `ink`).
One radius scale (`radius`, `radius_lg`, and the derived sm and xl). One icon set: Lucide, as
`gpui_kit::component::IconName` (the 106 defaults `assets::Assets` embeds) or, for any other
glyph, `gpui_kit::assets::IconName` with `AllAssets` or your own `AssetSource` (`icons.md`); a
product icon set replaces it wholesale, never mixes. One UI face, one mono face, at most one
display face used in one place per view. One signature. One layout archetype per window.

## Missing states are slop too

A polished screen with no empty, loading or error state is unfinished. `states.md` lists what to
add; the SKILL checklist requires it.

## Lint suppression

A line the lint gets wrong (a card suit, a musical sharp, a hex string that is data) takes
`// taste: allow <rule>` at its end or on the line above. Name the rule; there is no blanket
switch. Strings inside `log::`, `println!`, `panic!`, `assert!`, `.expect(` and block comments are
never linted.

## When a banned thing is right

A brand's own violet, a photograph as a hero, a gradient that is the data (a heat scale): write
the reason in DESIGN.md "Colour budget" and, for a theme, set `"allow_violet": true` on that
theme entry so `check` passes with the reason on record. The lint WARN stays as a reminder.
