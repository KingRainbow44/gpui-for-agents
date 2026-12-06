# render-div-is-block

> A bare `div()` is `display: block`. Say `.flex()` (or use `h_flex()` / `v_flex()`) before flex methods.

**Impact:** HIGH · **Version:** all

## Why

`Style::default()` uses `Display::Block`, so `.flex_col()`, `.items_center()`, `.gap_2()` and
`.justify_between()` silently do nothing on a plain `div()`. Kit's `h_flex()` (row, items centered)
and `v_flex()` (column) from `gpui_kit::component` set display for you. Note the asymmetry Kit calls
out: `h_flex` centres children on the cross axis, so a full-height column inside it needs
`.h_full()` or the row needs `.items_stretch()`. Flex children that must shrink (a truncating label,
a scroll region) need `.min_w_0()` / `.min_h_0()`.

## Bad

```rust,ignore
div().flex_col().gap_2().child(a).child(b) // block layout: no gap, no column
```

## Good

```rust
use gpui_kit::component::{h_flex, v_flex};

fn row(title: SharedString, detail: SharedString) -> impl IntoElement {
    h_flex()
        .gap_2()
        .child(div().flex_1().min_w_0().truncate().child(title))
        .child(detail)
}

fn column() -> impl IntoElement {
    v_flex().size_full().gap_3().child(row("Inbox".into(), "12".into()))
}
```

## See also

- [text-truncate](text-truncate.md), Kit Coding Guides "Layout, measurement, and scrolling"
