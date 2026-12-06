# Layouts

Generated desktop apps converge on one skeleton: sidebar, header, card grid. A dealt colour on that
skeleton still reads as the same app. The `layout` dial deals the skeleton per kind, and the
history file keeps consecutive products off the same one. Simple uses the same archetypes; pick
the one the task needs instead of dealing.

All widths are in rem (16 px at the default `font.size`), so they follow zoom.

## Numbers every layout shares

| Thing | compact | regular | airy |
| --- | --- | --- | --- |
| Toolbar height | 2.25 rem | 2.5 rem | 2.5 rem |
| Content padding | 0.75 rem | 1 rem | 1.5 rem |
| Row height | 1.75 rem | 2 rem | 2.5 rem |
| Gap inside a group | 0.25 to 0.5 rem | 0.5 rem | 0.5 rem |
| Gap between groups | 1 rem | 1 rem | 1.5 rem |
| Gap between sections | 1.5 rem | 1.5 rem | 2 rem |

Prose never runs wider than 68 characters: cap a text column at
30 rem at `text_sm`, 34 rem at `text_base`, 38 rem at `text_lg`. Exactly one region
of a window scrolls on each axis; nested vertical scrolling is a bug. A pane that can collapse
has a minimum width, a default and a maximum; the surplus goes to one named pane.

**The top strip.** Several archetypes put a breadcrumb, a search field or the primary action in one
toolbar-height row at the top of the window. That row is window content on every OS, drawn under
the system title bar on macOS. On Windows and Linux, where the window draws a Kit `TitleBar`
(`platform.md`), the same items may sit in the `TitleBar` instead. A macOS system title bar holds
no controls, so no archetype depends on putting one there.

## rail-list-detail

Kinds: comms, library, data, personal.

```
+----+----------------+--------------------------------+
| ic | Inbox      128 | Subject line           [Reply] |
| ic | row            |--------------------------------|
| ic | row (selected) | detail, scrolls alone          |
|    | row            |                                |
+----+----------------+--------------------------------+
 3.5   18 / 20 / 22     min 24, takes the surplus
```

Rail: 3.5 rem, icons only, every item with a tooltip (so the dealer never pairs this layout with a
text-only navigation signature: `ledger-lines`, `mono-labels`, `margin-notes`, `folio-header`).
List: scrolls alone. Detail: scrolls alone.
Primary action: top right of the detail header. Below 46 rem of window width
(`window.viewport_size().width < window.rem_size() * 46.`) the detail replaces the list, and a
ghost back button sits at the leading end of the detail header (in the title bar instead only when
the window draws a Kit `TitleBar`). Collapsed, selecting a row and opening it are two steps: arrows
move the selection and Enter opens the detail (the `gpui-guidance` skill's `a11y-active-descendant`
rule). The back button is the way back: it is a Kit Button, so Tab reaches it and Enter presses it.

```rust
use gpui_kit::component::ActiveTheme as _;

fn rail_list_detail(
    rail: impl IntoElement,
    list: impl IntoElement,
    detail: impl IntoElement,
    cx: &App,
) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .size_full()
        .child(
            div()
                .w(rems(3.5))
                .flex_shrink_0()
                .bg(theme.sidebar)
                .border_r_1()
                .border_color(theme.sidebar_border)
                .child(rail),
        )
        .child(
            div()
                .id("list")
                .w(rems(20.))
                .min_w(rems(18.))
                .max_w(rems(22.))
                .flex_shrink_0()
                .overflow_y_scroll()
                .border_r_1()
                .border_color(theme.border)
                .child(list),
        )
        .child(div().id("detail").flex_1().min_w(rems(24.)).overflow_y_scroll().child(detail))
}
```

## sidebar-document

Kinds: editor, library, personal.

```
+--------------+------------------------------------------+
| Notes        |          Title of the document           |
|  Today       |                                          |
|  Projects    |   body text in a capped measure,         |
|  Archive     |   centred in the surplus                 |
+--------------+------------------------------------------+
 14 / 15 / 16         document 30 to 38, centred
```

Sidebar: text navigation, collapsible to nothing (not to icons). Document: the only scroller,
measure capped, centred (37 rem here is 34 of `text_base` prose plus the padding). Primary action
lives at the trailing end of the top strip, not in the document column.

```rust
use gpui_kit::component::ActiveTheme as _;

fn sidebar_document(sidebar: impl IntoElement, document: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .size_full()
        .child(
            div()
                .w(rems(15.))
                .flex_shrink_0()
                .bg(theme.sidebar)
                .border_r_1()
                .border_color(theme.sidebar_border)
                .child(sidebar),
        )
        .child(
            div().id("document").flex_1().min_w_0().overflow_y_scroll().flex().justify_center().child(
                div().w_full().max_w(rems(37.)).px_6().py_8().child(document),
            ),
        )
}
```

## inspector-right

Kinds: creative, editor, data.

```
+-----------------------------------------+--------------+
| [tool][tool] | [zoom]            [Export]| Properties   |
|-----------------------------------------| Size   W  H  |
|              canvas, takes the surplus  | Fill   ...   |
|                                         | Stroke ...   |
+-----------------------------------------+--------------+
            min 28                          17 / 18 / 20
```

Canvas: pans, never scrolls the window. Inspector: scrolls alone, collapsible, shows the
selection's properties and an explicit "Nothing selected" state. No left sidebar: objects are
found on the canvas or through the command palette. Primary action: right end of the toolbar.

## command-first

Kinds: utility, editor, personal, game.

```
+--------------------------------------------------------+
| Workspace > Project > View          [Search...  Cmd K] |
|--------------------------------------------------------|
|                                                        |
|            one view, full width, capped at 60          |
|                                                        |
+--------------------------------------------------------+
```

No sidebar. Navigation is the breadcrumb in the top strip plus the command palette (Kit
`Command` with its `CommandItem`s), which must list every destination and action. The view is one column, centred,
capped at 60 rem. Primary action: in the view, at the end of its header line.

## table-with-drawer

Kinds: data, utility.

```
+--------------------------------------------------------+
| Orders  128      [Filter] [Columns]           [New...] |
|--------------------------------------------------------|
| id    customer        total   status        |  drawer  |
| ...   ...             ...     ...           |  24 / 26 |
| ...   (selected)      ...     ...           |  / 28    |
+--------------------------------------------------------+
```

The table is the window: full width, `DataTable`, the only scroller. Opening a row slides a Kit
`Sheet` from the right over the table (it does not push it). Filters sit in the toolbar, not in a
sidebar. Primary action: right end of the toolbar.

## stacked-utility

Kinds: utility, personal.

```
+------------------------------+
| General                      |
|  Launch at login        [ ]  |
|  Check for updates      [x]  |
|------------------------------|
| Appearance                   |
|  Theme             [System]  |
+------------------------------+
        fixed 26 to 30
```

A fixed-width window (26 to 30 rem, not resizable in width) of grouped setting rows: label left,
control right, help under the label. Groups are separated by a rule or by 1.5 rem of space, never
by nested cards. No sidebar until there are more than seven groups; then a Kit `Tabs` row on top.

```rust
use gpui_kit::component::ActiveTheme as _;

/// One setting: label and help on the left, the control on the right, 2.5 rem tall at least.
fn setting_row(label: SharedString, help: SharedString, control: impl IntoElement, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .items_center()
        .gap_4()
        .min_h(rems(2.5))
        .py_2()
        .child(
            div()
                .flex_1()
                .min_w_0()
                .flex()
                .flex_col()
                .gap_0p5()
                .child(div().text_sm().child(label))
                .child(div().text_xs().text_color(theme.muted_foreground).child(help)),
        )
        .child(div().flex_shrink_0().child(control))
}

fn stacked_utility(groups: Vec<AnyElement>) -> impl IntoElement {
    div().id("settings").w(rems(28.)).h_full().overflow_y_scroll().flex().flex_col().gap_6().p_4().children(groups)
}
```

## timeline

Kinds: personal, comms, library.

```
+--------------------------------------------------------+
|                Today                          [New...] |
|        09:40   entry title                             |
|                entry body, capped measure              |
|        08:15   entry title                             |
|   Yesterday                                            |
+--------------------------------------------------------+
        gutter 5        single column 40
```

One centred column (40 rem) with a date or time gutter (5 rem) on its left. Day headings are
sticky. No sidebar; filters are a segmented `Tabs` under the title. The column is the only
scroller. Primary action: top right, level with the first heading.

## board

Kinds: game, creative, library, data.

```
+--------------------------------------------------------+
| Library  42            [Sort] [Filter]       [Add...]  |
|--------------------------------------------------------|
| [tile] [tile] [tile] [tile] |  focus pane              |
| [tile] [TILE] [tile] [tile] |  large preview           |
| [tile] [tile] [tile] [tile] |  title, facts, [Play]    |
+--------------------------------------------------------+
   grid, tiles 10 to 14 wide       22 / 26 / 30
```

A grid of equal tiles and one focus pane for the selected tile. The grid scrolls; the focus pane
does not. Tiles carry an image or one figure and one line of text, nothing else. Primary action:
in the focus pane, under the title. With nothing selected the focus pane shows the collection's
summary, not an empty box.

## Choosing without the dealer

Start from the object. A stream of items you read in order: `timeline`. Items you compare by
column: `table-with-drawer`. One long thing you write or read: `sidebar-document`. A thing you
manipulate spatially: `inspector-right`. A set you browse by cover: `board`. Many small items each
with a body: `rail-list-detail`. A handful of switches: `stacked-utility`. A tool driven by
commands more than by browsing: `command-first`.

A utility with several pages (a text sidebar, a list or form per page, a status or action bar that
stays put) is `sidebar-document` with the page in place of the document: the page is the only
scroller and the bar is one toolbar-height strip under it with a hairline above. Write it in
DESIGN.md as `sidebar-document` and name the bar; it is not a ninth archetype.
