# perf-notify-granularity

> Notify the smallest entity that changed, and cache the stable heavy views beside it with `.cached`.

**Impact:** MEDIUM · **Version:** all

## Why

`cx.notify()` marks that view and its ancestors dirty and redraws the window, and every view not
drawn through `.cached(..)` renders again. Splitting state into child entities alone saves nothing:
the win comes from rendering the stable, expensive siblings as
`entity.cached(StyleRefinement::default().size_full())`, which skips their render and replays last
frame's paint until that entity notifies. So put fast-changing state (timers, progress, live
counts) in a small entity of its own and cache the heavy views next to it. A cached view must have
a definite size, and if it reads another entity it must `cx.observe` it and notify itself, or it
shows stale data.

## Good

```rust
struct Progress {
    percent: u8,
}

impl Render for Progress {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().child(format!("{}%", self.percent))
    }
}

struct Library {
    rows: Vec<SharedString>,
}

impl Render for Library {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().children(self.rows.iter().cloned())
    }
}

struct Workspace {
    progress: Entity<Progress>,
    library: Entity<Library>,
}

impl Render for Workspace {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div()
            .size_full()
            .child(self.progress.clone())
            .child(self.library.clone().cached(StyleRefinement::default().size_full()))
    }
}
```

Measure before caching: a frame overlay (`profiler` feature) or Kit's `gpui-fps` HUD shows whether
it matters.

## See also

- [state-notify](state-notify.md), Kit Coding Guides "Performance rules"
