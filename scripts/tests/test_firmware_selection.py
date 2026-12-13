"""Exercise the installer with synthetic sysfs trees, never host package state."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / 'config/includes.installer/usr/lib'
spec = importlib.util.spec_from_file_location('firmware', LIB / 'erdos/firmware.py')
fw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fw)


class FirmwareSelection(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.bus = Path(temp.name)
        self.modules = self.bus / 'modules'
        self.device('pci', 'bridge', vendor='0x8086', **{'class': '0x060000'})

    def device(self, bus, name, **fields):
        path = self.bus / bus / 'devices' / name
        path.mkdir(parents=True)
        for key, value in fields.items():
            (path / key).write_text(value + '\n')

    def select(self):
        return fw.needed(self.bus, self.modules)

    def test_virtual_graphics_and_network(self):
        self.device('pci', 'gpu', vendor='1af4', **{'class': '030000'})
        self.device('pci', 'net', vendor='1af4', **{'class': '020000'})
        self.assertEqual(self.select(), set())
        self.assertTrue(all(name.startswith('firmware-') for name in fw.OPTIONAL))

    def test_hybrid_laptop(self):
        for name, vendor, kind in [('igpu', '8086', '030000'), ('gpu', '1002', '038000'),
                                   ('wifi', '8086', '028000'), ('audio', '8086', '040100'),
                                   ('lan', '10ec', '020000')]:
            self.device('pci', name, vendor=vendor, **{'class': kind})
        self.assertEqual(self.select(), {fw.AMD, fw.INTEL, fw.AUDIO,
                                         'firmware-iwlwifi', 'firmware-realtek'})

    def test_usb_root_hub_and_radio(self):
        self.device('usb', '1-0:1.0', bInterfaceClass='09')
        self.device('usb', '1-2', idVendor='0e8d')
        self.device('usb', '1-2:1.0', bInterfaceClass='ff')
        self.assertEqual(self.select(), {'firmware-mediatek'})

    def test_oem_usb_driver_alias(self):
        self.device('usb', '1-1', idVendor='abcd')
        self.device('usb', '1-1:1.0', bInterfaceClass='ff', modalias='usb:vABCDp1234icFF')
        self.assertEqual(self.select(), fw.RADIOS)
        index = self.modules / 'kernel/modules.alias'
        index.parent.mkdir(parents=True)
        index.write_text('alias usb:vABCDp1234* rtw89_8852au\n')
        self.assertEqual(self.select(), fw.RADIOS)
        index.write_text('alias usb:vABCDp1234* usbio\n')
        self.assertEqual(self.select(), set())

    def test_unknown_network_and_sdio(self):
        self.device('pci', 'net', vendor='abcd', **{'class': '028000'})
        self.assertEqual(self.select(), fw.RADIOS)
        (self.bus / 'pci/devices/net').rename(self.bus / 'removed')
        self.device('sdio', 'mmc0')
        self.assertEqual(self.select(), fw.RADIOS)

    def test_missing_inventory_or_failed_purge_check(self):
        with patch.object(fw.subprocess, 'run') as run:
            for error in (OSError(), ValueError()):
                with patch.object(fw, 'needed', side_effect=error):
                    fw.install()
            run.assert_not_called()
            with patch.object(fw, 'needed', return_value=fw.OPTIONAL - {fw.AMD}):
                run.return_value.returncode = 1
                fw.install()
            run.assert_called_once_with(['dpkg', '--no-act', '--purge', fw.AMD])

    def test_full_boot_option(self):
        hook = (LIB / 'finish-install.d/16erdos-firmware').read_text()
        for command, expected in [('erdos.firmware=full quiet', False), ('quiet', True)]:
            with self.subTest(command=command):
                script = ('in_target() { echo "$1"; }\nlogger() { :; }\n' +
                          hook.replace('in-target', 'in_target').replace('$(cat /proc/cmdline)', command)
                          .replace('/usr/lib/erdos/firmware.py', '/dev/null'))
                result = fw.subprocess.check_output(['sh', '-c', script], text=True)
                self.assertEqual('python3' in result, expected)
                self.assertIn('dpkg-trigger', result)


if __name__ == '__main__':
    unittest.main()
