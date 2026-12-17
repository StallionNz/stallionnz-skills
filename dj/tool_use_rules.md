# Tool Use Rules (learned from real failures)

A distilled rulebook from actual tool failures observed during development of this project.
Every entry records a **real failure** from session history, its root cause, and the
**correct tool/approach** that should have been used. When a tool call fails, do not blindly
retry it — change the approach.

---

## 1. Complex shell commands with escaping and nesting

### Symptom
Command execution failures, JSON parse errors, unescaped quotes, or syntax errors when running complex nested commands.

### Root cause
Inline command strings with backslashes, nested double quotes, or shell heredocs become mangled across agent serialization layers.

### Correct approach
- Keep command lines short and simple. Use single quotes for outer strings.
- For scripts or multi-line code that is not simple, write a temporary file first (`write_to_file` to `_tmp.py` / `_tmp.sh`) and then run it.
- Use forward slashes `/` for cross-platform file paths.

---

## 2. Workspace scope & project root containment

### Symptom
When asked to "scan project", "inspect files" or "audit codebase", a tool call must not probe an external or parent drive root. It may only look at the active workspace root.

### Root cause
The agent assumed an ambiguous or external root directory instead of anchoring strictly to the active workspace. Probing external volumes risks leaking unrelated files or hitting security filters.

### Correct approach
- **Always anchor file operations to the workspace root**: all codebase scans, listings, searches, and tests must start within the project directory.
- **Never probe external drive roots** unless the user explicitly specifies an external path in their prompt.
- **When scope is ambiguous**, verify the working directory or project root before issuing broad filesystem commands.

---

## Prevention checklist (run before issuing a tool call)

1. **One command per need; keep it simple.** Write a script file when a command gets complicated.
2. **Anchor all project scans strictly to the workspace root** — never inspect external drive roots without explicit user request.
3. **On any tool error, change the approach** — simplify, split, or use a file rather than re-issuing an identical failed call.
4. **Environment-dependent tests SKIP when an external service is absent** (`skip`), never assert live state.
5. **Match errors by exception type or precise phrase**, never broad bare substrings.

---

## Quick reference: which tool for which situation

| Situation | Correct tool |
|-----------|--------------|
| Explore repo layout | `list_dir` / `glob` anchored to workspace |
| Find files by pattern / name | `grep_search` or file search tools |
| Read specific files | `view_file` |
| Edit an existing file | `replace_file_content` or `multi_replace_file_content` |
| Create a new file | `write_to_file` |
| Run shell commands | `run_command` with simple single-line syntax |
| Ask user clarification | `ask_question` |
