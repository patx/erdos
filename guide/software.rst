Install, update and remove software
===================================

ErdOS uses APT. Connect to the internet and check the clock before
downloading packages. On a fresh offline installation, the first refresh
downloads the package lists.

Update installed packages
-------------------------

#. Press :kbd:`Super+I` and open **Software updates**.
#. Choose **Check** to refresh the package lists. Read the result in the terminal.
#. If the refresh succeeded, choose **Install…**. Review the
   proposed changes before confirming. Leave the terminal open until it
   finishes.

The equivalent :doc:`terminal` commands are

.. code-block:: bash

   sudo apt update
   sudo apt upgrade

**Updating from 2.0 or 2.1?** Repeat **Check** and **Install…** once,
or run both commands above a second time. The first pass adds the
Husk package source. Until the next check, APT may hold back
``erdos-desktop``. After installation, open a new terminal with
:kbd:`Super+Enter`. See :doc:`husk` for keyboard shortcuts.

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

Understand the maintenance buttons
----------------------------------

.. figure:: images/updates.png
   :alt: Software updates page with Check, Install, Review and Clear buttons.

   Checking first gives APT a current list of available packages.

* **Check** refreshes the lists. It leaves installed versions alone.
* **Install…** proposes upgrades. Check the summary before confirming.
* **Review…** lists unused dependencies and can remove them along with
  their package configuration. Cancel if you rely on anything listed.
* **Clear** frees the disk space occupied by cached package downloads.
  You may need to download them again for a reinstall.

Check the installed and available versions
------------------------------------------

.. code-block:: bash

   apt policy erdos-desktop erdos-labwc burrow twig

**Installed** is the version on disk. **Candidate** is the version
APT would select from the sources it currently knows about. If no
candidate appears, check that **Check** finished successfully and note
any repository errors. Avoid starting another package operation while
the first is still running.

For ideas on what to install, see :doc:`extra-apps`. For the support
schedule and the difference between an image and a package, see :doc:`upgrades`.

Where updates come from
-----------------------

APT checks several repositories. Debian supplies the base system and
Mozilla supplies Firefox. ErdOS packages and companion projects update
independently of the installer image.

.. list-table::
   :header-rows: 1

   * - Component
     - Package
     - Source
   * - Settings and desktop defaults
     - ``erdos-desktop``
     - ErdOS archive
   * - Compositor and bundled wlroots
     - ``erdos-labwc``
     - ErdOS labwc fork on Gitman
   * - File manager
     - ``burrow``
     - Burrow on Gitman
   * - Terminal
     - ``husk``
     - Husk on Gitman
   * - Text editor
     - ``twig``
     - Twig on Gitman

Run ``apt policy burrow`` and look at the repository address below the
candidate version. If the expected source is missing, inspect the output
of ``sudo apt update`` for the first failed address. Include that address
and the package name when :doc:`asking for help <contributing>`.

Keep the Debian sources on ``forky`` when Debian 14 becomes stable.
See :ref:`release-schedule` for how this affects future updates.
