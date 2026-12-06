# state-entity-ownership

> Retained, shared or long-lived state lives in an `Entity<T>`; value-like UI is a `RenderOnce` component.

**Impact:** CRITICAL · **Version:** gpui-kit 0.12

## Why

GPUI owns all entity state. An `Entity<T>` is a refcounted handle: you read it with `.read(cx)` and
mutate it with `.update(cx, |state, cx| ..)`. `Rc<RefCell<T>>` shared between views bypasses GPUI's
change tracking, so nothing re-renders when it changes and nothing can observe it. Making every small
fragment an entity is the opposite mistake: an entity is for state that outlives a frame (input
contents, subscriptions, tasks, selection, undo history).

## Bad

```rust,ignore
struct Sidebar { filter: Rc<RefCell<String>> }      // other views mutate it, Sidebar never re-renders
struct Badge { count: usize }                        // pure value, needlessly made an entity
let badge = cx.new(|_| Badge { count });
```

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, IconName, button::Button};

pub struct Library {
    filter: SharedString,
}

impl Library {
    pub fn set_filter(&mut self, filter: SharedString, cx: &mut Context<Self>) {
        self.filter = filter;
        cx.notify();
    }
}

#[derive(IntoElement)]
struct CountBadge {
    count: usize,
}

impl RenderOnce for CountBadge {
    fn render(self, _: &mut Window, cx: &mut App) -> impl IntoElement {
        div()
            .px_1()
            .rounded(cx.theme().radius)
            .bg(cx.theme().muted)
            .text_color(cx.theme().muted_foreground)
            .child(self.count.to_string())
    }
}

struct Shell {
    library: Entity<Library>,
}

impl Render for Shell {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let filter = self.library.read(cx).filter.clone();
        div()
            .flex()
            .gap_2()
            .child(filter)
            .child(CountBadge { count: 3 })
            .child(Button::new("clear").icon(IconName::Close).accessibility_label("Clear search").on_click(cx.listener(|this, _, _, cx| {
                this.library.update(cx, |library, cx| library.set_filter("".into(), cx));
            })))
    }
}
```

## See also

- [state-notify](state-notify.md), [state-weak-captures](state-weak-captures.md)
- Kit Coding Guides, "Choose the right unit", "State ownership"
