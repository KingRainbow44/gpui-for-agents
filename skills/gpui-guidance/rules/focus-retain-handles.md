# focus-retain-handles

> Keep `FocusHandle`s on the view as tab stops, and show keyboard focus visibly.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

Create focus handles once, in `new`, and keep them on the view. `cx.focus_handle()` is not a tab
stop: call `.tab_stop(true)` on it, or Tab skips the element (`.tab_index(n)` on a handle only
orders it). Kit's `Root`
already binds Tab and Shift-Tab, so a tracked tab-stop handle is reachable with no key bindings of
your own. Show focus after keyboard navigation only, which is what users expect: gate the ring on
`handle.is_focused(window) && window.last_input_was_keyboard()` (`focus_visible` styles apply the
same test). The ring must meet 3:1 against its background. How it looks (Kit's `focus_ring_style`
on a 1 px border) is owned by `gpui-taste/references/accessibility-design.md` ("Focus"); the
examples here follow it. None of this applies unless the element `track_focus`es a handle.

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

struct Toolbar {
    bold: bool,
    italic: bool,
    bold_focus: FocusHandle,
    italic_focus: FocusHandle,
}

impl Toolbar {
    fn new(cx: &mut Context<Self>) -> Self {
        Self {
            bold: false,
            italic: false,
            bold_focus: cx.focus_handle().tab_stop(true),
            italic_focus: cx.focus_handle().tab_stop(true),
        }
    }
}

impl Render for Toolbar {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let border = cx.theme().border;
        let active = cx.theme().secondary_active;
        let tool = |handle: &FocusHandle, label: &'static str, on: bool, toggle: fn(&mut Self)| {
            div()
                .id(label)
                .role(Role::Button)
                .aria_label(label)
                .aria_toggled(on.into())
                .track_focus(handle)
                .px_2()
                .border_1()
                .border_color(border)
                .when(handle.is_focused(window) && window.last_input_was_keyboard(), |el| {
                    el.focus_ring_style(window, cx)
                })
                .when(on, |el| el.bg(active))
                .on_click(cx.listener(move |this, _, _, cx| {
                    toggle(this);
                    cx.notify();
                }))
                .child(label)
        };
        div()
            .flex()
            .gap_1()
            .child(tool(&self.bold_focus, "Bold", self.bold, |this| this.bold = !this.bold))
            .child(tool(&self.italic_focus, "Italic", self.italic, |this| this.italic = !this.italic))
    }
}
```

Overlays: move focus into a dialog or sheet when it opens and restore it to the trigger on dismiss.
Kit's `Dialog` and `Sheet` do this. `.focus_trap(id, &handle)` only keeps Root's Tab and Shift-Tab
cycling inside a container; a custom overlay still focuses its first control when it opens and
refocuses the trigger when it closes.

## See also

- [action-key-context-needs-focus](action-key-context-needs-focus.md), [a11y-name-everything](a11y-name-everything.md)
