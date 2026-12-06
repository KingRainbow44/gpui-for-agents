# style-theme-tokens

> Colors, radii and type come from `cx.theme()`. No raw `rgb`, `hsla` or hex in application UI.

**Impact:** HIGH · **Version:** gpui-kit 0.12

## Why

Kit themes are JSON (`themes/*.json`, `ThemeConfig`) projected onto a global `Theme`. A literal
`rgb(0x1e293b)` ignores light/dark switching, custom themes, high contrast and every theme the user
installs; it is also the most visible sign of generated UI. Use semantic roles: `background`,
`foreground`, `muted`/`muted_foreground`, `border`, `primary`/`primary_foreground`, `secondary`,
`accent`, `sidebar*`, `popover*`, `ring`, `danger`/`warning`/`success`/`info` (meanings only), and
`theme.radius` / `radius_lg` instead of `rounded_md()` guesses. A role the product needs that the
theme lacks belongs in the theme layer, not at the call site.

GPUI's `hsla()` takes hue in 0..1, not degrees. That alone is a reason to keep color math in one place.

## Bad

```rust,ignore
div().bg(rgb(0x0f172a)).text_color(gpui::white()).rounded_lg().border_color(hsla(220., 0.1, 0.3, 1.))
```

## Good

```rust
use gpui_kit::component::ActiveTheme as _;

fn panel(title: SharedString, cx: &App) -> impl IntoElement {
    let theme = cx.theme();
    div()
        .flex()
        .flex_col()
        .gap_2()
        .p_3()
        .bg(theme.group_box)
        .text_color(theme.group_box_foreground)
        .border_1()
        .border_color(theme.border)
        .rounded(theme.radius_lg)
        .child(div().text_color(theme.muted_foreground).child(title))
}
```

Theme files, the token roles and how to author a design system as a Kit theme: the `gpui-taste` skill.

## See also

- [style-visible-states](style-visible-states.md), Kit Design Guides "Color and themes"
