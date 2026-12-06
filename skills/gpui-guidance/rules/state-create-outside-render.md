# state-create-outside-render

> Create entities, `FocusHandle`s, scroll handles, `ListState`s and subscriptions in `new`, not in `render`.

**Impact:** CRITICAL · **Version:** all

## Why

`render` runs every frame. Anything created there is new every frame: an `InputState` loses its text
and caret, a `FocusHandle` is a different handle from the one you focused (so focus silently drops),
a scroll handle resets to the top, a subscription is created and dropped. Render builds elements from
state; it does not own state.

## Bad

```rust,ignore
fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
    let input = cx.new(|cx| InputState::new(window, cx)); // fresh, empty input every frame
    let focus = cx.focus_handle();                         // never the focused handle
    div().track_focus(&focus).child(Input::new(&input))
}
```

## Good

```rust
use gpui_kit::component::input::{Input, InputState};

struct Composer {
    focus_handle: FocusHandle,
    message: Entity<InputState>,
}

impl Composer {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        Self {
            focus_handle: cx.focus_handle(),
            message: cx.new(|cx| InputState::new(window, cx).placeholder("Message")),
        }
    }
}

impl Render for Composer {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().track_focus(&self.focus_handle).child(Input::new(&self.message))
    }
}
```

Element-local state that truly belongs to one element can use `window.use_keyed_state(key, cx, init)`,
which keeps the entity alive across frames while the element keeps rendering.

## See also

- [focus-retain-handles](focus-retain-handles.md), [list-state-lifetime](list-state-lifetime.md)
