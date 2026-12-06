# list-virtualize

> Long collections render through a virtual list; the list needs a definite height or it renders nothing.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

A scrolling `div` lays out and paints every child each frame; at a few hundred rows scrolling and
typing stutter. Pick by need:

| Need | Use |
|---|---|
| Equal-height rows, you own the row UI | GPUI `uniform_list(id, count, f)` |
| Variable heights, chat logs | GPUI `list(ListState, f)` |
| Known per-item sizes, horizontal or vertical | Kit `v_virtual_list` / `h_virtual_list` |
| Selection, search, sections, keyboard navigation | Kit `List` + `ListDelegate` |
| Columns, sorting, resizing | Kit `DataTable` + `TableDelegate` |

All of them request no intrinsic height. Inside an unsized parent they collapse to 0px. Give the list
`.size_full()`/`.flex_1()` inside a parent whose height is known, and `.min_h_0()` on flex ancestors.

## Bad

```rust,ignore
div().id("rows").overflow_y_scroll()
    .children(self.rows.iter().map(|row| row_view(row)))   // 10k rows laid out every frame
uniform_list("rows", n, f)                                  // inside an auto-height parent: 0px tall
```

## Good

```rust
struct Log {
    lines: Vec<(u64, SharedString)>,
    scroll: UniformListScrollHandle,
}

impl Render for Log {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        div().flex().flex_col().size_full().child(
            uniform_list(
                "log-lines",
                self.lines.len(),
                cx.processor(|this, range: std::ops::Range<usize>, _, _| {
                    range
                        .map(|ix| {
                            let (id, text) = &this.lines[ix];
                            div().id(("line", *id)).px_2().child(text.clone())
                        })
                        .collect::<Vec<_>>()
                }),
            )
            .track_scroll(&self.scroll)
            .flex_1(),
        )
    }
}
```

Each line keeps the id it was stored with, so ids survive trimming old lines off the top. Key rows
by domain id, never by index ([render-stable-ids](render-stable-ids.md)).

## See also

- [list-state-lifetime](list-state-lifetime.md), Kit `component/list.md`, `component/data-table.md`
