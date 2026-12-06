# async-off-main-thread

> Disk, network, parsing and anything over a millisecond goes through `background_spawn`; timers use the executor.

**Impact:** HIGH · **Version:** all

## Why

Render, listeners and `cx.spawn` bodies run on the main thread. Blocking there freezes input and
painting for every window. `std::thread::sleep` blocks the main thread and also defeats GPUI's test
clock; `cx.background_executor().timer(d)` is async and advanced deterministically in tests. GPUI has
no Tokio runtime: Tokio-only futures need their own runtime and a bridge back.

## Bad

```rust,ignore
.on_click(cx.listener(|this, _, _, cx| {
    this.text = std::fs::read_to_string(&this.path).unwrap_or_default(); // UI frozen during I/O
    std::thread::sleep(std::time::Duration::from_millis(300));          // and again
    cx.notify();
}))
```

## Good

```rust
use std::path::PathBuf;
use std::time::Duration;

struct Preview {
    path: PathBuf,
    text: SharedString,
    load: Option<Task<()>>,
}

impl Preview {
    fn load(&mut self, cx: &mut Context<Self>) {
        let path = self.path.clone();
        self.load = Some(cx.spawn(async move |this, cx| {
            cx.background_executor().timer(Duration::from_millis(150)).await; // debounce
            let text = cx
                .background_spawn(async move { std::fs::read_to_string(path).unwrap_or_default() })
                .await;
            this.update(cx, |this, cx| {
                this.text = text.into();
                cx.notify();
            })
            .ok();
        }));
    }
}
```

Native file pickers are async too. `cx.prompt_for_paths(PathPromptOptions { .. })` opens the
system Open panel and returns a receiver; await it inside `spawn`, read the file in the background,
then update the view. `cx.prompt_for_new_path(&dir, Some("Untitled.txt"))` is the Save panel. The
Open panel yields `Ok(Ok(Some(paths)))` when chosen, the Save panel `Ok(Ok(Some(path)))`, and both
`Ok(Ok(None))` on Cancel. `Ok(Err(..))` is a platform failure (Linux with no portal): propagate it
with `??` so `.detach_and_log_err` logs it, rather than treating it as Cancel.

```rust
use std::path::PathBuf;

actions!(notes, [Open]);

struct Notes {
    path: Option<PathBuf>,
    text: SharedString,
}

impl Notes {
    fn open(&mut self, _: &Open, _: &mut Window, cx: &mut Context<Self>) {
        let picked = cx.prompt_for_paths(PathPromptOptions {
            files: true,
            directories: false,
            multiple: false,
            prompt: Some("Open".into()),
        });
        cx.spawn(async move |this, cx| {
            let Some(mut paths) = picked.await?? else {
                return Ok(());
            };
            let path = paths.remove(0);
            let read = path.clone();
            let text = cx.background_spawn(async move { std::fs::read_to_string(read) }).await?;
            this.update(cx, |this, cx| {
                this.path = Some(path);
                this.text = text.into();
                cx.notify();
            })
        })
        .detach_and_log_err(cx);
    }
}
```

Tests answer the panel with `cx.simulate_path_prompt_response(..)`
([test-ui-integration](test-ui-integration.md)).

## See also

- [async-keep-tasks](async-keep-tasks.md), [test-deterministic-time](test-deterministic-time.md)
