# a11y-active-descendant

> In lists, menus and grids that keep focus on the container, mark the current item with `aria_active_descendant`.

**Impact:** MEDIUM · **Version:** gpui-pre 0.3.x

## Why

Composite widgets usually keep keyboard focus on one container and move a highlight with the arrow
keys. Keyboard users see the highlight; screen readers only see focus, which never moved, so they
announce nothing. Set `.aria_active_descendant()` on the highlighted child (it also needs an id and a
role): while an ancestor holds focus, GPUI reports that child as focused. It is safe to set
unconditionally; the claim is ignored while the container is unfocused. Add `aria_position_in_set`
and `aria_size_of_set` so "3 of 40" is read, which matters when the list is virtualized and most
siblings are not in the tree.

Kit's `Select` and `DataTable` already do this. Kit's `List`, `Menu` and `Tree` mark the current
item with `aria_selected` only, and `List` is a tab stop only through its search input
([a11y-keyboard-parity](a11y-keyboard-parity.md)). This rule is for custom composites: the
container must hold focus (it tracks a tab-stop handle) or the claim is ignored, and arrow-key
actions move the highlight. Each item needs its own name (`aria_label`; a plain string child is
not one). When moving the highlight and opening the item differ (a list beside or in place of a
detail pane), bind Enter to the open action too, or the keyboard can browse but never choose.

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

actions!(picker, [SelectPrev, SelectNext, Choose]);

struct Picker {
    focus: FocusHandle,
    items: Vec<(u64, SharedString)>,
    highlighted: usize,
    chosen: Option<u64>,
}

impl Picker {
    fn new(items: Vec<(u64, SharedString)>, cx: &mut Context<Self>) -> Self {
        Self { focus: cx.focus_handle().tab_stop(true), items, highlighted: 0, chosen: None }
    }

    fn select_prev(&mut self, _: &SelectPrev, _: &mut Window, cx: &mut Context<Self>) {
        self.highlighted = self.highlighted.saturating_sub(1);
        cx.notify();
    }

    fn select_next(&mut self, _: &SelectNext, _: &mut Window, cx: &mut Context<Self>) {
        self.highlighted = (self.highlighted + 1).min(self.items.len().saturating_sub(1));
        cx.notify();
    }

    fn choose(&mut self, _: &Choose, _: &mut Window, cx: &mut Context<Self>) {
        self.chosen = self.items.get(self.highlighted).map(|(id, _)| *id);
        cx.notify();
    }
}

impl Render for Picker {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let border = cx.theme().border;
        let active = cx.theme().list_active;
        let count = self.items.len();
        div()
            .id("picker")
            .role(Role::ListBox)
            .aria_label("Colour")
            .key_context("Picker")
            .track_focus(&self.focus)
            .border_1()
            .border_color(border)
            .when(self.focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
                el.focus_ring_style(window, cx)
            })
            .on_action(cx.listener(Self::select_prev))
            .on_action(cx.listener(Self::select_next))
            .on_action(cx.listener(Self::choose))
            .children(self.items.iter().enumerate().map(|(ix, (id, name))| {
                div()
                    .id(("colour", *id))
                    .role(Role::ListBoxOption)
                    .aria_label(name.clone())
                    .aria_selected(ix == self.highlighted)
                    .aria_position_in_set(ix + 1)
                    .aria_size_of_set(count)
                    .when(ix == self.highlighted, |el| el.aria_active_descendant().bg(active))
                    .child(name.clone())
            }))
    }
}

fn bind_picker_keys(cx: &mut App) {
    cx.bind_keys([
        KeyBinding::new("up", SelectPrev, Some("Picker")),
        KeyBinding::new("down", SelectNext, Some("Picker")),
        KeyBinding::new("enter", Choose, Some("Picker")),
    ]);
}
```

## See also

- [a11y-stable-node-ids](a11y-stable-node-ids.md), [list-virtualize](list-virtualize.md)
