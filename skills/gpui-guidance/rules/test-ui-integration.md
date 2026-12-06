# test-ui-integration

> Test entities with `#[gpui_kit::test]`; test UI flows by driving the real window with `TestWindowExt`.

**Impact:** MEDIUM · **Version:** gpui-kit 0.12

## Why

Plain `#[test]` cannot create entities. `#[gpui_kit::test]` gives a `TestAppContext` with a
deterministic executor. For behavior a user sees, Kit's `gpui_kit::test` helpers click, type and
press keys through the real event path, then you assert outcomes. Calling the handler directly
skips the thing under test. In test modules import Kit types explicitly: `use gpui_kit::*;` brings
GPUI's `test` macro in and can shadow Rust's `#[test]`. Add `features = ["test-support"]` to the
`gpui-kit` dev-dependency.

## Good

```rust
use gpui_kit::{AppContext as _, Context, TestAppContext};

struct Counter {
    count: usize,
}

impl Counter {
    fn increment(&mut self, cx: &mut Context<Self>) {
        self.count += 1;
        cx.notify();
    }
}

#[gpui_kit::test]
fn increments(cx: &mut TestAppContext) {
    let counter = cx.new(|_| Counter { count: 0 });
    counter.update(cx, |counter, cx| counter.increment(cx));
    assert_eq!(counter.read_with(cx, |counter, _| counter.count), 1);
}
```

Kit's queries and pointer helpers find only elements registered with `.test_support()` (call it
before `.track_focus(..)`); some Kit components, `Link` and `Rating` among them, never register
([a11y-test-the-tree](a11y-test-the-tree.md)). The full UI integration example (headless
window, `TestWindowExt`, `.test_support()` ids) is in the vendored Kit skill:
`gpui-kit/references/gpui/test.md`.

Events emitted during an interaction (`InputEvent::Change`, `PressEnter`, your own `cx.emit`) reach
subscriptions only when the outermost `cx.update_window(..)` returns, since GPUI flushes effects at
the end of the top-level update. Give each interaction whose result you assert its own
`update_window`, then `cx.run_until_parked()` before reading state in the next one. The `step`
helper below does both; `click_label` clicks whatever a reader would call that name, so the test
also proves the name exists. Copy them rather than rewriting them per suite.

```rust
use gpui_kit::component::button::Button;
use gpui_kit::test::{TestEventExt, TestQueryExt, TestWindowExt};
use gpui_kit::{
    AnyWindowHandle, App, AppContext as _, Context, IntoElement, MouseButton, ParentElement,
    Render, TestAppContext, Window, WindowOptions, div,
};

struct Tally {
    count: usize,
}

impl Render for Tally {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        div().child(Button::new("add").label("Add one").on_click(cx.listener(|this, _, _, cx| {
            this.count += 1;
            cx.notify();
        })))
    }
}

/// One interaction per top-level update, so its effects flush before the next one reads state.
fn step<R>(
    cx: &mut TestAppContext,
    window: AnyWindowHandle,
    f: impl FnOnce(&mut Window, &mut App) -> R,
) -> R {
    let out = cx.update_window(window, |_, window, cx| f(window, cx)).expect("window is open");
    cx.run_until_parked();
    out
}

fn click_label(window: &mut Window, label: &str, cx: &mut App) {
    let at = window.find_by_label(label).bounds().center();
    window.pointer_down(at, MouseButton::Left, cx);
    window.pointer_up(at, MouseButton::Left, cx);
}

#[gpui_kit::test]
fn adds_by_pointer_and_by_keyboard(cx: &mut TestAppContext) {
    cx.update(gpui_kit::init);
    let (window, tally) = cx.update(|cx| {
        gpui_kit::open_window(WindowOptions::default(), cx, |_, cx| cx.new(|_| Tally { count: 0 }))
            .expect("open test window")
    });
    step(cx, window, |window, cx| click_label(window, "Add one", cx));
    step(cx, window, |window, cx| {
        window.press("tab", cx);
        window.press("enter", cx);
    });
    assert_eq!(tally.read_with(cx, |tally, _| tally.count), 2);
}
```

Native dialogs are simulated, not shown. After the code under test calls `cx.prompt_for_paths(..)`
([async-off-main-thread](async-off-main-thread.md)), `cx.did_prompt_for_paths()` is true and
`cx.simulate_path_prompt_response(|_| Some(vec![path]))` answers it (`None` is Cancel); save
dialogs use `did_prompt_for_new_path` and `simulate_new_path_selection`, and `prompt` alerts
`simulate_prompt_answer("Delete")`. Run `cx.run_until_parked()` after answering.

## See also

- [test-deterministic-time](test-deterministic-time.md)
