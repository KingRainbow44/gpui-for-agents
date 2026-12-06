# render-stable-ids

> Derive `ElementId`s from domain identity: `("row", item.id)`, never the list index or a random value.

**Impact:** HIGH · **Version:** all

## Why

Element state (hover, scroll offset, animation progress, keyed state, focus bookkeeping) is keyed by
the id path. Index ids move state to the wrong row when the list is sorted, filtered or reordered:
the animation plays on the neighbour, the expanded row collapses. Random ids reset state every frame.
Ids must also be unique among siblings.

## Bad

```rust,ignore
items.iter().enumerate().map(|(ix, item)| div().id(ix).child(item.name.clone()))
```

## Good

```rust
#[derive(Clone)]
struct Track {
    id: u64,
    title: SharedString,
}

fn track_rows(tracks: &[Track]) -> impl IntoElement {
    div().children(tracks.iter().map(|track| {
        div().id(("track", track.id)).child(track.title.clone())
    }))
}
```

`ElementId` converts from `&'static str`, `SharedString`, `usize`/`u64`/`i32`, and the tuples
`(&'static str, usize | u64 | u32 | EntityId)` and `(SharedString, usize)`. There is no
`(&str, i32)` or `(SharedString, u64)`: cast the key, and suffix a literal (`("row", 3usize)`).
To replay a one-shot animation, change the id on purpose: `("saved", self.generation)`.

## See also

- [anim-pick-the-right-tool](anim-pick-the-right-tool.md), Kit Coding Guides "Stable identity"
