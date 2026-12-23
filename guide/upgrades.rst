Versions and upgrades
=====================

.. _release-schedule:

Release schedule
----------------

**ErdOS 2 Frigate is the current release.** We plan to keep this release
through Debian 14 and ship the next major version when Debian 15 is
stable and ErdOS is ready. There is no fixed release date.

When Debian 14 becomes stable
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Frigate uses Debian 14 (Forky). We released Frigate while Forky was
still in testing. During testing, `security fixes can take longer to arrive
<https://www.debian.org/security/faq#testing>`_.

Keep your existing APT sources and :doc:`update normally <software>`.
They name ``forky``, so your installation stays on Debian 14 when
Debian moves on to testing its next version. You can keep using the
same installer. After a fresh installation, run the available updates.

Updates and support
~~~~~~~~~~~~~~~~~~~

Fixes and features arrive through APT as they are ready. This includes
the labwc compositor, Settings, the Husk terminal, the Burrow file manager and the Twig
text editor. You can install these updates without downloading another
ISO. Save your work and sign out and back in after a compositor update.

The **2.2.1 desktop and compositor update** groups :doc:`overview`
previews by workspace. Press :kbd:`Escape` or tap :kbd:`Super` to leave
without switching windows. The new :doc:`workspace shortcuts <workspaces>`
use :kbd:`Super+1–9` to switch and :kbd:`Super+Shift+1–9` to move a window
and follow it.

On Frigate 2.0 or 2.1, run ``sudo apt update`` and ``sudo apt upgrade``
twice. The first upgrade adds the Husk repository. The second installs
Husk and the updated desktop. If Sakura is the system terminal, Husk
takes its place. Sakura remains installed and personal terminal
preferences are preserved.

Each major release receives ErdOS-specific updates until the next major
release ships. ErdOS-specific support for Bison ended with Frigate.

Frigate 2.2 installation media
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The 2.2 USB includes :doc:`husk` and a live CPU meter in
:ref:`Settings → About <current-usage>`. It retains :ref:`secure-boot`
support from 2.1. The base system still identifies itself as 2.0.0. If
you already use Frigate, update through APT to get the desktop changes.
You can keep your installation. APT does not switch a legacy BIOS
installation to UEFI or change firmware settings.

A live session can also download updates after it boots. Those changes
disappear when you restart. For lasting updates, run APT on the
installed system. If you have the original 2.0.0 USB, write the new
image to it to use Secure Boot.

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

The `archived Bison guide <https://erd.sh/guide/1>`_ covers ErdOS 1 on Debian 13.
Frigate uses Debian 14 (Forky).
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
