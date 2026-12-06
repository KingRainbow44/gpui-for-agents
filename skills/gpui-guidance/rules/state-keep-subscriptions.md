# state-keep-subscriptions

> Store every `Subscription` on its owner (or `.detach()` it on purpose). A dropped one is cancelled.

**Impact:** CRITICAL · **Version:** all

## Why

`cx.subscribe`, `cx.observe`, `cx.subscribe_in`, `cx.observe_global` and friends return a
`Subscription`. Dropping it unsubscribes immediately, so `cx.subscribe(..);` as a statement compiles,
runs, and never fires. The idiom is a `_subscriptions: Vec<Subscription>` field filled in `new`.

## Bad

```rust,ignore
fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
    let query = cx.new(|cx| InputState::new(window, cx));
    cx.subscribe_in(&query, window, |this, _, _: &InputEvent, _, cx| cx.notify()); // dropped here
    Self { query }
}
```

## Good

```rust
use gpui_kit::component::input::{Input, InputEvent, InputState};

struct Search {
    query: Entity<InputState>,
    edits: usize,
    _subscriptions: Vec<Subscription>,
}

impl Search {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        let query = cx.new(|cx| InputState::new(window, cx).placeholder("Filter"));
        let on_change = cx.subscribe_in(&query, window, |this, _, event: &InputEvent, _, cx| {
            if matches!(event, InputEvent::Change) {
                this.edits += 1;
                cx.notify();
            }
        });
        Self { query, edits: 0, _subscriptions: vec![on_change] }
    }
}

impl Render for Search {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().child(Input::new(&self.query))
    }
}
```

`.detach()` is right only when the subscription should live as long as the observed entity, such as
app-level wiring in `main`.

## See also

- [state-create-outside-render](state-create-outside-render.md)
