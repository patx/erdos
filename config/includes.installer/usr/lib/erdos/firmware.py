"""Select whole firmware packages during a fresh offline installation only."""
from fnmatch import fnmatchcase
from pathlib import Path
import subprocess

INTEL = 'firmware-intel-graphics'
AMD = 'firmware-amd-graphics'
AUDIO = 'firmware-sof-signed'
RADIOS = {
    'firmware-iwlwifi', 'firmware-atheros', 'firmware-brcm80211',
    'firmware-mediatek', 'firmware-realtek',
}
OPTIONAL = RADIOS | {INTEL, AMD, AUDIO}
PCI_NETWORK = {
    0x8086: 'firmware-iwlwifi',
    0x10ec: 'firmware-realtek',
    0x14e4: 'firmware-brcm80211',
    0x168c: 'firmware-atheros',
    0x17cb: 'firmware-atheros',
    0x14c3: 'firmware-mediatek',
    0x1814: 'firmware-mediatek',
}
USB_RADIO = {
    0x8087: 'firmware-iwlwifi',
    0x0bda: 'firmware-realtek',
    0x0a5c: 'firmware-brcm80211',
    0x0cf3: 'firmware-atheros',
    0x0e8d: 'firmware-mediatek',
    0x148f: 'firmware-mediatek',
}


def hexfield(device, name):
    return int((device / name).read_text().strip(), 16)


def vendor_interfaces(interfaces, modules):
    # A vendor-specific USB interface can be a rebranded Wi-Fi adapter,
    # fingerprint reader or webcam bridge. Match the installed kernel, even
    # if the separate installer kernel has no driver for this interface.
    if not interfaces:
        return set()
    indexes = list(modules.glob('*/modules.alias'))
    if not indexes:
        return RADIOS
    for index in indexes:
        aliases = [line.split() for line in index.read_text().splitlines()
                   if line.startswith('alias usb:')]
        if not aliases:
            return RADIOS
        for _, pattern, driver in aliases:
            if driver.startswith(('ath', 'brcm', 'bt', 'mt', 'rt', 'r81', 'iwl', 'qca')):
                if any(fnmatchcase(name, pattern) for name in interfaces):
                    return RADIOS
    return set()


def needed(bus, modules=Path('/lib/modules')):
    # Read enumerated devices, including ones with no driver in the installer.
    pci = list((bus / 'pci/devices').iterdir())
    if not pci:
        raise ValueError('no PCI inventory')
    keep = set()
    usb_controller = False
    for device in pci:
        vendor = hexfield(device, 'vendor')
        kind = hexfield(device, 'class') >> 8
        category = kind >> 8
        if vendor in (0x1002, 0x1022) and category in (0x03, 0x11, 0x12):
            keep.add(AMD)
        if vendor == 0x8086 and category in (0x03, 0x12):
            keep.add(INTEL)
        if category == 0x04:
            keep.add(AUDIO)
            # Intel also packages camera and visual sensing firmware here.
            if vendor == 0x8086 and kind in (0x0400, 0x0480):
                keep.add('firmware-iwlwifi')
        if category == 0x02:
            if vendor in PCI_NETWORK:
                keep.add(PCI_NETWORK[vendor])
            elif vendor not in (0x1af4, 0x15ad):  # virtio, VMware
                keep.update(RADIOS)
        if kind == 0x0805:  # SD host controller, including unenumerated SDIO radios
            keep.update(RADIOS)
        if kind == 0x0c03:
            usb_controller = True

    usb = bus / 'usb/devices'
    interfaces = [d for d in usb.iterdir() if ':' in d.name] if usb.exists() else []
    if usb_controller and not interfaces:
        keep.update(RADIOS)
    specific = []
    for interface in interfaces:
        kind = hexfield(interface, 'bInterfaceClass')
        if kind == 9:  # hub, including N-0:1.0
            continue
        parent = usb / interface.name.split(':')[0]
        vendor = hexfield(parent, 'idVendor')
        if vendor in USB_RADIO:
            keep.add(USB_RADIO[vendor])
        elif kind == 0xff:
            alias = (interface / 'modalias').read_text().strip()
            if not alias.startswith('usb:'):
                raise ValueError('invalid USB modalias')
            specific.append(alias)
        elif kind not in (1, 3, 7, 8, 14):
            # Rebranded adapters and Bluetooth controllers often have OEM IDs.
            keep.update(RADIOS)
    keep.update(vendor_interfaces(specific, modules))
    for name in ('sdio', 'serial'):
        devices = bus / name / 'devices'
        if devices.exists() and any(devices.iterdir()):
            keep.update(RADIOS)
    return keep


def install():
    try:
        keep = needed(Path('/sys/bus'))
    except (OSError, ValueError) as error:
        print(f'ErdOS: retaining full firmware, incomplete inventory: {error}')
        return
    remove = sorted(OPTIONAL - keep)
    if not remove:
        return
    # No dependency resolution or autoremove. A dependency on any candidate
    # vetoes the batch. Never hide a failed transaction after it has begun.
    if subprocess.run(['dpkg', '--no-act', '--purge', *remove]).returncode:
        print('ErdOS: firmware purge check failed, retaining full firmware')
        return
    print('ErdOS: removing unused firmware:', *remove, flush=True)
    subprocess.run(['dpkg', '--purge', *remove], check=True)


if __name__ == '__main__':
    install()
