# Strata: the Simple system

Strata is a quiet, layered, system-font design for GPUI Kit apps that should feel like they came
with the OS, on macOS, Windows and Linux alike. It starts from Fluent's four ideas (light, depth,
motion, material) and from what SwiftUI, Material and Adwaita agree on, and restates each as one
rule that Kit can express on every platform. It copies no kit's values: the neutrals, radii and
layer order below are Strata's own. `theme.json` (`Strata Light`, `Strata Dark`) is built from
`palette.json` by `design.py strata`; this file is the reasoning and the rules.

## Principles

1. **Depth is tone.** Three surface tones carry depth: base, raised, surface. Shadows belong to
   Kit's popovers, menus and dialogs only.
2. **Light is an edge.** A raised surface catches light on one edge (`strata_edge` below), and
   the focus ring is the only saturated light on screen.
3. **Motion follows depth.** A layer enters from the edge it belongs to and leaves the same way.
4. **No material.** Fluent's Mica and macOS vibrancy do not exist on every desktop, and a
   translucent pane makes text contrast depend on the wallpaper. Strata is opaque everywhere.
5. **One accent tint.** One of four tints marks the default commitment, focus, selection and
   progress. Nothing else is coloured unless it carries status.
6. **System type, small ramp.** `.SystemUIFont` at five sizes and three weights.
7. **Tokens are the same on every OS.** Chrome, modifier keys and scrollbars follow the platform;
   tokens do not, with one exception: the inactive window.

## Layers

One neutral family, tinted faintly toward the accent's blue (hue 210, 4 to 8 % saturation) so the
greys belong to the accent instead of sitting beside it.

| Role | Kit keys | Light | Dark | Used for |
| --- | --- | --- | --- | --- |
| base | `background`, `title_bar.*`, `status_bar.*`, `accordion.background` | `#F1F3F5` | `#1A1C1F` | window, chrome, scrolling canvas |
| rail | `sidebar.background` | `#EAEDF0` | `#1F2225` | navigation, one step off base |
| raised | `popover.background`, `group_box.background`, `list.background`, `table.background`, `tab.active.background` | `#FFFFFF` | `#25282C` | content pane, cards, popovers |
| surface | `secondary.background`, `muted.background`, `tab_bar.background`, `list.head.background`, `skeleton.background` | `#E5E8EB` | `#2E3237` | secondary fills, headers, segmented tracks |
| ink | `foreground`, `*.foreground` | `#181B1F` | `#ECEEF0` | text, icons |
| muted | `muted.foreground`, `tab.foreground`, `table.head.foreground` | `#596069` | `#A2A8B0` | metadata, help, inactive tabs |
| hairline | `border`, `sidebar.border`, `table.row.border` | `#D2D6DB` | `#3B4046` | dividers between regions and rows |
| stroke | `input.border`, `switch.background` | `#888B90` | `#6D7176` | the 3:1 edge of inputs, checkboxes, radios, off switches |
| accent | `primary.background`, `ring`, `list.active.border`, `slider`, `progress.bar` | `#3A6185` | `#8CB4DC` | one commitment per decision area |

**Topology.** Navigation and chrome sit on base and rail. The primary content pane is raised and
full-bleed: it meets the window edge and the rail with a hairline, with no margin, radius or card
around it. Cards exist only inside a scrolling base canvas (a settings page, a dashboard of
independent objects). This reads correctly on all three desktops: the content is the lightest
plane and the rail is visibly a different one. A card never sits on a raised pane, and a raised
pane never floats in base with a margin on four sides.

Hairline and stroke are different jobs. A hairline divides and may be faint. A stroke is the only
thing that says "this is a control", so it holds 3:1 against the ground.

Hover fills are the ground mixed toward ink until the step shows (1.1:1 or more); `accent.background`
is a translucent ink wash, because Kit paints it under a Ghost button on base, rail and surface as
well as in menus. Selection is the accent at 18 % alpha (Kit
clamps `list.active.background` to 20 %). Kit's `ListItem` draws that fill alone; no Kit component
reads `list.active.border`, so a custom row that wants it draws a full border, never one edge.

Status: `danger`, `success` and `warning` are the only other hues. `info` is a neutral ink-grey
(`#3D4753`, `#AEB8C4`), so an informational alert never competes with the primary button.

## Accent

| Tint | Light | Dark |
| --- | --- | --- |
| `steel` (default) | `#3A6185` | `#8CB4DC` |
| `teal` | `#2B6B6B` | `#7CC4C2` |
| `iris` | `#46558A` | `#A9B6E8` |
| `graphite` | `#3D4753` | `#C5CDD6` |

```bash
python3 <skill>/scripts/design.py strata --accent teal --name "Strata Teal" --out themes/theme-teal.json
```

Native apps take the user's accent. GPUI has no API for the OS accent colour, and a raw OS accent
would have uncontrolled contrast anyway, so Strata offers a fixed set: each tint passes every pair
in both modes and stays 30 degrees of hue away from danger, warning and success. Ship one, or
build several files and let Settings switch between them (`templates/load_theme.rs` loads any
number of sets). Warm tints are absent on purpose: clay sits on danger and ochre on warning.

## Type

| Step | Helper | Size at rem 16 | Weight | Line height | Use |
| --- | --- | --- | --- | --- | --- |
| caption | `text_xs()` | 12 | 400 | 1.25 | timestamps, table captions, help under a field |
| body | `text_sm()` | 14 | 400, 500 for row titles | 1.25, 1.45 for prose | controls, lists, prose in panels |
| subtitle | `text_base()` | 16 | 500 | 1.25 | section titles, dialog titles |
| title | `text_xl()` | 20 | 600 | 1.25 | window or page title |
| display | `text_3xl()` | 30 | 600 | 1.1 | one key figure on a summary card, never a label |

Display at 30 sits outside the Kit guide's 12 to 20 range; it is the one exception, for a numeral
or hero slot only. At most three text colours and three weights per view; aligned figures use the
mono face; prose is capped at 68 characters. Recipes: `references/hierarchy.md`.

`font.family` is `.SystemUIFont`; GPUI resolves it to SF Pro, Segoe UI Variable or the desktop's
UI font. `mono_font.family` is left unset so Kit picks Menlo, Consolas or DejaVu Sans Mono and
falls back when one is missing. Body is 14 on every OS (macOS sets it at 13, GNOME near 14.7); the
rem root makes one value and zoom moves it. `font.size` stays 16: Kit controls, icons and spacing
scale from it. Zoom changes `font.size`; density changes `Size`.

## Grid, radius, density

- Spacing: Kit's scale (`gap_1` 4, `gap_2` 8, `gap_3` 12, `gap_4` 16, `gap_6` 24, `gap_8` 32).
  Inside a group: 4 or 8. Between groups: 16. Between sections: 24 to 32. Content padding 16,
  toolbar height 40 (36 in a `.small()` region).
- Radius: `radius` 6 for controls, `radius.lg` 10 for cards, popovers and dialogs, `window.radius`
  10. It is the middle of what the desktops use (macOS about 6 and 10, Adwaita 6 and 12,
  Material 8 and 12, Fluent 4 and 8), so it looks at home on each. Pills and avatars use
  `rounded_full_style(cx)`.
- Density: Kit medium everywhere, 32 px controls on every OS. One height is a deliberate
  cross-platform choice. Toolbars, tables and trees may go `.small()` (24 px) for the whole
  region, which is also how a macOS build gets its tighter toolbar. Never `.xsmall()` for a whole
  window.
- Hit targets: 24 by 24 px at least, compact regions included. `.xsmall()` (20 px) is interactive
  only with padding that brings the target to 24.
- Layout: pick the archetype the task needs from `references/layouts.md`.

## Elevation and the lit edge

| Level | Treatment | Who draws it |
| --- | --- | --- |
| window, rail | base and rail tones, hairlines between regions | you, with `background`, `sidebar` and `border` |
| content pane | raised, full-bleed, hairline where it meets chrome | you, with `popover` or Kit `list`/`table` |
| card on a base canvas | raised, hairline, lit edge, no shadow | you, with `strata_edge` |
| popover, menu, select, tooltip | raised, Kit popover shadow | Kit (`popover_style`) |
| dialog, sheet, notification | raised, Kit's stronger shadow, dimmed `overlay` | Kit |

`shadow` is `false` in the theme. It toggles only the Button's `shadow_xs` (nothing else reads
`cx.theme().shadow`); popovers, menus, tooltips, sheets, dialogs and notifications draw their own
shadows regardless.

Strata's signature is the layer order: chrome on base, the primary content pane raised and
full-bleed, a hairline where they meet. Chrome is whatever the archetype has: a rail one step off
base (`rail-list-detail`, `sidebar-document`), or with no rail the toolbar or top strip on base
(`command-first`, `timeline`, `table-with-drawer`, `board`, `inspector-right`).
`stacked-utility` is the base canvas case of "Topology": its setting groups are cards on base.
Every Strata window has two planes and a hairline, rail or not, cards or not, and that is what
the squint test's fourth question looks for. The lit edge is added wherever a card exists; a window with no
base canvas has no card and needs no lit edge. Do not add a card to a raised pane to show one.

The lit edge is Strata's use of light. Light falls from above: a raised card in the dark theme
shows a brighter top edge, and in the light theme a darker bottom edge where its own shade falls.
The other three sides keep the hairline.

```rust
use gpui_kit::component::ActiveTheme as _;

/// A raised card on a base canvas: tone, hairline, and one edge that catches the light.
fn strata_edge(title: SharedString, body: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let lit = theme.foreground.opacity(if theme.is_dark() { 0.16 } else { 0.22 });
    div()
        .bg(theme.popover)
        .text_color(theme.popover_foreground)
        .border_1()
        .border_color(theme.border)
        .rounded(theme.radius_lg)
        .overflow_hidden()
        .child(
            div()
                .flex()
                .flex_col()
                .gap_2()
                .p_4()
                .when(theme.is_dark(), |el| el.border_t_1())
                .when(!theme.is_dark(), |el| el.border_b_1())
                .border_color(lit)
                .child(div().text_base().font_weight(FontWeight::MEDIUM).child(title))
                .child(body),
        )
}
```

## Controls and states

Kit components already carry Strata's states through the theme. For custom rows and tiles:

- hover: `list_hover`; pressed: `secondary_active`; selected: `list_active` fill, a full
  `list_active_border` border and medium weight; focus: `focus_ring_style(window, cx)` for
  keyboard focus, on an element that has a 1 px border; disabled: `opacity(0.5)`,
  `cursor_not_allowed()` and `a11y_disabled`, no hover response (`references/states.md`).
- Primary Button only for the default commit (Enter). Everything else default, outline or ghost.
- Arrow cursor on controls. Pointing hand on `Link` only.
- Inactive window: selection drops to `secondary`, the primary button to a default button, the
  window title in a Kit `TitleBar` to `muted_foreground`, never a content heading
  (`references/platform.md`).
- Icons: on sidebar items and toolbar actions, as the platforms do; never on section titles
  (`references/icons.md`).

## Platform adaptations

| | macOS | Windows | Linux (GNOME, KDE) |
| --- | --- | --- | --- |
| Window chrome | system title bar, traffic lights left; Kit `TitleBar` leaves their inset | client-decorated; Kit `TitleBar` draws caption buttons right (`TitleBar::window_options()`); `window.radius` applies | GNOME: client-decorated like Windows. KDE: KWin draws server-side decorations by default, so Kit's `TitleBar` draws no caption buttons. `window.radius` applies to client-decorated windows; `window.border` is Linux only |
| Title bar content | app title or document name, centred | document name left of the caption buttons | document name; GNOME puts primary actions in the header bar, so a toolbar may live there |
| Modifier keys | `⌘` for commands, `⌥` for alternates; `Kbd` renders glyphs | `Ctrl`, `Alt`; `Kbd` renders words with `+` | `Ctrl`, `Alt` as Windows |
| Scrollbars | overlay, appear while scrolling (Kit `ScrollbarMode::Scrolling`); on hover when the OS disables auto-hide | shown on hover, always-on when the OS disables auto-hide | as macOS |
| Menus | native menu bar (`cx.set_menus`) is the primary command surface | in-window menu bar or a `DropdownMenu` in the title bar | as Windows; follow the desktop's header-bar habit on GNOME |
| Toolbar density | `.small()` for the whole bar if the app wants the native tightness | medium | medium |
| Fonts | SF Pro via `.SystemUIFont`; Menlo | Segoe UI Variable; Consolas | Cantarell, Noto Sans, Ubuntu; DejaVu Sans Mono |
| Appearance | follows `Theme::sync_system_appearance`; Light and Dark | same; ship the high-contrast variant as a Settings choice | same via the portal; some sessions report Light only |

The same on every OS: tokens, control heights, radius, type ramp, layout, and dialog button order
(`Cancel`, then the action, as Kit's footer renders it; `references/platform.md` says why).
Decide the rest with `cfg!(target_os = "...")` at the composition point, never by duplicating
screens. Kit's `Kbd`, `TitleBar`, scrollbar mode and `sync_system_appearance` already do most of
the table.

## Motion

Fluent's motion is connected and directional. Strata keeps that as four rules, all on Kit
`motion_tokens()`:

1. **A layer moves along its own axis.** A sheet or inspector slides from the edge it is docked
   to, `distance_medium` with `duration_slow` and `easing_enter`; it leaves the same way with
   `easing_exit`. A popover rises `distance_short` from its trigger (Kit does this).
2. **Panes slide, they do not fade.** A pane that opens changes width or position with
   `spring_move`; opacity only finishes the last `duration_fast`.
3. **Selection never animates.** Selected, focused and hovered states change in place:
   `duration_instant` for keyboard, `duration_fast` for a pointer hover fill.
4. **Nothing moves on its own.** No entrance animation on first paint, no looping motion except a
   `Spinner` during a real wait.

Reduced motion is read from the OS by `gpui_kit::init`; Base's `transition`, `spring`, `Presence`
and `Sequence` check `cx.reduce_motion()` and finish at once. Recipes: `references/motion.md`.

## Checklist

- Content pane raised and full-bleed; chrome on base, a rail (where the archetype has one) one
  step off it; cards only on a base canvas, never nested, no shadow.
- One accent fill per decision area; `info` is neutral.
- Inputs, checkboxes and off switches show a 3:1 stroke; dividers stay hairlines.
- `.SystemUIFont`; five sizes, three weights, three text colours; no tracked caps.
- Radii 6 and 10 only, pills through `rounded_full_style`.
- Platform table applied: title bar, modifiers, scrollbars, menus (title case in the macOS menu bar
  only). Inactive window handled. DESIGN.md names the OSes the build was run on.
- States: hover, pressed, selected, focus, disabled, loading, error, empty, in both themes and the
  high-contrast variant (`design.py strata --contrast high`).
- `design.py check themes/theme.json` is `CHECK: PASS`; `design.py lint src/` is `LINT: PASS`.
