# setup-bootstrap

> `application().with_assets(..).run(|cx| { init(cx); open_window(..) })`, in that order.

**Impact:** CRITICAL · **Version:** gpui-kit 0.12

## Why

`gpui_kit::init` installs the theme, Base globals and component keybindings; any component rendered
before it panics on a missing global (`Theme::global`). `gpui_kit::open_window` wraps your view in
`Root`, which owns the dialog, sheet and notification layers: open the window with `cx.open_window`
and `window.open_dialog(..)` has nowhere to draw. Without `with_assets(assets::Assets)` every `Icon`
renders blank.

## Bad

```rust,ignore
fn main() {
    application().run(|cx| {
        // No assets, no init, no Root: icons blank, theme global missing, dialogs never show.
        cx.open_window(WindowOptions::default(), |_, cx| cx.new(|_| AppView)).unwrap();
    });
}
```

## Good

```rust
use gpui_kit::component::Theme;

struct AppView;

impl Render for AppView {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div().size_full().child("Ready")
    }
}

fn main() {
    application().with_assets(assets::Assets).run(|cx| {
        init(cx);
        let bounds = Bounds::centered(None, size(px(960.), px(640.)), cx);
        let options = WindowOptions {
            window_bounds: Some(WindowBounds::Windowed(bounds)),
            window_min_size: Some(size(px(480.), px(360.))),
            ..Default::default()
        };
        open_window(options, cx, |window, cx| {
            Theme::sync_system_appearance(Some(window), cx);
            window
                .observe_window_appearance(|window, cx| Theme::sync_system_appearance(Some(window), cx))
                .detach();
            cx.new(|_| AppView)
        })
        .expect("failed to open window");
        cx.activate(true);
    });
}
```

`init` leaves the theme in light mode whatever the OS says. The two `Theme::sync_system_appearance`
calls follow the OS light/dark setting at launch and when it changes; skip them once the user picks
a mode in Settings (`Theme::change(mode, None, cx)`). Set `window_min_size` so the layout is never
squeezed below what it was designed for. A `gpui-taste` theme does the same through its
`load_theme.rs` template.

`gpui_kit::open_window` returns `Result<(AnyWindowHandle, Entity<V>)>`: keep the entity when the app
needs to reach its root view later. Return the content view from the closure, never another `Root`.

## Upstream note

On Zed's main branch (Dec 2026) `App::open_window` is async and returns
`Task<Result<WindowHandle<V>>>`; dropping the task cancels the window. That change has not reached
`gpui-pre` 0.3.15. Code written against Zed main must `.detach_and_log_err(cx)` or await it.

## See also

- [setup-one-dependency](setup-one-dependency.md), [win-quit-mode](win-quit-mode.md)
- Kit Coding Guides, "Bootstrap and root ownership"
