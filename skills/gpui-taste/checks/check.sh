#!/usr/bin/env bash
# Validates both theme files, type-checks every snippet, loads the themes and the bundled fonts.
# Maintainers only: needs the pinned toolchain and a full Kit build (minutes, a few GB).
# Set CARGO_TARGET_DIR to share a build cache.
# fonts.rs only WARNs for a bundled family this machine also has installed: uninstall it to test it.
set -euo pipefail
cd "$(dirname "$0")"
python3 ../scripts/design.py selftest
python3 ../scripts/design.py check-library
python3 ../scripts/design.py check ../systems/simple/theme.json
python3 ../scripts/design.py check ../systems/tasteful/theme.json --fonts ../fonts --src ../templates
python3 gen.py
cargo check --examples --keep-going --quiet
cargo test --quiet
echo "CHECKS: PASS"
