#!/bin/sh
# Point Git at versioned hooks so the living-docs check gates every commit.
# Usage: sh scripts/install_git_hooks.sh [hooks-dir]     (default: tools/git-hooks)
set -eu

root=$(git rev-parse --show-toplevel)
cd "$root"

hooks=${1:-tools/git-hooks}
if [ ! -d "$hooks" ]; then
    mkdir -p "$hooks"
    cp "$(dirname "$0")/git-hooks/pre-commit" "$hooks/pre-commit"
    echo "Created $hooks/pre-commit from the bundled hook."
fi

git config core.hooksPath "$hooks"
chmod +x "$hooks/pre-commit" 2>/dev/null || true

echo "Installed Git hooks: core.hooksPath=$hooks"
echo "The pre-commit hook runs the living-docs check."
echo "Bypass a failing check once with: git commit --no-verify"
