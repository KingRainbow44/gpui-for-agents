# state-weak-captures

> Closures that outlive the frame capture `WeakEntity`, never `Entity`. Use `cx.listener` in render.

**Impact:** CRITICAL · **Version:** all

## Why

An entity that stores a subscription or task whose closure holds a strong `Entity` handle to itself is
a refcount cycle: it never drops, and neither does anything it owns. `cx.listener` and `cx.spawn` hand
you a weak handle already. `cx.processor` holds a strong one, so do not stash its result long term.

## Bad

```rust,ignore
let this = cx.entity();                         // strong
self._sub = cx.subscribe(&other, move |_, _, _, cx| {
    this.update(cx, |this, cx| this.refresh(cx)); // cycle: self -> sub -> closure -> self
});
```

## Good

```rust
struct Clock {
    ticks: u64,
    _ticker: Task<()>,
}

impl Clock {
    fn new(cx: &mut Context<Self>) -> Self {
        let ticker = cx.spawn(async move |this, cx| {
            loop {
                cx.background_executor().timer(std::time::Duration::from_secs(1)).await;
                // `this` is a WeakEntity: the loop ends once the view is gone.
                if this.update(cx, |clock, cx| { clock.ticks += 1; cx.notify(); }).is_err() {
                    break;
                }
            }
        });
        Self { ticks: 0, _ticker: ticker }
    }
}

impl Render for Clock {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().child(format!("{}s", self.ticks))
    }
}
```

When a plain closure must reach the entity, capture `cx.entity().downgrade()` and call
`weak.update(cx, ..).ok()`.

## See also

- [async-keep-tasks](async-keep-tasks.md), [state-keep-subscriptions](state-keep-subscriptions.md)
