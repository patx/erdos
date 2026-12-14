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
operating system information. See :doc:`benchmarks` for how to interpret
the readings. Check **Settings → About** for the desktop
package version.

Administrative commands
------------------------

Some tasks, such as installing software, start with ``sudo``. Read the
command before running it. Enter your own account password when prompted.
No dots or characters appear while you type. Use :kbd:`Ctrl+C` to cancel
an unsubmitted command or password prompt.

Type ``exit`` when you are done. For a practical example, see
:doc:`software`.

Work with files in a practice folder
------------------------------------

Use a fresh folder name. If the first command reports that the folder
exists, choose another name before continuing.

.. code-block:: bash

   mkdir ~/practice && cd ~/practice
   pwd

Check that the path ends in ``/practice`` and the folder is empty.

.. code-block:: bash

   printf 'First note\n' > notes.txt
   cp notes.txt copy.txt
   mv copy.txt second.txt
   ls -l
   cat second.txt

You should see ``notes.txt`` and ``second.txt``. The ``>`` operator writes
the command’s output to a file and replaces any previous contents.
Try pressing :kbd:`Tab` after typing ``cat sec`` to complete the name.
Open :doc:`burrow` and look in **Home → practice** to see the same files.

Understand a command error
--------------------------

**No such file or directory**
   Run ``pwd`` and ``ls -a``. Check spelling and capitalization.
   ``Pictures`` and ``pictures`` can be different directories.

**Command not found**
   Check the program name with ``command -v twig``, replacing ``twig``
   with your command. A package name can differ from its executable.

**Permission denied**
   Check the path and ownership with ``ls -l``. For a document, try
   saving in your own home folder. Avoid adding ``sudo`` to an unfamiliar
   command just to get past the message.

To give someone their own desktop, see :ref:`create-account`.
