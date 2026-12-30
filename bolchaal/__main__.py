"""Allow `python -m bolchaal ...` as well as the `bolchaal` command."""
from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
