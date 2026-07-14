"""
path_resolver.py — Resolve CLI input to a concrete (Path, repo_name) pair.

Resolution rules:
    naissance horizon           → CWD / "horizon",       repo_name = "horizon"
    naissance code/horizon      → CWD / "code/horizon",  repo_name = "horizon"
    naissance .                 → CWD,                   repo_name = CWD folder name
    naissance "C:\\x\\y" --apath → Path("C:\\x\\y"),       repo_name = "y"
"""

from pathlib import Path

from naissance import errors


def resolve(repo_name: str, *, apath: bool = False) -> tuple[Path, str]:
    """
    Resolve *repo_name* into an absolute Path and a clean repo name.

    Parameters
    ----------
    repo_name : str
        The raw positional argument from the CLI.
    apath : bool
        If True, treat *repo_name* as an absolute path.

    Returns
    -------
    (resolved_path, repo_name)
        The fully-resolved directory path and the repository name
        (last component of the path).
    """
    raw = repo_name.strip().strip('"').strip("'")

    # ── Dot notation: use CWD itself ──────────────────────────────────
    if raw in (".", "./", ".\\"):
        resolved = Path.cwd().resolve()
        name = resolved.name
        return resolved, name

    # ── Absolute path mode ────────────────────────────────────────────
    if apath:
        resolved = Path(raw).resolve()
    else:
        # Default: relative to CWD
        resolved = (Path.cwd() / raw).resolve()

    name = resolved.name

    if not name:
        errors.fail(f"Could not determine repository name from path: {resolved}")

    # Validate that the *parent* directory exists (the repo dir itself
    # may be created later).  For absolute paths the parent must exist;
    # for relative paths CWD is always valid so this is a safety net.
    parent = resolved.parent
    if not parent.exists():
        errors.fail(f"Parent directory does not exist: {parent}")
    if parent.exists() and not parent.is_dir():
        errors.fail(f"Parent path is not a directory: {parent}")

    return resolved, name
