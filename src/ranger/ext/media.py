"""Run console graphics and foreground media for Danger."""

import os
import re
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile

import ranger
from ranger.ext.img_display import direct_kitty_supported


QUIT_DANGER = 42
CONSOLE_UNAVAILABLE = 125


def linux_console():
    if not sys.platform.startswith('linux'):
        return False
    try:
        return bool(re.fullmatch(r'/dev/tty[1-9][0-9]?', os.ttyname(sys.stdin.fileno())))
    except (AttributeError, OSError, ValueError):
        return False


def run_on_console(arguments):
    """Host Danger in Shdi's pixel terminal on a numbered Linux console."""
    if not linux_console() or not sys.stdout.isatty():
        return None
    shdi = shutil.which('shdi') or shutil.which('yhwh-shdi')
    if not shdi:
        return None
    try:
        help_text = subprocess.run([shdi, '--help'], stdout=subprocess.PIPE, check=False,
                                   timeout=3).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    if b'terminal -- COMMAND' not in help_text:
        return None

    python_paths = [os.path.dirname(ranger.RANGERDIR)]
    if 'PYTHONPATH' in os.environ:
        python_paths.append(os.environ['PYTHONPATH'])
    environment = dict(os.environ, PYTHONPATH=os.pathsep.join(python_paths))
    child = [sys.executable, '-m', 'danger', *arguments]
    try:
        status = subprocess.call([shdi, 'terminal', '--', *child], env=environment)
    except OSError:
        return None
    return None if status == CONSOLE_UNAVAILABLE else status


def play_media(fm, label, files, flags):
    """Give mpv the foreground and carry its quit action back to Danger."""
    if label != 'danger-media' or flags:
        return False
    if linux_console():
        display = ['--vo=drm']
    elif direct_kitty_supported():
        display = ['--vo=kitty', '--vo-kitty-use-shm=no', '--profile=sw-fast']
    elif os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'):
        display = ['--fs']
    else:
        display = ['--vo=tct', '--vo-tct-256=yes']

    with NamedTemporaryFile(mode='w', prefix='danger-mpv-', encoding='utf-8') as keys:
        keys.write('q quit {0}\nESC quit\n'.format(QUIT_DANGER))
        keys.flush()
        process = fm.execute_command([
            'mpv', '--no-config', '--no-load-scripts', '--no-autoload-files',
            '--really-quiet', '--image-display-duration=inf', '--input-conf=' + keys.name,
            *display, '--', *files,
        ])
    if process and process.returncode == QUIT_DANGER:
        fm.exit()
    if not process or process.returncode:
        fm.notify("Could not play the selected media with mpv.", bad=True)
    return True
