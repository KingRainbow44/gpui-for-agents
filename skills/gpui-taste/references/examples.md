# Slop and fix, side by side

Five screens as an agent usually writes them (`slop_*`) and as they should be (`fixed_*`). Both
halves compile against Kit; only the second is allowed to ship. Read the pair, not the ban list:
the difference is almost never colour.

## 1. Stat-tile dashboard, or the object itself

The slop opens on four shadowed tiles of numbers nobody asked for. The fix opens on the object the
user came for, with the one figure that changes what they do next.

```rust
use gpui_kit::component::ActiveTheme as _;

fn slop_dashboard(cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let tile = |label: &'static str, value: &'static str| {
        div()
            .flex_1()
            .p_4()
            .bg(theme.popover)
            .border_1()
            .border_color(theme.border)
            .rounded(theme.radius_lg)
            .shadow_sm()
            .child(div().text_xs().text_color(theme.muted_foreground).child(label))
            .child(div().text_3xl().font_weight(FontWeight::BOLD).child(value))
    };
    div()
        .flex()
        .gap_4()
        .p_6()
        .child(tile("Total invoices", "128"))
        .child(tile("Paid", "96"))
        .child(tile("Overdue", "7"))
        .child(tile("Drafts", "25"))
}

fn fixed_invoices(rows: Vec<(SharedString, SharedString, SharedString)>, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .flex_col()
        .p_4()
        .child(
            div()
                .flex()
                .items_baseline()
                .gap_3()
                .pb_3()
                .child(div().text_xl().font_weight(FontWeight::SEMIBOLD).child("Invoices"))
                .child(div().text_sm().text_color(theme.muted_foreground).child("7 overdue of 128")),
        )
        .children(rows.into_iter().map(|(customer, due, amount)| {
            div()
                .flex()
                .items_center()
                .gap_3()
                .py_2()
                .border_t_1()
                .border_color(theme.border)
                .child(div().flex_1().text_sm().font_weight(FontWeight::MEDIUM).child(customer))
                .child(div().text_xs().text_color(theme.muted_foreground).child(due))
                .child(div().text_sm().font_family(theme.mono_font_family.clone()).child(amount))
        }))
}
```

## 2. Card in card, or rows on one surface

The slop wraps every setting in its own bordered card inside a bordered card. The fix is one
surface, a group label, and rows divided by hairlines.

```rust
use gpui_kit::component::{ActiveTheme as _, switch::Switch};

fn slop_settings(cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let card = || div().p_4().bg(theme.popover).border_1().border_color(theme.border).rounded(theme.radius_lg);
    card().child(div().text_base().child("General")).child(
        card()
            .mt_3()
            .child(card().flex().justify_between().child("Launch at login").child(Switch::new("login")))
            .child(card().mt_3().flex().justify_between().child("Check for updates").child(Switch::new("updates"))),
    )
}

fn fixed_settings(cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let row = |label: &'static str, control: Switch| {
        div()
            .flex()
            .items_center()
            .justify_between()
            .min_h(rems(2.5))
            .border_t_1()
            .border_color(theme.border)
            .text_sm()
            .child(label)
            .child(control)
    };
    div()
        .flex()
        .flex_col()
        .child(
            div()
                .pb_2()
                .text_xs()
                .font_weight(FontWeight::SEMIBOLD)
                .text_color(theme.muted_foreground)
                .child("General"),
        )
        .child(row("Launch at login", Switch::new("login")))
        .child(row("Check for updates", Switch::new("updates")))
}
```

## 3. Three primaries, or one decision

```rust
use gpui_kit::component::IconName;
use gpui_kit::component::button::{Button, ButtonVariants as _};

fn slop_toolbar() -> impl IntoElement {
    div()
        .flex()
        .gap_2()
        .child(Button::new("export").primary().icon(IconName::ExternalLink).label("Export"))
        .child(Button::new("share").primary().icon(IconName::Globe).label("Share"))
        .child(Button::new("new").primary().icon(IconName::Plus).label("New"))
}

fn fixed_toolbar() -> impl IntoElement {
    div()
        .flex()
        .items_center()
        .gap_1()
        .child(Button::new("export").ghost().label("Export…"))
        .child(Button::new("share").ghost().label("Share…"))
        .child(div().w_2())
        .child(Button::new("new").primary().label("New invoice…"))
}
```

The fix drops the icons too: three clear verbs need none (`icons.md`).

## 4. Rainbow tags, or one neutral tag

```rust
use gpui_kit::component::tag::Tag;

fn slop_tags() -> impl IntoElement {
    div()
        .flex()
        .gap_1()
        .child(Tag::primary().child("Design"))
        .child(Tag::success().child("Q3"))
        .child(Tag::warning().child("Client"))
        .child(Tag::info().child("Remote"))
        .child(Tag::danger().child("Urgent"))
}

/// Categories are neutral; colour is spent once, on the one tag that is a status.
fn fixed_tags() -> impl IntoElement {
    div()
        .flex()
        .gap_1()
        .child(Tag::secondary().outline().child("Design"))
        .child(Tag::secondary().outline().child("Q3"))
        .child(Tag::danger().child("Overdue"))
}
```

## 5. Icon-tile empty state, or a sentence and an action

```rust
use gpui_kit::component::{ActiveTheme as _, Icon, IconName};

fn slop_empty(cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .flex_col()
        .items_center()
        .gap_3()
        .child(
            div()
                .size_16()
                .flex()
                .items_center()
                .justify_center()
                .bg(theme.list_active)
                .rounded(theme.radius_lg)
                .child(Icon::new(IconName::Inbox)),
        )
        .child(div().text_xl().child("Nothing here yet!"))
        .child(div().text_sm().text_color(theme.muted_foreground).child("Get started by creating your first item."))
}
```

The fix is `no_invoices` in `states.md`: Kit `Empty`, what will appear, and the one action that
creates it.

## The squint test

Run the app and take four screenshots into `.gpui-taste/shots/`: light and dark, at the default
window size and at the minimum. The window must be frontmost and active in each: an inactive
window has no accent and a grey title, so it cannot answer questions 2 and 7. No tool in this
skill takes them:

| OS | One window to a file |
| --- | --- |
| macOS | `screencapture -o -l <window id> shot.png`, with the id from the command below; `screencapture -o -w shot.png` asks for a click on the window instead |
| Linux | `gnome-screenshot -w -f shot.png`, `spectacle -a -b -o shot.png`, or `grim` with a geometry on wlroots |
| Windows | `Alt+PrtScn` copies the active window; paste it into a file. It is a key press, not a command: with no input automation, list the Windows shots as missing |

The macOS window id, with no click (needs the Xcode command line tools; `<app>` is the process
name, which for `cargo run` is the binary's name):

```bash
swift -e 'import CoreGraphics
for w in CGWindowListCopyWindowInfo(.optionOnScreenOnly, kCGNullWindowID) as! [[String: Any]]
where w["kCGWindowOwnerName"] as? String == "<app>" { print(w["kCGWindowNumber"]!) }'
```

`screencapture` needs the Screen Recording permission for the terminal that runs it. The app makes
itself frontmost: `main` calls `cx.activate(true)` after `open_window` (`templates/load_theme.rs`).
Without that call a window started from a terminal opens behind it and every shot is the inactive
state. Only the macOS row was run when this page was written.

Nothing outside the app can switch its mode, page or size without input automation. A debug-only
switch is fine for this: read an environment variable at startup, call `set_mode` from
`templates/load_theme.rs` and set the window bounds from it, and keep it behind
`cfg!(debug_assertions)`. Without it, change the OS appearance and drag the window to its minimum.

A shot that was not taken is written down as missing in DESIGN.md, and every question it would
have answered reads "not seen". An answer worked out from the code is not an answer. Then answer
in the product's DESIGN.md, one line each:

1. Where does the eye land first, and is that the primary task's object?
2. How many accent fills are on screen? (One per decision area.)
3. How many distinct greys can you count? (Three surfaces, one border, one muted text.)
4. Is the signature visible in this shot? Where?
5. Is the layout archetype recognisable without the colours?
6. Cover the app name: could this be the previous deal, or any admin template?
7. Does the dark shot keep the same hierarchy, or did the cards vanish?
8. At the minimum size, what collapsed, and is the primary action still visible?

A "no" on 1, 4 or 6 is a rebuild of that screen, not a tweak. In Simple, question 4 is about the
two planes (chrome on base, content raised), with or without a rail, not the lit edge alone (`systems/simple/DESIGN.md` "Elevation and the lit edge").
