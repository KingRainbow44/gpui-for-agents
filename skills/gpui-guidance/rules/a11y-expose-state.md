# a11y-expose-state

> Report state and value, and answer the actions assistive tech sends. Visual state alone is invisible.

**Impact:** HIGH · **Version:** gpui-pre 0.3.x

## Why

A custom toggle that only changes colour, or a slider that only moves a thumb, tells a screen reader
nothing. Pair every visual state with its semantic setter: `aria_selected`, `aria_expanded`,
`aria_toggled(Toggled::True|False|Mixed)`, `aria_value` (text), `aria_numeric_value` with
`aria_min_numeric_value`/`aria_max_numeric_value`/`aria_numeric_value_step`, `aria_orientation`,
`aria_level` for headings and tree depth, `aria_row_index`/`aria_column_index` for grids. GPUI has
no `aria_disabled`; Kit's `.a11y_disabled(bool)` (`gpui_kit::base::A11yDisabledExt`) marks the node,
called last in the builder chain.

Assistive tech also *acts*: VoiceOver's increment gesture, Voice Control's "click", UIA's
`RangeValue.SetValue`. Some actions are built in: `.track_focus` advertises `Focus` (GPUI also
handles `Blur`), and `.on_click` advertises `Click`, which GPUI performs as a synthesized left click
at the centre of the node's bounds, so it reaches whatever is on top at that point. Anything else
needs `on_a11y_action`: `Increment`/`Decrement` for adjustables, `Expand`/`Collapse` for
disclosures, `SetValue` (value in `ActionData::NumericValue`/`Value`), `ScrollIntoView`. Route them
through the same methods the keyboard and pointer use, so all three paths stay identical.

## Bad

```rust,ignore
div().id("volume").child(thumb_at(self.volume)) // looks like a slider, reports nothing, ignores VoiceOver
```

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, ThemeStyled as _};

actions!(volume, [Louder, Quieter]);

struct Volume {
    level: f64,
    focus: FocusHandle,
}

impl Volume {
    fn new(cx: &mut Context<Self>) -> Self {
        Self { level: 50., focus: cx.focus_handle().tab_stop(true) }
    }

    fn nudge(&mut self, delta: f64, cx: &mut Context<Self>) {
        self.level = (self.level + delta).clamp(0., 100.);
        cx.notify();
    }
}

impl Render for Volume {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let border = cx.theme().border;
        let up = cx.entity().downgrade();
        let down = up.clone();
        div()
            .id("volume")
            .role(Role::Slider)
            .aria_label("Volume")
            .aria_numeric_value(self.level)
            .aria_min_numeric_value(0.)
            .aria_max_numeric_value(100.)
            .aria_numeric_value_step(5.)
            .aria_value(format!("{:.0}%", self.level))
            .key_context("Volume")
            .track_focus(&self.focus)
            .border_1()
            .border_color(border)
            .when(self.focus.is_focused(window) && window.last_input_was_keyboard(), |el| {
                el.focus_ring_style(window, cx)
            })
            .on_action(cx.listener(|this, _: &Louder, _, cx| this.nudge(5., cx)))
            .on_action(cx.listener(|this, _: &Quieter, _, cx| this.nudge(-5., cx)))
            .on_a11y_action(AccessibleAction::Increment, move |_, _, cx| {
                up.update(cx, |this, cx| this.nudge(5., cx)).ok();
            })
            .on_a11y_action(AccessibleAction::Decrement, move |_, _, cx| {
                down.update(cx, |this, cx| this.nudge(-5., cx)).ok();
            })
            .child(format!("{:.0}%", self.level))
    }
}

fn bind_volume_keys(cx: &mut App) {
    cx.bind_keys([
        KeyBinding::new("right", Louder, Some("Volume")),
        KeyBinding::new("left", Quieter, Some("Volume")),
    ]);
}
```

Prefer Kit's `Slider`, `Switch`, `Checkbox`, `Radio`, `Collapsible` and `Tree`, which already do this.

**Announcing a change.** GPUI cannot mark an element live, so a `div` with `Role::Status` is read
only when someone browses to it. Kit's `LiveRegion::new(id, text)`
(`gpui_kit::component::live_region`) is a `Role::Status` node that platforms announce whenever its
text changes. Feed it milestones ("Import started", "Imported 240 photos"), never a per-tick
percentage: every new string is spoken. Running progress belongs on Kit's `Progress`, whose value
is a numeric property read on demand, and in a small entity of its own
([perf-notify-granularity](perf-notify-granularity.md)).

## See also

- [a11y-keyboard-parity](a11y-keyboard-parity.md), [state-weak-captures](state-weak-captures.md)
