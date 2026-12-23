Everyday applications
=====================

The first four entries in the :doc:`menu` open your preferred programs.
Choose **Applications** to browse installed programs by category.
For quicker access to a favorite app, :ref:`assign a shortcut <app-shortcut>`.

Firefox · Web browser
---------------------

Press :kbd:`Super+B`. Click the address bar to enter a URL. Use
:kbd:`Ctrl+T` for a new tab and :kbd:`Ctrl+Shift+Y` to see downloads.
Open the downloaded file’s containing folder to find it in Burrow.
See :doc:`firefox` for tabs, bookmarks and saving pages as PDFs.

Burrow · File manager
---------------------

Press :kbd:`Super+E`. Select a folder or a removable drive in the
sidebar. Use the location bar to enter a path and :kbd:`Ctrl+H` to
show hidden files, including the ``.config`` directory in your home folder.

To copy a file to a USB drive, select it and press :kbd:`Ctrl+C`,
open the drive and press :kbd:`Ctrl+V`. Wait for the transfer to finish
and eject the drive before unplugging it. For a shared folder, see
:doc:`advanced-network`. For bookmarks, file transfers and Trash, see :doc:`burrow`.

Twig · Text editor
------------------

Press :kbd:`Super+T` to open the editor. Use it for plain text, notes
and configuration files. Try typing a short note, saving it to your home
folder and opening it again from Burrow. See :doc:`twig` for finding and replacing text.

Husk · Terminal
-----------------

Press :kbd:`Super+Enter` or :kbd:`Ctrl+Alt+T` to open
`Husk <https://patx.gitman.io/husk>`_. The terminal is
where you can run the commands in this manual. See :doc:`husk` for copying and pasting,
then try :doc:`terminal`.

Settings · Desktop and system
-----------------------------

Press :kbd:`Super+I` to open the :doc:`settings`. Try changing pointer
speed, manage accounts or check for software updates. The
:doc:`page directory <settings>` lists each sidebar entry.

Change the defaults
-------------------

Install the alternative program first. Open **Settings → Default apps**,
refresh the app list and choose the replacement. Click **Apply**. Test it
using the corresponding shortcut. Your existing windows stay open.
See :doc:`session` to start a program automatically at login.

Check app versions
------------------

Frigate 2.2 ships with Husk 0.1.0, Burrow 0.2.15, Twig 0.1.4-3
and Firefox. Earlier Frigate images shipped with Sakura.
Package revisions can change after :doc:`updates <software>`.
To see the current package versions, run

.. code-block:: bash

   dpkg-query -W burrow twig firefox husk

For optional office, multimedia and archive programs, see :doc:`extra-apps`.
