# SPDX-License-Identifier: MIT
"""Explicit lid and charge policies; logind and hardware enforce the settings."""
import configparser
import json
import re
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


# Kernel charge thresholds are optional and are enforced by hardware/firmware.

POWER_SUPPLIES = Path('/sys/class/power_supply')
CHARGE_FILE = Path('/etc/erdos/charge-limits.json')
BATTERY_NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,63}\Z')


def validate_charge(name, *states):
    if not isinstance(name, str) or not BATTERY_NAME.fullmatch(name) or name in ('.', '..'):
        raise ValueError('Choose a supported battery from Power settings.')
    if states and (len(states) != 1 or states[0] not in ('on', 'off')):
        raise ValueError('Choose whether the 80% charge limit is on or off.')


def charge_policy():
    if CHARGE_FILE.is_symlink():
        raise ValueError('The charge-limit configuration is a symbolic link; manage it manually.')
    if not CHARGE_FILE.exists():
        return {}
    policy = json.loads(CHARGE_FILE.read_text())
    if not isinstance(policy, dict):
        raise ValueError('Invalid charge-limit configuration.')
    for name, record in policy.items():
        validate_charge(name)
        if not isinstance(record, dict) or set(record) != {'original_end', 'original_start', 'start'}:
            raise ValueError('Invalid saved charge settings.')
        for key, value in record.items():
            if value is None and key != 'original_end': continue
            if type(value) is not int or not 0 <= value <= 100:
                raise ValueError('Invalid saved charge threshold.')
    return policy


def _threshold(device, kind):
    path = device / ('charge_control_' + kind + '_threshold')
    if kind == 'start' and not path.exists(): return None
    value = int(path.read_text().strip())
    if not 0 <= value <= 100: raise ValueError('Battery reported an invalid charge threshold.')
    return value


def _battery(name):
    validate_charge(name)
    device = POWER_SUPPLIES / name
    if (device/'type').read_text().strip() != 'Battery':
        raise ValueError('This device is not a battery.')
    end = device/'charge_control_end_threshold'
    if not end.is_file() or not end.stat().st_mode & 0o222:
        raise ValueError('This battery does not support setting a charge limit.')
    _threshold(device, 'end')
    return device


def charge_batteries():
    policy = charge_policy()
    result = []
    for device in sorted(POWER_SUPPLIES.glob('*')):
        try:
            _battery(device.name)
            result.append(dict(name=device.name, current=_threshold(device, 'end'), enabled=device.name in policy))
        except (OSError, ValueError):
            continue
    return result


def _set_thresholds(device, end, start):
    def write(kind, value):
        if value is not None and _threshold(device, kind) != value:
            (device/('charge_control_' + kind + '_threshold')).write_text(str(value) + '\n')
    # Some drivers require the start threshold to stay below the stop threshold.
    if start is not None and start > _threshold(device, 'end'):
        write('end', end); write('start', start)
    else:
        write('start', start); write('end', end)
    actual = _threshold(device, 'end')
    if actual != end or start is not None and _threshold(device, 'start') != start:
        raise RuntimeError(f'The battery did not accept the requested charge settings (reported limit: {actual}%).')


def _save_charge_policy(policy):
    if not policy:
        CHARGE_FILE.unlink(missing_ok=True)
        return
    CHARGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.charge-limits-', dir=CHARGE_FILE.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(json.dumps(policy, indent=2) + '\n')
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, CHARGE_FILE)
    finally:
        Path(temporary).unlink(missing_ok=True)


def set_charge_limit(name, enabled):
    validate_charge(name, enabled)
    policy = charge_policy()
    device = _battery(name)
    previous = (_threshold(device, 'end'), _threshold(device, 'start'))
    if enabled == 'on':
        if name not in policy:
            start = previous[1]
            policy[name] = dict(original_end=previous[0], original_start=start,
                                start=75 if start is not None and start >= 80 else start)
        desired = (80, policy[name]['start'])
    else:
        record = policy.pop(name, None)
        if record is None: return 'No ErdOS charge limit was configured for this battery.'
        desired = (record['original_end'], record['original_start'])
    try:
        _set_thresholds(device, *desired)
        _save_charge_policy(policy)
    except Exception as failure:
        try: _set_thresholds(device, *previous)
        except Exception as rollback:
            raise RuntimeError(f'{failure} Could not restore the previous thresholds: {rollback}') from failure
        raise
    return (f'{name}: charging limited to 80%, saved for future boots.' if enabled == 'on' else
            f'{name}: previous charge settings restored ({desired[0]}%); ErdOS limit removed.')


def restore_charge_limit(name):
    validate_charge(name)
    record = charge_policy().get(name)
    if record is not None:
        device = _battery(name)
        _set_thresholds(device, 80, record['start'])
