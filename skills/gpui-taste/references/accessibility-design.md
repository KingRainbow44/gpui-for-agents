# Accessibility, the design half

GPUI paints its own pixels. Nothing a browser gives for free (focus rings, names, scaling,
contrast adjustments) exists unless the theme and the composition supply it. This page is the
design side: what the tokens and layouts must guarantee. The programmatic side (roles, names,
`aria_*`, focus handles, key paths) lives in the `gpui-guidance` skill's `a11y-*` rules under
`../../gpui-guidance/rules/`; apply both.

## Contrast targets

`design.py check` measures these on the theme file against Kit's own fallback chain:

| Pair | Minimum | Aim |
| --- | --- | --- |
| `foreground` on `background`, `popover.foreground` on `popover.background` | 4.5:1 | 7:1 |
| `muted.foreground` on `background` | 4.5:1 | |
| text on `secondary`, `accent`, `sidebar`, `group_box`, `tab`, `table.head` fills | 4.5:1 | |
| `primary.foreground` on `primary.background` | 4.5:1 | |
| `muted.foreground` on `muted`, `secondary`, `popover`, `group_box`, `list.head` and (unless the rail is inverted) `sidebar` fills | 4.5:1 | |
| `primary.foreground` on `primary.hover.background` and `primary.active.background` | 4.5:1 | |
| text on `danger`, `success`, `warning`, `info` | 4.5:1 | |
| `danger.background` as error text on `background` and `popover.background` | 4.5:1 | |
| `link` on `background` and `popover.background`; `list.highlight.foreground` on a selected row | 4.5:1 | |
| `ring` against `background`, `popover.background` and `sidebar.background` | 3:1 | |
| `primary.background` and status fills against `background` | 3:1 | |
| `input.border` against `background` and `popover.background`; `switch.background` against `background` | 3:1 | |
| `slider`, `progress.bar`, `list.active.border`, `table.active.border`, `drag.border` against `background` | 3:1 | |
| `chart.1` to `chart.5` against `background` | | 3:1 |
| `accent.background` against `popover.background` (the hovered menu row) | 1.15:1 | |
| `accent.background` as Kit's Ghost hover (half alpha in dark) against `background`, `secondary.background` and (unless the rail is inverted) `sidebar.background` | 1.15:1 | |
| `list.active.background` and `table.active.background`, clamped to 20 % alpha, against their row ground | 1.15:1 | |
| `sidebar.accent.background` against `sidebar.background` | 1.15:1 | |
| `list.hover.background` against `list.background`; `secondary.hover.background` against `secondary.background` | 1.08:1 | |
| any two of `chart.1` to `chart.5` | distinct in hue or lightness | clear of the status colours |

`border` is a divider and may be faint. `input.border` is not: Kit paints the Input edge and the
unchecked Checkbox and Radio outline with it, and it is the only thing that says "this is a
control". Both systems derive it as a separate, darker stroke. Status text is held to 4.5:1 because
Button, Tag and Alert labels are 14 px, not large text.

Anything in code that paints its own text (a custom chip, a chart label) must pick a pair from the
table, not a new one. A WARN under 7:1 for body text is kept only for a dark theme with a soft ink
and a stated reason.

## Not by colour alone

Every state has a second cue:

| State | Colour | Second cue |
| --- | --- | --- |
| selected | `list_active` fill | medium weight, and on a custom row a full `list_active_border` border (Kit's `ListItem` draws the fill alone) |
| error | `danger` border | message text under the field, icon in the alert |
| success, warning, info | status fill | icon and words |
| disabled | lower opacity | no hover response, `cursor_not_allowed`, a reason nearby |
| focus | `ring` | position: a 3 px halo outside the control plus the control's own border recoloured, never clipped |
| link | `link` colour | underline |
| chart series | `chart.1..5` | legend labels, direct labels or distinct marks |

## Focus

- The ring is drawn outside the border. A parent that clips its children clips the ring: leave
  room. (`Theme::focus_ring` is a struct field, not a theme.json key; turned off through
  `Theme::update`, `focus_ring_style` keeps only the `ring`-tinted border, or a 1 px edge line on a
  borderless element.)
- Focus order follows reading order; after an overlay closes, focus returns to its trigger.
- Every action has a keyboard path; hover-only affordances are shortcuts to something reachable.
- Kit draws the ring as a 3 px halo in `ring` at 50 % alpha, and recolours the element's own
  border in opaque `ring`. The halo alone is under 3:1 in most themes; the opaque border is what
  meets it. So every custom focusable element has a 1 px border. The checker measures the opaque
  `ring` on `background`, `popover.background` and `sidebar.background`.

## Text scaling

Kit's `font.size` is the rem root. Test at base font 16 and 18, plus 20 for a reading product. Hierarchy,
wrapping, truncation, minimum window size and virtualised row heights must survive. Nothing is
sized by `px` except hairlines and raster bounds. Labels wrap or truncate with a tooltip path;
controls do not grow out of their rows.

## Reduced motion

Base's `transition`, `spring`, `Presence` and `Sequence` check `cx.reduce_motion()` and finish at
once when the OS asks. Linux follows a change of the setting live; macOS and Windows read it only
when asked, so re-read it on window activation (`motion.md`). Design the end states so they read without
the motion: a panel that is open looks open; a saved state looks saved. Nothing is revealed only
by an animation.

## High contrast

GPUI does not read the OS increase-contrast setting, so it is a user choice in Settings. Build the
variant from the dealer's `rebuild:` line (all six dials pinned, so it is the same hand, prints no
pin warning and leaves the history alone) with `--contrast high` appended: secondary text reaches
7:1 and every divider takes the 3:1 stroke. The step 3 deal command would deal a different hand.

```bash
python3 <skill>/scripts/<the rebuild: line> --contrast high --name "<Product> Contrast" --out themes/theme-contrast.json
python3 <skill>/scripts/design.py strata --contrast high --name "Strata Contrast" --out themes/theme-contrast.json
```

Load it as a second `ThemeSet` (`templates/load_theme.rs`, `use_theme_set`, which keeps the user's
light or dark choice) and switch to it from a Settings toggle.

## Hit targets

Pointer targets are at least 24 by 24 px everywhere, compact regions included. Kit medium controls
are 32 px tall and `.small()` ones 24; `.xsmall()` is 20, so an `.xsmall()` control is interactive
only with padding around it that brings the target to 24. Row height counts as the target for list
rows. Adjacent targets keep 4 px between them or a visible boundary. Icon-only buttons carry an
accessible name, and a tooltip where `icons.md` asks for one.

## Review

- Walk the primary task with the keyboard only, in both themes and the high-contrast variant, at
  base font 16 and 18 (20 for a reading product), with reduced motion on.
- Turn the accent grey in your head: can you still find the selection, the primary action and the
  errors? If not, add the second cue.
- Check the longest translation and a CJK string in every label slot.
