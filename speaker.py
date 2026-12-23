"""Entry point for the standalone .exe."""
import sys

from btspeaker.__main__ import main

if __name__ == "__main__":
    code = main()
    if code and sys.stdin and sys.stdin.isatty():
        input("Press Enter to close.")  # keep a double-clicked window readable
    sys.exit(code)
