#!/usr/bin/env python3
"""Run the installer log filter against a private copy of a debconf database."""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

HOOK = Path(__file__).resolve().parents[2] / 'config/includes.installer/usr/lib/finish-install.d/95erdos-installer-help'
BASE = """Name: example
Type: select
Choices-C: one, two
Choices: One, Two
Description: Choose one
Extended_description: Help
"""
FRENCH = """Choices-fr.UTF-8: Un, Deux
Description-fr: Choisir
Extended_description-fr: Aide
 suite
"""
OTHER = """Description-de: Auswahl
Extended_description-de: Hilfe
 Fortsetzung
Choices-de: Eins, Zwei
"""
END = """Owners: example

Name: next
Description-en: Next
"""


class InstallerArchive(unittest.TestCase):
    def filter(self, languages):
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / 'templates.dat'
            archive.write_text(BASE + FRENCH + OTHER + END)
            script = HOOK.read_text().replace('/target/var/log/installer/cdebconf/templates.dat', str(archive))
            script = script.replace('. /usr/share/debconf/confmodule', 'db_get() { RET=$LANGUAGES; }')
            subprocess.run(['sh', '-s'], input=script, text=True, check=True,
                           env={**os.environ, 'LANGUAGES': languages})
            return archive.read_text()

    def test_selected_language_and_canonical_values(self):
        self.assertEqual(self.filter('fr_CA:fr:en'), BASE + FRENCH + END)
        self.assertEqual(self.filter('en'), BASE + END)

    def test_unknown_language_preserves_archive(self):
        self.assertEqual(self.filter(''), BASE + FRENCH + OTHER + END)


if __name__ == '__main__':
    unittest.main()
