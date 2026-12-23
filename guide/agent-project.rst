Your first agent project
========================

Add **User guide** above **Settings** so you can open the manual with
one click. Work on a copy first. This exercise needs only your own
account, :doc:`an agent <agent-install>` and the standard Frigate menu.

Make a working copy
-------------------

Close Settings after applying any changes. Open a fresh Husk window.
The following commands assume the normal ErdOS configuration paths.
If you have already done this exercise, use a fresh directory to avoid
replacing your first backup.

.. code-block:: bash

   mkdir -p ~/DesktopLab
   cd ~/DesktopLab
   mkdir menu-test && cd menu-test &&
     cp ~/.config/labwc/menu.xml menu.before.xml &&
     cp menu.before.xml menu.xml

Stop if a command fails. If the personal menu is missing, read
:doc:`troubleshooting` before continuing. Keep this terminal open to
review and restore files. In a second terminal, run
``cd ~/DesktopLab/menu-test``, then start your agent there.

Ask for one change
------------------

.. code-block:: text

   Edit only menu.xml in this working directory. Keep menu.before.xml
   untouched. In the root menu put a User guide item just above Settings.
   Have it run firefox https://erd.sh/guide/ when selected. Keep the
   existing icons, status rows, applications and workspace submenus.
   Preserve the formatting of unrelated entries. Do not install packages,
   edit my active menu or reload the desktop. Show me what changed.

If you have replaced Firefox, substitute a command that opens the URL
in your preferred browser. To use a different menu layout, describe
where the entry belongs relative to an item you already have.

Review the result
-----------------

In the first terminal, make sure ``pwd`` ends in ``DesktopLab/menu-test``.
Run these commands separately.

.. code-block:: bash

   diff -u menu.before.xml menu.xml
   python3 -c "import xml.etree.ElementTree as ET; ET.parse('menu.xml')"

.. figure:: images/review.png
   :alt: Terminal comparison with one added User guide item immediately before Settings.

   The plus sign marks the new entry. In this example the rest of the
   menu stayed as it was. Your agent may split the entry across lines.

The comparison should show the new label and command. Stop if you see
unrelated deletions, startup commands or unfamiliar downloads. The Python
check prints nothing on success. It checks XML syntax only. Read the
command yourself before activating it.

Try it on the desktop
---------------------

First check that the active menu still matches the backup. Run
``diff -u menu.before.xml ~/.config/labwc/menu.xml``. If another edit
appeared, keep it and start again with a fresh copy.

Once you are happy with the change, run this in the first terminal.

.. code-block:: bash

   cp menu.xml ~/.config/labwc/menu.xml

Close and reopen the menu with :kbd:`Super+Space`. The standard ErdOS
menu reads the file when it opens. Choose **User guide** and check that
Firefox opens the manual. Tap :kbd:`Super`, open the menu again over
the previews, then press :kbd:`Super+Space` again to return to them.

.. figure:: images/guide-menu.png
   :alt: Desktop menu with User guide between Text Editor and Settings.

   The new launcher is available alongside the original menu items.

Undo the change
---------------

If this is the only change since you made the backup, return to the
first terminal and run

.. code-block:: bash

   cp menu.before.xml ~/.config/labwc/menu.xml
   diff -u menu.before.xml ~/.config/labwc/menu.xml

An empty comparison means the original is back. Reopen the menu to check.
If you made more edits, remove just **User guide** through
**Settings → Desktop menu → Delete** and choose **Apply** instead.

Ready to go further? Explore :doc:`larger desktop projects <agent>` or
:doc:`plan how to test your changes <agent-workflow>`.
