# anti-legacy-api

> Reject pre-2025 GPUI names. If an example uses them, it is from another era: re-derive from source.

**Impact:** CRITICAL (review) · **Version:** gpui-pre 0.3.x

## Why

Most GPUI code on the web (and in model training data) predates the 2025 context rework. Much of it
compiles against nothing current. `scripts/gpui_lint.py` flags every row but `AppContext`, which
is still a valid trait name, and warns on the deprecated scroll aliases.

| Old | Current |
|---|---|
| `Model<T>`, `View<T>`, `WeakView<T>` | `Entity<T>`, `WeakEntity<T>` |
| `ModelContext<T>`, `ViewContext<T>` | `Context<T>` plus a separate `&mut Window` |
| `WindowContext`, `AppContext` as a struct | `&mut Window` + `&mut App` (`AppContext` is a trait now) |
| `cx.new_model(..)`, `cx.new_view(..)` | `cx.new(..)` |
| `fn render(&mut self, cx: &mut ViewContext<Self>)` | `fn render(&mut self, window: &mut Window, cx: &mut Context<Self>)` |
| `cx.listener(\|this, ev, cx\| ..)` | `cx.listener(\|this, ev, window, cx\| ..)` |
| `cx.spawn(\|this, mut cx\| async move ..)` | `cx.spawn(async move \|this, cx\| ..)` |
| `focus_handle.focus(cx)` | `focus_handle.focus(window, cx)` |
| `App::new().run(..)`, `Application::new()` | `gpui_kit::application()` (Kit) / `gpui_platform::application()` |
| `on_scroll_wheel`, `ScrollWheelEvent` (deprecated aliases in gpui-pre 0.3.15) | `on_scroll`, `ScrollEvent` |
| `gpui-component` crate, `gpui_component::` paths | `gpui-kit`, `gpui_kit::component::` |
| `#[gpui::action]` (shown in Zed's stale `key_dispatch.md`) | `actions!` or `#[derive(Action)]` |

## Good

```rust
use gpui_kit::component::button::Button;

struct Note {
    title: SharedString,
}

impl Render for Note {
    fn render(&mut self, _window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        Button::new("note").label(self.title.clone()).on_click(cx.listener(|this, _, _window, cx| {
            this.title = "Edited".into();
            cx.notify();
        }))
    }
}
```

## See also

- `references/versions.md` for the Kit / gpui-pre / Zed main matrix
