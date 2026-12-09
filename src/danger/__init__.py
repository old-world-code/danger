# This file is part of Danger, the console file manager.
# License: GNU GPL version 3, see the file "AUTHORS" for details.

"""The Danger command-line entry point."""

import sys


def main():
    """Start Danger, honoring --clean before importing the file manager."""
    args = sys.argv[1:]
    if '--' in args:
        args = args[:args.index('--')]
    sys.dont_write_bytecode = '-c' in args or '--clean' in args

    import ranger  # pylint: disable=import-outside-toplevel
    return ranger.main()
