Plan, test and undo desktop changes
===================================

You can start with a feature you want and let an agent work out where
it belongs. The most useful details are what should happen, what should
stay the same and how you will tell whether it works.

Choose where the change belongs
-------------------------------

.. list-table::
   :header-rows: 1
   :widths: 33 37 30

   * - Goal
     - Starting point
     - Test
   * - Change the menu or snap a window to a custom width
     - Personal labwc files under ``~/.config/labwc/``
     - Keep a terminal open to restore the originals
   * - Create an app or a Settings tool
     - A project folder and a launcher in your home directory
     - Run it manually before adding a shortcut
   * - Start a dock or clipboard tool
     - A personal :doc:`startup entry <session>`
     - Sign in twice and check for duplicates
   * - Show a password prompt after sleep
     - A :ref:`screen-locker` and idle handler
     - Try manual lock, then suspend and wake
   * - Choose an account at boot
     - A system :ref:`graphical-login`
     - Verify an alternate console login before restarting
   * - Change how window previews are drawn
     - A separate build of the ErdOS labwc fork
     - Try it in a spare session before replacing your normal one
   * - Ship different defaults to several computers
     - A branch of the ErdOS installer source
     - Boot the ISO and install to a disposable virtual disk

Give the agent a brief
----------------------

For example, a wide editor and narrow reference window can be useful
when you write with a browser open beside your work.

.. code-block:: text

   I use ErdOS 2 with labwc. Read /usr/share/erdos/customize.md and
   inspect my existing window shortcuts. I want one shortcut to snap
   the active window to the left two thirds and another for the right
   third. Keep Super+Left and Super+Right for equal halves.

   Show me unused key combinations first. Work on copies of my files.
   Keep changes in my account and tell me how to undo them. Wait for
   me to approve the comparison before changing my working desktop.

A personal change like this should not require replacing the system
compositor. A project that really does change the compositor needs a
source tree, a build environment and more test time. Tell the agent
how much disk space and CPU time it may use.

Keep a recovery path
--------------------

#. Make a :doc:`backup <backups>`. Ask the agent to record the original
   paths, newly created files, packages and enabled services. A file that
   did not exist before the change needs a different undo step from one
   you edited.
#. Review the proposed commands before granting access. For work on a
   system service, ask which accounts it affects and how to restore the
   old service from a text console. Keep credentials in the sign-in
   prompt supplied by the tool.
#. Test a small part first. For the tiling example, open Burrow and
   Twig. Try both new widths, the old half-screen shortcuts and
   :kbd:`Super+Down`. Repeat on an external screen if you use one.
#. Check the :doc:`menu`, :doc:`overview` and a fresh login. Keep a
   short note of the working version and the exact recovery steps.

If a desktop reload fails
-------------------------

Use a terminal that is already open or press :kbd:`Super+Enter`.
Restore the affected file from your backup. Run ``labwc --reconfigure``
from a terminal **inside the running desktop** for changes to ``rc.xml``.
A separate text console may have no connection to that session.

If you cannot reach the desktop, use :ref:`console-recovery`. After
recovery, ask for a smaller change and include the exact error message.
Review any copied logs for private details.

After an update
---------------

A working personal configuration can hide a new default. Compare your
file with the new example under ``/etc/skel/.config/`` when one exists.
Ask the agent to merge only the entries you want. If you run a personal
build of an app or the compositor, record where it lives and how to
return to the packaged copy. See :doc:`upgrades`.
