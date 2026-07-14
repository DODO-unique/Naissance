"""
cli.py — Argument parsing for naissance.

Usage:
    naissance <repo_name>                 # CWD-relative (default)
    naissance <absolute_path> --apath     # Absolute path
    naissance .                           # CWD, folder name = repo name
    naissance <repo_name> --public        # Override visibility
"""

import argparse

from naissance import __version__


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """
    Parse command-line arguments and return a Namespace.

    Parameters
    ----------
    argv : list[str] | None
        Explicit argument list (for testing).  Defaults to sys.argv[1:].
    """
    parser = argparse.ArgumentParser(
        prog="naissance",
        description="Git Repository Genesis — create local + remote repos in one shot.",
    )

    parser.add_argument(
        "repo_name",
        help=(
            'Name (or path) of the repository to create. '
            'Resolved relative to CWD by default. '
            'Use "." for current directory. '
            'Use --apath for absolute paths.'
        ),
    )

    parser.add_argument(
        "--apath",
        action="store_true",
        default=False,
        help="Treat repo_name as an absolute path.",
    )

    parser.add_argument(
        "--name",
        default=None,
        help="Explicit name for the remote repository (overrides directory name).",
    )

    parser.add_argument(
        "--public",
        action="store_true",
        default=False,
        help="Create the remote repository as public (default: private).",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"naissance {__version__}",
    )

    return parser.parse_args(argv)
