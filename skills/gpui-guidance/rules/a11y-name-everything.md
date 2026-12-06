# a11y-name-everything

> Every node gets a name a person would say. Icon-only controls get one too; a tooltip is not a name.

**Impact:** HIGH · **Version:** gpui-pre 0.3.x

## Why

A role without a name is announced as "button" and nothing else. Names come from Kit's own label
APIs (a Button's label, `Switch::label`, `Input` placeholder plus a visible `Label`) or an explicit
`.aria_label(..)`. A `text!` child names its parent only for the Button, CheckBox, Link, MenuItem
and RadioButton roles, and Kit's test queries do not see that name; a bare string child names
nothing ([a11y-native-is-explicit](a11y-native-is-explicit.md)). Use `aria_label`. The name says what the control does to what:
"Delete draft", not "Delete" next to twenty rows, not "Trash icon". `aria_description` carries
secondary text (a settings subtitle, a hint) that is read after name, role and value.
`aria_keyshortcuts("Cmd+Shift+P")` announces a shortcut; it does not bind it.

A Kit `Button` is named by its `label`, or by `.accessibility_label(..)` when it shows only an icon.
Its tooltip becomes the description, not the name, so an icon button with only a tooltip is still
announced as "button". Add a tooltip only when the icon's meaning, scope or shortcut needs
explaining (Kit Design Guides); familiar icons like Copy or Close need a name, not a hover label.

When a parent already carries the name, build visible text with `Text::new_inaccessible(..)` so the
tree does not read the same words twice. Accessible names may stay in English when the visible UI
is localized (Kit Design Guides); visible copy may not.

## Bad

```rust,ignore
Button::new("del").ghost().icon(IconName::Delete)                  // announced as "button"
Button::new("del").ghost().icon(IconName::Delete).tooltip("Delete") // still just "button"
div().id("row").role(Role::Row).aria_label(name.clone()).child(text!(name)) // read twice
```

## Good

```rust
use gpui_kit::component::{IconName, Selectable as _, button::{Button, ButtonVariants as _}};

fn track_row(id: u64, title: SharedString, starred: bool) -> impl IntoElement {
    div()
        .id(("track-row", id))
        .role(Role::ListItem)
        .aria_label(title.clone())
        .child(Text::new_inaccessible(title.clone()))
        .child(
            Button::new(("favourite", id))
                .ghost()
                .icon(IconName::Star)
                .accessibility_label(format!("Favourite {title}"))
                .toggled(starred)
                .selected(starred),
        )
}
```

`.toggled(starred)` reports the star as a pressed toggle button (a snapshot's `checked()`).
`.selected(starred)` only paints the selected style and reaches no reader; the row is not selected.

## See also

- [a11y-native-is-explicit](a11y-native-is-explicit.md), [a11y-stable-node-ids](a11y-stable-node-ids.md)
