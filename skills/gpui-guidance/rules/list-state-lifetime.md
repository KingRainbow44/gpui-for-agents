# list-state-lifetime

> Create `ListState` / scroll handles once, store them, and tell `ListState` when items change.

**Impact:** HIGH · **Version:** all

## Why

`ListState` caches every measured row height and the scroll position. Recreating it in render resets
both each frame (the list jumps to the top while you scroll). It does not diff your data either: after
inserting, removing or resizing rows, call `splice(old_range, new_count)`, `reset(count)` or
`remeasure_items(range)`, or heights go stale and scroll position jumps.

## Good

```rust
struct Chat {
    messages: Vec<SharedString>,
    list: ListState,
}

impl Chat {
    fn new() -> Self {
        Self { messages: Vec::new(), list: ListState::new(0, ListAlignment::Bottom, px(400.)) }
    }

    fn push(&mut self, message: SharedString, cx: &mut Context<Self>) {
        let ix = self.messages.len();
        self.messages.push(message);
        self.list.splice(ix..ix, 1);
        cx.notify();
    }
}

impl Render for Chat {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let messages = self.messages.clone();
        div().flex().flex_col().size_full().child(
            list(self.list.clone(), move |ix, _, _| {
                div().p_2().child(messages[ix].clone()).into_any_element()
            })
            .flex_1(),
        )
    }
}
```

`ListAlignment::Bottom` starts at the newest item, which is what a chat or log wants.

## See also

- [list-virtualize](list-virtualize.md), [state-create-outside-render](state-create-outside-render.md)
