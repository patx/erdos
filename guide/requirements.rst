System requirements
===================

ErdOS 2 Frigate runs on **64-bit Intel and AMD PCs**. Look for
``amd64`` or ``x86_64`` in the processor description. This image cannot
boot on an ARM computer or a 32-bit-only processor.

What your computer needs
------------------------

.. list-table::
   :header-rows: 1

   * - Resource
     - Minimum
     - Everyday use
   * - CPU
     - 2 cores
     - 2 or more cores
   * - Memory
     - 2 GiB RAM
     - 4 GiB or more
   * - Disk space for ErdOS
     - 10 GiB
     - 20 GiB or more

For web browsing and routine upgrades, aim for the everyday column.
Allow additional space for documents, games, development tools and
backups. A drive sold as 20 GB holds about 18.6 GiB.

The :doc:`release benchmarks <benchmarks>` show how little space a
fresh desktop uses. The installer needs room for the initial copy before
it removes unused firmware. Updates, new kernels and applications also
need space beyond the initial installation.

Before you boot
---------------

* **USB drive.** Use a spare drive of **4 GB or larger**. Writing the
  image erases that drive. This is separate from the disk where you
  plan to install ErdOS.
* **Firmware.** The 2.2 image supports :ref:`secure-boot`. When keeping
  another operating system, boot in the same UEFI or legacy BIOS mode.
  Check its recovery instructions before changing firmware settings.
* **Internet.** Installation works offline. Connect after installation
  for package updates, extra software and downloads.
* **Graphics and input.** Start a :doc:`live session <live>` to check
  the display, keyboard, mouse or touchpad. You can operate the desktop
  without multi-finger gestures. See :ref:`keyboard-tour`.

Trying ErdOS in a virtual machine
---------------------------------

To match the release test, use two virtual CPUs, 2 GiB RAM, a 24 GiB
virtual disk, UEFI and VirtIO graphics. Attach the ISO as a virtual DVD.
The test used a 1280 × 800 display with 3D acceleration off. You can
allocate more memory if you want to browse the web inside the guest.

Ready to try it? :doc:`Prepare the installation media <media>` or read
about :ref:`installing alongside another system <alongside>`.
