# text-truncate

> Use `.truncate()` (or `.line_clamp(n)`), and make sure flex layout actually narrows the element.

**Impact:** MEDIUM · **Version:** all

## Why

`.text_ellipsis()` cuts text whenever it is laid out against a definite width narrower than the
text. `.truncate()` adds `overflow_hidden` and `whitespace_nowrap`, so the text also stays on one
line and nothing spills. The trap is the width. A flex item's automatic minimum width is its
content, so a text item without hidden overflow never shrinks below the full string and there is
nothing to cut. `overflow_hidden` drops that minimum to zero for the element itself, but any flex
wrapper around the text still needs `.min_w_0()`. Give the text's item `.flex_1()` so it takes the
space left over. Long names, paths and translations are normal content, so design for them.

## Bad

```rust,ignore
h_flex().child(div().text_ellipsis().child(path)).child(size)         // can't shrink below the path
h_flex().child(div().child(div().truncate().child(path))).child(size) // wrapper lacks min_w_0
```

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, h_flex};

fn file_row(name: SharedString, path: SharedString, cx: &App) -> impl IntoElement {
    h_flex()
        .w_full()
        .gap_2()
        .child(div().flex_none().child(name))
        .child(
            div()
                .flex_1()
                .min_w_0()
                .truncate()
                .text_color(cx.theme().muted_foreground)
                .child(path),
        )
}
```

`.text_ellipsis_start()` keeps the end of a path visible; `.text_ellipsis_middle()` suits file names.

## See also

- [render-div-is-block](render-div-is-block.md)
