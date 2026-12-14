Install ErdOS
=============

Check the :doc:`system requirements <requirements>` before choosing a disk.
The text installer works offline. Start with :doc:`media`.
:doc:`Back up important files <backups>` to another device
and verify the backup before you change partitions. Keep the computer on
power. Use the arrow keys to move, :kbd:`Tab` to change buttons,
:kbd:`Space` to mark a choice and :kbd:`Enter` to continue.

Choose a firmware option
------------------------

**Install ErdOS**
   Use this for a computer you plan to keep using with its present hardware.
   Connect docks and Wi-Fi or Bluetooth adapters before starting. After
   copying the system, the installer removes unneeded firmware packages
   based on the devices it detects. Allow room for the initial full copy.

**Install ErdOS (full firmware)**
   Choose this for a portable drive, a system image for multiple computers,
   or hardware that is disabled or disconnected during setup. It retains
   all firmware families bundled on the image.

Choose your language, keyboard layout and time zone when prompted. Create
your own account and remember its password for administrative tasks.

Use an entire disk
------------------

.. warning::

   Confirming a whole-disk installation erases the selected disk, including
   any other operating system on it. To keep another system, follow
   :ref:`alongside` instead.

#. Select **Guided – use entire disk**. Identify the destination by model
   and capacity. Never rely on its position in the list.
#. Select the disk and review the suggested partition layout. Guided
   installation uses ext4. Advanced users can choose Btrfs for a new
   root partition in manual partitioning.
#. Review the final list of changes. Select **Yes** only when the disk
   and partitions match your plan.

.. figure:: ../docs/install-disk.png
   :alt: Installer listing a 12.9 GB vda disk and a 25.8 GB vdb disk.

   Example with two virtual disks. To install on the larger disk, move
   the highlight down to the second entry.

.. figure:: ../docs/install-confirmation.png
   :alt: Confirmation listing EFI, ext4 and swap partitions on vdb.

   The final screen lists the second disk, vdb. Choose No if any device
   or partition looks wrong.

.. _alongside:

Keep another operating system
-----------------------------

#. Back up the existing system. Use its disk tools to shrink a partition,
   leaving at least 20 GiB **unallocated**. Free space inside a filesystem
   cannot be used directly by this guided option.
#. Boot the installer in the same UEFI or BIOS mode as the existing system.
#. Choose **Guided – use the largest continuous free space**. If this
   choice is missing, stop and check the unallocated space.
#. Confirm that only new Linux partitions will be formatted. Preserve
   existing system and data partitions, including the EFI System Partition.
   Stop if you are unsure. Some systems require additional boot setup.

First boot
----------

Remove the installation media when prompted. Sign in with the account you
created. The local login on the first console starts the desktop.
Open :doc:`network`, then :doc:`software` to refresh package lists.
If an adapter works only from USB, see :ref:`missing-firmware`.

Follow :doc:`first-login` to test your new desktop.

Prefer a sign-in screen at startup? See :ref:`graphical-login`.
