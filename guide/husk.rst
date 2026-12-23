Husk terminal
===============

Choose **Terminal** in the :doc:`menu`, press :kbd:`Super+Enter` or
use :kbd:`Ctrl+Alt+T`. On a fresh Frigate 2.2 installation, this opens
`Husk <https://patx.gitman.io/husk>`_. The shell inside the window reads your commands and displays
the results.

Run your first command
----------------------

Type the following and press :kbd:`Enter`.

.. code-block:: bash

   cat /etc/erdos-release

.. figure:: images/husk.png
   :alt: Husk displaying the Frigate release file and a new shell prompt.

   The base version stays at 2.0.0 on the 2.2 installation media.

Look for ``CODENAME=Frigate``. For package versions that change as
you install updates, see :doc:`upgrades`. Press :kbd:`Up` to recall
your last command. Press :kbd:`Ctrl+C` to clear an unfinished command.

Copy text between windows
-------------------------

Select output with the mouse and use :kbd:`Ctrl+Shift+C` to copy it.
Paste it into Twig with :kbd:`Ctrl+V`. To paste into the terminal, use
:kbd:`Ctrl+Shift+V`. Check the contents first, especially if you copied
several lines. A pasted line break can run a command.

:kbd:`Ctrl+C` in a terminal usually asks the foreground program to stop.
Leave a package installation running until it finishes.

Keep a second shell handy
-------------------------

Press :kbd:`Super+Enter` again to open another independent window.
You can :doc:`tile the two windows <windows>` to watch a running
command while you work in the other shell. Run ``pwd`` in each
window to check its working folder.

Start in the right folder
-------------------------

Open a folder in :doc:`burrow`, right-click the empty area and choose
**Open in Terminal**. Run ``pwd`` to see where the shell started.
Type ``ls`` to compare the file names with the ones in Burrow.

Press :kbd:`Ctrl+Shift+R` to search previous output. At the shell
prompt, type ``exit`` and press :kbd:`Enter` to close the window.

Adjust the text size
--------------------

Use :kbd:`Ctrl++` to enlarge the text, :kbd:`Ctrl+-` to shrink it
and :kbd:`Ctrl+0` to reset it. To change the default, copy
``/etc/xdg/husk/husk.ini`` to ``~/.config/husk/husk.ini`` if you
do not already have a personal file. Edit the copy in Twig, run
``husk -C`` to check it and press :kbd:`Ctrl+Shift+F5` to reload.

Continue with :doc:`terminal` for paths and administrative commands.
See the `Husk configuration guide <https://gitman.io/patx/husk/src/CONFIGURATION.md>`_
for fonts, colours and keyboard shortcuts.
