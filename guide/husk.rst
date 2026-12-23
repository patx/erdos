Husk terminal
===============

Choose **Terminal** in the :doc:`menu`, press :kbd:`Super+Enter` or
use :kbd:`Ctrl+Alt+T`. Husk is the window. The shell inside it reads
your commands and displays the results.

Run your first command
----------------------

Type the following and press :kbd:`Enter`.

.. code-block:: bash

   cat /etc/erdos-release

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

Continue with :doc:`terminal` for paths and administrative commands.
See the `Husk configuration guide <https://gitman.io/patx/husk/src/CONFIGURATION.md>`_
for fonts, colours and keyboard shortcuts.
