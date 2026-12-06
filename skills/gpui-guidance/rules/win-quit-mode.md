# win-quit-mode

> Decide what closing the last window does. On macOS the default keeps the app running.

**Impact:** MEDIUM · **Version:** gpui-pre 0.3.x

## Why

GPUI's default `QuitMode` follows platform convention: on macOS closing the last window leaves the app
alive in the Dock (expected for document apps, wrong for a single-window utility); on Windows and
Linux it quits. A utility that lingers invisibly after its window closes looks like a hang. Set the
mode with `cx.set_quit_mode(..)` or `gpui_kit::application().with_quit_mode(..)`:
`QuitMode::LastWindowClosed` quits on every platform when the last window closes, `Explicit` only
on `cx.quit()`. Quit is also an action, so the menu item and `cmd-q` share it.

## Good

```rust
actions!(app, [Quit]);

fn wire_quit(cx: &mut App) {
    // Single-window utility: quit with its window everywhere.
    cx.set_quit_mode(QuitMode::LastWindowClosed);
    cx.on_action(|_: &Quit, cx| cx.quit());
    cx.bind_keys([KeyBinding::new(if cfg!(target_os = "macos") { "cmd-q" } else { "ctrl-q" }, Quit, None)]);
}
```

## See also

- [win-menus](win-menus.md)
