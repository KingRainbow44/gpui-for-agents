# test-deterministic-time

> In tests, drive time and tasks explicitly: `run_until_parked`, `advance_clock`. Never sleep.

**Impact:** MEDIUM · **Version:** all

## Why

The test executor is single-threaded and deterministic: spawned and detached tasks run only when
the test lets them, and timers from `background_executor().timer(..)` fire only on the fake clock.
`cx.run_until_parked()` runs every ready task without moving the clock.
`cx.executor().advance_clock(d)` moves the clock forward, running ready tasks as it passes each
timer, so a timer due within `d` has fired and its task has run by the time it returns. Real sleeps
make tests slow and flaky; awaiting real I/O or threads panics unless you call
`cx.executor().allow_parking()`. `#[gpui_kit::test(iterations = 10)]` reruns with different seeds
to shake out ordering bugs.

## Good

```rust
use std::time::Duration;
use gpui_kit::{AppContext as _, Context, Task, TestAppContext};

struct Debounced {
    fired: bool,
    task: Option<Task<()>>,
}

impl Debounced {
    fn poke(&mut self, cx: &mut Context<Self>) {
        self.task = Some(cx.spawn(async move |this, cx| {
            cx.background_executor().timer(Duration::from_millis(300)).await;
            this.update(cx, |this, _| this.fired = true).ok();
        }));
    }
}

#[gpui_kit::test]
fn fires_after_delay(cx: &mut TestAppContext) {
    let entity = cx.new(|_| Debounced { fired: false, task: None });
    entity.update(cx, |entity, cx| entity.poke(cx));
    cx.executor().advance_clock(Duration::from_millis(299));
    assert!(!entity.read_with(cx, |entity, _| entity.fired));
    cx.executor().advance_clock(Duration::from_millis(1));
    assert!(entity.read_with(cx, |entity, _| entity.fired));
}
```

## See also

- [async-off-main-thread](async-off-main-thread.md)
