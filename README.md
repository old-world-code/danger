# Danger

Danger is The Third Mountain's fork of [Ranger](https://github.com/ranger/ranger),
the terminal file manager with Vim keybindings. Its default three-column view
shows the parent directory, the current directory, and a preview of the selected
item.

## Install

Use Python 3.8 or later with curses. Install into an isolated environment with
[pipx](https://pipx.pypa.io/):

```sh
pipx install philes
danger
```

For an editable install from a checkout, activate a Python virtual environment
and run `make develop`. Use `make uninstall` in the same environment to remove
it. The distribution is named `philes` and installs the `danger` and
`rifle` commands. Danger and Ranger share the `ranger` Python package name,
so install each in its own environment.

To run directly from the checkout, use `./danger.py` with Pillow installed.

## Use

Move with the arrow keys or `h`, `j`, `k`, and `l`. Press Enter to open a file
or `q` to quit.

- **Image previews** appear in the right pane. Danger uses direct Kitty graphics
  in Kitty and the YHWH terminal, and renders into character cells in other
  terminals. Press `zi` to toggle previews. Change `preview_images_method` in
  `rc.conf` to select another backend, such as `sixel` or `ueberzug`.
- **Video playback** uses [Vision](https://github.com/the-third-mountain/vision)
  when it is on `PATH` and Danger detects X11, a Linux virtual console, or a
  YHWH Shaddai console. Press Enter or use `:open_with vision`. Press `q`
  in Vision to return to Danger.

User configuration lives in `~/.config/danger` by default. Run
`danger --copy-config=rc` or `danger --copy-config=rifle` to copy the
[settings](src/ranger/config/rc.conf) or [opener rules](src/ranger/config/rifle.conf).
See [the manual](doc/danger.pod) for options, keybindings, and optional preview
dependencies.

## License

Danger keeps Ranger's GNU GPL version 3 [license](LICENSE). See [AUTHORS](AUTHORS)
for the upstream contributors.
