Install, update and remove software
===================================

ErdOS uses APT. Connect to the internet and check the clock before
downloading packages. On a fresh offline installation, the first refresh
downloads the package lists.

Update installed packages
-------------------------

#. Press :kbd:`Super+I` and open **Software updates**.
#. Refresh the package lists. Read the result in the terminal.
#. If the refresh succeeded, choose the upgrade action. Review the
   proposed changes before confirming. Leave the terminal open until it
   finishes.

The equivalent :doc:`terminal` commands are

.. code-block:: bash

   sudo apt update
   sudo apt upgrade

Sign out and back in after a desktop update. Restart after installing a
new kernel to use it. See :doc:`upgrades` for version checks and release
changes.

Find and install an app
-----------------------

For example, to add the VLC media player, look up the package and inspect
its description and dependencies first.

.. code-block:: bash

   apt search '^vlc$'
   apt show vlc
   sudo apt install vlc

Check the required disk space and additional packages. Once installation
finishes, open the desktop menu and choose **Applications → Multimedia**
to find VLC. Command-line tools may have no launcher.

Remove an app
-------------

If you installed VLC for this example and no longer want it, run
``sudo apt remove vlc``. Review the list before agreeing. Cancel if it
includes a desktop component or other software you want to keep.

The unused-package action under **Software updates** can also purge
configuration for automatically installed packages that are no longer
required. Read that list separately. Removing a shortcut under
**Desktop menu** only changes the menu.
