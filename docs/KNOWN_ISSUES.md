# Known Issues

Bugs and quirks tracked here until they're fixed.

---

## Active

### Windows: `cp1252` encoding crash on `gh` output
- **Status**: Fixed in v2.0.0
- **Description**: `gh` outputs UTF-8 text, but Python's `subprocess` defaults to `cp1252` on Windows, causing `UnicodeDecodeError`.
- **Fix applied**: Explicit `encoding="utf-8"` and `errors="replace"` on all subprocess calls.

---

## Potential Edge Cases

- **Network failures mid-operation** — if `gh repo create` succeeds but `git push` fails, the remote exists but is empty. Re-running naissance will show `⨯ Remote repository already exists`. Manual cleanup required via `gh repo delete`.
- **Repo name collisions** — if you already have a remote repo with the same name under your GitHub account, naissance exits with an error. Use `--name` to pick a different name.
- **Symlinked directories** — path resolution follows symlinks via `Path.resolve()`. Behavior is correct but the displayed path will be the resolved target, not the symlink.

---

> Found a bug? Open an issue on [GitHub](https://github.com/DODO-unique/Naissance/issues).
