ErdOS 2 user guide
==================

The **desktop menu** launches apps. **Window Overview** finds windows
you already have open. On most keyboards, **Super** is the key with the
Windows logo.

.. container:: paths

   :doc:`Desktop menu <menu>`
   Press :kbd:`Super+Space` or right-click the desktop. Launch apps,
   check Wi-Fi and volume, or shut down.

   :doc:`Window Overview <overview>`
   Tap :kbd:`Super` or swipe up with three fingers. Pick a window,
   open the menu over the previews or return to your work.

.. figure:: images/overview-menu.png
   :alt: Desktop menu open over the Settings and file manager previews in Window Overview.

   Press Super+Space in overview to open the menu. Escape returns to the previews.

Try the :doc:`two-minute desktop tour <desktop>` or
:doc:`start from a USB drive <live>`.

**Make ErdOS your own.** You can :doc:`customize your desktop with an agent <agent>`
to add a graphical login, lock the screen, build a dock, change Window
Overview or create your own installation image.

This guide covers the **ErdOS 2 RC1 (Frigate) prerelease** on Debian Forky.
See the :ref:`release schedule <release-schedule>` for update and support details.
If Settings → About shows ErdOS 1.1, use the
`Bison guide <https://erd.sh/guide>`_.

.. toctree::
   :caption: Getting started
   :maxdepth: 1

   live
   install

.. toctree::
   :caption: The ErdOS desktop
   :maxdepth: 1

   desktop
   menu
   overview
   workspaces
   shortcuts

.. toctree::
   :caption: Applications and settings
   :maxdepth: 1

   apps
   customize
   agent
   network
   advanced-network
   hardware

.. toctree::
   :caption: Maintenance and help
   :maxdepth: 1

   software
   upgrades
   terminal
   tips
   troubleshooting
   contributing
