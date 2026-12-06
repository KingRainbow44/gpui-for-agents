# render-stateful-needs-id

> Call `.id(..)` before `on_click`, `tooltip`, `active`, `on_hover`, `on_drag`, `overflow_*_scroll`, `role` and `aria_*`.

**Impact:** HIGH · **Version:** all

## Why

Those methods live on `StatefulInteractiveElement`; `.id()` turns `Div` into `Stateful<Div>`. Without
it the compiler says `no method named on_click found for struct Div`. Helpers that build a clickable
element return `Stateful<Div>`. `hover`, `focus`, `focus_visible`, `group_hover`, `on_mouse_down`,
`on_action` and `track_focus` work without an id.

Calling `.hover()`, `.tooltip()`, `.on_hover()` or `.on_drag()` twice on one element trips a debug
assertion. Merge the closures.

## Bad

```rust,ignore
div().on_click(|_, _, _| {})           // E0599: on_click is not on Div
div().id("x").hover(|s| s).hover(|s| s) // debug panic: hover style already set
```

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

fn tile(
    id: SharedString,
    label: SharedString,
    focus: &FocusHandle,
    window: &Window,
    cx: &App,
) -> Stateful<Div> {
    let theme = cx.theme();
    div()
        .id(id)
        .role(Role::Button)
        .aria_label(label.clone())
        .track_focus(focus)
        .px_3()
        .py_2()
        .rounded(theme.radius)
        .hover(|style| style.bg(theme.secondary_hover))
        .active(|style| style.bg(theme.secondary_active))
        .border_1()
        .border_color(theme.border)
        .when(focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
            el.focus_ring_style(window, cx)
        })
        .child(label)
}
```

The caller passes a `.tab_stop(true)` handle and chains `.on_click(..)` on the returned tile.

Prefer Kit's `Button` (`.ghost()`, `.outline()`) over a clickable `div` for commands: it already has
focus, keyboard activation, disabled and loading states, and an accessible role.

## See also

- [render-stable-ids](render-stable-ids.md), [a11y-name-everything](a11y-name-everything.md)
