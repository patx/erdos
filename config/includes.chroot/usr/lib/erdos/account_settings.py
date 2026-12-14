# SPDX-License-Identifier: MIT
"""Local interactive accounts only. Never handle password text in Settings."""
from dataclasses import dataclass
import grp
import os
from pathlib import Path
import pwd
import re


@dataclass(frozen=True)
class Account:
    name: str
    uid: int
    admin: bool


def accounts():
    # Restrict management to local logins with a conventional home directory.
    sudo = grp.getgrnam('sudo')
    result = {}
    for line in Path('/etc/passwd').read_text(errors='replace').splitlines():
        name, _, uid, gid, _, home, shell = line.split(':')
        if (1000 <= int(uid) < 60000 and home == '/home/' + name
                and Path(shell).name not in ('nologin', 'false')
                and re.fullmatch('[a-z_][a-z0-9_-]{0,31}', name)):
            result[name] = Account(name, int(uid), name in sudo.gr_mem or int(gid) == sudo.gr_gid)
    return result


def validate(action, name, uid):
    if action not in ('create', 'grant', 'revoke', 'remove'):
        raise ValueError('Unknown account operation.')
    if not re.fullmatch('[a-z_][a-z0-9_-]{0,31}', name):
        raise ValueError('Use a lowercase username with up to 32 letters, digits, underscores or hyphens. Start with a letter or underscore.')
    if action == 'create':
        if uid != 'new':
            raise ValueError('Expected a new account.')
    elif not re.fullmatch('[1-9][0-9]{3,4}', uid):
        raise ValueError('Invalid account ID.')


def check_change(action, name, uid, caller):
    validate(action, name, uid)
    users = accounts()
    if not any(user.uid == caller and user.admin for user in users.values()):
        raise ValueError('Sign in as a local administrator to manage other accounts.')
    if action == 'create':
        if os.path.lexists('/home/' + name):
            raise ValueError('That home folder already exists. Choose another username.')
        try:
            pwd.getpwnam(name)
        except KeyError:
            return
        raise ValueError('That username already exists.')
    target = users.get(name)
    if not target or str(target.uid) != uid or pwd.getpwnam(name).pw_uid != target.uid:
        raise ValueError('The account changed. Refresh the list and try again.')
    if target.uid == caller:
        raise ValueError('You cannot remove your own account or change your own access.')
    # The calling administrator must remain a separate member of sudo.
    if (action == 'grant' and target.admin) or (action == 'revoke' and not target.admin):
        raise ValueError('Administrator access changed. Refresh the list and try again.')
