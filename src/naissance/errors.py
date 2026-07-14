"""
errors.py — Centralized error handler for naissance.

Provides TUI-style output (✓ / ⨯ / ⚠) and prevents raw subprocess
tracebacks from ever reaching the user's terminal.
"""

import sys


# ── ANSI color codes ──────────────────────────────────────────────────
_GREEN = "\033[92m"
_RED = "\033[91m"
_YELLOW = "\033[93m"
_CYAN = "\033[96m"
_DIM = "\033[90m"
_BOLD = "\033[1m"
_RESET = "\033[0m"


# ── Symbols ───────────────────────────────────────────────────────────
_CHECK = "✓"
_CROSS = "⨯"
_WARN = "⚠"
_SPARKLE = "✨"


def success(msg: str) -> None:
    """Print a green success line: ✓ msg"""
    print(f"  {_GREEN}{_CHECK}{_RESET} {msg}")


def fail(msg: str, *, exit_code: int = 1) -> None:
    """Print a red failure line: ⨯ msg — then exit."""
    print(f"  {_RED}{_CROSS} {msg}{_RESET}", file=sys.stderr)
    sys.exit(exit_code)


def warn(msg: str) -> None:
    """Print a yellow warning line: ⚠ msg (non-fatal)."""
    print(f"  {_YELLOW}{_WARN} {msg}{_RESET}")


def info(msg: str) -> None:
    """Print a dim informational line."""
    print(f"  {_DIM}{msg}{_RESET}")


def banner(repo_name: str) -> None:
    """Print the final celebration line."""
    print(f"\n  {_SPARKLE} {_CYAN}{_BOLD}{repo_name}{_RESET} is alive.\n")


def header() -> None:
    """Print the naissance header."""
    print(f"""
{_DIM}┼─────────────────────────────────────────────────────────────┼
|       _   __      _
|      / | / /___ _(_)_____________ _____  ________
|     /  |/ / __ `/ / ___/ ___/ __ `/ __ \\/ ___/ _ \\
|    / /|  / /_/ / (__  |__  ) /_/ / / / / /__/  __/
|   /_/ |_/\\__,_/_/____/____/\\__,_/_/ /_/\\___/\\___/
|                                        v2.0.0
|
|            Git Repository Genesis Utility
┼─────────────────────────────────────────────────────────────┼{_RESET}
""")


# ── Preflight error helpers ───────────────────────────────────────────
# Each checks a single condition and calls fail() if it's not met.

def require_tool(tool: str, friendly: str | None = None) -> None:
    """Verify a CLI tool is available on PATH."""
    import shutil

    label = friendly or tool
    if shutil.which(tool) is None:
        fail(f"{label} is not installed or not on PATH")


def require_gh_auth() -> None:
    """Verify the GitHub CLI is authenticated."""
    import subprocess

    result = subprocess.run(
        ["gh", "auth", "status"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if result.returncode != 0:
        fail("GitHub CLI is not authenticated. Run: gh auth login")
