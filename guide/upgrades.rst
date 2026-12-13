Versions and upgrades
=====================

.. _release-schedule:

Release schedule
----------------

**Stable ErdOS releases follow Debian stable.** We plan a new major
ErdOS version for each new Debian stable release. We ship when the
desktop and installer are ready, with no fixed release date.

Which version should I use?
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* **ErdOS 1.1 Bison** uses Debian 13 (Trixie). Choose
  `Bison <https://erd.sh/guide>`_ if you want the current stable release.
* **ErdOS 2 Frigate RC1** is a preview of the next release. It uses
  Debian 14 (Forky), which is still in testing. During testing,
  `security fixes can take longer to arrive <https://www.debian.org/security/faq#testing>`_.
  We plan to release the stable version of Frigate once
  `Debian 14 is stable <https://www.debian.org/releases/>`_ and Frigate is ready.

Frigate's APT sources use the name ``forky``. When Debian 14 becomes
stable, keep those sources and update normally. Your installation will
stay on Debian 14 when Debian begins testing its next version.

Updates and support
~~~~~~~~~~~~~~~~~~~

Between major releases, fixes and new features arrive through APT as
they are ready. See :doc:`software` for how to install them.

Each stable ErdOS release receives **ErdOS-specific updates until the
next stable ErdOS release**. A release candidate (RC) is a preview for
testing. For example, Bison still receives updates while Frigate is an RC.
ErdOS-specific support for Bison ends when Frigate becomes stable.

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

Bison uses Debian 13. ErdOS 2 Frigate uses Debian Forky (testing).
Routine updates on Bison keep you on Bison. Changing the Debian base
affects system packages as well as the desktop.

.. caution::

   The Bison migration procedure is for development testing on a disposable
   copy. Keep a verified backup and working recovery media. To try ErdOS 2
   without changing Bison, start a :doc:`live session <live>`.

For a migration test, fully update the copy of Bison first. Follow the
`repository and package checks <https://github.com/patx/erdos/blob/main/docs/updates.md#upgrading-from-bison-to-erdos-2>`_
for Frigate. Stop if the required ErdOS 2 packages are unavailable.

Check your customizations
-------------------------

Your personal menu, shortcuts and startup entries can outlive a package
update. If a new menu row is missing, compare ``~/.config/labwc/menu.xml``
with ``/etc/skel/.config/labwc/menu.xml``. Back up your version first and
copy only the entries you want. See :doc:`tips` for a way to inspect changes.
