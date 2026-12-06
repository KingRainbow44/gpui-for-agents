---
name: gpui-guidance
description: 'Modern best practices for building native desktop apps with GPUI and GPUI Kit (gpui-kit 0.12, gpui-pre 0.3.15). Use when writing, reviewing or debugging GPUI/GPUI Kit Rust code: app setup, entities and state, render, async tasks, actions and keybindings, focus, lists, text, theming tokens, motion, windows and menus, tests, and above all accessibility, which a natively rendered UI must build explicitly. 42 rules whose 44 Rust examples are type-checked, plus a linter. Routes to the gpui-kit skill for component APIs, gpui-taste for visual design, and rust-skills for general Rust.'
---

# GPUI Guidance

Rules for GPUI as it ships in **GPUI Kit 0.12** (one dependency, `gpui-kit`). Every Rust `Good`
example in `rules/` type-checks against that release and every TOML one parses (`checks/check.sh`).
This file is the index.

Snippets assume two imports at the top of the file, and so must your app:

```rust,ignore
use gpui_kit::*;
use gpui_kit::prelude::*;
```

The glob is GPUI itself (elements, `Window`, `Context`, `Role`, `actions!`). The prelude adds
`FluentBuilder` (`.when`, `.when_some`, `.when_else`, `.map` on any element), the one trait the
glob leaves out; without it those methods do not exist. `TaskExt` (`.detach_and_log_err`) is
already in the glob. To take only the missing trait, write `use gpui_kit::prelude::FluentBuilder as _;`. Test snippets are the exception: they import every
name explicitly, since the glob can shadow `#[test]` ([test-ui-integration](rules/test-ui-integration.md)).

## Read alongside

| Skill | Owns | Read when |
|---|---|---|
| `gpui-kit` (Longbridge, vendored) | Component APIs, Kit Coding Guides, GPUI mechanism references | Choosing or calling any Kit component; architecture, ownership, naming |
| `gpui-kit-design-guides` (vendored) | Normative Design Guides | Anything with a visible surface |
| `gpui-taste` | Design systems (Tasteful default, Simple), Kit theme JSON, anti-slop gate | Theming, picking a look, reviewing a screen |
| `rust-skills` (vendored) | General Rust: ownership, errors, API, perf | Rust questions that are not GPUI-specific |

The Kit guides are requirements. These rules add the GPUI traps the guides assume you know, and
make accessibility a first-class category. If a skill is not installed, fetch
`https://gpui-kit.com/llms.txt` and load pages as Markdown by appending `.md`.

## Non-negotiables

- **Never invent an API.** Grep the resolved crate (`~/.cargo/registry/src/*/gpui-pre-0.3.15/src`,
  `gpui-component-0.12.0/src`) for the real signature. Most GPUI on the web is pre-2025
  ([anti-legacy-api](rules/anti-legacy-api.md)); check [versions](references/versions.md).
- **Accessibility is not free.** GPUI paints pixels. Nothing reaches a screen reader, voice
  control or UI automation unless an element has an id, a role and a name
  ([a11y-native-is-explicit](rules/a11y-native-is-explicit.md)). Prefer Kit components, which do it.
- **Tokens, not values.** Colors, radii, type and motion come from `cx.theme()`.
- **State lives in entities, created once.** Never in `render`.
- **Every `Task` and `Subscription` is held or detached on purpose.**

## How to use

1. Find the task below; scan those categories in the index; open every rule that bears on the code.
2. Write the code. Higher impact wins a conflict: CRITICAL > HIGH > MEDIUM.
3. Run the linter, then the project's tests:
   `python3 <this skill>/scripts/gpui_lint.py src Cargo.toml`. It takes any files or folders and
   skips Cargo's `target/`, so for a Cargo example (`examples/notes/main.rs` beside the manifest)
   pass `examples/notes`, or `.` from the crate root to lint everything.
4. When reviewing, cite findings by rule id (`state-keep-subscriptions`) with the fix.

Done when the build is clean, the linter reports no errors, every opened rule is applied or skipped
for a stated reason, and the [accessibility pass](#accessibility-pass) holds.

## Task → categories

| Task | Categories |
|---|---|
| New app or Cargo setup | `setup-`, `win-`, `anti-` |
| New view or component | `state-`, `render-`, `a11y-`, `style-` |
| Custom interactive element (anything clickable that is not a Kit component) | `a11y-` (all), `render-stateful-needs-id`, `focus-`, `style-visible-states` |
| Async, I/O, timers, file pickers | `async-`, `state-weak-captures`, `test-deterministic-time`, `perf-notify-granularity` (progress) |
| Shortcuts, commands, menus | `action-`, `win-menus`, `focus-` |
| Long lists, tables, logs | `list-`, `perf-`, `a11y-active-descendant`, `a11y-stable-node-ids` |
| Text display or entry | `text-`, `a11y-name-everything` |
| Theming, look and feel | `style-`, then the `gpui-taste` skill |
| Animation | `anim-`, `a11y-system-settings` |
| Slow or janky UI | `perf-`, `list-`, `render-pure`, `async-off-main-thread` |
| Tests | `test-`, `a11y-test-the-tree` |
| Code review | every category the code touches, then `anti-` and `a11y-` |

## Index

### Setup (`setup-`)
- [setup-one-dependency](rules/setup-one-dependency.md) CRITICAL: depend on `gpui-kit` alone; `use gpui_kit::*;`.
- [setup-bootstrap](rules/setup-bootstrap.md) CRITICAL: `application().with_assets(..).run(|cx| { init(cx); open_window(..) })`.
- [setup-macos-shaders](rules/setup-macos-shaders.md) HIGH: Kit compiles shaders at runtime; `missing Metal Toolchain` means a second GPUI.

### State (`state-`)
- [state-entity-ownership](rules/state-entity-ownership.md) CRITICAL: retained state in `Entity<T>`; value-like UI is `RenderOnce`.
- [state-create-outside-render](rules/state-create-outside-render.md) CRITICAL: entities, focus/scroll handles, `ListState`, subscriptions in `new`.
- [state-notify](rules/state-notify.md) CRITICAL: `cx.notify()` after mutating rendered state; never from `render`.
- [state-weak-captures](rules/state-weak-captures.md) CRITICAL: long-lived closures capture `WeakEntity`; use `cx.listener`.
- [state-keep-subscriptions](rules/state-keep-subscriptions.md) CRITICAL: store every `Subscription` or detach it.
- [state-no-reentrant-update](rules/state-no-reentrant-update.md) CRITICAL: never touch an entity inside its own `update`.

### Async (`async-`)
- [async-keep-tasks](rules/async-keep-tasks.md) CRITICAL: a dropped `Task` is cancelled.
- [async-closure-shape](rules/async-closure-shape.md) HIGH: `cx.spawn(async move |this, cx| ..)`.
- [async-off-main-thread](rules/async-off-main-thread.md) HIGH: I/O and heavy work via `background_spawn`.

### Render (`render-`)
- [render-components](rules/render-components.md) HIGH: Kit components first; import their builder traits.
- [render-div-is-block](rules/render-div-is-block.md) HIGH: `div()` is block; `.flex()` or `h_flex`/`v_flex`.
- [render-stateful-needs-id](rules/render-stateful-needs-id.md) HIGH: `.id(..)` before click, tooltip, scroll, `role`, `aria_*`.
- [render-stable-ids](rules/render-stable-ids.md) HIGH: ids from domain identity, never indexes.
- [render-pure](rules/render-pure.md) HIGH: no I/O, notify, spawn or focus requests in `render`.

### Accessibility (`a11y-`)
- [a11y-native-is-explicit](rules/a11y-native-is-explicit.md) CRITICAL: no node without id + role; Kit components first.
- [a11y-keyboard-parity](rules/a11y-keyboard-parity.md) CRITICAL: everything operable by keyboard, in reading order, no traps.
- [a11y-name-everything](rules/a11y-name-everything.md) HIGH: names a person would say; no double-reading.
- [a11y-expose-state](rules/a11y-expose-state.md) HIGH: `aria_selected/expanded/toggled/value`, handle `on_a11y_action`.
- [a11y-stable-node-ids](rules/a11y-stable-node-ids.md) HIGH: global id = node identity; `text!` in loops needs `id =`.
- [a11y-system-settings](rules/a11y-system-settings.md) HIGH: reduced motion, rem-based scaling, contrast, not colour alone.
- [a11y-test-the-tree](rules/a11y-test-the-tree.md) HIGH: assert roles/labels/focus with Kit's AX queries (custom elements need `.test_support()`); inspect per OS.
- [a11y-active-descendant](rules/a11y-active-descendant.md) MEDIUM: composites report the highlighted child.

### Actions and focus (`action-`, `focus-`)
- [action-one-command-one-action](rules/action-one-command-one-action.md) HIGH: menu, button and shortcut dispatch one `Action`.
- [action-key-context-needs-focus](rules/action-key-context-needs-focus.md) HIGH: scoped bindings need focus inside the context.
- [action-platform-modifiers](rules/action-platform-modifiers.md) MEDIUM: `cmd-` on macOS, `ctrl-` elsewhere.
- [focus-retain-handles](rules/focus-retain-handles.md) HIGH: tab-stop handles kept on the view (Kit `Root` binds Tab); show focus for keyboard users.

### Lists and text (`list-`, `text-`)
- [list-virtualize](rules/list-virtualize.md) HIGH: virtual lists, with a definite height.
- [list-state-lifetime](rules/list-state-lifetime.md) HIGH: `ListState` once; `splice`/`reset` on change.
- [text-use-kit-inputs](rules/text-use-kit-inputs.md) HIGH: Kit `Input`/`Textarea`/`Editor`; never hand-roll IME.
- [text-truncate](rules/text-truncate.md) MEDIUM: `.truncate()`, with `.min_w_0()` on any flex wrapper.

### Style and motion (`style-`, `anim-`)
- [style-theme-tokens](rules/style-theme-tokens.md) HIGH: `cx.theme()` roles; no raw colors.
- [style-visible-states](rules/style-visible-states.md) HIGH: hover, pressed, focus, selected, disabled all distinct.
- [anim-pick-the-right-tool](rules/anim-pick-the-right-tool.md) MEDIUM: `with_animation` vs Base `transition`/`spring`.

### Performance, windows, tests, legacy
- [perf-notify-granularity](rules/perf-notify-granularity.md) MEDIUM: notify small entities; `.cached(..)` the heavy views beside them.
- [win-quit-mode](rules/win-quit-mode.md) MEDIUM: `set_quit_mode` decides what closing the last window does.
- [win-menus](rules/win-menus.md) MEDIUM: menus from actions; Kit `AppMenuBar` off macOS.
- [test-ui-integration](rules/test-ui-integration.md) MEDIUM: `#[gpui_kit::test]`; drive the real window.
- [test-deterministic-time](rules/test-deterministic-time.md) MEDIUM: `advance_clock`, `run_until_parked`, never sleep.
- [anti-legacy-api](rules/anti-legacy-api.md) CRITICAL: `ViewContext`, `Model`, `new_view` and friends are gone.

## Accessibility pass

Before calling a screen done:

- [ ] Every interactive element is a Kit component or has `.id()`, `.role()`, a name, its state, and
  a tracked focus handle made with `.tab_stop(true)`.
- [ ] Every piece of readable content (headings, values, help, empty states) is `text!`/`Text::new`
  or sits under an ancestor's `aria_label`; a bare string child reaches no reader
  (`a11y-native-is-explicit`).
- [ ] Tab reaches every control and every scroll region in reading order (Kit `Root` binds Tab, so don't); Enter/Space activate; Escape closes the top overlay and restores focus.
- [ ] Keyboard focus is visible on every focusable element and meets 3:1; the ring recipe is in
  `gpui-taste/references/accessibility-design.md` (`focus-retain-handles`).
- [ ] Repeated items have domain ids; `text!` in loops has `id =`; composites set `aria_active_descendant`.
- [ ] No state conveyed by colour alone; text contrast >= 4.5:1, UI boundaries >= 3:1.
- [ ] Hand-rolled per-frame effects check `cx.reduce_motion()` (`gpui_kit::init` reads the OS setting, once on macOS and Windows); sizes in rems so `font.size` scales the UI.
- [ ] A `#[gpui_kit::test]` asserts the key controls by label and role and runs the primary flow by keyboard alone; custom elements call `.test_support()` before `.track_focus` (`a11y-test-the-tree`).

## Tools

- `scripts/gpui_lint.py PATH...`: heuristic checks mapped to rule ids (legacy API, dropped tasks and
  subscriptions, state created in render, blocking calls in render, clickable `div` without
  role or id, icon-only buttons and role'd elements without a name, `text!` and index ids in loops, `secondary-`
  in `KeyBinding::new`, a second GPUI dependency). Exits 1 on errors. `--selftest` checks itself.
- `checks/check.sh`: type-checks every rule's Rust `Good` block against the pinned release and
  parses the TOML ones.
- Design lint and theme checks live in the `gpui-taste` skill (`scripts/design.py`).
