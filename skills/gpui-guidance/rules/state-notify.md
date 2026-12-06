# state-notify

> After mutating an entity's rendered state, call `cx.notify()`. Never call it from `render`.

**Impact:** CRITICAL · **Version:** all

## Why

GPUI re-renders a view only when its entity is notified. Assigning a field does nothing visible until
something else happens to redraw the window, which makes the bug intermittent. Notifying inside
`render` does not fix it: GPUI ignores invalidations while the window is drawing, so the notify is
dropped and the view stays stale. Kit's Coding Guides call this a notify loop; in gpui-pre 0.3.15
a view drawn in a single window drops the notify instead.

`Entity::write(cx, value)` and the `GpuiBorrow` from `entity.as_mut(cx)` notify for you.

## Bad

```rust,ignore
.on_click(cx.listener(|this, _, _, _| this.expanded = !this.expanded))   // no notify: stale UI

fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
    self.frames += 1;
    cx.notify();                                                       // dropped mid-draw
    div()
}
```

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

struct Disclosure {
    expanded: bool,
    focus: FocusHandle,
}

impl Disclosure {
    fn new(cx: &mut Context<Self>) -> Self {
        Self { expanded: false, focus: cx.focus_handle().tab_stop(true) }
    }
}

impl Render for Disclosure {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let border = cx.theme().border;
        div()
            .id("disclosure")
            .role(Role::Button)
            .aria_label("Details")
            .aria_expanded(self.expanded)
            .track_focus(&self.focus)
            .border_1()
            .border_color(border)
            .when(self.focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
                el.focus_ring_style(window, cx)
            })
            .on_click(cx.listener(|this, _, _, cx| {
                this.expanded = !this.expanded;
                cx.notify();
            }))
            .child(if self.expanded { "Hide details" } else { "Show details" })
    }
}
```

For continuous animation use `with_animation` or `window.request_animation_frame()`, not notify.

## See also

- [perf-notify-granularity](perf-notify-granularity.md), [anim-pick-the-right-tool](anim-pick-the-right-tool.md)
