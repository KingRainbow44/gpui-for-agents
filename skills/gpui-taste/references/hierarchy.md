# Hierarchy, type and spacing

A screen reads in the order its contrast is spent. These rules and recipes apply to both systems;
the numbers are the same in each system's DESIGN.md.

## Rules

- **Three text colours per view at most**: `foreground`, `muted_foreground`, and the accent as a
  link. Primary content is `foreground`. If more than half the text is muted, nothing is primary
  (`lint` warns `all-muted`).
- **Three weights at most**: 400 body, 500 for row titles and labels, 600 for view and section
  titles. GPUI never synthesises a weight, so a face must have a file for each; the bundled ones do, bar the exceptions listed in `systems/tasteful/DESIGN.md` "Fonts". The display weight of a dealt pairing replaces 600 on the one display line.
- **One emphasis per row**: a title, one meta line, one trailing figure. A row with two bold
  things has no title. The figure is `foreground` only when it is what the list is scanned for (an
  amount in a ledger); a duration, a count or a date takes `muted_foreground`.
- **Size and weight before colour.** Colour is for state, not for rank.
- **Numbers align.** Columns of figures use the mono face (tabular by construction) and align
  right. A lone figure in a sentence stays in the UI face.
- **Line height**: 1.25 for UI text up to `text_sm`, 1.45 for prose, 1.1 for a display line.
- **Measure**: prose is capped at 68 characters: 30 rem at `text_sm`, 34 rem at `text_base`, 38 rem at `text_lg`.
- **Spacing rhythm**: 0.25 or 0.5 rem inside a group, 1 rem between groups, 1.5 to 2 rem between
  sections. Reach for a bigger gap before a divider, and for a divider before a box.
- **Body size is one value on every OS**: `text_sm` (14 px at the default rem root). macOS sets
  body at 13 and GNOME near 14.7 at the same nominal size; Kit's rem root makes 14 the shared
  value, and the user's zoom moves it.

## List row

```rust
use gpui_kit::component::ActiveTheme as _;

/// Title, one muted meta line, one mono figure: foreground only when the list is scanned for it.
fn list_row(
    title: SharedString,
    meta: SharedString,
    figure: SharedString,
    scanned_for_figure: bool,
    cx: &App,
) -> impl IntoElement {
    let theme = cx.theme();
    let figure_color = if scanned_for_figure { theme.foreground } else { theme.muted_foreground };
    div()
        .flex()
        .items_center()
        .gap_3()
        .px_3()
        .py_2()
        .child(
            div()
                .flex_1()
                .min_w_0()
                .flex()
                .flex_col()
                .gap_0p5()
                .child(div().text_sm().font_weight(FontWeight::MEDIUM).truncate().child(title))
                .child(div().text_xs().text_color(theme.muted_foreground).truncate().child(meta)),
        )
        .child(
            div()
                .flex_shrink_0()
                .text_sm()
                .font_family(theme.mono_font_family.clone())
                .text_color(figure_color)
                .child(figure),
        )
}
```

`scanned_for_figure` is true for an amount in a ledger and false for a duration, a count or a date.

## Detail header

```rust
use gpui_kit::component::ActiveTheme as _;

/// Title, one line of meta, actions on the right. The title is the only text_xl on the view.
fn detail_header(title: SharedString, meta: SharedString, actions: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .items_start()
        .gap_4()
        .pb_4()
        .child(
            div()
                .flex_1()
                .min_w_0()
                .flex()
                .flex_col()
                .gap_1()
                .child(
                    div()
                        .text_xl()
                        .line_height(relative(1.25))
                        .font_weight(FontWeight::SEMIBOLD)
                        .child(title),
                )
                .child(div().text_sm().text_color(theme.muted_foreground).child(meta)),
        )
        .child(div().flex().flex_shrink_0().gap_2().child(actions))
}
```

## Section header

```rust
use gpui_kit::component::ActiveTheme as _;

/// A section title is text_base at 500; its optional count is muted, never a badge.
fn section_header(title: SharedString, count: Option<usize>, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .items_baseline()
        .gap_2()
        .child(div().text_base().font_weight(FontWeight::MEDIUM).child(title))
        .children(count.map(|n| div().text_xs().text_color(theme.muted_foreground).child(n.to_string())))
}
```

## Form group

Label above the control, 0.25 rem apart; help under the control in `text_xs`; 1 rem between
fields; 1.5 rem between groups. An error replaces the help line, in `danger`, with the field's
border in `danger` through `InputGroup::invalid` (`states.md` "Error").

```rust
use gpui_kit::component::ActiveTheme as _;

fn field(label: SharedString, help: SharedString, control: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .flex_col()
        .gap_1()
        .child(div().text_sm().font_weight(FontWeight::MEDIUM).child(label))
        .child(control)
        .child(div().text_xs().text_color(theme.muted_foreground).child(help))
}

fn form_group(title: SharedString, fields: Vec<AnyElement>) -> impl IntoElement {
    div()
        .flex()
        .flex_col()
        .gap_4()
        .pb_6()
        .child(div().text_base().font_weight(FontWeight::MEDIUM).child(title))
        .children(fields)
}
```

## Key and value block

Kit's `DescriptionList` covers the bordered form. For a plain block: keys in muted on a fixed
column, values in foreground, one row per fact.

```rust
use gpui_kit::component::ActiveTheme as _;

fn facts(rows: Vec<(SharedString, SharedString)>, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div().flex().flex_col().gap_2().children(rows.into_iter().map(|(key, value)| {
        div()
            .flex()
            .gap_4()
            .text_sm()
            .child(div().w(rems(8.)).flex_shrink_0().text_color(theme.muted_foreground).child(key))
            .child(div().flex_1().min_w_0().child(value))
    }))
}
```

## Toolbar grouping

0.25 rem inside a group of related actions, 0.75 rem between groups, a separator only between
kinds of action (editing against view options). One primary at most, at the trailing end.

```rust
use gpui_kit::component::button::{Button, ButtonVariants as _};
use gpui_kit::component::separator::Separator;
use gpui_kit::component::{ActiveTheme as _, IconName};

fn toolbar(cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .items_center()
        .gap_3()
        .h(rems(2.5))
        .px_3()
        .border_b_1()
        .border_color(theme.border)
        .child(
            div()
                .flex()
                .gap_1()
                .child(Button::new("undo").ghost().icon(IconName::Undo).accessibility_label("Undo").tooltip("Undo"))
                .child(Button::new("redo").ghost().icon(IconName::Redo).accessibility_label("Redo").tooltip("Redo")),
        )
        .child(Separator::vertical())
        .child(Button::new("sort").ghost().icon(IconName::SortAscending).label("Sort"))
        .child(div().flex_1())
        .child(Button::new("new-invoice").primary().label("New invoice…"))
}
```
