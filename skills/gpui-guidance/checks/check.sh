#!/usr/bin/env bash
# Type-check every rule example against the pinned gpui-kit release; test profile so #[test] bodies count.
set -euo pipefail
cd "$(dirname "$0")"
python3 gen.py
cargo check --examples --profile test --keep-going --message-format short 2>&1 | grep -E '^(examples|error)' | grep -v '^error: could not compile' || true
cargo check --examples --profile test --keep-going --quiet
echo "CHECKS: PASS"
