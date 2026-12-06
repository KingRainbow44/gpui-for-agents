// Loads both systems' theme.json through ThemeRegistry and applies each mode. Not part of the skill

// The examples are the dependency's real users; this keeps the unused-dependency lint quiet.
use gpui_kit as _;

#[cfg(test)]
mod tests {
    use gpui_kit::TestAppContext;
    use gpui_kit::component::{ActiveTheme as _, Theme, ThemeMode, ThemeRegistry, try_parse_color};

    const SYSTEMS: [(&str, &str); 2] = [
        ("Strata", include_str!("../systems/simple/theme.json")),
        ("Almanac", include_str!("../systems/tasteful/theme.json")),
    ];

    // Kit falls back silently on a colour it cannot parse, so every value is parsed here.
    fn every_colour_parses(json: &str) {
        let set: serde_json::Value = serde_json::from_str(json).expect("theme.json is JSON");
        for theme in set["themes"].as_array().expect("themes array") {
            for (key, value) in theme["colors"].as_object().expect("colors object") {
                let value = value.as_str().expect("colour is a string");
                assert!(try_parse_color(value).is_ok(), "{}: {key} = {value}", theme["name"]);
            }
        }
    }

    #[gpui_kit::test]
    fn both_systems_register_and_apply_in_both_modes(cx: &mut TestAppContext) {
        cx.update(gpui_kit::init);
        for (name, json) in SYSTEMS {
            every_colour_parses(json);
            cx.update(|cx| {
                ThemeRegistry::global_mut(cx)
                    .load_themes_from_str(json)
                    .unwrap_or_else(|e| panic!("{name}: {e}"));
                let light_name = format!("{name} Light");
                let dark_name = format!("{name} Dark");
                let registry = ThemeRegistry::global(cx);
                let light = registry.themes().get(light_name.as_str()).cloned().expect("light registered");
                let dark = registry.themes().get(dark_name.as_str()).cloned().expect("dark registered");
                assert!(!light.mode.is_dark(), "{light_name} must be mode light");
                assert!(dark.mode.is_dark(), "{dark_name} must be mode dark");

                Theme::update(cx, |theme| {
                    theme.light_theme = light.clone();
                    theme.dark_theme = dark.clone();
                });
                for (mode, config) in [(ThemeMode::Light, &light), (ThemeMode::Dark, &dark)] {
                    Theme::change(mode, None, cx);
                    let theme = cx.theme();
                    assert_eq!(theme.theme_name(), &config.name);
                    let background = config.colors.background.as_deref().expect("background set");
                    assert_eq!(theme.background, try_parse_color(background).unwrap());
                    let primary = config.colors.primary.as_deref().expect("primary set");
                    assert_eq!(theme.primary, try_parse_color(primary).unwrap());
                    assert_eq!(theme.radius, gpui_kit::px(config.radius.expect("radius set") as f32));
                }
            });
        }
    }
}
