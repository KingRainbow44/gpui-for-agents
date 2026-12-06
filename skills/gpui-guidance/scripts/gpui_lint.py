#!/usr/bin/env python3
"""Heuristic linter for GPUI / GPUI Kit code. Each finding names the rule in ../rules/ it enforces."""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ERROR, WARN = "error", "warn"

LEGACY = [
    (r"\bViewContext\b|\bModelContext\b|\bWindowContext\b", "Context<T> plus &mut Window"),
    (r"\bWeakView<|\bView<|\bModel<", "Entity<T> / WeakEntity<T>"),
    (r"\.new_view\(|\.new_model\(", "cx.new(..)"),
    (r"\bApp::new\(\)|\bApplication::new\(\)", "gpui_kit::application()"),
    (r"\bgpui_component::", "gpui_kit::component::"),
    (r"#\[gpui::action\]", "actions! or #[derive(Action)]"),
    (r"\b(?:cx|window)\.spawn(?:_in)?\((?:\s*\w+\s*,)?\s*(?:move\s*)?\|[^|]+\|\s*async\b", "spawn(async move |..| ..)"),
    (r"\.focus\(\s*cx\s*\)", "focus(window, cx)"),
    (r"\bcx\.listener\(\s*(?:move\s*)?\|[^|,]*,[^|,]*,[^|,]*\|", "cx.listener(|this, ev, window, cx| ..)"),
]
DEPRECATED = re.compile(r"\bScrollWheelEvent\b|\.on_scroll_wheel\(")
TASKS = "spawn|spawn_in|spawn_with_priority|spawn_in_with_priority|background_spawn"
# Every App/Context/Window method returning Subscription in gpui-pre 0.3.15.
SUBSCRIPTIONS = (
    "subscribe|subscribe_in|subscribe_self|observe|observe_in|observe_self|observe_global|"
    "observe_global_in|observe_new|observe_release|observe_release_in|on_release|on_release_in|"
    "observe_window_activation|observe_window_bounds|observe_window_appearance|"
    "observe_window_display|observe_window_visibility|observe_button_layout_changed|observe_displays|"
    "observe_keystrokes|observe_pending_input|intercept_keystrokes|on_focus|on_focus_in|on_focus_out|"
    "on_focus_lost|on_blur|on_app_quit|on_app_restart|on_app_lifecycle|on_window_closed|"
    "on_keyboard_layout_change|on_text_scale_factor_change|on_thermal_state_change|on_system_sleep|"
    "on_system_wake|on_memory_warning|on_missing_glyphs"
)
OWNED = re.compile(rf"\.({TASKS}|{SUBSCRIPTIONS})(?:::<[^()]*>)?\(")
# Only receivers we know: the call must start the statement, or sit behind `let _ =` / `_ =`.
DROPPED_RECEIVER = re.compile(
    r"\s*(?:#!?\[[^\]]*\]\s*)*(?:let\s+_\s*(?::[^=;]*)?=\s*|_\s*=\s*)?(?:[\w.]*\.)?(?:cx|window)(?:\.(?:background|foreground)_executor\(\s*\))?\s*"
)
CREATES = re.compile(r"\bcx\.new\(|\bcx\.focus_handle\(\)|\bListState::new\(|\bcx\.subscribe(?:_in)?\(|\bcx\.observe(?:_in)?\(")
BLOCKING = re.compile(r"thread::sleep|std::fs::|reqwest::blocking|\.recv\(\)")
CLOSURE = re.compile(r"[(,=]\s*(?:move\s+)?(?:async\s+)?(?:move\s+)?\|[^|;{}]*\|")
LOOPS = re.compile(r"\.(?:map|flat_map|filter_map)\(\s*(?:move\s*)?\|([^|]*)\||\bfor\s+(.+?)\s+in\b[^{;]*\{")
TEXT_NO_ID = re.compile(r"\btext!\s*[(\[{](?!\s*id\s*=)")
# Roles a reader announces by name.
NEEDS_NAME = {"Button", "CheckBox", "DefaultButton", "Link", "MenuItem", "MenuItemCheckBox",
              "MenuItemRadio", "RadioButton", "Switch", "Tab", "ListItem", "ListBoxOption", "TreeItem",
              "Row", "Slider", "SpinButton", "ComboBox", "Status", "Heading", "Image",
              "ProgressIndicator", "Dialog", "AlertDialog", "ScrollView"}
# AccessKit takes the name from descendants only for these (accesskit_consumer labelled_by).
NAMED_BY_CONTENT = {"Button", "CheckBox", "DefaultButton", "Link", "MenuItem", "MenuItemCheckBox",
                    "MenuItemRadio", "RadioButton"}
CFG = re.compile(r"\bcfg!?\s*\(")
PLATFORM = re.compile(r"\b(?:target_os|target_family|windows|unix)\b")
RAW = re.compile(r'[bc]?r(#*)"')
CHAR = re.compile(r"'(?:[^'\\\n]|\\(?:x[0-9a-fA-F]{2}|u\{[0-9a-fA-F_]{1,6}\}|.))'")
IDENT = re.compile(r"[A-Za-z_]\w*")


def blank(src):
    """(code, strings): comments and literals blanked, offsets kept; strings maps quote offset -> text."""
    out = list(src)
    strings = {}
    n = len(src)

    def wipe(a, b):
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "

    i = 0
    while i < n:
        c = src[i]
        raw = RAW.match(src, i)
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            wipe(i, j)
        elif src.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if src.startswith("/*", j):
                    depth, j = depth + 1, j + 2
                elif src.startswith("*/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
            wipe(i, j)
        elif raw or c == '"':
            if raw:
                start, close = raw.end(), '"' + raw[1]
                k = src.find(close, start)
                end, j = (n, n) if k < 0 else (k, k + len(close))
            else:
                start = k = i + 1
                while k < n and src[k] != '"':
                    k += 2 if src[k] == "\\" else 1
                end, j = (n, n) if k >= n else (k, k + 1)
            strings[i] = src[start:end]
            wipe(i, j)
            out[i] = '"'
            if end < n:
                out[j - 1] = '"'
        elif c == "'":
            m = CHAR.match(src, i)
            j = m.end() if m else i + 1
            if m:
                wipe(i, j)
        else:
            m = IDENT.match(src, i)
            j = m.end() if m else i + 1
        i = j
    return "".join(out), strings


def match_paren(code, i):
    """Index of the bracket closing the one at code[i]."""
    depth = 0
    for j in range(i, len(code)):
        if code[j] in "([{":
            depth += 1
        elif code[j] in ")]}":
            depth -= 1
            if depth == 0:
                return j
    return len(code) - 1


def arg_end(code, i):
    """Index of the `,` `;` or closing bracket that ends the expression starting at code[i]."""
    depth = 0
    for j in range(i, len(code)):
        c = code[j]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if not depth:
                return j
            depth -= 1
        elif c in ",;" and not depth:
            return j
    return len(code)


def statement_prefix(code, i):
    """Text from the start of the statement holding code[i] up to i; None when i is inside brackets."""
    depth = 0
    for j in range(i - 1, -1, -1):
        c = code[j]
        if c in ")]":
            depth += 1
        elif c in "([":
            if not depth:
                return None
            depth -= 1
        elif c in "{}" and not depth or c == ";" and not depth:
            return code[j + 1:i]
        elif c == "}":
            depth += 1
        elif c == "{":
            depth -= 1
    return code[:i]


def chain(code, i, calls=None):
    """Top-level text of the chain at code[i], args collapsed to (..); `calls` gets (method, args)."""
    out = []
    j = i
    while j < len(code):
        c = code[j]
        if c in "([{":
            close = match_paren(code, j)
            name = re.search(r"\.(\w+)\s*$", "".join(out))
            if calls is not None and c == "(" and name:
                calls.append((name[1], code[j + 1:close]))
            out.append(c + ".." + code[close])
            j = close + 1
            k = re.compile(r"\s*").match(code, j).end()
            if code[k:k + 1] not in (".", "?"):
                break
        elif c in ")]};,":
            break
        else:
            out.append(c)
            j += 1
    return "".join(out)


def fn_bodies(code, name):
    """(match, open brace, close brace) for each `fn name` with a body; trait declarations skipped."""
    for m in re.finditer(rf"\bfn\s+{name}\s*(?:<[^>]*>)?\s*\(", code):
        k = re.compile(r"[{;]").search(code, match_paren(code, m.end() - 1) + 1)
        if k and k.group() == "{":
            yield m, k.start(), match_paren(code, k.start())


def platform_cfg(code, a, b):
    """True when a cfg!/#[cfg] in code[a:b] names a platform predicate anywhere inside it."""
    return any(PLATFORM.search(code, m.end(), match_paren(code, m.end() - 1)) for m in CFG.finditer(code, a, b))


def has_platform_split(code, i):
    """True when any fn around code[i] (or the file, outside any fn) branches on the platform."""
    around = [(m, a, b) for m, a, b in fn_bodies(code, r"\w+") if a < i < b]
    if not around:
        return platform_cfg(code, 0, len(code))
    for m, a, b in around:
        attrs = max(code.rfind(c, 0, m.start()) for c in ";{}") + 1
        if platform_cfg(code, a, b) or platform_cfg(code, attrs, m.start()):
            return True
    return False


def index_name(params, header, before):
    """The loop variable that holds a position: enumerate's counter, or a bare name over a range."""
    t = re.match(r"\s*\(\s*(\w+)\s*,", params)
    if t and "enumerate()" in before + header:
        return t[1]
    ranged = re.search(r"\bin\s[^{]*\.\.", header) or re.search(r"\.\.=?[\w.()\s]*\)\s*$", before[-200:])
    return params.strip() if ranged and params.strip() in ("ix", "i", "idx", "index") else None


def line_of(src, i):
    return src.count("\n", 0, i) + 1


def lint_rust(path, src):
    found = []
    code, strings = blank(src)

    def add(i, sev, rule, msg):
        found.append((path, line_of(code, i), sev, rule, msg, i))

    local_types = set(re.findall(r"\b(?:struct|enum|type|trait|union)\s+(\w+)", code))
    for pattern, now in LEGACY:
        for m in re.finditer(pattern, code):
            if IDENT.search(m.group(0))[0] not in local_types:
                text = " ".join(m.group(0).split())
                add(m.start(), ERROR, "anti-legacy-api", f"`{text}` is pre-2025 GPUI; use {now}")
    for m in DEPRECATED.finditer(code):
        add(m.start(), WARN, "anti-legacy-api", f"`{m.group(0)}` is a deprecated alias; use ScrollEvent / on_scroll")

    for m in re.finditer(r'\bKeyBinding::new\(\s*"', code):
        keys = strings.get(m.end() - 1, "")
        if re.search(r"(?:^|[\s-])secondary-", keys):
            add(m.start(), ERROR, "action-platform-modifiers",
                "KeyBinding::new panics on `secondary-`; use KeyBinding::load or a cfg split")
        elif re.search(r"(?:^|[\s-])(?:cmd|ctrl)-", keys) and not has_platform_split(code, m.start()):
            add(m.start(), WARN, "action-platform-modifiers", "hard-coded modifier with no per-platform split")

    for m in OWNED.finditer(code):
        prefix = statement_prefix(code, m.start())
        if prefix is None or not DROPPED_RECEIVER.fullmatch(prefix):
            continue
        if re.match(r"\s*;", code[match_paren(code, m.end() - 1) + 1:]):
            start = m.start() - len(re.sub(r"^\s*(?:#!?\[[^\]]*\]\s*)*", "", prefix))
            if m.group(1) in TASKS.split("|"):
                add(start, ERROR, "async-keep-tasks", f"`{m.group(1)}` Task dropped, which cancels it: store it or `.detach()`")
            else:
                add(start, ERROR, "state-keep-subscriptions",
                    f"`{m.group(1)}` Subscription dropped, which unsubscribes: store it or `.detach()`")

    for _, b0, b1 in fn_bodies(code, "render"):
        closures = [(c.start() + 1, arg_end(code, c.end())) for c in CLOSURE.finditer(code, b0, b1)]
        for m in CREATES.finditer(code, b0, b1):
            if not any(a <= m.start() < b for a, b in closures):
                add(m.start(), WARN, "state-create-outside-render", f"`{m.group(0)}` in render runs every frame")
        for m in BLOCKING.finditer(code, b0, b1):
            add(m.start(), ERROR, "async-off-main-thread", f"`{m.group(0)}` blocks the UI thread")

    for m in re.finditer(r"(?<![.\w])(?:div|h_flex|v_flex)\(\)", code):
        calls = []
        text = chain(code, m.start(), calls)
        role = next((re.match(r"\s*Role::(\w+)", a) for n, a in calls if n == "role"), None)
        named = any(n in ("aria_label", "accessibility_label")
                    or n in ("when", "when_some", "when_else", "map") and re.search(r"\baria_label\(", a)
                    for n, a in calls)
        texted = role and role[1] in NAMED_BY_CONTENT and any(
            n in ("child", "children") and re.search(r"\btext!|\bText::new\(", a) for n, a in calls)
        if role and role[1] in NEEDS_NAME and not named and not texted:
            add(m.start(), WARN, "a11y-name-everything",
                f"Role::{role[1]} without .aria_label(..) is read with no name; string children are no name")
        if ".on_click(" in text and ".role(" not in text:
            add(m.start(), WARN, "a11y-native-is-explicit", "clickable element has no role: invisible to assistive tech")
        if ".on_click(" in text and ".id(" not in text:
            add(m.start(), ERROR, "render-stateful-needs-id", "on_click needs `.id(..)` first")
    for m in re.finditer(r"\bButton::new\(", code):
        text = chain(code, m.start())
        if ".icon(" in text and not re.search(r"\.(?:label|accessibility_label)\(", text):
            add(m.start(), WARN, "a11y-name-everything",
                "icon-only Button needs .accessibility_label(..) or .label(..); a tooltip is only a description")

    for m in re.finditer(r"Role::GenericContainer", code):
        add(m.start(), ERROR, "a11y-native-is-explicit", "GenericContainer is filtered out; omit .role()")

    seen = set()
    for m in LOOPS.finditer(code):
        if m[1] is not None:
            params, a, b = m[1], m.start(), match_paren(code, code.index("(", m.start()))
        else:
            params, a = m[2], m.end() - 1
            b = match_paren(code, a)
        before = code[max(0, code.rfind(";", 0, m.start()), m.start() - 300):m.start()]
        ix = index_name(params, m.group(0), before)
        body = code[a:b]
        for t in re.finditer(r"\.id\(", body):
            close = match_paren(code, a + t.end() - 1)
            arg = code[a + t.end():close]
            if ix and (re.search(rf"(?<![.\w]){ix}\b", arg) or re.search(rf"\{{{ix}[}}:]", src[a + t.end():close])):
                if a + t.start() not in seen:
                    seen.add(a + t.start())
                    add(a + t.start(), WARN, "render-stable-ids", "index id; key repeated elements by domain id")
        if re.search(r"\.(?:with_)?id\(", body):
            continue
        for t in TEXT_NO_ID.finditer(body):
            if a + t.start() not in seen:
                seen.add(a + t.start())
                add(a + t.start(), WARN, "a11y-stable-node-ids",
                    "text! in a loop with no keyed parent shares one id; use text!(id = key, ..)")
    found.sort(key=lambda f: f[5])
    return [f[:5] for f in found]


DEP_TABLE = re.compile(r"(?:^|\.)(?:dev-|build-)?dependencies")
TOML_KEY = re.compile(r"[\"']?([\w-]+)[\"']?\s*[.=]")
TOML_PACKAGE = re.compile(r"\bpackage\s*=\s*[\"']([\w-]+)[\"']")


def lint_toml(path, src):
    deps = []
    table = ""
    for n, line in enumerate(src.splitlines(), 1):
        s = line.split("#")[0].strip()
        header = re.fullmatch(r"\[\[?\s*(.+?)\s*\]\]?", s)
        if header:
            table = header[1]
            dep = re.search(rf"{DEP_TABLE.pattern}\.[\"']?([\w-]+)[\"']?$", table)
            if dep:
                deps.append([n, dep[1]])
            continue
        in_deps = DEP_TABLE.search(table)
        package = TOML_PACKAGE.search(s)
        key = TOML_KEY.match(s)
        if in_deps and in_deps.end() == len(table) and key:
            deps.append([n, package[1] if package else key[1]])
        elif in_deps and package and deps:
            # `package = ".."` inside a [dependencies.name] table renames the header's entry.
            deps[-1][1] = package[1]
    names = [(n, name.replace("_", "-")) for n, name in deps]
    has_kit = any(name == "gpui-kit" for _, name in names)
    found = []
    for n, name in names:
        if name in ("gpui", "gpui-pre", "gpui-component") and has_kit:
            found.append((path, n, ERROR, "setup-one-dependency", f"`{name}` beside gpui-kit: depend on gpui-kit alone"))
        elif name == "gpui-component":
            found.append((path, n, ERROR, "anti-legacy-api", "`gpui-component` was renamed: depend on gpui-kit"))
    return found


def source_files(root):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        # Cargo's output: `target` beside a manifest, or any dir Cargo tagged.
        dirnames[:] = [d for d in dirnames if not (
            d == "target" and "Cargo.toml" in filenames or (Path(dirpath) / d / "CACHEDIR.TAG").exists())]
        for name in filenames:
            yield Path(dirpath) / name


def lint_paths(paths):
    found = []
    for root in paths:
        for f in source_files(Path(root)):
            if not f.is_file():
                continue
            if f.suffix == ".rs":
                found += lint_rust(str(f), f.read_text(errors="replace"))
            elif f.name == "Cargo.toml":
                found += lint_toml(str(f), f.read_text(errors="replace"))
    return found


R = "impl Render for V {\n    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {\n%s\n    }\n}"
# (source, expected "line:rule" findings); an empty string means no findings.
CASES = [
    ("// Ported from ViewContext-era code.\n/// Replaces the old `View<T>`.\nfn f() { let s = \"Model<T>\"; }", ""),
    ("struct Model<T>(T);\nfn f(m: Model<u8>) {}", ""),
    ("fn f(){ cx.spawn(|this, mut cx| async move { }).detach(); }", "1:anti-legacy-api"),
    ("fn f(){ self.focus_handle.focus(cx); }", "1:anti-legacy-api"),
    ("fn f(){ div().id(\"a\").role(Role::Button).aria_label(\"A\").on_click(cx.listener(|this, ev, cx| {})) }", "1:anti-legacy-api"),
    ("fn f(){ div().id(\"a\").on_scroll_wheel(|_, _, _| {}) }", "1:anti-legacy-api"),
    ("fn f(){\n    cx.spawn(async move |_, _| { let s = r#\"a\"b)\"#; });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.spawn(async move |_, _| { let s = br\"a)\"; });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.spawn(async move |_, _| { let c = ')'; });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.spawn(async move |_, _| { let c = '\"'; });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.spawn(async move |_, _| { fn g<'a>(x: &'a str) {} });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.spawn(async move |_, _| {\n        // :) )\n    });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    // cx.spawn(foo);\n}", ""),
    ("fn f(){\n    cx.observe_global::<Theme>(|_, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    let _ = cx.subscribe(&e, |_, _, _, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    let _ = cx.spawn(async move |_, _| {});\n}", "2:async-keep-tasks"),
    ("fn f(){\n    _ = cx.spawn(async move |_, _| {});\n}", "2:async-keep-tasks"),
    ("fn f(){\n    self.busy = true; cx.spawn(async move |_, _| {});\n}", "2:async-keep-tasks"),
    ("fn f(){\n    window.spawn(cx, async move |cx| {});\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.background_spawn(async move { 1 });\n}", "2:async-keep-tasks"),
    ("fn f(){\n    cx.subscribe_in(&e, window, |_, _, _, _, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.observe_release(&e, |_, _, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.observe_window_activation(window, |_, _, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.on_app_quit(|_, _| async {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.on_release(|_, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.spawn(async move |_, _| {})\n        .detach();\n}", ""),
    ("fn f() -> Task<()> {\n    cx.spawn(async move |_, _| {})\n}", ""),
    ("fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {\n"
     "    cx.spawn(async move |this, cx| {}).detach();\n"
     "    div().id(\"x\").role(Role::Button).aria_label(\"X\").on_click(cx.listener(|this, _, window, cx| {\n"
     "        let s = cx.new(|cx| InputState::new(window, cx));\n"
     "    })).child(Button::new(\"x\").icon(IconName::Close).accessibility_label(\"Close\"))\n}", ""),
    ("fn f(){\n    self.task = Some(cx.spawn(async move |_, _| {}));\n    self._sub = cx.subscribe(&e, |_, _, _, _| {});\n}", ""),
    (R % "        let q = '}';\n        let e = cx.new(|_| X);\n        div()", "4:state-create-outside-render"),
    (R % "        // closes } early\n        let e = cx.new(|_| X);\n        div()", "4:state-create-outside-render"),
    (R % "        let s = r#\"say \"}\" \"#;\n        let e = cx.new(|_| X);\n        div()", "4:state-create-outside-render"),
    (R % "        let q = self.text.replace('\"', \"'\");\n        let e = cx.new(|_| X);\n        div()",
     "4:state-create-outside-render"),
    (R % "        // don't call cx.new( here\n        div()", ""),
    (R % "        let f = self.input.focus_handle();\n        div()", ""),
    (R % "        div().id(\"a\").role(Role::Button).aria_label(\"A\").on_mouse_down(MouseButton::Left, move |_, window, cx| { cx.new(|_| X); })", ""),
    (R % "        let f = window.use_keyed_state(\"f\", cx, |_, cx| cx.focus_handle());\n        div()", ""),
    ("impl Render for V {\n    fn render<'a>(&'a mut self, w: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {\n"
     "        cx.new(|_| X);\n        div()\n    }\n}", "3:state-create-outside-render"),
    ("trait T { fn render(&mut self) -> u8; }\nfn other() {\n    let e = cx.new(|_| X);\n}", ""),
    ("impl Editor {\n    fn render(&mut self, _: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {\n"
     "        let opens = self.text.chars().filter(|c| matches!(c, '{' | '[')).count();\n        div()\n    }\n\n"
     "    fn new(window: &mut Window, cx: &mut Context<Self>) -> Self {\n"
     "        let input = cx.new(|cx| InputState::new(window, cx));\n        Self { input }\n    }\n}", ""),
    ("impl RenderOnce for Field {\n    fn render(self, window: &mut Window, cx: &mut App) -> impl IntoElement {\n"
     "        let state = window.use_keyed_state(self.id.clone(), cx, |window, cx| InputState::new(window, cx));\n"
     "        Input::new(&state)\n    }\n}", ""),
    ("fn f(){\n    h_flex().id(\"a\").on_click(|_, _, _| {})\n}", "2:a11y-native-is-explicit"),
    ("fn f(){\n    v_flex().role(Role::Button).aria_label(\"A\").on_click(|_, _, _| {})\n}", "2:render-stateful-needs-id"),
    ("fn f(){\n    div() // add .role( later\n        .on_click(|_, _, _| {})\n}", "2:a11y-native-is-explicit 2:render-stateful-needs-id"),
    ("fn f() -> impl IntoElement {\n    div() // (row\n        .on_click(|_, _, _| {})\n}",
     "2:a11y-native-is-explicit 2:render-stateful-needs-id"),
    ("fn f(){\n    div().on_click(|_, _, _| { let c = ')'; })\n}", "2:a11y-native-is-explicit 2:render-stateful-needs-id"),
    ("fn f(){ let s = \"div().on_click(x)\"; }", ""),
    ("fn f(){ div().id(\"r\").role(Role::Row).aria_label(n).h_flex().on_click(|_, _, _| {}) }", ""),
    ("fn f(){ div().id(\"o\").role(Role::ListBoxOption).child(name.clone()) }", "1:a11y-name-everything"),
    ("fn f(){ div().id(\"o\").role(Role::ListItem).child(text!(name.clone())) }", "1:a11y-name-everything"),
    ("fn f(){ div().id(\"o\").role(Role::ListBoxOption).child(text!(id = \"t\", name.clone())) }",
     "1:a11y-name-everything"),
    ("fn f(){ div().id(\"h\").role(Role::Heading).child(Text::new(\"t\", title)) }", "1:a11y-name-everything"),
    ("fn f(){ div().id(\"k\").role(Role::CheckBox).child(Text::new(\"t\", label)) }", ""),
    ("fn f(){ div().id(\"o\").role(Role::ListItem).child(div().aria_label(n)) }", "1:a11y-name-everything"),
    ("fn f(){ div().id(\"b\").role(Role::Button).child(text!(\"Save\")) }", ""),
    ("fn f(){ div().id(\"o\").role(Role::ListBoxOption).aria_label(n.clone()).child(n) }", ""),
    ("fn f(){ div().id(\"s\").role(Role::Status).when_some(l, |el, l| el.aria_label(l)) }", ""),
    ("fn f(){ div().id(\"l\").role(Role::List).child(\"x\") }", ""),
    ("div().on_click(cx.listener(Self::toggle)) // no id, no role\ndiv().id(\"card\").role(Role::Button)",
     "1:a11y-native-is-explicit 1:render-stateful-needs-id 2:a11y-name-everything"),
    ("fn f(){ Button::new(\"x\").icon(IconName::Close).tooltip(\"Close\") }", "1:a11y-name-everything"),
    ("fn f(){ Button::new(\"s\").icon(IconName::Check).tooltip_with_action(\"Save\", &Save, None) }", "1:a11y-name-everything"),
    ("fn f(){ Button::new(\"x\").icon(IconName::Close).accessibility_label(\"Close\").tooltip(\"Close\") }", ""),
    ("fn f(){ Button::new(\"a,b;c\\\"d\").icon(IconName::Close).label(\"Close\") }", ""),
    ("fn f(){ div().w_20().text_ellipsis().child(name) }", ""),
    ("fn f(){ v.iter().map(|t| text![t.clone()]) }", "1:a11y-stable-node-ids"),
    ("fn f(){ v.iter().flat_map(|t| Some(text!(t.clone()))) }", "1:a11y-stable-node-ids"),
    ("fn f(){ v.iter().filter_map(|t| Some(text!(t.clone()))) }", "1:a11y-stable-node-ids"),
    ("fn f(){ v.iter().map(|t| div().id(t.id).child(text!(t.name.clone()))) }", ""),
    ("fn f(){\n    groups.iter().map(|g| {\n        div().children(g.items.iter().map(|t| text!(t.name.clone())))\n    })\n}",
     "3:a11y-stable-node-ids"),
    ("fn rows(v: &[Row]) -> impl IntoElement {\n    let names: Vec<_> = v.iter().map(|r| r.name.trim_start_matches('(')).collect();\n"
     "    div().child(text!(\"Header\"))\n}", ""),
    ("fn rows(v: &[Row]) -> impl IntoElement {\n    div().children(v.iter().map(|r| {\n"
     "        let n = r.name.trim_end_matches(')');\n        text!(n)\n    }))\n}", "4:a11y-stable-node-ids"),
    ("fn f(){\n    for (ix, r) in rows.iter().enumerate() {\n        out.push(div().id(ix));\n    }\n}", "3:render-stable-ids"),
    ("fn f(){ v.iter().enumerate().map(|(ix, r)| div().id(SharedString::from(format!(\"row-{ix}\")))) }", "1:render-stable-ids"),
    ("fn f(){ v.iter().map(|item| { let i = item.id; div().id(i) }) }", ""),
    ("fn f(){ m.iter().map(|(id, r)| div().id(id)) }", ""),
    ("fn f(){ v.iter().map(|t| text!(t", "1:a11y-stable-node-ids"),
    ("div().on_click(", "1:a11y-native-is-explicit 1:render-stateful-needs-id"),
    ("fn f(){\n    cx.spawn(async move {", ""),
    ("fn render(", ""),
    ("fn f(){ KeyBinding::new(\"g secondary-s\", Save, None); }", "1:action-platform-modifiers"),
    ("// target_os = \"macos\" split\nfn f(){ KeyBinding::new(\"cmd-s\", Save, None); }", "2:action-platform-modifiers"),
    ("#[cfg(target_os = \"macos\")]\nfn other(){}\nfn f(){ KeyBinding::new(\"cmd-s\", Save, None); }", "3:action-platform-modifiers"),
    ("fn f(){ KeyBinding::new(\"shift-cmd-z\", Redo, None); }", "1:action-platform-modifiers"),
    ("fn f(){ let k = if cfg!(target_os=\"macos\") {\"cmd-s\"} else {\"ctrl-s\"}; KeyBinding::new(\"cmd-q\", Q, None); }", ""),
    ("#[cfg(target_os = \"macos\")]\nfn mac(){ KeyBinding::new(\"cmd-s\", Save, None); }", ""),
    ("#[cfg(all(unix, not(target_os = \"macos\")))]\nfn f(){ KeyBinding::new(\"ctrl-s\", Save, None); }", ""),
    ("#[cfg(windows)]\nfn f(){ KeyBinding::new(\"ctrl-s\", Save, None); }", ""),
    ("#[cfg(target_os = \"macos\")]\nfn outer(){ fn inner(){ KeyBinding::new(\"cmd-s\", Save, None); } }", ""),
    ("fn f(){\n    cx.observe_self(|_, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.subscribe_self(|_, _: &E, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.on_window_closed(|_, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    cx.observe_window_visibility(window, |_, _, _| {});\n}", "2:state-keep-subscriptions"),
    ("fn f(){\n    #[allow(unused)]\n    cx.spawn(async move |_, _| {});\n}", "3:async-keep-tasks"),
    ("fn f(){\n    let _: Task<()> = cx.spawn(async move |_, _| {});\n}", "2:async-keep-tasks"),
    ("fn f(){ ex.spawn(|| async {}); }", ""),
    ("fn f(){ b.spawn(\n    move |_| async move {}, s); }", ""),
    ("fn f(){ ids.iter().map(|i| div().id(*i)) }", ""),
    ("fn f(){ v.iter().enumerate().map(|(i, item)| div().id(item.i)) }", ""),
    ("fn f(){ (0..n).map(|i| div().id(i)) }", "1:render-stable-ids"),
]
TOML_CASES = [
    ('[dependencies]\ngpui = "0.2"\ngpui-component = "0.5"\n', "3:anti-legacy-api"),
    ('[dependencies]\ngpui-kit = "0.12"\n\n[dependencies.gpui]\nversion = "0.2"\n', "4:setup-one-dependency"),
    ('[dependencies]\ngpui-kit = "0.12"\ngpui.workspace = true\n', "3:setup-one-dependency"),
    ('[dependencies]\ngpui-kit = "0.12"\ngpui-pre = "0.3"\nui = { package = "gpui-component", version = "0.5" }\n',
     "3:setup-one-dependency 4:setup-one-dependency"),
    ('[dependencies]\ngpui-kit = "0.12"\n[target.\'cfg(target_os = "macos")\'.dependencies]\n'
     'gpui_platform = { package = "gpui-pre-platform", version = "=0.3.15" }\n# gpui = "0.2" was removed\n', ""),
    ('[workspace.dependencies]\ngpui-kit = "0.12"\ngpui = "0.2"\n[features]\ngpui = []\n', "3:setup-one-dependency"),
    ('[dependencies]\ngpui-kit = "0.12"\n[dev-dependencies.gpui]\nversion = "0.2"\n', "3:setup-one-dependency"),
    ('[dependencies]\ngpui-kit = "0.12"\n[build-dependencies.gpui]\nversion = "0.2"\n', "3:setup-one-dependency"),
    ("[dependencies]\ngpui-kit = '0.12'\nui = { package = 'gpui-component' }\n", "3:setup-one-dependency"),
    ('# migrated from gpui-kit\nhomepage = "https://gpui-kit.com"\n[dependencies]\ngpui-kit-assets = "0.12"\ngpui = "0.2"\n', ""),
    ('[dependencies]\ngpui-kit = "0.12"\n[dependencies.gpui]\npackage = "gpui-pre"\n', "3:setup-one-dependency"),
    ('[dependencies]\ngpui = { package = "gpui-kit", version = "0.12" }\n', ""),
    ('[dependencies]\ngpui-kit = "0.12"\n[dependencies.ui]\npackage = "gpui-component"\n', "3:setup-one-dependency"),
]


def selftest():
    failed = 0
    for lint, cases in ((lint_rust, CASES), (lint_toml, TOML_CASES)):
        for src, expected in cases:
            got = " ".join(sorted(f"{f[1]}:{f[3]}" for f in lint("case", src)))
            if got != " ".join(sorted(expected.split())):
                failed += 1
                print(f"FAIL {src!r}\n  expected: {expected or '-'}\n  got:      {got or '-'}")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        legacy = "fn f(cx: &mut ViewContext<Self>) {}\n"
        for rel in ("ws/Cargo.toml", "ws/target/debug/a.rs", "ws/out/CACHEDIR.TAG", "ws/out/b.rs",
                    "ws/src/target/mod.rs", "ws/src/lib.rs"):
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(legacy if rel.endswith(".rs") else "")
        (root / "ws/src/dir.rs").mkdir()
        (root / "ws/src/broken.rs").symlink_to(root / "nowhere.rs")
        got = sorted(Path(f[0]).relative_to(root).as_posix() for f in lint_paths([root / "ws"]))
        if got != ["ws/src/lib.rs", "ws/src/target/mod.rs"]:
            failed += 1
            print(f"FAIL walk: {got}")
        if len(lint_paths([root / "ws/target/debug"])) != 1:
            failed += 1
            print("FAIL: a root inside target/ was skipped")
        run = subprocess.run([sys.executable, __file__, str(root / "missing")], capture_output=True, text=True)
        if run.returncode != 2:
            failed += 1
            print(f"FAIL missing path exit {run.returncode}")
    total = len(CASES) + len(TOML_CASES) + 3
    if failed:
        sys.exit(f"selftest: {failed} of {total} failed")
    print(f"selftest: PASS ({total} cases)")


def main():
    args = sys.argv[1:]
    if args == ["--selftest"]:
        return selftest()
    if not args:
        sys.exit("usage: gpui_lint.py PATH... | --selftest")
    missing = [p for p in args if not Path(p).exists()]
    if missing:
        print(f"gpui_lint.py: no such path: {', '.join(missing)}", file=sys.stderr)
        sys.exit(2)
    found = lint_paths(args)
    for path, line, sev, rule, msg in found:
        print(f"{path}:{line}: {sev} [{rule}] {msg}")
    errors = sum(1 for f in found if f[2] == ERROR)
    print(f"{len(found)} findings, {errors} errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
