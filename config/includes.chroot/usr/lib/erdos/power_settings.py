# SPDX-License-Identifier: MIT
"""Explicit lid policy overrides; systemd-logind remains the power manager."""
import configparser
import os
from pathlib import Path
import tempfile

LID_FILE = Path('/etc/systemd/logind.conf.d/90-erdos-lid.conf')
MARKER = '# Managed by ErdOS Settings: laptop lid behavior.\n'
LID_KEYS = ('HandleLidSwitch', 'HandleLidSwitchExternalPower', 'HandleLidSwitchDocked')
LID_ACTIONS = ('default', 'suspend', 'ignore')


def validate_lid(values):
    if len(values) != 3 or any(value not in LID_ACTIONS for value in values):
        raise ValueError('Choose System default, Sleep or Do nothing for each lid setting.')


def lid_values():
    if not LID_FILE.exists():
        return ('default',) * 3
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    parser.read(LID_FILE)
    values = tuple(parser.get('Login', key, fallback='default') for key in LID_KEYS)
    validate_lid(values)
    return values


def save_lid(values):
    validate_lid(values)
    if LID_FILE.is_symlink():
        raise ValueError('The ErdOS lid configuration is a symbolic link. Keep it managed manually.')
    if LID_FILE.exists():
        source = LID_FILE.read_text()
        if not source.startswith(MARKER):
            raise ValueError('The lid configuration was edited outside Settings. Keep it managed manually or move it aside first.')
        parser = configparser.ConfigParser(interpolation=None)
        parser.optionxform = str
        parser.read_string(source)
        if parser.defaults() or set(parser.sections()) != {'Login'} or set(parser['Login']) - set(LID_KEYS):
            raise ValueError('The lid configuration contains other settings. Move those to a separate logind configuration file first.')
    settings = [key + '=' + value for key, value in zip(LID_KEYS, values) if value != 'default']
    if not settings:
        LID_FILE.unlink(missing_ok=True)
        return
    LID_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.erdos-lid-', dir=LID_FILE.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(MARKER + '[Login]\n' + '\n'.join(settings) + '\n')
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, LID_FILE)
    finally:
        Path(temporary).unlink(missing_ok=True)
