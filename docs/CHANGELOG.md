# Changelog

All notable changes to Naissance will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

---

# [2.0.1] - 2026-07-14

2.0.0 build did not include defaults.yml.

### FIXED
- Add .yml in MANIFEST.in - By default build only reads python files- 
- Load YAML resources with importlib.resources

---

## [2.0.0] - 2026-07-14

Complete rewrite from `repo_up.py` into a proper Python package.

### Added
- **Remote repo creation** via GitHub CLI (`gh repo create`)
- **Automatic directory state detection** — adapts behavior based on whether the target is empty, non-empty, or already git-initialized
- **`defaults.yml`** configuration file — all runtime decisions driven by config, zero interactive prompts
- **Centralized error handler** — TUI-style `✓` / `⨯` output, no raw tracebacks leak
- **Path resolution** — supports CWD-relative, absolute (`--apath`), and dot notation (`.`)
- **`--name` flag** — override the remote repository name independently from the directory name
- **`--public` flag** — create public repos (default: private)
- **`python -m naissance`** support

### Changed
- Rewritten from a single-file script into a multi-module package
- No longer prompts for any input during execution
- Removed manual remote URL input — `gh` handles remote creation

### Removed
- Interactive path and URL prompts
- Notepad `.gitignore` editing workflow
- Windows-only path regex validation

---

## [1.0.0]

Original `repo_up.py` — interactive single-file script.

### Features
- Interactive prompts for path and remote URL
- README.md and .gitignore scaffolding
- Git init, commit, and push workflow
