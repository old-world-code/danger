"""Regression checks for automatic image previews."""

from __future__ import absolute_import

import base64
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

from PIL import Image
import pytest

from ranger.ext import img_display
from ranger.ext import media

from ranger.ext.img_display import ANSIImageDisplayer, KittyImageDisplayer, get_image_displayer


@pytest.mark.parametrize(('term', 'program'), [
    ('xterm-kitty', ''),
    ('xterm-256color', 'yhwh-kitty-graphics'),
    ('xterm-ghostty', ''),
    ('xterm-256color', 'ghostty'),
])
def test_auto_uses_direct_kitty_graphics(monkeypatch, term, program):
    monkeypatch.setenv('TERM', term)
    monkeypatch.setenv('TERM_PROGRAM', program)
    monkeypatch.delenv('TMUX', raising=False)
    monkeypatch.delenv('STY', raising=False)
    image_displayer = get_image_displayer('auto')
    assert isinstance(image_displayer, KittyImageDisplayer)
    assert image_displayer.direct


@pytest.mark.parametrize(('term', 'tmux'), [
    ('tmux-256color', ''),
    ('screen-256color', ''),
    ('xterm-ghostty', '/tmp/tmux-test/default,123,0'),
])
def test_auto_uses_ansi_in_multiplexers(monkeypatch, term, tmux):
    monkeypatch.setenv('TERM', term)
    monkeypatch.setenv('TERM_PROGRAM', 'ghostty')
    monkeypatch.setenv('TMUX', tmux)
    assert isinstance(get_image_displayer('auto'), ANSIImageDisplayer)


def test_kitty_upload_sends_image_parameters_once():
    # Repeating a=T on a continuation restarts the upload in some terminals.
    displayer = KittyImageDisplayer()
    parameters = {'a': 'T', 'f': 100}
    # pylint: disable=protected-access
    packets = list(displayer._format_cmd_str(parameters, payload=b'abcdefgh', max_slice_len=3))
    assert packets == [b'a=T,f=100,m=1;abc', b'm=1;def', b'm=0;gh']


@contextmanager
def _no_cursor_move(*_position):
    yield


@pytest.mark.parametrize(('source_size', 'preview_size'), [
    ((7, 2), (80, 23)),
    ((4, 21), (16, 84)),
    ((1, 500), (1, 84)),
])
def test_kitty_preview_sends_a_fitted_bitmap(monkeypatch, tmp_path, source_size, preview_size):
    monkeypatch.setenv('TERM', 'xterm-kitty')
    monkeypatch.delenv('TMUX', raising=False)
    monkeypatch.delenv('STY', raising=False)
    monkeypatch.delenv('YHWH_PTY_GRAPHICS', raising=False)
    monkeypatch.setattr(img_display, 'get_font_dimensions', lambda: (8, 14))
    monkeypatch.setattr(img_display, 'temporarily_moved_cursor', _no_cursor_move)

    path = tmp_path / 'image.png'
    Image.new('RGB', source_size).save(path)
    displayer = get_image_displayer('auto')
    packets = []
    monkeypatch.setattr(displayer, '_write', packets.append)
    displayer.draw(path, 0, 0, 10, 6)

    options = packets[0].split(b';', 1)[0].split(b',')
    assert all(not option.startswith((b'c=', b'r=')) for option in options)
    data = base64.b64decode(b''.join(packet.split(b';', 1)[1] for packet in packets))
    with Image.open(BytesIO(data)) as preview:
        assert preview.size == preview_size


def test_shdi_preview_sends_pixels_at_the_pty_cell_size(monkeypatch, tmp_path):
    monkeypatch.setenv('TERM', 'xterm-256color')
    monkeypatch.setenv('TERM_PROGRAM', 'shdi')
    monkeypatch.setenv('YHWH_PTY_GRAPHICS', 'rgb')
    monkeypatch.delenv('TMUX', raising=False)
    monkeypatch.delenv('STY', raising=False)
    monkeypatch.setattr(img_display, 'get_font_dimensions', lambda: (10, 20))
    monkeypatch.setattr(img_display, 'temporarily_moved_cursor', _no_cursor_move)
    path = tmp_path / 'preview.png'
    Image.new('RGBA', (2, 1), (64, 128, 255, 255)).save(path)
    displayer = get_image_displayer('auto')
    packets = []
    monkeypatch.setattr(displayer, '_write', packets.append)
    displayer.draw(path, 2, 3, 3, 3)

    header = packets[0].split(b';', 1)[0]
    data = b''.join(packet.split(b';', 1)[1] for packet in packets)
    assert {b'f=32', b's=30', b'v=15'} <= set(header.split(b','))
    assert base64.b64decode(data) == bytes((64, 128, 255, 255)) * (30 * 15)


@pytest.mark.parametrize('key', ['q', 'ESC'])
def test_console_media_player_propagates_q(monkeypatch, key):
    monkeypatch.setattr(media, 'linux_console', lambda: True)
    files = ['first clip.mp4', 'eclipse.jpg']

    def execute(command):
        config = next(arg.split('=', 1)[1] for arg in command if arg.startswith('--input-conf='))
        assert '--vo=drm' in command
        assert command[-3:] == ['--', *files]
        bindings = dict(line.split(' ', 1) for line in Path(config).read_text().splitlines())
        selected = bindings[key].split()
        return SimpleNamespace(returncode=int(selected[1]) if len(selected) > 1 else 0)

    def quit_danger():
        raise SystemExit

    fm = SimpleNamespace(execute_command=execute, exit=quit_danger)
    if key == 'q':
        with pytest.raises(SystemExit):
            media.play_media(fm, 'danger-media', files, '')
    else:
        assert media.play_media(fm, 'danger-media', files, '')


@pytest.mark.parametrize('colors', [8, 0])
def test_ansi_preview_accounts_for_terminal_cell_shape(monkeypatch, tmp_path, capsys, colors):
    monkeypatch.delenv('COLORTERM', raising=False)
    monkeypatch.setattr(img_display.curses, 'tigetnum', lambda _capability: colors)
    monkeypatch.setattr(img_display, 'get_font_dimensions', lambda: (9, 24))
    monkeypatch.setattr(img_display, 'temporarily_moved_cursor', _no_cursor_move)
    positions = []
    monkeypatch.setattr(img_display, 'move_cur', lambda y, x: positions.append((y, x)))

    path = tmp_path / 'square.png'
    Image.new('RGB', (1, 1), 'white').save(path)
    ANSIImageDisplayer().draw(path, 0, 0, 8, 8)

    assert positions == [(0, 0), (1, 0), (2, 0)]
    character = '\u2580' if colors else '@'
    assert capsys.readouterr().out.count(character) == 24
