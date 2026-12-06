# Motion

Motion explains a change. It is never ambient. Durations and curves come from
`cx.theme().motion_tokens()`. Base's `transition`, `spring`, keyframe playback, `Presence` and
`Sequence` check `cx.reduce_motion()` and finish at once (gpui-base `motion.rs`, `motion/presence.rs`,
`motion/sequence.rs`).

## Tokens

| Token | Default | Use |
| --- | --- | --- |
| `duration_instant` | 0 ms | state that must not animate (selection on keyboard navigation) |
| `duration_fast` | 120 ms | hover, press, tooltip, small opacity changes |
| `duration_normal` | 180 ms | popover, menu, panel expansion, tab indicator |
| `duration_slow` | 280 ms | sheets, large reveals |
| `easing_enter` | ease-out (0.16, 1, 0.3, 1) | things appearing |
| `easing_exit` | ease-in (0.4, 0, 1, 1) | things leaving |
| `easing_move` | (0.2, 0, 0, 1) | things moving in place |
| `spring_control` | 180 ms spring | a control value chasing a target |
| `spring_move` | 280 ms, damping 0.85 | a pane or indicator chasing a position |
| `distance_short`, `distance_medium` | 0.25 rem, 0.5 rem | how far a reveal slides |

Read them, do not restate them: `let motion = cx.theme().motion_tokens().clone();`.

## Pick the tool

| Need | Tool |
| --- | --- |
| A value that follows state and may flip mid-flight (panel open, indicator x) | `gpui_kit::base::transition` or `spring` |
| A one-shot playback (a "Saved" flash) | `with_animation(("saved", generation), Animation::new(d), f)` with a changing id |
| Show and hide with an exit animation | `gpui_kit::base::Presence` |
| Many items entering in order | `gpui_kit::base::Stagger` delays, same transition |
| Chart data drawing in | Kit `Plot` already does it |

```rust
use gpui_kit::base::{Spring, Transition, spring, transition};
use gpui_kit::component::ActiveTheme as _;

/// An inspector that slides open; the spring redirects if the user toggles again mid-flight.
fn inspector(open: bool, body: impl IntoElement, window: &mut Window, cx: &mut App) -> impl IntoElement {
    let motion = cx.theme().motion_tokens().clone();
    let width: Pixels = spring(
        ("inspector", "width"),
        if open { rems(20.).to_pixels(window.rem_size()) } else { px(0.) },
        motion.spring_move.clone(),
        window,
        cx,
    );
    let opacity = transition(
        ("inspector", "opacity"),
        if open { 1.0_f32 } else { 0.0 },
        Transition::new(motion.duration_fast).easing(if open { motion.easing_enter } else { motion.easing_exit }),
        window,
        cx,
    );
    div().w(width).overflow_hidden().opacity(opacity).child(body)
}
```

Animating `w()` reflows the pane every frame; it is acceptable for one inspector, not for list
rows. Prefer opacity and transform where they tell the same story.

## Rules

- Hover and press: `duration_fast`, opacity or background only. Kit controls already do this.
- Popovers and menus: Kit owns them. Do not wrap them in another animation.
- Selection moved by keyboard: instant. A tab indicator moved by pointer: `spring_control`.
- A preview that follows the pointer updates in place; it fades out once, after the interaction.
- No fade-in on panels that are already in memory. No motion on initial window paint except a
  genuine load.
- Never require motion to understand state: the end state alone must read correctly.

## Reduced motion

`gpui_kit::init` reads the OS preference (macOS Reduce motion, Windows Animation effects, the
Linux portal) and Base transitions finish immediately when it is on. Only Linux follows a change
live. macOS and Windows read the setting when `gpui_kit::base::apply_system_reduce_motion(cx)` is
called, so call it when the window becomes active (`platform.md`, "The inactive window"). A Settings
override:

```rust
use gpui_kit::base::{ReduceMotionPreference, set_reduce_motion_preference};

fn apply_motion_setting(choice: &str, cx: &mut App) {
    let preference = match choice {
        "reduce" => ReduceMotionPreference::Reduce,
        "allow" => ReduceMotionPreference::Allow,
        _ => ReduceMotionPreference::System,
    };
    set_reduce_motion_preference(preference, cx);
}
```

Test with reduced motion on: nothing may stay hidden, mid-way or unreadable.
