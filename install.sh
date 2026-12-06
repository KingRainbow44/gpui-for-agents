#!/usr/bin/env bash
# Install the GPUI skills into an agent's skills directory.
# Usage: ./install.sh [--project | --dir PATH] [--link] [--force]
#   default    ~/.claude/skills (user-wide, Claude Code)
#   --project  ./.claude/skills in the current directory
#   --dir      any skills directory (other agents, CI images)
#   --link     symlink instead of copy, so edits here show up live
#   --force    replace same-named skills this script did not install
set -euo pipefail

repo="$(cd "$(dirname "$0")" && pwd)"
dest="$HOME/.claude/skills"
link=0
force=0
marker=".installed-by-gpui-for-agents"
while [ $# -gt 0 ]; do
  case "$1" in
    --project) dest="$PWD/.claude/skills" ;;
    --dir)
      if [ $# -lt 2 ] || [ -z "$2" ]; then echo "--dir needs a path" >&2; exit 2; fi
      dest="$2"; shift ;;
    --link) link=1 ;;
    --force) force=1 ;;
    -h|--help) sed -n 2,8p "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

skills=(
  "skills/gpui-guidance"
  "skills/gpui-taste"
  "vendor/gpui-kit/skills/gpui-kit"
  "vendor/gpui-kit/skills/gpui-kit-design-guides"
  "vendor/rust-skills"
)

# A copy carries the marker; a link is ours when it resolves to this checkout, by any path.
ours() {
  if [ -L "$1" ]; then [ "$(cd "$1" 2>/dev/null && pwd -P)" = "$(cd "$2" && pwd -P)" ]; else [ -f "$1/$marker" ]; fi
}

# Copies without build output, so a checkout that ran the checks does not ship gigabytes.
copy_skill() {
  (cd "$1" && find . \( -name target -o -name __pycache__ -o -path ./checks/examples \) -prune \
    -o ! -name Cargo.lock ! -name .DS_Store -print) |
  while IFS= read -r rel; do
    if [ -d "$1/$rel" ] && [ ! -L "$1/$rel" ]; then mkdir -p "$2/$rel"; else cp -P "$1/$rel" "$2/$rel"; fi
  done
}

if [ ! -f "$repo/vendor/gpui-kit/skills/gpui-kit/SKILL.md" ] || [ ! -f "$repo/vendor/rust-skills/SKILL.md" ]; then
  git -C "$repo" submodule update --init
fi

for src in "${skills[@]}"; do
  target="$dest/$(basename "$src")"
  if [ ! -f "$repo/$src/SKILL.md" ]; then echo "missing $repo/$src/SKILL.md" >&2; exit 1; fi
  if [ -d "$target" ] && [ ! -L "$target" ] && [ "$(cd "$target" && pwd -P)" = "$(cd "$repo/$src" && pwd -P)" ]; then
    echo "refusing to install $src over itself" >&2; exit 1
  fi
  if { [ -e "$target" ] || [ -L "$target" ]; } && [ "$force" = 0 ] && ! ours "$target" "$repo/$src"; then
    echo "refusing to replace $target: not installed by this script (rerun with --force)" >&2; exit 1
  fi
done

mkdir -p "$dest"
tmp=""
trap '[ -z "$tmp" ] || rm -rf "$tmp"' EXIT
for src in "${skills[@]}"; do
  name="$(basename "$src")"
  target="$dest/$name"
  if [ "$link" = 0 ]; then
    tmp="$dest/.$name.tmp.$$"
    rm -rf "$tmp"
    mkdir "$tmp"
    copy_skill "$repo/$src" "$tmp"
    # Kit keeps its licenses at the repo root, not beside each skill.
    case "$src" in vendor/gpui-kit/*) cp "$repo/vendor/gpui-kit/LICENSE-APACHE" "$repo/vendor/gpui-kit/LICENSE-DOCS.md" "$tmp/" ;; esac
    : > "$tmp/$marker"
  fi
  # rm on a symlink removes the link, never what it points at.
  if [ -L "$target" ]; then rm "$target"; elif [ -e "$target" ]; then rm -rf "$target"; fi
  if [ "$link" = 1 ]; then
    ln -s "$repo/$src" "$target"
  else
    mv "$tmp" "$target"
    tmp=""
  fi
  echo "installed $name -> $target"
done
echo "Done. Start a new agent session so it picks up the skills."
