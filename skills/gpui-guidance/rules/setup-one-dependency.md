# setup-one-dependency

> Depend on `gpui-kit` alone and import GPUI through it: `use gpui_kit::*;`.

**Impact:** CRITICAL · **Version:** gpui-kit 0.12 (gpui-pre 0.3.15)

## Why

GPUI Kit re-exports a pinned snapshot of Zed's GPUI (`gpui-pre`). Adding `gpui` from crates.io (0.2.x, a
much older API) or from Zed's git next to it gives you two incompatible copies of every type:
`gpui::Window` and `gpui_kit::Window` stop unifying and errors read like nonsense. The Kit facade also
fixes macro paths (`gpui_kit::actions!`) that break when GPUI is only reachable through the Kit.

## Bad

```toml
[dependencies]
gpui = "0.2"            # old crates.io API, different crate from Kit's gpui-pre
gpui-component = "0.5"  # pre-rename package, pulls yet another GPUI
gpui-kit = "0.12.0"
```

## Good

```toml
[dependencies]
gpui-kit = "0.12.0"

[dev-dependencies]
gpui-kit = { version = "0.12.0", features = ["test-support"] }
```

```rust
use gpui_kit::component::{ActiveTheme as _, button::{Button, ButtonVariants as _}};
use gpui_kit::prelude::*;
use gpui_kit::*;

struct Hello {
    busy: bool,
}

impl Render for Hello {
    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        div()
            .size_full()
            .bg(cx.theme().background)
            .when(!self.busy, |el| el.child(Button::new("go").primary().label("Continue")))
    }
}
```

`gpui_kit::prelude` brings `FluentBuilder` for `.when`/`.map`, the one trait the glob leaves out.
`TaskExt` (`.detach_and_log_err`) already comes with the glob. Every snippet in these rules assumes
both lines.

The only extra GPUI crate an app may name is `gpui-pre-platform` at Kit's exact pin, and only to switch a
feature on (see `setup-macos-shaders`).

## See also

- [setup-bootstrap](setup-bootstrap.md)
- Kit Coding Guides, "Architecture at a glance"
