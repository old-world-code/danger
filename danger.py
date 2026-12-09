#!/usr/bin/env python3
# This file is part of ranger, the console file manager.  (coding: utf-8)
# License: GNU GPL version 3, see the file "AUTHORS" for details.

# =====================
# This embedded bash script can be executed by sourcing this file.
# It will cd to Danger's last location after you exit it.
# The first argument specifies the launcher, which defaults to "danger".
# The other arguments are passed to Danger.
"""":
temp_file="$(mktemp -t "danger_cd.XXXXXXXXXX")"
danger="${1:-danger}"
if [ -n "${1:-}" ]; then
    shift
fi
"$danger" --choosedir="$temp_file" -- "${@:-$PWD}"
return_value="$?"
if chosen_dir="$(cat -- "$temp_file")" && [ -n "$chosen_dir" ] && [ "$chosen_dir" != "$PWD" ]; then
    cd -- "$chosen_dir"
fi
rm -f -- "$temp_file"
return "$return_value"
"""

from __future__ import (absolute_import, division, print_function)

import os.path
import sys


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), 'src'))
    from danger import main  # pylint: disable=import-outside-toplevel

    sys.exit(main())
