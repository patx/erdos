Versions and upgrades
=====================

Check your installed version
----------------------------

Open **Settings → About**. The base image identifies the installation
media. The desktop package and compositor versions can change separately.
If the running compositor differs from the installed copy, save your work
and log out, then log back in.

For an installed ErdOS 2 system, use :doc:`software` for routine updates.
If the archive keyring changed, refresh the package lists again so APT
can see newly configured sources.

Coming from Bison
------------------

Bison uses Debian 13. ErdOS 2 development builds use Debian Forky.
Routine updates on Bison keep you on Bison. Changing the Debian base
affects system packages as well as the desktop.

.. caution::

   The Bison migration procedure is for development testing on a disposable
   copy. Keep a verified backup and working recovery media. To try ErdOS 2
   without changing Bison, start a :doc:`live session <live>`.

For a migration test, fully update the copy of Bison first. Follow the
`repository and package checks <https://github.com/patx/erdos/blob/erdos-2/docs/updates.md#upgrading-from-bison-to-erdos-2>`_
for the development branch. Stop if the required ErdOS 2 packages are
unavailable.

Check your customizations
-------------------------

Your personal menu, shortcuts and startup entries can outlive a package
update. If a new menu row is missing, compare ``~/.config/labwc/menu.xml``
with ``/etc/skel/.config/labwc/menu.xml``. Back up your version first and
copy only the entries you want. See :doc:`tips` for a way to inspect changes.
