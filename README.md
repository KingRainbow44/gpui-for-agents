# gpui-for-agents

Agent skills that make coding agents good at [GPUI](https://gpui.rs) and
[GPUI Kit](https://gpui-kit.com/docs/): correct, current, accessible code, and interfaces with a
point of view.

| Skill | What it gives an agent |
|---|---|
| **gpui-guidance** | 42 rules for GPUI as shipped in `gpui-kit` 0.12 (state, render, async, actions, focus, lists, text, style, motion, windows, tests, legacy APIs) with a full **accessibility** category, since a natively rendered UI gets no browser accessibility for free. All 41 Rust `Good` examples type-check against the pinned release; the TOML ones are parsed. Includes `gpui_lint.py`. |
| **gpui-taste** | Design systems on top of Kit's Design Guides: **Tasteful** (default; dealt palette, type, radius, density and a signature so apps stop looking alike) and **Simple** (a calm, native-feeling system distilled from Fluent, SwiftUI and Material, for every platform). Ships Kit theme JSON, the fonts its type pairings name, an anti-slop gate and a way to add your own system. |
| gpui-kit, gpui-kit-design-guides | Longbridge's official GPUI Kit skills, a git submodule pinned to the 0.12.0 tag. The rules above defer to them. |
| rust-skills | General Rust rules by leonardomso, a git submodule pinned to a known revision. |

## Install

```bash
git clone --recurse-submodules https://github.com/KingRainbow44/gpui-for-agents
cd gpui-for-agents
./install.sh            # ~/.claude/skills
./install.sh --project  # ./.claude/skills in the current project
./install.sh --dir PATH # any agent's skills directory
./install.sh --link     # symlink, for working on the skills themselves
./install.sh --force    # also replace same-named skills this script did not install
```

A rerun replaces earlier installs from this script, copy or link. It refuses to touch a same-named
skill it did not install unless you pass `--force`.

Then start a new agent session. Ask for GPUI work as usual; the skills trigger on GPUI, GPUI Kit
and desktop-UI tasks.

## Layout

```
skills/gpui-guidance/   SKILL.md index, rules/, references/, scripts/gpui_lint.py, checks/
skills/gpui-taste/      SKILL.md, systems/{tasteful,simple}/, library/, fonts/, references/, templates/, scripts/design.py, checks/
vendor/gpui-kit/        submodule: longbridge/gpui-kit at v0.12.0 (skills/ is Apache-2.0 / CC BY 4.0)
vendor/rust-skills/     submodule: leonardomso/rust-skills (MIT)
install.sh
```

## Bundled fonts

`skills/gpui-taste/fonts/` holds the 33 font families the Tasteful type pairings use: 119 static
`.ttf` files, 17.7 MB, all under the SIL Open Font License 1.1 and unmodified from upstream. GPUI
draws a fallback face, without an error, for a family it cannot find, so the fonts ship with the
skill and nothing is downloaded when an agent uses it. `design.py fonts --theme themes/theme.json
--out assets/fonts` copies the families one theme names (about 0.5 to 3.1 MB) into an app, each with its
`OFL.txt`, and prints the `add_fonts` call. Each folder has the family's licence and a
`source.json` with the upstream URL and SHA-256 of every file; `NOTICE` lists the families. The
`system` pairing and the Simple system use the platform face and need none of them.

GPUI gives one weight per font file and does not read a variable font's weight axis, so the bundle
is static files only. `checks/fonts.rs` adds every file to the OS text system and resolves each
family and weight a pairing needs; it has been run on macOS only.

## Verifying the skills

```bash
skills/gpui-guidance/checks/check.sh                 # type-check Rust Good examples, parse TOML ones
python3 skills/gpui-guidance/scripts/gpui_lint.py --selftest
python3 skills/gpui-taste/scripts/design.py check-library   # palettes, font digests, pairing weights
skills/gpui-taste/checks/check.sh                    # themes, snippets, fonts through GPUI
```

`check.sh` needs Rust 1.100 and builds GPUI Kit once (several GB in `target/`); point
`CARGO_TARGET_DIR` at an existing GPUI build to share it. Kit compiles Metal shaders at runtime, so
macOS needs no Metal toolchain. With Python older than 3.11 the TOML blocks are not parsed.

The companion project `gpui-example` holds three apps written by fresh agents given only these
skills: the Kit default look, the Simple system, and the Tasteful system.

## Versions

Pinned to `gpui-kit` 0.12.0 (GPUI snapshot `gpui-pre` 0.3.15). Differences from Zed's main branch
are listed in `skills/gpui-guidance/references/versions.md`. To move to a new Kit release: bump the
`gpui-kit` pin in both `checks/Cargo.toml` files, run the checks (they update `Cargo.lock`), fix
what breaks, and check out the matching tag in `vendor/gpui-kit`.

## Credits

- [GPUI Kit](https://github.com/longbridge/gpui-kit) skills and docs by Longbridge (Apache-2.0, docs CC BY 4.0)
- [rust-skills](https://github.com/leonardomso/rust-skills) by leonardomso (MIT)
- Ideas from [taste-skill](https://github.com/Leonxlnx/taste-skill) and uizze's anti-UI-slop rules
- [GPUI](https://github.com/zed-industries/zed/tree/main/crates/gpui) by Zed Industries
- The bundled typefaces, by their designers and foundries (SIL OFL 1.1); see `NOTICE`

Original material in this repository is MIT licensed; the bundled fonts are OFL 1.1. See `LICENSE`
and `NOTICE`.
