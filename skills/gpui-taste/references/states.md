# States

A screen is not done until each of these exists, in both themes, and none relies on colour alone.
Kit components carry hover, pressed, focus, selected and disabled themselves; the work is the
screen-level states and any custom row or tile.

| State | Kit piece | Rule |
| --- | --- | --- |
| Empty | `Empty` with `EmptyHeader`, `EmptyMedia`, `EmptyTitle`, `EmptyDescription`, `EmptyContent` | Say what will appear here and offer the one action that creates it. No illustration, no exclamation mark. |
| Loading | `Skeleton` when the shape is known; `Spinner` in the control that started the wait; `Button::loading` | Only for a real wait. Keep context visible, block duplicate submission. |
| Error | `Alert::error` inline next to the thing that failed; `Notification::error` for background work | What happened, then how to recover. No codes, no apology. |
| Offline, read-only, no permission | `Alert::warning` banner or `muted_foreground` note, controls `disabled` | Say why the control is off, where the user can act. |
| Disabled | `Disableable::disabled(true)`; custom: `opacity(0.5)` plus `cursor_not_allowed()` | No hover or pressed response. Pair with a tooltip or note when the reason is not obvious. |
| Focus visible | Kit draws it; custom: `focus_ring_style(window, cx)` when `handle.is_focused(window) && window.last_input_was_keyboard()` | `ring` colour, outside the border, never clipped by a parent. A custom focusable element has a 1 px border. |
| Hover | Kit draws it; custom: `list_hover` fill | Modest; never the only cue to an action. |
| Pressed, open | Kit draws it; a Button that owns a popup stays pressed while it is open | Persistent while the popup is up. |
| Selected | `ListItem::selected`, `Tab`, `SidebarMenuItem::active`; custom: `list_active` fill, a full `list_active_border` border and medium weight (Kit's `ListItem` draws the fill alone; no Kit component reads the border key) | On the item's own surface, a border on all sides or none. No leading-edge bar. |

## Empty

```rust
use gpui_kit::component::empty::{
    Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle,
};
use gpui_kit::component::{Icon, IconName, button::Button};

fn no_invoices() -> impl IntoElement {
    // Kit's Empty reports no role or text, so the wrapper carries both sentences for a reader.
    div()
        .id("no-invoices")
        .role(Role::Status)
        .aria_label("No invoices yet. Invoices you create or import appear here.")
        .flex()
        .size_full()
        .child(
            Empty::new()
                .header(
                    EmptyHeader::new()
                        .media(EmptyMedia::new().child(Icon::new(IconName::Inbox)))
                        .title(EmptyTitle::new().child("No invoices yet"))
                        .description(EmptyDescription::new().child("Invoices you create or import appear here.")),
                )
                .content(EmptyContent::new().child(Button::new("new-invoice").label("New invoice…"))),
        )
}
```

The wrapper is the `gpui-guidance` skill's `a11y-native-is-explicit` rule: without an id, a role
and an `aria_label`, a screen reader meets this empty state as a lone button.
The media stays in its default variant: `EmptyMediaVariant::Icon` frames the icon in a muted
rounded tile, which `icons.md` bans. The action is a default Button, not primary: creating the first item is not a decision area's
default commit. A filtered-to-nothing list is a different empty state: "No results for 'x'" with a
`Clear filter` action.

## Loading

```rust
use gpui_kit::component::button::{Button, ButtonVariants as _};
use gpui_kit::component::{Disableable as _, skeleton::Skeleton};

/// Rows whose shape is known while the real rows load.
fn row_skeletons(count: usize) -> impl IntoElement {
    div().flex().flex_col().gap_2().children((0..count).map(|_| {
        div()
            .flex()
            .items_center()
            .gap_3()
            .child(Skeleton::new().size_6())
            .child(Skeleton::new().h_4().w_48())
    }))
}

/// The control that started the wait shows it and blocks a second submit.
fn save_button(saving: bool) -> impl IntoElement {
    Button::new("save").primary().label("Save").loading(saving).disabled(saving)
}
```

Switching between panels whose content is already in memory is immediate; no skeleton.

## Error

```rust
use gpui_kit::component::alert::Alert;
use gpui_kit::component::notification::Notification;
use gpui_kit::component::WindowExt as _;

/// Inline, next to the list that failed to load.
fn projects_failed() -> impl IntoElement {
    Alert::error("projects-failed", "Couldn’t load projects. Check your connection and try again.")
}

/// Background work that failed while the user was elsewhere.
fn report_export_failed(window: &mut Window, cx: &mut App) {
    window.push_notification(
        Notification::error("Couldn’t export the report. The file is still unsaved."),
        cx,
    );
}
```

Validation errors sit under their field as `text_xs` text in `danger` (`cx.theme().danger`), with
the field's border in `danger` too: put the `Input` in an `InputGroup` and set `.invalid(true)`,
which draws the `danger` border and ring (a bare `Input` has no such switch). Never `danger_foreground`: that role is the text on a danger
fill and is white in most themes. The checker holds `danger` to 4.5:1 on the grounds for this
reason. Keep the user's input.

```rust
use gpui_kit::component::ActiveTheme as _;
use gpui_kit::component::input::{Input, InputGroup, InputState};

/// The control for `field` in `hierarchy.md`: the group frame turns danger while invalid.
fn email_control(state: &Entity<InputState>, invalid: bool) -> impl IntoElement {
    InputGroup::new("email").input(Input::new(state)).invalid(invalid)
}

/// Replaces the help line under a field while its value is invalid.
fn field_error(message: SharedString, cx: &App) -> impl IntoElement {
    div().text_xs().text_color(cx.theme().danger).child(message)
}
```

## Read-only and offline

```rust
use gpui_kit::component::alert::Alert;

fn offline_banner(visible: bool) -> impl IntoElement {
    Alert::warning("offline", "Offline. Changes are kept here and sync when you reconnect.")
        .banner()
        .visible(visible)
}
```

Controls that cannot act while offline are `disabled`, not hidden, so the layout does not jump.

## Custom row with every state

```rust
use gpui_kit::base::A11yDisabledExt as _;
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

fn tile(
    id: SharedString,
    label: SharedString,
    selected: bool,
    disabled: bool,
    focus: &FocusHandle,
    window: &Window,
    cx: &App,
) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .id(id)
        .track_focus(focus)
        .role(Role::ListItem)
        .aria_label(label.clone())
        .aria_selected(selected)
        .px_3()
        .py_2()
        .rounded(theme.radius)
        .border_1()
        .border_color(if selected { theme.list_active_border } else { theme.border })
        .when(selected, |el| el.bg(theme.list_active).font_weight(FontWeight::MEDIUM))
        .when(!disabled && !selected, |el| el.hover(|style| style.bg(theme.list_hover)))
        .when(disabled, |el| el.opacity(0.5).cursor_not_allowed())
        .when(focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
            el.focus_ring_style(window, cx)
        })
        .child(label)
        .a11y_disabled(disabled)
}
```

Selected uses fill, border and weight together. The ring shows for keyboard focus only (a click
does not draw it), and the tile's own 1 px border is what the ring recolours at full strength.
Disabled drops hover and tells assistive technology through `a11y_disabled`, which wraps the
element and so comes last. The arrow cursor stays: this is a control, not a link.

## Checklist per screen

- Empty, filtered-empty, loading, error, offline or read-only where it applies.
- Every control: hover, pressed, focus-visible, disabled; selection where there is a selection.
- Both themes and the high-contrast variant; base font 16 and 18 (20 for a reading product);
  reduced motion on; the window inactive; the longest translation you expect.
