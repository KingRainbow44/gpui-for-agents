# a11y-native-is-explicit

> GPUI draws pixels, so nothing is accessible by default. A node exists only when an element has an id and a role.

**Impact:** CRITICAL · **Version:** gpui-pre 0.3.x

## Why

A web page gets an accessibility tree from its DOM for free: a `<button>` is a button to VoiceOver,
Narrator and Orca whether or not anyone thought about it. GPUI paints to a GPU surface. Screen
readers, voice control, switch access and UI automation see only what GPUI reports through
[AccessKit](https://accesskit.dev/), which maps to NSAccessibility on macOS, UI Automation on
Windows and AT-SPI on Linux.

GPUI reports an element only when it has a global id (its own `.id()` composed with every id above
it) **and** a role. A `div` with `on_click` but no role is a hole in the tree: a screen-reader user
hears nothing, a voice-control user cannot say "click Save", and UI automation cannot find it.

Consequences, in order of preference:

1. Use Kit components (`Button`, `Switch`, `Checkbox`, `List`, `Input`, `Tabs`, `Menu`, `Dialog`).
   They set roles, names, states, focus and keyboard handling, and are tested against the AX tree.
   Check the gaps first: `SidebarMenuItem` and a non-searchable `List` are not tab stops
   ([a11y-keyboard-parity](a11y-keyboard-parity.md)).
2. A custom interactive element sets `.id()`, `.role()` and an accessible name, exposes its
   state ([a11y-expose-state](a11y-expose-state.md)) and tracks a tab-stop focus handle
   ([a11y-keyboard-parity](a11y-keyboard-parity.md)).
3. Decorative layout stays roleless so it does not clutter the tree.
   `Role::GenericContainer` is filtered out and asserts in debug builds; omit `.role()` instead.

Text is not a node either. A bare `&str`, `String` or `SharedString` child paints but is in no
node: `Text` gets `Role::Label` only when it has an id (`text!`, `Text::new`), and a `div` takes
its name only from `.aria_label(..)`. So every readable piece (a heading, a settings value, help
text, an empty state) is a `text!`, or sits inside an element whose `aria_label` says the same
thing; a heading is `.id(..).role(Role::Heading).aria_level(1).aria_label(..)` (`.role` needs the
id). Kit's `Empty` has no role and passes its children through as they are, so its usual
bare-string title and description reach no reader: wrap it in
`div().id(..).role(Role::Status).aria_label(..)`.

`Role`, `Toggled`, `Orientation` and `AccessibleAction` (AccessKit's `Action`, unrelated to GPUI's
`Action` trait) are re-exported from `gpui_kit`. The full AccessKit crate is `gpui_kit::accesskit`.

## Bad

```rust,ignore
div().on_click(cx.listener(Self::toggle)).child(Icon::new(IconName::Check)) // no id, no role: invisible
div().id("card").role(Role::GenericContainer)                              // filtered out, debug-asserts
```

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

struct Tile {
    pinned: bool,
    focus: FocusHandle,
}

impl Tile {
    fn new(cx: &mut Context<Self>) -> Self {
        Self { pinned: false, focus: cx.focus_handle().tab_stop(true) }
    }
}

impl Render for Tile {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let border = cx.theme().border;
        div()
            .id("pin-tile")
            .role(Role::Button)
            .aria_label("Pin to sidebar")
            .aria_toggled(if self.pinned { Toggled::True } else { Toggled::False })
            .track_focus(&self.focus)
            .border_1()
            .border_color(border)
            .when(self.focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
                el.focus_ring_style(window, cx)
            })
            .on_click(cx.listener(|this, _, _, cx| {
                this.pinned = !this.pinned;
                cx.notify();
            }))
            .child(if self.pinned { "Pinned" } else { "Pin" })
    }
}
```

AccessKit has no toggle-button role: a `Button` with `aria_toggled` is announced as a toggle.
`.on_click` also fires on Enter and Space while focused, and advertises AccessKit's `Click` action.
GPUI performs that action as a left click at the centre of the node's bounds, so whatever is on
top at that point (a child control, an overlay) receives it.

## See also

- [a11y-name-everything](a11y-name-everything.md), [a11y-test-the-tree](a11y-test-the-tree.md),
  GPUI's `_accessibility` module docs, Kit Design Guides "Accessibility checklist"
