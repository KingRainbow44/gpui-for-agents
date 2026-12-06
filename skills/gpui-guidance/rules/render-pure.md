# render-pure

> `render` reads state and returns elements. No I/O, no notify, no spawning, no focus requests.

**Impact:** HIGH · **Version:** all

## Why

Render runs every frame the view is dirty, and frames are cheap only if render is. Side effects in
render repeat at frame rate and race with GPUI's own phases: requesting focus mid-render, spawning a
task per frame, or notifying (dropped while the window draws, so the UI stays stale). Precompute
derived data when the source changes, store it, and render from it.

## Bad

```rust,ignore
fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
    let rows = std::fs::read_dir(&self.dir).unwrap().count();   // I/O per frame
    self.focus_handle.focus(window, cx);                        // steals focus every frame
    cx.spawn(async move |_, _| {}).detach();                    // task per frame
    div().child(rows.to_string())
}
```

## Good

```rust
struct Folder {
    entries: Vec<SharedString>,
    summary: SharedString,
}

impl Folder {
    fn set_entries(&mut self, entries: Vec<SharedString>, cx: &mut Context<Self>) {
        self.summary = format!("{} items", entries.len()).into();
        self.entries = entries;
        cx.notify();
    }
}

impl Render for Folder {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().child(self.summary.clone())
    }
}
```

Focus once when a view is created or an overlay opens (in the window builder, or with
`cx.defer_in(window, ..)`), not from render.

## See also

- [state-create-outside-render](state-create-outside-render.md), [perf-notify-granularity](perf-notify-granularity.md)
