# setup-macos-shaders

> Kit already compiles Metal shaders at startup. `missing Metal Toolchain` means a second GPUI is in the build.

**Impact:** HIGH · **Version:** gpui-kit 0.12 (gpui-pre-platform 0.3.15)

## Why

GPUI's macOS backend can compile its Metal shaders at build time with Xcode's `metal` tool. Recent
Xcode ships that toolchain as a separate download, so a fresh machine fails with:

`cannot execute tool 'metal' due to missing Metal Toolchain`

Kit 0.12 enables `runtime_shaders` on both of its platform crates (`gpui-pre-platform` for the
default engine, `gpui-fast-platform` for the `gpui-fast` feature), so with Kit alone the shaders
compile at startup and the toolchain is never needed. Adding `runtime_shaders` yourself changes
nothing. When the error appears, something else compiles GPUI: `gpui` from crates.io, Zed's git
repository, or a `gpui-pre*` crate at a version other than Kit's pin. Find it with
`cargo tree -i gpui` and `cargo tree -d | grep '^gpui'`, then remove it
([setup-one-dependency](setup-one-dependency.md)). If that dependency must stay, install the
toolchain: `xcodebuild -downloadComponent MetalToolchain`.

## Good

```toml
[dependencies]
gpui-kit = "0.12.0"
```

## Also

- Debug builds of GPUI are slow enough to misjudge your own app's performance. Copy Kit's
  `[profile.dev.package]` table (opt-level 3 for `gpui-pre`, `gpui-component`, `taffy`, ...).
- Rust 1.100 or newer. macOS 15+, Windows 10+ (MSVC, CMake), Linux needs the packages listed on
  `https://gpui-kit.com/docs/installation.md`.
