# a11y-system-settings

> Honour reduced motion, scale with the theme's font size, and meet contrast without relying on colour.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

A browser gives users zoom, forced colours and `prefers-reduced-motion` for free. A GPUI app owns
all three:

- **Motion.** `gpui_kit::init` reads the OS reduced-motion setting into `cx.reduce_motion()`.
  Only Linux follows later changes; on macOS and Windows call
  `gpui_kit::base::apply_system_reduce_motion(cx)` again to pick up a toggle made while running.
  GPUI's `with_animation`, Base `transition`/`spring`/`Presence` then shorten or skip; check
  `cx.reduce_motion()` before any hand-rolled per-frame effect (parallax, shimmer loops).
- **Text size.** Kit's `Root` sets the window rem size from `theme.font_size`. Size text and spacing
  in rems (`text_sm()`, `rems(..)`, Kit `Sizable`) rather than `px` so one setting scales the whole UI.
  Offer a text-size setting that changes `font.size`, and let layouts reflow (truncate with intent,
  [text-truncate](text-truncate.md)). Breakpoints are in rems too, so a larger text size collapses
  the layout sooner: `window.viewport_size().width < window.rem_size() * 46.`
- **Contrast.** Body text 4.5:1 or better, large text and meaningful borders and focus rings 3:1.
  Ship a high-contrast theme variant; GPUI does not read the OS "increase contrast" setting, so make
  it a user choice. Never signal state by colour alone: add an icon, label, weight or shape.
- **Targets.** Pointer targets at least 24×24px even in dense layouts; Kit `Size::Small` controls
  meet this, `XSmall` icon buttons need padding around them.

## Good

```rust
use gpui_kit::component::{ActiveTheme as _, Icon, IconName};

fn status(ok: bool, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    let (icon, word) = if ok {
        (IconName::CircleCheck, "Synced")
    } else {
        (IconName::TriangleAlert, "Sync failed")
    };
    div()
        .id("sync-status")
        .role(Role::Status)
        .aria_label(word)
        .flex()
        .items_center()
        .gap_1()
        .text_sm()
        .text_color(if ok { theme.success } else { theme.danger })
        .child(Icon::new(icon))
        .child(word)
}
```

The icon shape plus the word carries the state; colour only reinforces it. The word is a bare
string, so the `aria_label` is what a screen reader gets. To have a change announced, use Kit's
`LiveRegion` ([a11y-expose-state](a11y-expose-state.md)).

## See also

- [anim-pick-the-right-tool](anim-pick-the-right-tool.md), [style-theme-tokens](style-theme-tokens.md),
  `gpui-taste/references/accessibility-design.md`
