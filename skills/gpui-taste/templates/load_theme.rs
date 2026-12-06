// Copy the font and theme fns, window_options and START_MODE; main and Shell are the wiring.
use std::borrow::Cow;

use gpui_kit::component::{Theme, ThemeMode, ThemeRegistry, TitleBar};
use gpui_kit::prelude::*;
use gpui_kit::*;

/// The ThemeSet `design.py deal` or `design.py strata` wrote.
const THEME_SET: &str = include_str!("../themes/theme.json");
// Match --name; deal prints both theme names.
const LIGHT: &str = "Almanac Light";
const DARK: &str = "Almanac Dark";
// None follows the OS. A dark-first deal (the dealer's `mode:` line) sets Some(ThemeMode::Dark).
const START_MODE: Option<ThemeMode> = None;

/// The list `design.py fonts` printed. Delete this fn and its call for `.SystemUIFont` themes.
pub fn install_fonts(cx: &mut App) {
    // GPUI draws its fallback face for a family it cannot find, and only logs a warning.
    cx.text_system()
        .add_fonts(vec![
            Cow::Borrowed(include_bytes!("../assets/fonts/newsreader/Newsreader16pt-Regular.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/newsreader/Newsreader16pt-Medium.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/newsreader/Newsreader16pt-SemiBold.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/newsreader/Newsreader16pt-Bold.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-code-pro/SourceCodePro-Regular.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-code-pro/SourceCodePro-Medium.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-code-pro/SourceCodePro-Semibold.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-code-pro/SourceCodePro-Bold.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Regular.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Medium.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Semibold.ttf")),
            Cow::Borrowed(include_bytes!("../assets/fonts/source-sans-3/SourceSans3-Bold.ttf")),
        ])
        .expect("bundled fonts load");
}

/// Registers a set and points both modes at it; call again for the contrast set or a Strata tint.
pub fn use_theme_set(json: &str, light: &str, dark: &str, cx: &mut App) {
    ThemeRegistry::global_mut(cx)
        .load_themes_from_str(json)
        .expect("theme.json is a valid Kit ThemeSet");
    let registry = ThemeRegistry::global(cx);
    let light = registry.themes().get(light).cloned().expect("light theme is in the set");
    let dark = registry.themes().get(dark).cloned().expect("dark theme is in the set");
    Theme::update(cx, |theme| {
        theme.light_theme = light;
        theme.dark_theme = dark;
    });
    // update() alone does not reload the colours; change() does, and the user's mode survives.
    let mode = Theme::global(cx).mode;
    Theme::change(mode, None, cx);
}

pub fn install_theme(cx: &mut App) {
    use_theme_set(THEME_SET, LIGHT, DARK, cx);
}

/// Follows the OS light and dark switch. Skip it once START_MODE or the user has picked a mode.
pub fn follow_system_appearance(window: &mut Window, cx: &mut App) {
    // Linux reads the appearance reliably only through a window, so sync once here too.
    Theme::sync_system_appearance(Some(window), cx);
    window
        .observe_window_appearance(|window, cx| Theme::sync_system_appearance(Some(window), cx))
        .detach();
}

/// A Settings toggle that overrides the OS choice.
pub fn set_mode(mode: ThemeMode, cx: &mut App) {
    Theme::change(mode, None, cx);
}

/// The system title bar on macOS, Kit's TitleBar elsewhere; the minimum is the smallest size designed for.
pub fn window_options() -> WindowOptions {
    let base = if cfg!(target_os = "macos") { WindowOptions::default() } else { TitleBar::window_options() };
    WindowOptions { window_min_size: Some(size(px(480.), px(360.))), ..base }
}

struct Shell;

impl Render for Shell {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        // TitleBar::window_options() removes the system chrome, so the window must draw its own.
        div().flex().flex_col().size_full().when(!cfg!(target_os = "macos"), |el| el.child(TitleBar::new()))
    }
}

fn main() {
    application().with_assets(assets::Assets).run(|cx| {
        init(cx);
        // Fonts first: the theme names families, and the first layout resolves them.
        install_fonts(cx);
        install_theme(cx);
        open_window(window_options(), cx, |window, cx| {
            match START_MODE {
                Some(mode) => set_mode(mode, cx),
                None => follow_system_appearance(window, cx),
            }
            cx.new(|_| Shell)
        })
        .expect("failed to open window");
        // Without this a `cargo run` window opens behind the terminal and renders inactive.
        cx.activate(true);
    });
}
