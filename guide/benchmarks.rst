Disk and RAM benchmarks
=================================

A fresh Frigate 2.1 installation with Secure Boot enabled used **1.39 GiB of disk space**
and **305.3 MiB of RAM** at the idle desktop in the release test.
Compared with ErdOS 1.1 Bison, that saved **367.5 MiB on disk** and
**36.5 MiB of memory** before opening any applications.

Bison and Frigate compared
--------------------------

.. list-table::
   :header-rows: 1
   :class: footprint

   * - Metric
     - Bison
     - Frigate
     - Saved
   * - Disk
     - 1.75 GiB
     - **1.39 GiB**
     - 20.5%
   * - Idle RAM
     - 341.8 MiB
     - **305.3 MiB**
     - 10.7%
   * - ISO
     - 1,111.3 MiB
     - **1,042.6 MiB**
     - 6.2%

The disk row counts space used after installation. The ISO download shrank by 68.7 MiB. It still includes firmware for
many different computers so you can try the hardware before installing.
The table rounds each measurement separately. Savings use the original
byte counts.

Why your results may differ
---------------------------

**Disk space.** The standard installer detects connected hardware and
removes firmware packages it can do without. A laptop with a physical
GPU and Wi-Fi adapter can keep more firmware than the test machine.
Choosing **Install ErdOS (full firmware)** keeps all the bundled families.
Package lists, logs, updates and personal files also take space.

**Memory.** The test measured a signed-in desktop with no application
windows open. Firefox tabs, background services and programs you add
under :doc:`Startup apps <session>` all need memory. Use the
:doc:`requirements` to decide how much RAM and disk space to allocate.

How the project measured each release
-------------------------------------

Both tests used offline UEFI installations in QEMU/KVM with two virtual
CPUs, 2 GiB of RAM, a 24 GiB disk and a 1280 × 800 VirtIO display.
There was no network adapter, Bluetooth adapter or 3D acceleration.
The releases used different kernels and QEMU versions.

#. Boot from the installed disk with the ISO detached. Sign in to the
   desktop and leave application windows closed. Take the measurements
   before installing updates or additional software.
#. Wait two minutes. Read ``MemTotal`` and ``MemAvailable`` from
   ``/proc/meminfo`` five times, ten seconds apart. For each reading,
   subtract available memory from total memory. Report the middle
   value after sorting the five results.
#. Add the used filesystem blocks on the root and EFI partitions.
   Exclude swap and unallocated space. Measure the ISO separately.

The `release measurements <https://erd.sh/footprint.json>`_ include
the individual samples and exact byte counts. The
`measurement script <https://github.com/patx/erdos/blob/main/scripts/measure-footprint.py>`_
shows how to repeat the test from a second console.

Check your own installation
---------------------------

Open :doc:`Sakura <sakura>` and run

.. code-block:: bash

   df -h /
   free -h

Look at **Used** for the root filesystem and **available** on the
**Mem** line. Available memory estimates how much room remains for
applications. Linux can reuse some memory currently holding cached data.

For a separate EFI partition, run ``df -h /boot/efi`` as well. Count it
only if the last column says ``/boot/efi``. If it says ``/``, you are
looking at the root filesystem again. These commands give a quick
snapshot while the terminal is open.
