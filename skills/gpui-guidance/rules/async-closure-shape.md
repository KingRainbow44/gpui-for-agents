# async-closure-shape

> `cx.spawn(async move |this, cx| { .. })`: an async closure. Not `|this, mut cx| async move { .. }`.

**Impact:** HIGH · **Version:** gpui-pre 0.3.x

## Why

Current GPUI takes `AsyncFnOnce`. Blog posts and older crates use a closure returning a future, which
no longer type-checks and produces long errors about `AsyncFnOnce` bounds. The shapes:

| Call | Closure | `this` | `cx` |
|---|---|---|---|
| `Context<T>::spawn` | `async move \|this, cx\|` | `WeakEntity<T>` | `&mut AsyncApp` |
| `Context<T>::spawn_in(window, ..)` | `async move \|this, cx\|` | `WeakEntity<T>` | `&mut AsyncWindowContext` |
| `App::spawn` / `AsyncApp::spawn` | `async move \|cx\|` | | `&mut AsyncApp` |
| `Window::spawn(cx, ..)` | `async move \|cx\|` | | `&mut AsyncWindowContext` |
| `background_spawn(fut)` | a `Send` future, no context | | |

Return types: `WeakEntity::update` returns `Result` (the entity may be gone), `AsyncApp::update`
returns the value directly (panics if the app is gone), `AsyncWindowContext::update` returns `Result`.

## Bad

```rust,ignore
cx.spawn(|this, mut cx| async move {
    this.update(&mut cx, |this, cx| cx.notify())?;
    anyhow::Ok(())
})
```

## Good

```rust
struct Status {
    label: SharedString,
}

impl Status {
    fn refresh(&mut self, window: &mut Window, cx: &mut Context<Self>) {
        cx.spawn_in(window, async move |this, cx| {
            let label: SharedString = cx.background_spawn(async { "Synced".into() }).await;
            this.update_in(cx, |this, _window, cx| {
                this.label = label;
                cx.notify();
            })
        })
        .detach_and_log_err(cx);
    }
}
```

## See also

- [async-keep-tasks](async-keep-tasks.md)
