from __future__ import absolute_import

from types import SimpleNamespace

from ranger.gui import ui


class Settings(object):  # pylint: disable=too-few-public-methods
    update_tmux_title = True


class FileManager(object):  # pylint: disable=too-few-public-methods
    def __init__(self):
        self.notifications = []

    def notify(self, message, bad=False):
        self.notifications.append((message, bad))


def test_enter_from_a_console_pty_uses_the_return_binding():
    interface = ui.UI(fm=SimpleNamespace(input_is_blocked=lambda: False))
    interface.win = SimpleNamespace(getch=lambda: ord('\r'))
    interface.settings = SimpleNamespace(flushinput=False)
    keys = []
    interface.handle_key = keys.append
    interface.handle_input()
    assert keys == [ord('\n')]


def test_handle_multiplexer_missing_screen_executable(monkeypatch):
    monkeypatch.setattr(ui, '_in_tmux', lambda: False)
    monkeypatch.setattr(ui, '_in_screen', lambda: True)

    def missing_screen(*args, **kwargs):
        raise OSError(2, 'No such file or directory')

    monkeypatch.setattr(ui, 'check_output', missing_screen)

    file_manager = FileManager()
    user_interface = ui.UI(fm=file_manager)
    user_interface.settings = Settings()

    user_interface.handle_multiplexer()

    assert file_manager.notifications == [(
        "Couldn't access previous multiplexer window name, "
        "won't be able to restore.",
        False,
    )]
