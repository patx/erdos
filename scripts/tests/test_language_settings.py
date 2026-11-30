#!/usr/bin/env python3
"""Failure safety at the system-configuration boundary, never host locale writes."""
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('language_settings', ROOT/'config/includes.chroot/usr/lib/erdos/language_settings.py')
languages = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(languages)


class LanguageSafety(unittest.TestCase):
    def test_generation_failure_preserves_system_defaults_and_existing_locales(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            supported = root/'SUPPORTED'; supported.write_text('fr_FR.UTF-8 UTF-8\nen_US.UTF-8 UTF-8\n')
            sources = root/'sources'; sources.mkdir()
            gen = root/'locale.gen'; gen.write_text('# administrator comment\nen_US.UTF-8 UTF-8\n')
            conf = root/'locale.conf'; conf.write_text('LANG=en_US.UTF-8\n')
            policy = root/'policy'; policy.write_text('# existing policy\n')
            with patch.multiple(languages, SUPPORTED=supported, SOURCES=sources,
                                LOCALE_GEN=gen, LOCALE_CONF=conf, RETENTION=policy):
                # locale-gen may itself return success after a localedef failure.
                for command_error, expected in ((subprocess.CalledProcessError(1, 'locale-gen'), subprocess.CalledProcessError),
                                                (None, RuntimeError)):
                    with self.subTest(failure=expected.__name__):
                        with patch.object(languages, 'call', side_effect=command_error), patch.object(
                                languages.subprocess, 'check_output', return_value='C.utf8\nen_US.utf8\n'):
                            with self.assertRaises(expected):
                                languages.apply_system('fr_FR.UTF-8', 'en_US.UTF-8')
                        self.assertEqual(gen.read_text(), '# administrator comment\nen_US.UTF-8 UTF-8\n')
                        self.assertEqual(conf.read_text(), 'LANG=en_US.UTF-8\n')
                        self.assertEqual(policy.read_text(), '# existing policy\n')
                with patch.object(languages, 'call') as command:
                    with self.assertRaises(ValueError):
                        languages.apply_system('fr_FR.UTF-8; touch bad', 'en_US.UTF-8')
                    command.assert_not_called()
                self.assertEqual(gen.read_text(), '# administrator comment\nen_US.UTF-8 UTF-8\n')


if __name__ == '__main__':
    unittest.main(verbosity=2)
