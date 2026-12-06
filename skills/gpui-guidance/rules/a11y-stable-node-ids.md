# a11y-stable-node-ids

> An element's global id is its AccessKit node identity. Keep it stable across frames and unique within a frame.

**Impact:** HIGH · **Version:** gpui-pre 0.3.x

## Why

Each frame GPUI sends AccessKit a tree; the platform adapter diffs it against the last one. A node
whose id changed is "removed" and a new one "added": screen readers re-announce, lose the reading
cursor and drop focus. Two nodes with the same global id in one frame collide, and in release builds
one of them is silently dropped.

Traps:

- `text!(s)` derives its id from the **source location** of the macro call. Inside a `map`, a loop or
  a helper fn, every result has the same id. Use `text!(id = key, s)`, call `.with_id(key)` on the
  `Text`, or wrap each in an element with its own id.
- Index ids (`("row", ix)`) change meaning when rows sort, filter or insert. Key by domain id.
- Ids derived from labels change when the label is edited or translated.
- Regenerating a subtree under a new parent id (for example toggling a wrapper) re-creates every node.

## Bad

```rust,ignore
div().id("todos").role(Role::List).children(todos.iter().map(|t| text!(t.title.clone()))) // one id, N nodes
```

## Good

```rust
struct Todo {
    id: u64,
    title: SharedString,
}

fn todo_list(todos: &[Todo]) -> impl IntoElement {
    div()
        .id("todos")
        .role(Role::List)
        .aria_label("To do")
        .children(todos.iter().enumerate().map(|(ix, todo)| {
            div()
                .id(("todo", todo.id))
                .role(Role::ListItem)
                .aria_label(todo.title.clone())
                .aria_position_in_set(ix + 1)
                .aria_size_of_set(todos.len())
                .child(text!(id = todo.id, todo.title.clone()))
        }))
}
```

## See also

- [render-stable-ids](render-stable-ids.md), [a11y-name-everything](a11y-name-everything.md)
