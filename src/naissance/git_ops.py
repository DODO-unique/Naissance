"""
git_ops.py — Git and GitHub CLI subprocess wrappers.

Every function routes errors through the centralized ErrorHandler so
that raw tracebacks never leak into the user's terminal.
"""

import subprocess
from pathlib import Path

from naissance import errors


def _run(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    check: bool = True,
    label: str | None = None,
) -> subprocess.CompletedProcess[str]:
    """
    Run a subprocess, suppressing raw output.

    Parameters
    ----------
    cmd : list[str]
        The command and its arguments.
    cwd : Path | None
        Working directory for the command.
    check : bool
        If True, call errors.fail() on non-zero exit.
    label : str | None
        Human-readable label for error messages (e.g. "git init").

    Returns
    -------
    subprocess.CompletedProcess
    """
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
    except FileNotFoundError:
        errors.fail(f"{cmd[0]} is not installed or not on PATH")
    except PermissionError:
        errors.fail(f"Permission denied while running: {' '.join(cmd)}")
    except Exception as exc:
        # Catch-all — no raw tracebacks should ever leak
        errors.fail(f"Unexpected error running {cmd[0]}: {exc}")

    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "unknown error"
        tag = label or " ".join(cmd[:2])
        errors.fail(f"{tag} failed: {detail}")

    return result


# ── Git operations ────────────────────────────────────────────────────

def git_init(path: Path) -> None:
    """Initialize a git repository at *path*."""
    _run(["git", "init"], cwd=path, label="git init")
    errors.success("Git initialized")


def git_add(path: Path, *targets: str) -> None:
    """Stage files.  Pass '.' to stage everything."""
    _run(["git", "add", *targets], cwd=path, label="git add")


def git_commit(path: Path, message: str) -> None:
    """Create a commit with *message*."""
    _run(["git", "commit", "-m", message], cwd=path, label="git commit")
    errors.success("Initial commit")


def git_push(path: Path, branch: str) -> None:
    """Push to origin with upstream tracking."""
    _run(["git", "push", "-u", "origin", branch], cwd=path, label="git push")
    errors.success(f"Pushed to {branch}")


def git_branch_current(path: Path, default: str = "main") -> str:
    """Return the current branch name, falling back to *default*."""
    result = _run(
        ["git", "branch", "--show-current"],
        cwd=path,
        check=False,
        label="git branch",
    )
    branch = result.stdout.strip() if result.returncode == 0 else ""
    return branch or default


def git_has_remote(path: Path, name: str = "origin") -> bool:
    """Check whether a git remote named *name* already exists."""
    result = _run(
        ["git", "remote", "get-url", name],
        cwd=path,
        check=False,
        label="git remote",
    )
    return result.returncode == 0


# ── GitHub CLI operations ─────────────────────────────────────────────

def gh_repo_create_clone(
    name: str,
    *,
    visibility: str = "private",
    clone_into: Path | None = None,
) -> None:
    """
    Create a remote repo and clone it locally.

    Used when the target directory does NOT exist or is EMPTY.
    """
    vis_flag = "--public" if visibility == "public" else "--private"
    cmd = ["gh", "repo", "create", name, vis_flag, "--clone"]

    if clone_into is not None:
        # gh repo create <name> --clone clones into ./<name>
        # We run it from the parent so the folder lands at the right spot.
        _run(cmd, cwd=clone_into.parent, label="gh repo create --clone")
    else:
        _run(cmd, label="gh repo create --clone")

    errors.success(f"GitHub repository created ({visibility})")


def gh_repo_create_source(
    path: Path,
    name: str,
    *,
    visibility: str = "private",
    push: bool = True,
) -> None:
    """
    Create a remote repo from an existing local repo.

    Used when the target directory already has files / is git-initialized.
    """
    vis_flag = "--public" if visibility == "public" else "--private"
    cmd = ["gh", "repo", "create", name, vis_flag, "--source=."]
    if push:
        cmd.append("--push")

    _run(cmd, cwd=path, label="gh repo create --source")
    errors.success(f"GitHub repository created ({visibility})")


def gh_repo_exists(name: str) -> bool:
    """Check whether a remote repository with *name* already exists."""
    result = _run(
        ["gh", "repo", "view", name],
        check=False,
        label="gh repo view",
    )
    return result.returncode == 0