# Danger

Danger is the `danger` command installed by the `philes` distribution on PyPI.
Run `make check` before releasing with `make push-prod`. Reinstall `philes`
from PyPI and check `danger --version` after publishing.

Keep image previews in the `auto` setting. Terminals with a known Kitty
graphics implementation use the same PNG renderer. Recognize Ghostty by
`TERM=xterm-ghostty` or `TERM_PROGRAM=ghostty` when it uses a different
terminfo entry. Use character cells by default inside tmux and screen.
Verify a detailed PNG in Ghostty, move to a text file, and resize the preview.

On numbered Linux consoles, use Shdi's `terminal --` command to host the
ordinary Danger interface through DRM/KMS. Use direct RGB/RGBA transfers
when the child PTY advertises `YHWH_PTY_GRAPHICS=rgb`. Test the PNG, JPEG,
and MP4 in Root's `img/` on a real virtual console. A foreground media
session carries `q` back to Danger as a quit request. Esc returns to the
browser and a natural end of playback resumes browsing.
