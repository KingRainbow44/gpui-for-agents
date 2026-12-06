# anim-pick-the-right-tool

> Fixed playback: `with_animation` with a stable id. A value chasing a target: Base `transition`/`spring`.

**Impact:** MEDIUM · **Version:** gpui-kit 0.12

## Why

`with_animation(id, Animation, f)` plays once per id; a second click during playback does not retarget
it and rebuilding the `Animation` does not restart it (change the id: `("saved", generation)`).
Values that follow state (panel open, selection indicator position) belong to `gpui_kit::base::
transition` or `spring`. Both continue from the current sample when the target flips mid-flight;
only `spring` also keeps the current velocity, so use it when a reversal must stay smooth. GPUI's
own `with_spring` (on `AnimationExt`) does the same for a single element. Durations and curves
come from `cx.theme().motion_tokens()` so the product moves consistently. All of these honour
reduced motion, which `gpui_kit::init` reads from the OS (only once on macOS and Windows, see
[a11y-system-settings](a11y-system-settings.md)); check `cx.reduce_motion()` yourself only for
hand-rolled effects.

`AnimationExt` (`with_animation`) is not in the prelude: `use gpui_kit::AnimationExt as _;`.

## Bad

```rust,ignore
div().with_animation("panel", Animation::new(Duration::from_millis(200)), move |el, t| {
    el.h(px(if open { 240. * t } else { 240. * (1. - t) }))   // restarts or ignores clicks; animates layout
})
```

## Good

```rust
use gpui_kit::AnimationExt as _;
use gpui_kit::base::{Transition, transition};
use gpui_kit::component::ActiveTheme as _;

struct Details {
    open: bool,
    saved_generation: usize,
}

impl Render for Details {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let motion = cx.theme().motion_tokens().clone();
        let opacity = transition(
            ("details", "opacity"),
            if self.open { 1.0_f32 } else { 0.0 },
            Transition::new(motion.duration_normal).easing(motion.easing_enter),
            window,
            cx,
        );
        div()
            .child(div().opacity(opacity).child("Details"))
            .child(
                div().child("Saved").with_animation(
                    ("saved", self.saved_generation),
                    Animation::new(motion.duration_fast),
                    |el, t| el.opacity(t),
                ),
            )
    }
}
```

Animate opacity and transforms in preference to size: layout animation reflows every frame.

## See also

- Kit `docs/animation.md`, `base/motion.md`; Kit Design Guides "Motion"
