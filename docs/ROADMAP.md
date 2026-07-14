# Roadmap

What's coming in future versions of Naissance.

---

## v2.1 — Project Scaffolding & Configuration

- [ ] **Editable defaults via CLI** — `naissance config set visibility public`, so users can tune `defaults.yml` without opening the file
- [ ] **TUI output refresh** — richer terminal output (spinners, progress indicators, better color palette, cleaner layout)
- [ ] **`uv` project initialization** — `uv init` for Python projects
- [ ] **LICENSE file generation** — pick from common licenses (MIT, Apache-2.0, GPL-3.0)
- [ ] **`.gitignore` templates** — language-aware templates (Python, Node, Rust, etc.)
- [ ] **README template** — auto-populate with project name, description, and badges

## v2.2 — Developer Tooling

- [ ] **Pre-commit hooks** — auto-configure pre-commit with sensible defaults
- [ ] **Ruff configuration** — Python linter/formatter setup
- [ ] **Pytest scaffolding** — `tests/` directory with a starter test file
- [ ] **`gh` installation guidance** — if `gh` is not found, suggest platform-specific install commands (`winget`, `brew`, `apt`, etc.) instead of just showing an error

## v3.0 — Multi-Platform & Extensibility

- [ ] **Plugin system** — allow custom scaffolding steps via user-defined scripts
- [ ] **GitLab / Bitbucket support** — not just GitHub
- [ ] **Interactive mode** — opt-in `--interactive` flag for users who want prompts back
- [ ] **Config profiles** — multiple defaults presets (e.g., `python`, `node`, `rust`)

---

## Considerations

Ideas being explored — not committed to, but worth tracking.

### Config file format
Currently using `defaults.yml` (YAML) which requires the `pyyaml` dependency. Considering switching to a format that Python handles natively — `TOML` (stdlib since 3.11 via `tomllib`), `.ini`, or plain `.json` — to drop the third-party dependency entirely. No decision made yet.

### Distribution beyond PyPI
Would like to eventually publish naissance to Linux package repositories (AUR, Homebrew, apt/deb, etc.) so it's installable without pip. This is a long-term ambition, not an active goal.

---

> **Guiding principle:** Naissance is meant to get out of the way. Every feature should reduce friction, not add steps. If a feature requires the user to think at runtime, it doesn't belong here.
