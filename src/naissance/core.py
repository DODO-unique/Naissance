"""
core.py — Main orchestrator for naissance.

Executes the full repo-genesis workflow with ZERO interactive prompts.
All decisions are driven by defaults.yml.
"""

import enum
from pathlib import Path

from importlib import resources
import yaml

from naissance import errors
from naissance import git_ops
from naissance import path_resolver


# ── Directory state enum ──────────────────────────────────────────────

class DirState(enum.Enum):
    NOT_EXISTS = "not_exists"
    EMPTY = "empty"
    NON_EMPTY = "non_empty"
    GIT_INITIALIZED = "git_initialized"


def _detect_state(path: Path) -> DirState:
    """Detect the current state of the target directory."""
    if not path.exists():
        return DirState.NOT_EXISTS

    if not path.is_dir():
        errors.fail(f"Path exists but is not a directory: {path}")

    # Check for .git/ first — a git repo is always "non-empty" but
    # we treat it as its own state.
    if (path / ".git").is_dir():
        return DirState.GIT_INITIALIZED

    # Check if directory is truly empty
    children = list(path.iterdir())
    if not children:
        return DirState.EMPTY

    return DirState.NON_EMPTY


# ── Defaults loader ──────────────────────────────────────────────────

def _load_defaults() -> dict:
    """Load defaults.yml from the package directory."""
    project_root = resources.files("naissance")
    defaults_path = project_root.joinpath("defaults", "defaults.yml") 

    if not defaults_path.exists():
        errors.fail(f"defaults.yml not found at: {defaults_path}")

    try:
        with open(defaults_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except yaml.YAMLError as exc:
        errors.fail(f"Failed to parse defaults.yml: {exc}")

    return data or {}


# ── Scaffold helpers ─────────────────────────────────────────────────

def _create_scaffold(path: Path, defaults: dict) -> list[str]:
    """
    Create README.md and .gitignore based on defaults.
    Returns list of created filenames (for staging).
    """
    created: list[str] = []

    if defaults.get("create_readme", True):
        readme = path / "README.md"
        if not readme.exists():
            readme.write_text("", encoding="utf-8")
            errors.success("README.md")
            created.append("README.md")
        else:
            errors.warn("README.md already exists, skipping")

    if defaults.get("create_gitignore", True):
        gitignore = path / ".gitignore"
        if not gitignore.exists():
            gitignore.write_text("", encoding="utf-8")
            errors.success(".gitignore")
            created.append(".gitignore")
        else:
            errors.warn(".gitignore already exists, skipping")

    return created


# ── State handlers ────────────────────────────────────────────────────

def _handle_not_exists(
    path: Path,
    repo_name: str,
    visibility: str,
    defaults: dict,
) -> None:
    """Directory doesn't exist → create it, clone remote into it."""
    path.mkdir(parents=True, exist_ok=True)
    errors.success(f"Directory created: {path}")

    # Create remote and clone into the directory.
    # gh repo create <name> --clone creates ./<name> in the parent dir,
    # so we need the parent, and the folder name must match repo_name.
    git_ops.gh_repo_create_clone(
        repo_name,
        visibility=visibility,
        clone_into=path,
    )

    # Scaffold files inside the now-cloned repo
    created = _create_scaffold(path, defaults)

    if created:
        git_ops.git_add(path, *created)
        git_ops.git_commit(path, defaults.get("initial_commit_message", "initial commit"))
        branch = git_ops.git_branch_current(path, defaults.get("default_branch", "main"))
        git_ops.git_push(path, branch)


def _handle_empty(
    path: Path,
    repo_name: str,
    visibility: str,
    defaults: dict,
) -> None:
    """Directory exists but is empty → clone remote into it."""
    # gh repo create --clone will try to create the subdir, but it
    # already exists (empty). We init locally instead, then use --source.
    git_ops.git_init(path)

    # Create remote from the local source
    created = _create_scaffold(path, defaults)
    if created:
        git_ops.git_add(path, *created)
        git_ops.git_commit(path, defaults.get("initial_commit_message", "initial commit"))

    git_ops.gh_repo_create_source(
        path,
        repo_name,
        visibility=visibility,
        push=True,
    )


def _handle_non_empty(
    path: Path,
    repo_name: str,
    visibility: str,
    defaults: dict,
) -> None:
    """Directory has files but no .git → init, scaffold, push."""
    git_ops.git_init(path)

    _create_scaffold(path, defaults)

    # Stage everything
    git_ops.git_add(path, ".")
    git_ops.git_commit(path, defaults.get("initial_commit_message", "initial commit"))

    git_ops.gh_repo_create_source(
        path,
        repo_name,
        visibility=visibility,
        push=True,
    )


def _handle_git_initialized(
    path: Path,
    repo_name: str,
    visibility: str,
    defaults: dict,
) -> None:
    """Directory already has .git → just link remote."""
    errors.info("Git already initialized")

    if git_ops.git_has_remote(path):
        errors.fail("Repository already has a remote origin configured")

    git_ops.gh_repo_create_source(
        path,
        repo_name,
        visibility=visibility,
        push=True,
    )


# ── Handler dispatch ─────────────────────────────────────────────────

_HANDLERS = {
    DirState.NOT_EXISTS: _handle_not_exists,
    DirState.EMPTY: _handle_empty,
    DirState.NON_EMPTY: _handle_non_empty,
    DirState.GIT_INITIALIZED: _handle_git_initialized,
}


# ── Main entry ────────────────────────────────────────────────────────

def run(args) -> None:
    """
    Execute the full repository genesis workflow.

    Parameters
    ----------
    args : argparse.Namespace
        Parsed CLI arguments (repo_name, apath, public).
    """
    errors.header()
    print("  Birthing repository...\n")

    # ── Load configuration ────────────────────────────────────────────
    defaults = _load_defaults()

    # ── Preflight checks ──────────────────────────────────────────────
    errors.require_tool("git")
    errors.success("git found")

    errors.require_tool("gh", friendly="GitHub CLI (gh)")
    errors.require_gh_auth()
    errors.success("gh authenticated")

    # ── Resolve path ──────────────────────────────────────────────────
    resolved_path, repo_name = path_resolver.resolve(
        args.repo_name,
        apath=args.apath,
    )

    # --name overrides the directory-derived repo name
    if args.name:
        repo_name = args.name.strip()

    errors.success(f"Path resolved: {resolved_path}")

    # ── Determine visibility ──────────────────────────────────────────
    if args.public:
        visibility = "public"
    else:
        visibility = defaults.get("visibility", "private")

    # ── Check if remote already exists ────────────────────────────────
    if git_ops.gh_repo_exists(repo_name):
        errors.fail(f"Remote repository already exists: {repo_name}")

    # ── Detect directory state ────────────────────────────────────────
    state = _detect_state(resolved_path)
    errors.info(f"Directory state: {state.value}")

    # ── Dispatch to the appropriate handler ───────────────────────────
    handler = _HANDLERS[state]
    handler(resolved_path, repo_name, visibility, defaults)

    # ── Done ──────────────────────────────────────────────────────────
    errors.banner(repo_name)
