# state-no-reentrant-update

> Never read or update an entity from inside its own `update`. Use the `&mut self` you have, or defer.

**Impact:** CRITICAL · **Version:** all

## Why

While an entity is leased for `update`, its state is out of the map. Touching the same entity again
panics: `cannot update Editor while it is already being updated`. The usual sources are a
subscription callback that synchronously updates the emitter, a helper that calls
`self_handle.read(cx)`, and `cx.global::<G>()` inside `cx.update_global::<G, _>(..)` (same lease rule
for globals).

## Bad

```rust,ignore
self.handle.update(cx, |doc, cx| {
    let title = self.handle.read(cx).title.clone();  // panics: already being updated
    doc.rename(title, cx);
});
```

## Good

```rust
struct Document {
    title: SharedString,
    saves: usize,
}

impl Document {
    fn rename(&mut self, title: SharedString, cx: &mut Context<Self>) {
        self.title = title;
        cx.notify();
        // Work that must touch this entity again goes after the current update.
        cx.defer(|_cx| {});
    }

    fn save(&mut self, cx: &mut Context<Self>) {
        let title = self.title.clone();  // read through &mut self, not the handle
        self.saves += 1;
        self.rename(title, cx);
    }
}
```

## See also

- [state-notify](state-notify.md)
