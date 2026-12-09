# This file is part of Danger, the console file manager.
# License: GNU GPL version 3, see the file "AUTHORS" for details.

"""Run Danger with python -m danger."""

import sys

from danger import main


if __name__ == '__main__':
    sys.exit(main())
