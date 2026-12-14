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

Can your computer run ErdOS?
----------------------------

Check the :doc:`system requirements <requirements>` before downloading.
For everyday use, allow **4 GiB of RAM and 20 GiB of disk space**.

In the :doc:`release benchmarks <benchmarks>`, Frigate used **1.37 GiB
on disk and 303.3 MiB of idle RAM**. See how that compares with Bison
and how to measure your own computer.

Start with :doc:`media` or take the :doc:`desktop`.
If you just installed it, work through :doc:`first-login`.

Find a task
-----------

* **Sharing a computer?** :ref:`Create a separate account <create-account>`.
* **Where did my window go?** :doc:`Find a preview <overview>` or
  :doc:`switch workspaces <workspaces>`.
* **Where did my download go?** :doc:`Locate it in Firefox <firefox>`,
  then :doc:`organize it in Burrow <burrow>`.
* **How do I change a setting?** :doc:`Find the right Settings page <settings>`
  or :doc:`look up a shortcut <shortcuts>`.
* **What should I save before I reinstall?** :doc:`Back up and test your files <backups>`.
* **Something went wrong.** :doc:`Troubleshoot a symptom <troubleshooting>`
  or :doc:`report a problem <contributing>`.

**Make ErdOS your own.** :doc:`Install an agent <agent-install>` and
:doc:`try a reversible menu change <agent-project>`. You can also :doc:`customize your desktop with an agent <agent>`
to add a graphical login, lock the screen, build a dock, change Window
Overview or create your own installation image.

This guide covers **ErdOS 2.0 (Frigate)** on Debian Forky.
See the :ref:`release schedule <release-schedule>` for update and support details.

.. toctree::
   :caption: Getting started
   :maxdepth: 1

   requirements
   benchmarks
   media
   live
   install
   first-login

.. toctree::
   :caption: The ErdOS desktop
   :maxdepth: 1

   desktop
   menu
   overview
   windows
   workspaces
   screenshots
   shortcuts

.. toctree::
   :caption: Applications
   :maxdepth: 1

   apps
   burrow
   twig
   firefox
   sakura
   extra-apps

.. toctree::
   :caption: Settings and customization
   :maxdepth: 1

   settings
   customize
   appearance
   input
   session
   accounts
   language

.. toctree::
   :caption: Working with coding agents
   :maxdepth: 1

   agent-install
   agent-project
   agent
   agent-workflow

.. toctree::
   :caption: Networks and devices
   :maxdepth: 1

   network
   advanced-network
   hardware
   printing

.. toctree::
   :caption: Software and maintenance
   :maxdepth: 1

   software
   upgrades
   backups

.. toctree::
   :caption: Reference and help
   :maxdepth: 1

   terminal
   tips
   troubleshooting
   glossary
   contributing
