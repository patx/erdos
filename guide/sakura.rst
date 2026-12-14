Sakura terminal
===============

Choose **Terminal** in the :doc:`menu`, press :kbd:`Super+Enter` or
use :kbd:`Ctrl+Alt+T`. Sakura is the window. The shell inside it reads
your commands and displays the results.

.. figure:: images/sakura.png
   :alt: A terminal showing the version and codename from the ErdOS release file.

   The prompt returns below the output when the command has finished.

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

Press :kbd:`Ctrl+Shift+T` to open a new terminal tab. For example, leave
a coding agent running in one tab and review its proposed changes in the
other. Use :kbd:`Ctrl+Left` and :kbd:`Ctrl+Right` to switch tabs.
Run ``pwd`` in each one before assuming they are in the same folder.
Use :kbd:`Ctrl+Shift+W` to close a tab once its commands are finished.

If you want to see both terminals at once, open a second Sakura window
and :doc:`tile the two windows <windows>`.

Start in the right folder
-------------------------

Open a folder in :doc:`burrow`, right-click the empty area and choose
**Open in Terminal**. Run ``pwd`` to see where the shell started.
Type ``ls`` to compare the file names with the ones in Burrow.

Use the terminal’s right-click menu to explore its options. Press
:kbd:`Super+Space` if you want the ErdOS menu instead. When you are
back at the shell prompt, type ``exit`` and press :kbd:`Enter` to finish.

Continue with :doc:`terminal` for paths and administrative commands.

For more key combinations, see the
`Sakura manual <https://manpages.debian.org/testing/sakura/sakura.1.en.html>`_.
