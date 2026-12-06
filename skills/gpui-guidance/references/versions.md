# Versions and upstream drift

This skill targets the stack an application gets from one dependency, `gpui-kit = "0.12.0"`.

| Layer | Crate | Version | Import |
|---|---|---|---|
| Kit facade | `gpui-kit` | 0.12.0 | `use gpui_kit::*;` |
| Components | `gpui-component` | 0.12.0 | `gpui_kit::component` |
| Behavior, motion, test support | `gpui-base` | 0.12.0 | `gpui_kit::base` |
| GPUI | `gpui-pre` | =0.3.15 (snapshot of Zed's `crates/gpui`) | re-exported by `gpui_kit` |
| Platform | `gpui-pre-platform` | =0.3.15 | `gpui_kit::platform` |
| Accessibility | `accesskit` | 0.25 | `gpui_kit::accesskit`, `Role`, `AccessibleAction` |
| Toolchain | Rust | 1.100, edition 2024 | |

The GPUI and platform rows describe Kit's default engine. Kit's `gpui-fast` feature switches the
core, platform and every enabled layer to GPUI Fast (`gpui-fast`, `gpui-fast-platform` 0.1.20)
without changing imports. Drop any direct `gpui-pre` or `gpui-pre-platform` dependency when you
enable it: it is then a second GPUI engine that `gpui_kit` no longer re-exports.

Check what a project actually resolves before trusting any example: `cargo tree -i gpui-pre`.

## Other GPUI sources you will meet

| Source | Status | What to do |
|---|---|---|
| `gpui` on crates.io | Older Zed publish, not what Kit builds on | Do not mix with `gpui-kit`; one GPUI per binary |
| `gpui-component` on crates.io / `gpui_component::` paths | Pre-Kit name of the component layer | Use `gpui_kit::component::` |
| Zed `main` (`crates/gpui`) | Moves weekly | Only when the project depends on Zed git directly |
| Blog posts, gists, model memory from before 2025 | `ViewContext`/`Model` era | Treat as wrong ([anti-legacy-api](../rules/anti-legacy-api.md)) |

## Known deltas: gpui-pre 0.3.15 vs Zed main (Dec 2026)

| API | gpui-pre 0.3.15 (Kit) | Zed main |
|---|---|---|
| `App::open_window` | synchronous, `Result<WindowHandle<V>>` | returns `Task<Result<WindowHandle<V>>>`; await it or `.detach_and_log_err(cx)` |

Only this delta has been checked against Zed main; nothing else in the rules has. When a project
tracks Zed main, re-check every signature in `crates/gpui/src` before applying a rule's snippet.

`on_scroll_wheel` and `ScrollWheelEvent` still compile in gpui-pre 0.3.15 as deprecated aliases of
`on_scroll` and `ScrollEvent`; use the new names.

## Known errata in the vendored `gpui-kit` skill

These snippets do not compile against gpui-pre 0.3.15. Use the real signature.

| File | Shows | Real |
|---|---|---|
| `references/gpui/focus-handle.md` | `focus_handle.focus(cx)` | `focus_handle.focus(window, cx)` |
| `references/gpui/focus-handle.md` | `focus_handle.is_focused(cx)` | `focus_handle.is_focused(window)` |
| `references/gpui/focus-handle.md` | `cx.blur()` | `window.blur(cx)` |
| `references/gpui/focus-handle.md` | `div().on_focus(..)` / `.on_blur(..)` / `.on_mount(..)` | no such element methods; subscribe with `cx.on_focus(&handle, window, \|this, window, cx\| ..)` / `cx.on_blur(..)` and keep the `Subscription` |
| `references/gpui/focus-handle.md` | `fn on_enter(&mut self, _: &Enter, cx: &mut Context<Self>)` and 3-argument `cx.listener(\|this, _, cx\| ..)` closures | `cx.listener` closures take `(this, event, window, cx)`; handlers add `window: &mut Window` |
| `references/gpui/focus-handle.md` | `event.key == Key::Tab` on `KeyDownEvent` | `event.keystroke.key == "tab"` |
| `references/gpui/action.md` | handlers `fn save(&mut self, _: &Save, cx: &mut Context<Self>)` | `cx.listener` needs `fn save(&mut self, _: &Save, window: &mut Window, cx: &mut Context<Self>)` |
| `references/usage.md` | `gpui-kit = "0.7"` | `gpui-kit = "0.12.0"` |
| `references/usage.md` | `cx.theme().surface`, `cx.theme().destructive` | no such fields in 0.12; `background`/`secondary`/`muted` for surfaces, `danger` for destructive |

## Documentation

- Kit docs index for agents: `https://gpui-kit.com/llms.txt`; full text: `https://gpui-kit.com/llms-full.txt`
- Any Kit page as Markdown: append `.md`, e.g. `https://gpui-kit.com/component/button.md`
- Kit Coding Guides / Design Guides: `https://gpui-kit.com/docs/coding-guides.md`, `.../design-guides.md`
- GPUI accessibility guide: the `_accessibility` module in `gpui-pre`'s source (`src/_accessibility.rs`)
- GPUI website: `https://gpui.rs`
