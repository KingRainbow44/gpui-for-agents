# win-menus

> Build the menu bar from the same actions as the shortcuts; bind keys before `set_menus`.

**Impact:** MEDIUM · **Version:** gpui-kit 0.12

## Why

On macOS users expect an app menu with About, Settings, Hide and Quit, and menu items show their
shortcut by looking up the action's binding, so bind keys first. Menu actions dispatch through the
focused window and fall back to global `cx.on_action` handlers. Windows and Linux have no global menu
bar: give the same menus to Kit with `GlobalState::global_mut(cx).set_app_menus(..)` and render
Kit's `AppMenuBar` in the window (for example inside a `TitleBar`). `AppMenuBar::new` reads the
menus when it is created; call its `reload` after changing them. A command palette (`Command`) can
reuse the same actions.

## Good

```rust
use gpui_kit::component::{GlobalState, menu::AppMenuBar};

actions!(app, [About, Quit, NewNote]);

fn menus() -> Vec<Menu> {
    vec![
        Menu::new("Notes").items([
            MenuItem::action("About Notes", About),
            MenuItem::separator(),
            MenuItem::os_submenu("Services", SystemMenuType::Services),
            MenuItem::separator(),
            MenuItem::action("Quit Notes", Quit),
        ]),
        Menu::new("File").items([MenuItem::action("New Note", NewNote)]),
    ]
}

fn install_menus(cx: &mut App) {
    let new_note = if cfg!(target_os = "macos") { "cmd-n" } else { "ctrl-n" };
    cx.bind_keys([KeyBinding::new(new_note, NewNote, None)]);
    if cfg!(target_os = "macos") {
        cx.bind_keys([KeyBinding::new("cmd-q", Quit, None)]);
        cx.set_menus(menus());
    } else {
        GlobalState::global_mut(cx).set_app_menus(menus().into_iter().map(Menu::owned).collect());
    }
}

struct Shell {
    menu_bar: Entity<AppMenuBar>,
}

impl Shell {
    fn new(cx: &mut Context<Self>) -> Self {
        Self { menu_bar: AppMenuBar::new(cx) }
    }
}

impl Render for Shell {
    fn render(&mut self, _: &mut Window, _: &mut Context<Self>) -> impl IntoElement {
        div()
            .flex()
            .flex_col()
            .size_full()
            .when(!cfg!(target_os = "macos"), |el| el.child(self.menu_bar.clone()))
    }
}
```

## See also

- [action-one-command-one-action](action-one-command-one-action.md), [action-platform-modifiers](action-platform-modifiers.md)
