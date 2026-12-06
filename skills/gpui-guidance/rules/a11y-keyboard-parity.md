# a11y-keyboard-parity

> Everything the pointer can do, the keyboard can do, in a tab order that follows the visual order.

**Impact:** CRITICAL · **Version:** gpui-kit 0.12

## Why

Keyboard access is the base layer for screen readers, switch access and voice control, and power
users. In GPUI an element is only reachable when it tracks a `FocusHandle` that is a tab stop, and
`cx.focus_handle()` is not one until you call `.tab_stop(true)` (`.tab_index(n)` on a handle only
orders it). Kit's `Root`,
which `gpui_kit::open_window` puts around every window, already binds Tab and Shift-Tab to
`focus_next`/`focus_prev` (by `tab_index`, then tree order) and keeps them inside an active
`focus_trap`. Do not bind Tab yourself. Checklist:

- Every custom interactive element: an id, a role, a name, `.track_focus(&handle)` with a tab-stop
  handle, and a visible keyboard focus ring ([focus-retain-handles](focus-retain-handles.md)).
  `.on_click` already fires on Enter and Space (on key release) while the element is focused; bind
  actions only for other keys (arrows, Delete).
- Order: leave `tab_index` at its default and lay the tree out in reading order. Use `tab_index` only
  to fix a real mismatch; `tab_stop(false)` for elements reached another way (items inside a
  composite that uses arrow keys, [a11y-active-descendant](a11y-active-descendant.md)).
- No keyboard traps: Escape closes the topmost overlay and returns focus to what opened it. Kit's
  `Root`, `Dialog`, `Sheet` and `Popover` do this; custom overlays must too.
- Hover-only affordances (row actions, previews) also appear on focus or in a context menu.
- Drag and drop has a keyboard alternative (move up/down actions, cut and paste).
- Not every Kit component is a tab stop. `SidebarMenuItem` is `Role::TreeItem` with no focus
  handle, so Tab never reaches it: give each destination a shortcut, a menu item or a focusable
  control elsewhere. Kit's `List` (0.12) is a tab stop only with `.searchable(true)`: then Tab
  lands in its search input and Up/Down/Enter/Escape work from there. A non-searchable `List` is
  reached by a click or `ListState::focus` from code, never by Tab. It also keys rows by index
  (`list-item-{ix}`) and draws no focus ring, so a list the user must Tab to without a search
  field is hand-rolled as in [a11y-active-descendant](a11y-active-descendant.md).
  Kit's `Select` is a tab stop: Up, Down, Enter and Space open it; once open, Enter chooses
  (Space too, unless a search field has focus) and Escape closes.
- A scroll region with nothing focusable inside (a reading pane, a log, a history page) scrolls by
  pointer only. Give it a tab-stop handle, a name, and arrow and page keys that move its
  `ScrollHandle`, as below.

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

struct Card {
    focus: FocusHandle,
    opened: bool,
}

impl Card {
    fn new(cx: &mut Context<Self>) -> Self {
        Self { focus: cx.focus_handle().tab_stop(true), opened: false }
    }
}

impl Render for Card {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let border = cx.theme().border;
        div()
            .id("card")
            .role(Role::Button)
            .aria_label("Open card")
            .track_focus(&self.focus)
            .border_1()
            .border_color(border)
            .when(self.focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
                el.focus_ring_style(window, cx)
            })
            .on_click(cx.listener(|this, _, _, cx| {
                this.opened = true;
                cx.notify();
            }))
            .child("Card")
    }
}
```

A scroll region the keyboard can reach:

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

actions!(reader, [LineDown, LineUp, PageDown, PageUp]);

struct Reader {
    focus: FocusHandle,
    scroll: ScrollHandle,
}

impl Reader {
    fn new(cx: &mut Context<Self>) -> Self {
        Self { focus: cx.focus_handle().tab_stop(true), scroll: ScrollHandle::new() }
    }

    fn scroll_by(&mut self, dy: Pixels, cx: &mut Context<Self>) {
        let offset = self.scroll.offset();
        // GPUI offsets go negative as content moves up.
        let y = (offset.y - dy).clamp(-self.scroll.max_offset().y, px(0.));
        self.scroll.set_offset(point(offset.x, y));
        cx.notify();
    }
}

impl Render for Reader {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let line = window.rem_size() * 2.;
        let border = cx.theme().border;
        div()
            .id("article")
            .role(Role::ScrollView)
            .aria_label("Article")
            .key_context("Reader")
            .track_focus(&self.focus)
            .track_scroll(&self.scroll)
            .overflow_y_scroll()
            .size_full()
            .border_1()
            .border_color(border)
            .when(self.focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
                el.focus_ring_style(window, cx)
            })
            .on_action(cx.listener(move |this, _: &LineDown, _, cx| this.scroll_by(line, cx)))
            .on_action(cx.listener(move |this, _: &LineUp, _, cx| this.scroll_by(-line, cx)))
            .on_action(cx.listener(move |this, _: &PageDown, _, cx| {
                // Bounds are measured at prepaint, so read them here, not in render.
                this.scroll_by(this.scroll.bounds().size.height - line, cx)
            }))
            .on_action(cx.listener(move |this, _: &PageUp, _, cx| {
                this.scroll_by(line - this.scroll.bounds().size.height, cx)
            }))
            .child(text!("Long article text."))
    }
}

fn bind_reader_keys(cx: &mut App) {
    cx.bind_keys([
        KeyBinding::new("down", LineDown, Some("Reader")),
        KeyBinding::new("up", LineUp, Some("Reader")),
        KeyBinding::new("pagedown", PageDown, Some("Reader")),
        KeyBinding::new("pageup", PageUp, Some("Reader")),
        KeyBinding::new("space", PageDown, Some("Reader")),
    ]);
}
```

## See also

- [focus-retain-handles](focus-retain-handles.md), [action-key-context-needs-focus](action-key-context-needs-focus.md)
