# style-visible-states

> Every interactive element shows hover, pressed, focus-visible, selected and disabled distinctly.

**Impact:** HIGH · **Version:** all

## Why

A control that does not answer the pointer reads as broken; one without a keyboard focus ring is
unusable from the keyboard. Kit components implement the states. Custom interactive rows and tiles
must add them from theme roles: `list_hover`/`list_active` (or `secondary_hover`/`secondary_active`),
a focus ring as `gpui-taste/references/states.md` draws it, reduced opacity plus `cursor_not_allowed` for disabled, announced with
`.a11y_disabled(..)` (`gpui_kit::base::A11yDisabledExt`, last in the chain since it wraps the
element). Selection must not rely on color alone: pair the fill with a border, weight or check
mark, and expose it with `aria_selected` ([a11y-expose-state](a11y-expose-state.md)).

## Good

```rust
use gpui_kit::base::A11yDisabledExt as _;
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

fn nav_item(
    id: SharedString,
    label: SharedString,
    focus: &FocusHandle,
    selected: bool,
    disabled: bool,
    on_click: impl Fn(&ClickEvent, &mut Window, &mut App) + 'static,
    window: &Window,
    cx: &App,
) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .id(id)
        .role(Role::Tab)
        .aria_label(label.clone())
        .aria_selected(selected)
        .track_focus(focus)
        .px_2()
        .py_1()
        .rounded(theme.radius)
        .border_1()
        .border_color(if selected { theme.list_active_border } else { theme.border })
        .when(focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
            el.focus_ring_style(window, cx)
        })
        .when(selected, |el| el.bg(theme.list_active).font_weight(FontWeight::MEDIUM))
        .when(!disabled && !selected, |el| {
            el.hover(|style| style.bg(theme.list_hover)).cursor_pointer()
        })
        .when(disabled, |el| el.opacity(0.5).cursor_not_allowed())
        .when(!disabled, |el| el.on_click(on_click))
        .child(label)
        .a11y_disabled(disabled)
}
```

The caller passes a `.tab_stop(true)` handle and puts the items under a `Role::TabList` parent. A
disabled tab stays focusable but is announced disabled and ignores Enter, Space and clicks.

## See also

- [focus-retain-handles](focus-retain-handles.md), Kit Design Guides "Interaction states"
