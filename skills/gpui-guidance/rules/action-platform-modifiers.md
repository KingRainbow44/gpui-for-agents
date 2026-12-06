# action-platform-modifiers

> Bind `cmd-` on macOS and `ctrl-` elsewhere. `KeyBinding::new` rejects `secondary-`.

**Impact:** MEDIUM · **Version:** gpui-pre 0.3.x

## Why

A shortcut written `cmd-s` works on macOS only (`cmd`, `super` and `win` are the platform key, which
Windows and Linux reserve). `secondary-` means cmd on macOS and ctrl elsewhere, but
`KeyBinding::new` parses with the plain parser and panics on it; only `KeyBinding::load(.., cx)`
resolves it. `KeyBinding::new` also panics on any typo in a keystroke or context predicate, so bind
in one function that runs at startup, where a mistake fails immediately.

## Bad

```rust,ignore
cx.bind_keys([KeyBinding::new("cmd-s", Save, None)]);        // Windows/Linux: no save shortcut
cx.bind_keys([KeyBinding::new("secondary-s", Save, None)]);  // panics
```

## Good

```rust
actions!(app, [Save, Find, Redo]);

/// The macOS keys or the Windows/Linux ones; `KeyBinding::new` wants a `&'static str`.
fn secondary(mac: &'static str, other: &'static str) -> &'static str {
    if cfg!(target_os = "macos") { mac } else { other }
}

fn bind_keys(cx: &mut App) {
    cx.bind_keys([
        KeyBinding::new(secondary("cmd-s", "ctrl-s"), Save, None),
        KeyBinding::new(secondary("cmd-f", "ctrl-f"), Find, Some("Workspace")),
        KeyBinding::new(secondary("cmd-shift-z", "ctrl-y"), Redo, None),
    ]);
}
```

Kit's `Input` context already binds `cmd-f` (Search), `cmd-[`/`cmd-]` (Outdent/Indent) and the
editing keys, `ctrl-` off macOS (`gpui-base-0.12.0/src/input/base/state.rs`). While a searchable
editor (`cmd-f`) or multi-line input (`cmd-[`/`cmd-]`) has focus it handles them, so the
`Workspace`-scoped `Find` above never fires; a single-line input passes them on. A binding with no
context counts as deepest and overrides the input's own instead. Give commands that must work while
typing in an editor other keys.

Platform conventions beyond the modifier: preferences are `cmd-,` on macOS and usually `ctrl-,`
elsewhere; quit is `cmd-q` on macOS and `alt-f4`/window close on Windows. See the `gpui-taste`
skill's platform reference.

## See also

- [action-one-command-one-action](action-one-command-one-action.md)
