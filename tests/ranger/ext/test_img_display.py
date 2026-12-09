"""Regression checks for automatic image previews."""

from __future__ import absolute_import


from ranger.ext.img_display import ANSIImageDisplayer, KittyImageDisplayer, get_image_displayer


def test_auto_uses_kitty_direct_in_yhwh(monkeypatch):
    monkeypatch.setenv('TERM_PROGRAM', 'yhwh-kitty-graphics')
    monkeypatch.setenv('TERM', 'xterm-256color')
    monkeypatch.delenv('TMUX', raising=False)
    image_displayer = get_image_displayer('auto')
    assert isinstance(image_displayer, KittyImageDisplayer)
    assert image_displayer.direct

    monkeypatch.setenv('TERM', 'tmux-256color')
    assert isinstance(get_image_displayer('auto'), ANSIImageDisplayer)


def test_kitty_upload_sends_image_parameters_once():
    # Repeating a=T on a continuation restarts the upload in some terminals.
    displayer = KittyImageDisplayer()
    parameters = {'a': 'T', 'f': 100}
    # pylint: disable=protected-access
    packets = list(displayer._format_cmd_str(parameters, payload=b'abcdefgh', max_slice_len=3))
    assert packets == [b'a=T,f=100,m=1;abc', b'm=1;def', b'm=0;gh']
