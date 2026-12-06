# Signatures

A signature is the one move that makes a product recognisable. The dealer picks one per product;
DESIGN.md names where it appears. A signature used once is a glitch; used on every surface of its
kind it is identity. Never combine two: the `layout` dial (`layouts.md`) already supplies the
second, compositional axis.

Seven signatures restyle a surface (`ink-rule`, `inverted-sidebar`, `numeral-display`,
`mono-labels`, `hard-shadow`, `oversized-title`, `stamp-badges`). Four change how every screen is
composed (`margin-notes`, `folio-header`, `ledger-lines`, `bracket-focus`); those are the ones
that survive a greyscale screenshot. `library/compat.json` vetoes hands where a signature would
not show (ink-rule on a palette that already rules in ink) or would fight another dial.

Chrome on a darker tone, cards on a tinted ground and ruled tables are not signatures: every
desktop app has them. They are palette behaviour.

Every snippet reads `cx.theme()` only. Imports are shown once per block; `gpui_kit::*` and
`gpui_kit::prelude::*` are assumed.

## ink-rule

Section dividers and the title underline are a 1 px rule in `foreground`, not in `border`. Grey
hairlines remain for table rows and inputs. Kinds: editor, library, data, utility, comms.

```rust
use gpui_kit::component::ActiveTheme as _;

fn section_title(title: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .pb_1()
        .border_b_1()
        .border_color(theme.foreground)
        .text_sm()
        .font_weight(FontWeight::SEMIBOLD)
        .text_color(theme.foreground)
        .child(title)
}
```

Not on: list rows, menu separators, inputs (they keep `border`).

## inverted-sidebar

The navigation rail is the dark palette inside the light theme: `sidebar.*` keys take the dark
mode's `bg`, `ink`, `border` and accent, and an active row lifted from that `bg`. In dark mode the rail is `surface`. The dealer
writes the keys; code just uses `Sidebar`. Kinds: data, comms, editor, game.

```rust
use gpui_kit::component::IconName;
use gpui_kit::component::sidebar::{Sidebar, SidebarMenu, SidebarMenuItem};

fn rail(selected: usize) -> impl IntoElement {
    Sidebar::new("rail").child(
        SidebarMenu::new()
            .child(SidebarMenuItem::new("Inbox").icon(IconName::Inbox).active(selected == 0))
            .child(SidebarMenuItem::new("Archive").icon(IconName::Folder).active(selected == 1)),
    )
}
```

Not on: inspectors, secondary panes. Only one inverted region per window.

The rail holds `SidebarMenu` items and nothing else: no `Input`, no `Button`, no
`muted_foreground` labels, no custom focusable rows. Every role outside `sidebar.*` is still the
light theme's, so anything else painted there is the wrong mode. The checker requires `ring` to
reach 3:1 on the rail; the dealer redeals this signature for a palette whose accent cannot (12 of
the 18).

## numeral-display

The product's key number is set large in the mono face, tabular by construction, with its label
underneath in `muted_foreground`. Kinds: data, personal, game.

```rust
use gpui_kit::component::ActiveTheme as _;

fn key_figure(value: SharedString, label: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .flex_col()
        .gap_1()
        .child(
            div()
                // taste: allow display-type
                .text_3xl()
                .line_height(relative(1.1))
                .font_family(theme.mono_font_family.clone())
                .font_weight(FontWeight::MEDIUM)
                .text_color(theme.foreground)
                .child(value),
        )
        .child(div().text_xs().text_color(theme.muted_foreground).child(label))
}
```

Not on: table cells, badges, more than one figure per card.

## mono-labels

Section labels, metadata and shortcuts are set in the mono face at `text_xs` in
`muted_foreground`. Body and controls stay in the UI face. Kinds: editor, data, creative, game.

```rust
use gpui_kit::component::ActiveTheme as _;

fn meta_label(text: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .text_xs()
        .font_family(theme.mono_font_family.clone())
        .text_color(theme.muted_foreground)
        .child(text)
}
```

Not on: button labels, dialog titles, prose. Navigation is text only: no icons in the sidebar (`icons.md`).

## hard-shadow

The one primary raised surface per view (the active card, the hero panel) carries a solid offset
shadow in `foreground` with no blur, and a 1 px `foreground` border. Sibling cards and everything
else are flat: the Kit guide forbids a shadow on every card. Kinds: creative, game, personal.
Theme: radius sharp or soft, on a light-first palette (the dealer redeals otherwise).

```rust
use gpui_kit::component::{ActiveTheme as _, box_shadow};

fn poster_card(body: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .p_4()
        .bg(theme.popover)
        .border_1()
        .border_color(theme.foreground)
        .rounded(theme.radius)
        .shadow(vec![box_shadow(px(3.), px(3.), px(0.), px(0.), theme.foreground)])
        .child(body)
}
```

Not on: popovers, menus and dialogs (Kit owns those shadows), list rows, inputs, every card in a
grid.

## oversized-title

One title per view in the pairing's display face and display weight at `text_3xl` or above, tight
line height, followed by a `muted_foreground` subtitle at `text_sm`. Kinds: library, personal,
creative.

```rust
use gpui_kit::component::ActiveTheme as _;

// Both from the dealer's "type consts" line; the family is registered with add_fonts.
const DISPLAY: &str = "Newsreader 16pt";
const DISPLAY_WEIGHT: FontWeight = FontWeight(500.);

fn view_title(title: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        // taste: allow display-type
        .text_3xl()
        .line_height(relative(1.05))
        .font_family(DISPLAY)
        .font_weight(DISPLAY_WEIGHT)
        .text_color(theme.foreground)
        .child(title)
}
```

Not on: dialogs, sidebars, more than one per view.

## stamp-badges

Statuses are square-cornered outlined `Tag`s in the mono face, sentence case, two to eight
characters. Kit's `Badge` is a count, dot or icon overlay, so a worded state is a `Tag`. Kinds:
data, creative, utility.

```rust
use gpui_kit::component::{ActiveTheme as _, tag::Tag};

fn stamp(status: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    Tag::secondary()
        .outline()
        .rounded(px(0.))
        .text_xs()
        .font_family(theme.mono_font_family.clone())
        .child(status)
}
```

Not on: counts (use `Badge`), long labels, anything that is not a state.

## margin-notes

Every reading surface has a fixed left gutter. Metadata (time, author, line number, status) hangs
in the gutter, right-aligned; content always starts on the second column, so every screen shares
one vertical axis. Kinds: editor, library, comms, personal.

```rust
use gpui_kit::component::ActiveTheme as _;

/// One row: the note hangs in a 7 rem gutter, the body starts on the shared second column.
fn gutter_row(note: SharedString, body: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .items_start()
        .gap_4()
        .child(
            div()
                .w(rems(7.))
                .flex_shrink_0()
                .pt_0p5()
                .text_xs()
                .text_right()
                .text_color(theme.muted_foreground)
                .child(note),
        )
        .child(div().flex_1().min_w_0().child(body))
}

/// List and detail use the same gutter: the title of the detail sits on the list's text column.
fn thread(title: SharedString, messages: Vec<(SharedString, SharedString)>, cx: &App) -> impl IntoElement {
    let rows: Vec<AnyElement> = messages
        .into_iter()
        .map(|(time, text)| gutter_row(time, div().text_sm().child(text), cx).into_any_element())
        .collect();
    div()
        .flex()
        .flex_col()
        .gap_3()
        .child(gutter_row("".into(), div().text_xl().font_weight(FontWeight::SEMIBOLD).child(title), cx))
        .children(rows)
}
```

Not on: toolbars, dialogs, tables (a table has its own columns). The gutter width never changes
inside a window.

## folio-header

Every view opens with the same line: a two-digit index numeral, the title and the count, on one
baseline, numerals in the mono face. `03  Invoices  128`. The index is the view's position in the
navigation, so the header doubles as orientation. Kinds: data, library, utility, personal, game.

```rust
use gpui_kit::component::ActiveTheme as _;

fn folio(index: usize, title: SharedString, count: usize, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let numeral = |text: String| {
        div()
            .text_sm()
            .font_family(theme.mono_font_family.clone())
            .text_color(theme.muted_foreground)
            .child(text)
    };
    div()
        .flex()
        .items_baseline()
        .gap_3()
        .pb_2()
        .border_b_1()
        .border_color(theme.border)
        .child(numeral(format!("{index:02}")))
        .child(div().flex_1().text_xl().font_weight(FontWeight::SEMIBOLD).child(title))
        .child(numeral(count.to_string()))
}

/// The detail of one object carries the same line, indexed inside its list: `03.14  Invoice 2041`.
fn folio_detail(view: usize, row: usize, title: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .items_baseline()
        .gap_3()
        .child(
            div()
                .text_sm()
                .font_family(theme.mono_font_family.clone())
                .text_color(theme.muted_foreground)
                .child(format!("{view:02}.{row:02}")),
        )
        .child(div().text_xl().font_weight(FontWeight::SEMIBOLD).child(title))
}
```

Not on: dialogs, sheets, settings groups. One folio per view.

## ledger-lines

No cards anywhere. Sections are separated by a full-width `border` rule and whitespace; content
sits directly on the window ground. A group is a rule, a small label, then rows. Kinds: data,
personal, utility, comms, library.

```rust
use gpui_kit::component::ActiveTheme as _;

fn ledger_section(label: SharedString, body: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .flex_col()
        .gap_3()
        .pt_3()
        .pb_6()
        .border_t_1()
        .border_color(theme.border)
        .child(
            div()
                .text_xs()
                .font_weight(FontWeight::SEMIBOLD)
                .text_color(theme.muted_foreground)
                .child(label),
        )
        .child(body)
}

/// A detail pane is a stack of sections; nothing in it has a background, a radius or a border box.
fn ledger_detail(sections: Vec<(SharedString, AnyElement)>, cx: &App) -> impl IntoElement {
    let stack: Vec<AnyElement> = sections
        .into_iter()
        .map(|(label, body)| ledger_section(label, body, cx).into_any_element())
        .collect();
    div().flex().flex_col().px_6().children(stack)
}
```

Not on: popovers, menus, dialogs (Kit's overlays keep their surface). No `GroupBox` with a fill, no
bordered tile, no card inside the work area.

## bracket-focus

The selected thing is drawn as a square 2 px outline in `foreground` with no fill, like a crop
mark. Unselected items keep a transparent border of the same width so nothing shifts. Kinds:
creative, game, editor, data. Theme: radius sharp or soft.

```rust
use gpui_kit::component::ActiveTheme as _;

fn bracket_tile(id: SharedString, selected: bool, body: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .id(id)
        .p_3()
        .border_2()
        .rounded(px(0.))
        .border_color(if selected { theme.foreground } else { theme.transparent })
        .when(selected, |el| el.font_weight(FontWeight::MEDIUM))
        .when(!selected, |el| el.hover(|style| style.bg(theme.list_hover)))
        .child(body)
}
```

Not on: Kit `ListItem`, `Tab` and `SidebarMenuItem` (they keep their fill; the bracket is for
custom tiles, canvases, thumbnails and board cards). Focus still uses `focus_ring_style`.
