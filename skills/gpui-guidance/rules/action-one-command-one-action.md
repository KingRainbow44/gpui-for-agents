# action-one-command-one-action

> Every command is an `Action`. Menu item, toolbar button and shortcut all dispatch the same one.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

Actions give one implementation, one enabled state and one shortcut label everywhere. A button that
calls a method directly and a key binding that calls another drift apart. Define unit actions with
`gpui_kit::actions!` (Kit's copy works when GPUI is only reachable through the Kit). Actions with
fields derive `Action` plus `serde::Deserialize` and `schemars::JsonSchema`.

## Bad

```rust,ignore
.on_click(cx.listener(|this, _, _, cx| this.archive(cx)))       // button path
.on_key_down(cx.listener(|this, ev: &KeyDownEvent, _, cx| {      // separate keyboard path
    if ev.keystroke.key == "e" { this.archive_selected(cx) }
}))
```

## Good

```rust
use gpui_kit::component::button::Button;

actions!(mail, [Archive, Reply]);

struct Inbox {
    focus_handle: FocusHandle,
    archived: usize,
}

impl Inbox {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        let focus_handle = cx.focus_handle();
        focus_handle.focus(window, cx);
        Self { focus_handle, archived: 0 }
    }

    fn archive(&mut self, _: &Archive, _: &mut Window, cx: &mut Context<Self>) {
        self.archived += 1;
        cx.notify();
    }
}

impl Render for Inbox {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let focus = self.focus_handle.clone();
        div()
            .key_context("Inbox")
            .track_focus(&self.focus_handle)
            .on_action(cx.listener(Self::archive))
            .child(Button::new("archive").label("Archive").on_click(move |_, window, cx| {
                focus.dispatch_action(&Archive, window, cx);
            }))
    }
}

fn bind(cx: &mut App) {
    cx.bind_keys([KeyBinding::new("e", Archive, Some("Inbox"))]);
}
```

## See also

- [action-key-context-needs-focus](action-key-context-needs-focus.md), [action-platform-modifiers](action-platform-modifiers.md), [win-menus](win-menus.md)
