# text-use-kit-inputs

> Use Kit's `Input`, `Textarea`, `NumberInput` or `Editor`. Do not hand-roll a text field.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

GPUI has no text field; building one means implementing `EntityInputHandler` with UTF-16 ranges,
IME composition (marked text), selection, clipboard, caret blink and accessibility. Agents that
attempt it ship fields that break on emoji, CJK input methods and screen readers. Kit's `InputState`
already does all of it, plus validation, masks, placeholder, clearing and events.

## Good

```rust
use gpui_kit::component::input::{Input, InputEvent, InputState};

struct Rename {
    name: Entity<InputState>,
    valid: bool,
    _subscriptions: Vec<Subscription>,
}

impl Rename {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        let name = cx.new(|cx| InputState::new(window, cx).placeholder("Project name"));
        let subscription = cx.subscribe_in(&name, window, |this, state, event: &InputEvent, _, cx| {
            if matches!(event, InputEvent::Change) {
                this.valid = !state.read(cx).value().trim().is_empty();
                cx.notify();
            }
        });
        Self { name, valid: false, _subscriptions: vec![subscription] }
    }
}

impl Render for Rename {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().child(Input::new(&self.name).cleanable(true))
    }
}
```

`InputEvent` also carries `PressEnter { secondary, shift }`, `Focus` and `Blur`. Multi-line text is
`Textarea`; code is `Editor` (tree-sitter or syntect feature). If you truly need a custom editor,
read GPUI's `examples/input.rs` first and keep every range UTF-16 at the handler boundary.

## See also

- [state-keep-subscriptions](state-keep-subscriptions.md), Kit `component/input.md`
