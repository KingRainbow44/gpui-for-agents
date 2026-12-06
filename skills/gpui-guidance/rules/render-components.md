# render-components

> Reuse Kit components first; write `RenderOnce` + `#[derive(IntoElement)]` for your own value-like pieces.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

Kit's 75+ components carry behavior an agent forgets to rebuild: focus rings, keyboard activation,
disabled/loading, ARIA roles, popover dismissal, focus restore. A hand-rolled clickable `div` button
has none of that. When you do need your own component, `RenderOnce` consumes `self` each frame and
needs no entity. `#[derive(IntoElement)]` turns it into a child. Builders take `impl Into<..>`.

Most Kit builder methods come from traits, so import them or the method "does not exist":
`ButtonVariants` (`.primary()`, `.ghost()`), `Sizable` (`.small()`), `Disableable` (`.disabled()`),
`Selectable` (`.selected()`), `ActiveTheme` (`cx.theme()`), `StyledExt`, `WindowExt`
(`window.open_dialog`). The compiler's `help: trait X ... is implemented but not in scope` names it.

Before using a component, confirm the API in source or `https://gpui-kit.com/component/{name}.md`:
plausible-looking methods that do not exist are the most common failure (Kit's own Non-negotiables).

Icons too: `gpui_kit::component::IconName` is only the 106-icon default set, listed in
`gpui-kit-assets-0.12.0/default-icons.txt` (enum in `gpui-component-0.12.0/src/icon.rs`). `Trash`,
`Archive`, `Briefcase`, `ListTodo` and `SquareCheck` are not in it. For the full Lucide catalog use
`gpui_kit::assets::IconName` (every `.icon(..)` but `Marker`'s accepts it; that one takes
`MarkerIcon::new().child(Icon::new(name))`) and serve `assets::AllAssets` instead of
`assets::Assets`, or the icon draws blank.

## Bad

```rust,ignore
div().id("save").bg(blue).rounded_md().on_click(..).child("Save") // no focus, no keyboard, no role
```

## Good

```rust
use gpui_kit::component::{
    ActiveTheme as _, Disableable as _, Sizable as _,
    button::{Button, ButtonVariants as _},
    h_flex,
};

#[derive(IntoElement)]
struct SaveBar {
    dirty: bool,
    saving: bool,
}

impl RenderOnce for SaveBar {
    fn render(self, _: &mut Window, cx: &mut App) -> impl IntoElement {
        h_flex()
            .justify_end()
            .gap_2()
            .p_2()
            .border_t_1()
            .border_color(cx.theme().border)
            .child(Button::new("discard").ghost().small().label("Discard").disabled(!self.dirty))
            .child(
                Button::new("save")
                    .primary()
                    .small()
                    .label("Save")
                    .loading(self.saving)
                    .disabled(!self.dirty),
            )
    }
}
```

## See also

- [state-entity-ownership](state-entity-ownership.md), vendored `gpui-kit` skill component catalogue
