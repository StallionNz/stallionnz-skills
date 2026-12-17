#!/bin/sh
# Point Git at versioned hooks so the living-docs check gates every commit.
# Usage: sh scripts/install_git_hooks.sh [--dry-run] [hooks-dir]   (default: tools/git-hooks)
set -eu

dry_run=0
if [ "${1:-}" = "--dry-run" ]; then
    dry_run=1
    shift
fi

root=$(git rev-parse --show-toplevel)
cd "$root"

hooks=${1:-tools/git-hooks}
if [ ! -d "$hooks" ]; then
    if [ "$dry_run" = "1" ]; then
        echo "Would create $hooks/pre-commit from the bundled hook."
    else
        mkdir -p "$hooks"
        cp "$(dirname "$0")/git-hooks/pre-commit" "$hooks/pre-commit"
        echo "Created $hooks/pre-commit from the bundled hook."
    fi
fi

if [ "$dry_run" = "1" ]; then
    echo "Would set git config core.hooksPath $hooks"
    echo "Dry run only. No changes made."
    exit 0
fi

git config core.hooksPath "$hooks"
chmod +x "$hooks/pre-commit" 2>/dev/null || true

echo "Installed Git hooks: core.hooksPath=$hooks"
echo "The pre-commit hook runs the living-docs check."
echo "Bypass a failing check once with: git commit --no-verify"
