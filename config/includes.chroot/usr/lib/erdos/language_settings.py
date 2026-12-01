# SPDX-License-Identifier: MIT
"""Locale selection and explicit system setup; no daemon or extra libraries."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

SUPPORTED = Path('/usr/share/i18n/SUPPORTED')
SOURCES = Path('/usr/share/i18n/locales')
LOCALE_GEN = Path('/etc/locale.gen')
LOCALE_CONF = Path('/etc/locale.conf')
LEGACY_CONF = Path('/etc/default/locale')
RETENTION = Path('/etc/dpkg/dpkg.cfg.d/02-erdos-language')
PACKAGE_INFO = Path('/var/lib/dpkg/info')
FORMAT_KEYS = ('LC_TIME', 'LC_NUMERIC', 'LC_MONETARY', 'LC_MEASUREMENT', 'LC_PAPER',
               'LC_ADDRESS', 'LC_NAME', 'LC_TELEPHONE', 'LC_IDENTIFICATION')
SAFE_LOCALE = re.compile(r'[A-Za-z][A-Za-z0-9_@.\-]*\Z')


def catalog():
    choices = {'C.UTF-8': 'English (international)'}
    for line in SUPPORTED.read_text().splitlines():
        fields = line.split()
        if len(fields) != 2 or fields[1] != 'UTF-8' or not SAFE_LOCALE.fullmatch(fields[0]):
            continue
        name = fields[0]
        if name == 'C.UTF-8':
            continue
        source = name.split('.')[0] + ('@' + name.split('@', 1)[1] if '@' in name else '')
        path = SOURCES / source
        label = name.split('.')[0].replace('_', ' — ')
        if path.is_file():
            data = path.read_text(errors='replace')
            parts = []
            for key in ('language', 'territory'):
                match = re.search(r'^' + key + r'\s+"([^"\n]+)"', data, re.M)
                if match:
                    value = re.sub(r'<U([0-9A-Fa-f]{4,8})>',
                                   lambda m: chr(int(m[1], 16)), match[1])
                    parts.append(value)
            if parts:
                label = parts[0] + (' (' + parts[1] + ')' if len(parts) > 1 else '')
                if '@' in name:
                    label += ' — ' + name.split('@', 1)[1].replace('_', ' ').capitalize()
        if label in choices.values():
            label += ' — ' + name.split('.')[0]
        choices[name] = label
    return choices


def system_values():
    values = {}
    path = LOCALE_CONF if LOCALE_CONF.exists() else LEGACY_CONF
    if path.exists():
        for line in path.read_text().splitlines():
            key, _, value = line.partition('=')
            if key == 'LANG' or key.startswith('LC_'):
                values[key] = value.strip().strip('"\'')
    lang = values.get('LANG', 'en_US.UTF-8')
    return lang, values.get('LC_TIME', lang)


def validate(language, formats):
    available = catalog()
    if language not in available or formats not in available:
        raise ValueError('Choose a language and a region from the list.')


def call(*args):
    # Fixed C environment avoids inheriting stale or malformed locale overrides.
    env = {k: v for k, v in os.environ.items() if not k.startswith('LC_') and k not in ('LANGUAGE', 'I18NPATH', 'LOCPATH')}
    env['LANG'] = 'C.UTF-8'
    return subprocess.run(args, check=True, env=env)


def atomic_write(path, content):
    fd, temporary = tempfile.mkstemp(prefix='.' + path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(content)
            os.fchmod(stream.fileno(), 0o644)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def translation_rules(language):
    base = language.split('_', 1)[0].split('.', 1)[0].split('@', 1)[0]
    # Keep English fallback and both plain, regional and modifier directories.
    lines = ['# Selected by ErdOS Language & Region; English remains available.',
             'path-include=/usr/share/locale/locale.alias']
    for code in sorted({'en', base} - {'C'}):
        for suffix in ('', '/*', '_*', '@*'):
            lines.append('path-include=/usr/share/locale/' + code + suffix)
    return '\n'.join(lines) + '\n'


def apply_system(language, formats):
    validate(language, formats)
    old = LOCALE_GEN.read_text() if LOCALE_GEN.exists() else ''
    entries = {line.strip() for line in old.splitlines() if not line.lstrip().startswith('#')}
    additions = [name + ' UTF-8' for name in sorted({language, formats} - {'C.UTF-8'})
                 if name + ' UTF-8' not in entries]
    if additions:
        atomic_write(LOCALE_GEN, old.rstrip() + '\n' + '\n'.join(additions) + '\n')
    try:
        call('/usr/sbin/locale-gen', '--keep-existing')
        generated = subprocess.check_output(['/usr/bin/locale', '-a'], text=True)
        normalize = lambda name: name.lower().replace('utf-8', 'utf8')
        available = {normalize(name) for name in generated.splitlines()}
        if not all(normalize(name) in available for name in (language, formats)):
            raise RuntimeError('Locale generation failed; system language was not changed.')
    except Exception:
        atomic_write(LOCALE_GEN, old)
        raise
    messages = language.split('.')[0]
    if '@' in language:
        messages += '@' + language.split('@', 1)[1]
    fallback = messages + ':en' if messages != 'C' else 'C'
    values = ['LANG=' + language, 'LANGUAGE=' + fallback,
              *[key + '=' + formats for key in FORMAT_KEYS]]
    call('/usr/sbin/update-locale', '--reset', *values)
    # Debian 13 uses locale.conf; older installations/PAM may read default/locale.
    if LEGACY_CONF.resolve() != LOCALE_CONF.resolve():
        call('/usr/sbin/update-locale', '--locale-file=' + str(LEGACY_CONF), '--reset', *values)
    atomic_write(RETENTION, translation_rules(language))
    print('Language and regional formats saved for all users. Log out completely and sign in again.')
    print('Existing personal locale overrides take precedence. App translations may need installing separately.')


def install_translations():
    language, _ = system_values()
    validate(language, language)
    # Refresh rules even when restoring translations on an existing installation.
    atomic_write(RETENTION, translation_rules(language))
    base = language.split('_', 1)[0].split('.', 1)[0].split('@', 1)[0]
    if base in ('C', 'en'):
        print('English fallback translations are already retained.'); return
    # md5sums records survive path-exclude, unlike installed-file lists on some
    # dpkg versions. Read package metadata, never fetch or execute user commands.
    locale_path = re.compile(r'usr/share/locale/' + re.escape(base) + r'(?:[_@][^/]+)?/LC_MESSAGES/')
    packages = set()
    for metadata in PACKAGE_INFO.glob('*.md5sums'):
        if not any(len(fields := line.split(None, 1)) == 2 and locale_path.match(fields[1])
                   for line in metadata.read_text(errors='replace').splitlines()):
            continue
        package = metadata.name.removesuffix('.md5sums')
        if not re.fullmatch(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?', package):
            continue
        status = subprocess.run(['/usr/bin/dpkg-query', '-W', '-f=${db:Status-Status}', package],
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        if status.returncode == 0 and status.stdout == 'installed':
            packages.add(package)
    if not packages:
        print('No installed Debian packages list translations for this language.'); return
    print('Restoring selected-language translations by reinstalling these existing packages:')
    print(' '.join(sorted(packages)))
    print('Downloads can be much larger than the translation files. Review APT before confirming.')
    call('/usr/bin/apt-get', 'update')
    call('/usr/bin/apt-get', '--reinstall', '--no-remove', '--no-install-recommends', 'install', *sorted(packages))
    print('Debian app translations restored. Restart apps after logging in again.')
    print('Firefox language packs and extra fonts are separate; ErdOS labels currently remain English.')
