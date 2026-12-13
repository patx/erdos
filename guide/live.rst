Try ErdOS from USB
==================

Use the live session to check your computer before installing. The ErdOS 2
Frigate RC1 image is for 64-bit Intel and AMD computers (amd64). You can
also attach the ISO to a virtual machine. A VM with 2 GiB of memory and
a 24 GiB virtual disk matches the size of the project's test setup.

Prepare the image
-----------------

#. Download the `Frigate RC1 ISO <https://downloads.erd.sh/v2.0.0-rc1/erdos-amd64.iso>`_
   and its `SHA-256 checksum <https://downloads.erd.sh/v2.0.0-rc1/erdos-amd64.iso.sha256>`_
   into the same directory.
#. On Linux, open a terminal in the directory containing both files and run
   ``sha256sum -c erdos-amd64.iso.sha256``. Wait for
   ``erdos-amd64.iso: OK``. If the check fails, replace the damaged or
   mismatched files before continuing.
#. Use an image writer to write the ISO to a spare USB drive. Check the
   destination first. **Writing the image erases the USB drive.**
   In a VM, attach the ISO as a virtual optical disk instead.

Sign in to the live desktop
---------------------------

#. Start the computer from the USB drive using its boot-device menu.
   This release candidate requires Secure Boot to be disabled.
#. Choose **Try ErdOS**. At the console, type ``user``, press :kbd:`Enter`,
   then type ``live`` and press :kbd:`Enter` again. The password stays
   invisible as you type.
#. Press :kbd:`Super+Space` to open the :doc:`menu`. Try the
   :doc:`desktop`, join Wi-Fi, play audio and check any external screens.

Save files you want to keep on another drive before shutting down. Changes
to the live session disappear after reboot. The live password is public.
To install, restart from the same media and follow :doc:`install`.
