Command-line basics
===================

Open Sakura with :kbd:`Super+Enter`. Type one command and press
:kbd:`Enter`. In examples that show a dollar sign at the beginning of a
line, the dollar sign represents the prompt. Leave it out when typing.

Find your way around
--------------------

.. code-block:: bash

   pwd
   ls
   cd ~/.config
   ls -a
   cd ~

``pwd`` prints the current folder. ``ls`` lists its contents.
``cd`` changes folders. A tilde represents your home folder, and
``ls -a`` includes names beginning with a dot. Put paths containing spaces
in quotes, for example ``cd "Project Notes"`` if that folder exists.

Read system information
-----------------------

.. code-block:: bash

   df -h /
   free -h
   cat /etc/os-release

These commands show disk usage for the root filesystem, memory use and
operating system information. Check **Settings → About** for the desktop
package version.

Administrative commands
------------------------

Some tasks, such as installing software, start with ``sudo``. Read the
command before running it. Enter your own account password when prompted.
No dots or characters appear while you type. Use :kbd:`Ctrl+C` to cancel
an unsubmitted command or password prompt.

Type ``exit`` when you are done. For a practical example, see
:doc:`software`.
