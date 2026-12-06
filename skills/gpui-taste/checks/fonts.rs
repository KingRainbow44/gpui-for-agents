// Adds every bundled font to the OS text system and resolves each family GPUI's way.
use std::borrow::Cow;
use std::collections::{BTreeMap, HashSet};
use std::path::Path;

use gpui_kit::{Font, FontId, FontWeight, TextSystem};
use serde_json::{Value, json};

fn face(family: &str, weight: u64) -> Font {
    let mut face = gpui_kit::font(family.to_string());
    face.weight = FontWeight(weight as f32);
    face
}

// get_font_for_id only knows direct hits, so a fallback face comes back as None.
fn resolves(text: &TextSystem, face: &Font) -> Option<FontId> {
    let id = text.resolve_font(face);
    text.get_font_for_id(id).filter(|hit| hit.family == face.family).map(|_| id)
}

fn read(path: &Path) -> Value {
    serde_json::from_str(&std::fs::read_to_string(path).unwrap()).unwrap()
}

// harness = false: the macOS platform panics off the main thread, and #[test] runs off it.
fn main() {
    let skill = Path::new(env!("CARGO_MANIFEST_DIR")).parent().unwrap();
    let mut bundled = BTreeMap::<String, Vec<u64>>::new();
    let mut files = Vec::new();
    for dir in std::fs::read_dir(skill.join("fonts")).unwrap() {
        let dir = dir.unwrap().path();
        if !dir.join("source.json").exists() {
            continue;
        }
        let source = read(&dir.join("source.json"));
        let weights = bundled.entry(source["family"].as_str().unwrap().to_string()).or_default();
        for file in source["files"].as_array().unwrap() {
            // design.py fonts leaves these out: their weight class collides with another file's.
            if file.get("gpui_weight").is_some() {
                continue;
            }
            weights.push(file["weight"].as_u64().unwrap());
            // Borrowed is the include_bytes! path the template takes; Owned loads another way.
            let bytes: &'static [u8] = std::fs::read(dir.join(file["file"].as_str().unwrap())).unwrap().leak();
            files.push(Cow::Borrowed(bytes));
        }
    }

    // The test platform's text system is a no-op, so this takes the one the app would get.
    let text = TextSystem::new(gpui_kit::platform::current_platform(true).text_system());
    // A family installed on this machine would resolve without the bundle and prove nothing.
    let system = text.all_font_names();
    let installed: Vec<_> = bundled.keys().filter(|family| system.contains(family)).collect();
    if !installed.is_empty() {
        println!("WARN installed system-wide, so their bundle files are not proven here: {installed:?}");
    }

    text.add_fonts(files).expect("bundled fonts load");
    for (family, weights) in bundled.iter().filter(|(family, _)| !installed.contains(family)) {
        let mut faces = HashSet::new();
        for weight in weights {
            let id = resolves(&text, &face(family, *weight));
            faces.insert(id.unwrap_or_else(|| panic!("{family} {weight} fell back to another family")));
        }
        assert_eq!(faces.len(), weights.len(), "{family}: two of {weights:?} drew the same file");
    }

    let mut checked = 0;
    for pairing in read(&skill.join("library/type.json")).as_array().unwrap() {
        let id = pairing["id"].as_str().unwrap();
        if id == "system" {
            continue;
        }
        let ramp = pairing.get("ui_weights").cloned().unwrap_or(json!([400, 500, 600]));
        for (role, weights) in [("ui", ramp), ("display", json!([pairing["display_weight"]])), ("mono", json!([400]))] {
            let family = pairing[role].as_str().unwrap();
            let has = bundled.get(family).unwrap_or_else(|| panic!("{id}: {role} family {family:?} is not bundled"));
            for weight in weights.as_array().unwrap() {
                let weight = weight.as_u64().unwrap();
                assert!(has.contains(&weight), "{id}: {role} {family} needs {weight}, bundled {has:?}");
                checked += 1;
            }
        }
    }
    println!("fonts: {} families bundled, {checked} (family, weight) needs of type.json have their own file", bundled.len());
}
