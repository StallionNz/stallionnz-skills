---
name: resolving-merge-conflicts
description: Resolve a merge or rebase conflict safely. Use when a git merge or rebase is paused with conflicts.
license: MIT
---

# Resolve merge conflicts

1. Look at the current state: `git status`, `git log`, and the conflicted files. Do not reset or abort.
2. Find why each side changed. Read commit messages, PRs and issues. Understand what each side wanted.
3. Resolve each conflict hunk by hunk. Keep both sides when they can work together. If they cannot, choose the side that matches the goal of this merge and note the trade-off. Do not invent new behaviour.
4. Run the project's checks: type check, tests, then format. Fix what the merge broke.
5. Finish the operation. Stage the files and commit. For a rebase, use `git rebase --continue` until all commits are applied. For a merge, use `git merge --continue`.

## Guardrails

- Never run `merge --abort`, `rebase --abort`, `reset --hard`, `git clean` or force-push unless the user asks.
- Never drop one side without understanding it.
- If intent is unclear, or the file is generated/binary/lockfile, stop and ask.
- Do not finish with a known failing check. Report what you ran.
