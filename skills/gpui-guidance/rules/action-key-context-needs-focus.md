# action-key-context-needs-focus

> Scoped bindings fire only when focus is inside the `key_context`. Track focus and focus something.

**Impact:** HIGH · **Version:** all

## Why

Key dispatch walks from the focused element up the tree. With nothing focused it starts at the root,
so a binding scoped to `Some("Editor")` never matches and `on_action` handlers inside never run. The
symptom: shortcuts "randomly" work after the user clicks somewhere. Give the view a `FocusHandle`,
attach it with `track_focus`, and focus it when the window opens.

## Bad

```rust,ignore
div().key_context("Editor").on_action(cx.listener(Self::save)) // nothing focused: never fires
```

## Good

```rust
actions!(editor, [Save]);

struct Editor {
    focus_handle: FocusHandle,
}

impl Editor {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        let focus_handle = cx.focus_handle();
        focus_handle.focus(window, cx);
        Self { focus_handle }
    }

    fn save(&mut self, _: &Save, _: &mut Window, _: &mut Context<Self>) {}
}

impl Focusable for Editor {
    fn focus_handle(&self, _: &App) -> FocusHandle {
        self.focus_handle.clone()
    }
}

impl Render for Editor {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        div()
            .key_context("Editor")
            .track_focus(&self.focus_handle)
            .on_action(cx.listener(Self::save))
            .size_full()
    }
}
```

The element that tracks the handle must be drawn in every state. If it renders only once data has
loaded, or only when the list is non-empty or the window is wide, the handle is focused but absent
from the frame, dispatch falls back to the root, and the context's shortcuts go dead in exactly
those states. Put `key_context` and `track_focus` on the view's outer element and branch inside it.

App-wide commands (quit, new window, preferences) are global handlers: `cx.on_action(|_: &Quit, cx|
cx.quit())` with an unscoped binding, so they work even with no window focused.

## See also

- [focus-retain-handles](focus-retain-handles.md)
