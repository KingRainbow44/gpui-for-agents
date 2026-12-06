# Platform

Keep one information architecture and one theme across macOS, Windows and Linux. Change only what
carries meaning on each OS. Kit already handles most of it; this page says what, and what is left
to you.

## What Kit does

| Concern | Kit behaviour | Your part |
| --- | --- | --- |
| Title bar | `TitleBar` leaves room for macOS traffic lights and draws caption buttons on Windows, and on Linux only when the window is client-decorated (KWin's server-side decorations draw their own); `TitleBar::window_options()` asks for client decorations | put the document name and at most one action group in it; keep the drag region free of click handlers |
| Appearance | `Theme::sync_system_appearance` follows the OS light and dark setting | call it on `observe_window_appearance` (`templates/load_theme.rs`) |
| Scrollbars | `Theme::sync_scrollbar_appearance` (run by `init`) reads the OS auto-hide setting: on, macOS and Linux show while scrolling and Windows on hover; off, Windows shows always and macOS and Linux on hover | give scrolling regions a gutter if content needs clearance; never a second scrollbar |
| Shortcuts | `Kbd` renders `⌘⇧K` on macOS and `Ctrl+Shift+K` elsewhere; `Kbd::binding_for_action` reads the real binding | bind `cmd-k` on macOS and `ctrl-k` elsewhere with `cfg!`; `KeyBinding::new` panics on `secondary-` (the `gpui-guidance` skill's `action-platform-modifiers` rule) |
| Fonts | `.SystemUIFont` maps to SF Pro, Segoe UI Variable or the desktop UI font; the platform mono default has a fallback probe | any other family is embedded with `add_fonts`; the Tasteful pairings ship in `<skill>/fonts/` (`design.py fonts`) |
| Reduced motion | `gpui_kit::init` reads the OS setting into `cx.reduce_motion()` and follows changes on Linux only | on macOS and Windows call `gpui_kit::base::apply_system_reduce_motion(cx)` when the window becomes active (`motion.md`) |
| Window border and radius | `window.radius` rounds client-decorated windows (Windows, Linux); `window.border` colours the frame on Linux only | set them in the theme; macOS ignores both |

## What you decide

| | macOS | Windows | Linux |
| --- | --- | --- | --- |
| Primary command surface | native menu bar (`cx.set_menus`) | in-window menu bar, or a `DropdownMenu` in the title bar | as Windows; GNOME apps put primary actions in the header bar |
| Modifier wording in copy | glyphs via `Kbd` | words via `Kbd` | words via `Kbd` |
| Settings location | `App menu › Settings…` with `⌘,` | `…` menu or gear in the title bar; no fixed shortcut | as Windows; GNOME's HIG binds `Ctrl+,` to Preferences |
| Density | medium | medium | medium; desktops scale text, so test at base font 16 and 18 (20 for a reading product) |
| Quit on last window | app keeps running | app quits | app quits |
| Menu item case | title case in the native menu bar only (`New Window`, `Check for Updates…`) | sentence case | sentence case |

Decide at the composition point with `cfg!`, not with duplicated screens. The window options are
the first such point: macOS keeps the system title bar, Windows and Linux draw Kit's `TitleBar`
in the window. The in-window menu bar for Windows and Linux is Kit's `AppMenuBar`
(the `gpui-guidance` skill's `win-menus` rule). One `menus()` function feeds both, so its labels
take their case per OS (`menu_label` below). List the OSes the build was run on in DESIGN.md's
"Platform notes"; a row of this table that was never run is "not verified", not "applied".

```rust
use gpui_kit::component::TitleBar;

/// The system title bar on macOS; elsewhere the options a window that renders TitleBar needs.
fn window_options() -> WindowOptions {
    let base = if cfg!(target_os = "macos") { WindowOptions::default() } else { TitleBar::window_options() };
    WindowOptions { window_min_size: Some(size(px(480.), px(360.))), ..base }
}

actions!(notes, [NewNote]);

/// Title case in the native macOS menu bar, sentence case in AppMenuBar on Windows and Linux.
fn menu_label(mac: &'static str, elsewhere: &'static str) -> &'static str {
    if cfg!(target_os = "macos") { mac } else { elsewhere }
}

fn file_menu() -> Menu {
    Menu::new("File").items([MenuItem::action(menu_label("New Note", "New note"), NewNote)])
}
```

A window opened with `TitleBar::window_options()` has no system chrome, so its root view must
render `TitleBar::new()` as its first child off macOS; `templates/load_theme.rs` does both, sets
the minimum size, and calls `cx.activate(true)` so the window opens frontmost.

## Dialog buttons

One order on every OS: `Cancel`, then the action, with the action on the trailing edge. Kit's
dialog footer renders exactly that everywhere (`dialog/alert_dialog.rs` has no per-OS branch), and
the Kit Design Guides ask for nothing else. Windows and KDE natively put the affirmative button
first; this skill does not follow them, because a custom footer on two of four desktops is more
drift than the convention is worth. Keep custom footers in Kit's order too.

## The inactive window

Every desktop dims the window that does not have focus, and an app that stays fully lit behind
another reads as foreign. When `window.is_window_active()` is false: selection fills drop to
`secondary`, the primary button renders as a default button, and the window title in a Kit
`TitleBar` goes to `muted_foreground`. Only that title: the OS already dims a system title bar, and
content headings, the display line and the signature keep their colour. This applies to rows and
buttons you draw; a Kit component with its own fill (`SidebarMenuItem`'s active row) stays as Kit
draws it. It is the one state where tokens are swapped at runtime.

```rust
use gpui_kit::component::ActiveTheme as _;

/// A selected row that goes grey while the window is in the background.
fn selected_row(label: SharedString, window: &Window, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let active = window.is_window_active();
    div()
        .px_3()
        .py_2()
        .rounded(theme.radius)
        .border_1()
        .border_color(if active { theme.list_active_border } else { theme.border })
        .bg(if active { theme.list_active } else { theme.secondary })
        .font_weight(FontWeight::MEDIUM)
        .child(label)
}
```

Observe activation in the root view so the frame repaints, and so macOS and Windows pick up a
changed reduced-motion setting:

```rust
struct Shell {
    _activation: Subscription,
}

impl Shell {
    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {
        let _activation = cx.observe_window_activation(window, |_, _, cx| {
            gpui_kit::base::apply_system_reduce_motion(cx);
            cx.notify();
        });
        Self { _activation }
    }
}
```

## Shortcut display

```rust
use gpui_kit::component::kbd::Kbd;

/// Kbd formats the stroke for the platform: ⌘K on macOS, Ctrl+K elsewhere.
fn command_palette_hint() -> impl IntoElement {
    div().flex().items_center().gap_2().child("Search commands").child(Kbd::label(if cfg!(target_os = "macos") {
        "⌘K"
    } else {
        "Ctrl+K"
    }))
}
```

Prefer `Kbd::binding_for_action_in(&action, &focus_handle, window)` (or
`Kbd::binding_for_action(&action, Some("Context"), window)`) where an Action exists, so the hint
can never drift from the binding.

## Things that do not change per platform

Tokens, spacing, radius scale, control heights (32 px medium on every OS: one height is a
deliberate cross-platform choice, and a macOS toolbar that wants the tighter native feel uses
`.small()` for the whole bar), type ramp, the signature, the layout (the top strip of `layouts.md`
may be the Kit `TitleBar` on Windows and Linux; its items and their order stay), iconography, copy voice,
dialog button order, state treatments, and the keyboard path through a workflow (only the modifier
differs).
