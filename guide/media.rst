Download and prepare a USB drive
================================

Check the :doc:`system requirements <requirements>` first.

The same ErdOS 2 image lets you try the desktop and install it. Use it
on a 64-bit Intel or AMD computer. The ``amd64`` label also covers Intel
processors. An ARM computer needs a different build.

Choose your starting point
--------------------------

* **Try it on your computer.** Get a spare USB drive of 4 GB or larger. Copy anything you want to keep off the drive first.
* **Try it in a virtual machine.** Create a 64-bit Linux guest with a new
  virtual disk. The project tests with 2 GiB of RAM and a 24 GiB disk.
  Attach the ISO as a virtual DVD. You can skip the USB writing step.
* **Already running Frigate?** Use :doc:`software` to get updates. You
  can keep your current installation.

Download and check the image
----------------------------

Download the `ErdOS 2 ISO <https://downloads.erd.sh/v2.1/erdos-amd64.iso>`_
and its `checksum <https://downloads.erd.sh/v2.1/erdos-amd64.iso.sha256>`_.
Keep both files together. If the checksum opens in a browser tab, save
the page as plain text using the original filename.

Open a terminal in the download folder. Use the instructions for the
system you are using to prepare the drive.

Linux
   Run ``sha256sum -c erdos-amd64.iso.sha256``. Look for
   ``erdos-amd64.iso: OK``.

Windows
   In PowerShell, run ``Get-FileHash .\erdos-amd64.iso -Algorithm SHA256``.
   Compare the **Hash** value with the first field in the checksum file.

macOS
   Run ``shasum -a 256 erdos-amd64.iso``. Compare the first field with
   the one in the checksum file.

All 64 characters must match. Uppercase and lowercase letters are
equivalent. A missing file error usually means you are in another folder
or the browser renamed a download. If the values differ, download both
files again before writing anything.

Write and start the USB drive
-----------------------------

.. warning::

   Writing an image replaces the contents of the entire USB drive.
   Disconnect other removable drives to make it easier to identify the
   target. Leave the computer’s internal disk alone.

#. Open a USB image writer on your current system. For example,
   `Etcher <https://etcher.balena.io/>`_ lets you select an image file,
   select a target drive and flash the image.
#. Select ``erdos-amd64.iso``. Match the target’s model and size to
   the spare drive. Start writing and wait for verification to finish.
   Simply copying the ISO into a folder on the drive will not boot it.
#. Eject the drive. If the host offers to format it after writing, decline.
#. Connect it to the computer you want to try. Open the one-time boot
   menu during startup. The key varies by manufacturer. Choose the USB
   entry in the same boot mode as any system you intend to keep.

At the boot menu select **Try ErdOS** for a :doc:`live session <live>`.
The other two entries start the :doc:`installer <install>`. If the
computer starts its usual system, check that the USB device appears in
the boot menu and that your firmware permits booting it.

.. _secure-boot:

UEFI Secure Boot
----------------

With **Frigate 2.1**, leave Secure Boot enabled and choose the UEFI
entry for your USB drive. Both **Try ErdOS** and **Install ErdOS** use
the signed boot path. You can still check the ISO checksum before writing
the USB. Secure Boot checks the boot programs and kernel, while the
checksum covers the entire download.

If you see **Security Violation** before the menu appears, check that
you wrote the new image. The original Frigate 2.0.0 USB used an unsigned
loader. Updating an installed desktop with APT leaves older USB drives
unchanged.

Some computers trust only Windows boot loaders by default. Debian’s
signed loader needs the Microsoft third-party UEFI certificate. See
`Debian’s Secure Boot guide <https://wiki.debian.org/SecureBoot>`_.
On a managed or encrypted computer, check the owner’s recovery
instructions before changing firmware settings. Keep existing keys in
place.

After a UEFI installation, remove the USB and start ErdOS from disk.
Open Sakura and run ``mokutil --sb-state``. The expected result with
Secure Boot active is ``SecureBoot enabled``. If you installed in legacy
BIOS mode, Secure Boot is unavailable for that installation.
