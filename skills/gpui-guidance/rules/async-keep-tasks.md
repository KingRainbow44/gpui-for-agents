# async-keep-tasks

> A `Task` runs only while it is held. Store it, await it, or `.detach()` it; never drop it by accident.

**Impact:** CRITICAL · **Version:** all

## Why

Dropping a `Task` cancels it. `cx.spawn(..);` as a statement starts work that is cancelled at the
semicolon. Store the task in a field when the work belongs to the entity (replacing the field cancels
the previous run, which is exactly what a search-as-you-type wants), `.detach()` fire-and-forget
work, and `.detach_and_log_err(cx)` a `Task<Result<..>>` so failures are not silent.

## Bad

```rust,ignore
fn reload(&mut self, cx: &mut Context<Self>) {
    cx.spawn(async move |this, cx| { /* never runs */ });
}
```

## Good

```rust
struct Results {
    rows: Vec<SharedString>,
    pending: Option<Task<()>>,
}

impl Results {
    fn search(&mut self, query: SharedString, cx: &mut Context<Self>) {
        // Replacing the field drops, and so cancels, the previous search.
        self.pending = Some(cx.spawn(async move |this, cx| {
            let rows = cx
                .background_spawn(async move { vec![query] })
                .await;
            this.update(cx, |this, cx| {
                this.rows = rows;
                this.pending = None;
                cx.notify();
            })
            .ok();
        }));
    }
}
```

## See also

- [async-closure-shape](async-closure-shape.md), [async-off-main-thread](async-off-main-thread.md)
