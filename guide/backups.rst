Back up and restore your files
==============================

Before reinstalling, changing a login service or experimenting with
your desktop, decide what you would miss if the drive failed. A second
folder on the same drive is useful for undoing an edit. Keep a separate
copy on another device for recovery after disk failure.

Choose what to keep
-------------------

* Your documents, pictures, downloads, saved projects and any files
  stored directly in **Home**. Check for work on other disks as well.
* Your browser bookmarks and any application data you need. In Firefox,
  open the bookmarks manager and use **Import and Backup** to export
  bookmarks if you only need a portable list of sites.
* Your own desktop changes. Press :kbd:`Ctrl+H` in Burrow to see hidden
  directories. The table below covers common choices.

.. list-table::
   :header-rows: 1

   * - What you changed
     - Where to look in Home
   * - Menu, window rules, shortcuts and login commands
     - ``.config/labwc/``
   * - Gestures, personal settings tools and background copy
     - ``.config/erdos/``
   * - Startup launchers
     - ``.config/autostart/``
   * - GTK appearance
     - ``.config/gtk-3.0/``
   * - Personal scripts and local applications
     - ``.local/bin/`` and ``.local/share/applications/``

Some paths appear only after you customize the desktop. A backup of these
folders alone does not include every application’s data. Private files
and browser profiles can contain account credentials. Keep your backup
on storage you control.

Make and check a copy
---------------------

#. Close apps that are still writing to your files. Connect your backup
   drive. In :doc:`burrow`, open the drive and make a folder with today’s
   date. Check that you can create files there.
#. Select the folders you want to keep in **Home**. Use :kbd:`Ctrl+C`,
   open the dated folder on the other drive and use :kbd:`Ctrl+V`.
   Wait for the transfer to finish. Investigate any skipped files.
#. Eject and reconnect the drive. Open several documents from the backup,
   including a recent one. Compare them with the originals.
#. Copy one file back to a new test folder in **Home**. Check that you
   can open and edit it. Eject and unplug the backup before partitioning.

Preserve desktop permissions in an archive
------------------------------------------

For a compact copy of your labwc files, run the following from a terminal.
Choose an unused archive name. The command includes hidden entries inside
the folder and retains file modes such as executable permissions.

.. code-block:: bash

   cd ~ && tar -czf labwc-backup.tar.gz .config/labwc
   tar -tzf labwc-backup.tar.gz

Check that the list contains the files you expect, then copy the archive
to the backup drive. The archive is compressed and **unencrypted**.

Restore to a separate folder
----------------------------

Copy your own archive back to **Home**. Make a new folder and unpack
there so that you can compare files before changing the running desktop.

.. code-block:: bash

   cd ~
   mkdir restored-labwc && tar -xzf labwc-backup.tar.gz -C restored-labwc
   diff -u ~/.config/labwc/menu.xml ~/restored-labwc/.config/labwc/menu.xml

If the folder already exists, choose another name for this restoration.
Review differences and bring back only the changes you want. For an
older installation, see :doc:`upgrades` before replacing new defaults.
