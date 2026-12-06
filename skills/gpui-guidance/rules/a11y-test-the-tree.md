# a11y-test-the-tree

> Assert accessibility in Rust tests through Kit's AX queries, then spot-check the real tree with the OS inspector.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

What a screen reader gets is the AccessKit tree, not the pixels. Kit's test helpers read the same
semantic properties: `window.find_by_label(..)`, `find_all_by_role(Role::..)`, and on each
`ElementSnapshot` `role()`, `label()`, `description()`, `value()`, `focused()`, `selected()`,
`expanded()`, `checked()`, `disabled()`. Driving the UI by label rather than by internal method
proves the control is named, reachable and operable.

Every accessor returns an `Option`, and `None` means "not exposed", not "false":

- `disabled()` is `Some(true)` or `None`, never `Some(false)`; assert `!= Some(true)` for enabled.
- `checked()` reads the toggled state: a Kit Button's `.toggled(true)` shows here. Its
  `.selected(true)` is paint only, so `selected()` stays `None`.
- `label()` is the node's own name (`aria_label`, a Kit label), never a `text!` child's text.
- `find_by_label` panics when two registered elements share a label (a heading and the sidebar
  item it names): use `find_all_by_label`, or narrow with `window.within(id)`.

Test the keyboard, not just the tree: one test per screen runs the primary flow with
`press("tab" | "enter" | "space" | "escape", cx)` alone and checks `focused()` along the way, as
below. A `find(id)` on a roleless `div().id(..).test_support()` proves layout only; assert
`role()` and `label()` to prove a reader sees it.

The queries see only registered elements: many Kit components register themselves, and your own
elements need `.test_support()` (`gpui_kit::TestSupportExt`), called before `.track_focus(..)` so
the focus binding is observed. Not all do: `Link`, `Rating`, `Alert`, `Empty`, `Tag`, `Badge`,
`Spinner`, `Skeleton`, `Separator`, `GroupBox` and `Bubble` among them, so `window.click(..)` on a
`Link` id finds nothing. When a query misses a component, wrap it in
`div().id("..").test_support()` and query that id with `window.find(..)`. `Empty` also has no role
and exposes no text, so its wrapper needs `.role(Role::Status).aria_label(..)` as well
([a11y-native-is-explicit](a11y-native-is-explicit.md)). A custom `div` with a
role but no `.test_support()` is in the AccessKit tree yet missing from every query, and
`focused()` panics on a focusable element whose binding was not observed.

Automated tests do not replace one manual pass on each platform you ship to: macOS Accessibility
Inspector + VoiceOver (run as a bundled `.app`; unbundled binaries are not addressable), Windows
Accessibility Insights + Narrator, Linux Accerciser + Orca. Re-read the tree after every action;
node indexes are snapshots. Report automated and manual evidence separately (Kit
`docs/ACCESSIBILITY-UI-TESTING.md`).

## Good

```rust
use gpui_kit::component::button::Button;
use gpui_kit::test::{TestQueryExt, TestWindowExt};
use gpui_kit::{
    AppContext as _, Bounds, Context, IntoElement, ParentElement, Render, Role, TestAppContext,
    Window, WindowBounds, WindowOptions, div, px, size,
};

struct Toolbar;

impl Render for Toolbar {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().child(Button::new("save").label("Save")).child(Button::new("share").label("Share"))
    }
}

#[gpui_kit::test]
fn toolbar_is_named_and_reachable(cx: &mut TestAppContext) {
    cx.update(gpui_kit::init);
    let (handle, _) = cx.update(|cx| {
        gpui_kit::open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(Bounds::new(
                    Default::default(),
                    size(px(480.), px(320.)),
                ))),
                ..Default::default()
            },
            cx,
            |_, cx| cx.new(|_| Toolbar),
        )
        .expect("open test window")
    });
    cx.update_window(handle, |_, window, cx| {
        window.render_frame(cx);
        assert_eq!(window.find_all_by_role(Role::Button).len(), 2);
        assert_eq!(window.find_by_label("Save").role(), Some(Role::Button));
        assert_ne!(window.find_by_label("Save").disabled(), Some(true));
        window.press("tab", cx);
        assert_eq!(window.find_by_label("Save").focused(), Some(true));
        window.press("tab", cx);
        assert_eq!(window.find_by_label("Share").focused(), Some(true));
    })
    .unwrap();
}
```

## See also

- [test-ui-integration](test-ui-integration.md), [a11y-keyboard-parity](a11y-keyboard-parity.md)
