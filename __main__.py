"""Allow running as `python -m naissance`."""

from naissance.cli import parse_args
from naissance.core import run

run(parse_args())
