"""
main.py — Thin wrapper so `python main.py <args>` still works.
"""

from naissance.cli import parse_args
from naissance.core import run


def main():
    run(parse_args())


if __name__ == "__main__":
    main()
