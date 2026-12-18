Customize your desktop with an agent
====================================

What would you change if you could design your own desktop? You can ask
a coding agent to build it. Give ErdOS a graphical sign-in screen, write
a new app, change how Window Overview draws each preview, or build an
installer that brings your whole setup to another computer.

**You can ask for a feature even if it has no switch in Settings.** An
agent with the right tools and permissions can work on the same files,
programs and source code that make up ErdOS. You decide how far to go.

Getting started
---------------

#. :doc:`Install and sign in to a coding agent <agent-install>`.
#. :doc:`Add a User guide entry to your menu <agent-project>`. Practice
   comparing files and undoing a change before working on your login.
#. :doc:`Plan a larger project <agent-workflow>`. Decide whether it
   belongs in your account, a system service or the desktop source.

Start with the desktop you want
-------------------------------

Open Sakura with :kbd:`Super+Enter` and start the agent as your normal user.
Describe what should happen from the moment you turn on the computer.
For example, you could start with this request.

.. code-block:: text

   Make this ErdOS 2 laptop work like a traditional desktop. I want a
   graphical login at boot, a bottom panel with open windows and a clock,
   and a password prompt when I wake the laptop. Keep Super for Window
   Overview and Super+Space for the desktop menu.

   Read /usr/share/erdos/customize.md and inspect my current setup.
   Tell me which parts affect everyone on the computer. Show me what
   needs installing, test each change and leave me a way to undo it.

You can make that request in one conversation. The examples below show
how to check each part and how to ask for more.

.. _graphical-login:

Add a graphical login
---------------------

A graphical login lets you choose an account and start a desktop session.
It runs before your personal startup programs, so changing it needs
administrator access and can affect everyone who signs in.

.. code-block:: text

   Replace my console login with a graphical greeter. Choose a display
   manager that can start the existing labwc Wayland session. Show my
   account at startup, require my password and return to the greeter
   when I log out. Keep a working text console for recovery.

ErdOS provides the session entry at
``/usr/share/wayland-sessions/labwc.desktop``. Ask the agent to check
that the display manager sees it and to explain how to restore console
login before making the service the default.

**Try it.** Check that you can sign in on a spare text console first.
After restarting, choose **labwc** at the greeter. Test the desktop menu,
audio and overview. Choose **Logout** and confirm that you return to the
greeter and can sign in again.

.. _screen-locker:

Lock an open session
--------------------

A screen locker keeps your apps open while you step away. Adding a login
screen alone does not lock a running desktop. You can use either feature
independently. For the built-in setup, see :ref:`idle-lock`. If you already
use it, ask for a shortcut and menu entry that run ``erdos-lock`` and keep
your existing timer.

.. code-block:: text

   Add a Wayland screen locker to my account. Check whether Super+L is
   free and use it to lock immediately. Add a Lock entry above Logout
   in my desktop menu. Lock after ten minutes of inactivity and before
   sleep, including when closing the lid puts the laptop to sleep.
   Leave my current power settings alone.

One option is **swaylock** for the lock screen and **swayidle** for idle
and sleep events. Have the agent check for existing idle handlers, test
manual locking first and start only one idle handler at login. The
`swayidle manual <https://manpages.debian.org/testing/swayidle/swayidle.1.en.html>`_
includes an example that waits for the locker before sleep.

**Try it.** Save your work and keep a window open. Test the shortcut and
the menu entry separately. Unlock with your account password and check
that the same window is still there. Then test the idle timer, sleep and
lid-close behavior on your laptop. Sign out and back in and repeat the
tests before relying on automatic locking.

Build a panel, dock or launcher
-------------------------------

A panel can show running windows. A dock can keep favorite apps available
even when they are closed. Ask for either or design your own combination.

.. code-block:: text

   Give me a thin bottom bar. Pin Firefox, Burrow and Twig on the left,
   show running windows in the middle and put volume and a clock on the
   right. Hide the bar in full screen. Let me try it before you make it
   start at login.

An agent can configure an existing tool such as Waybar, add a launcher
such as Rofi, or write a program for a layout you have in mind. Once a
program works, a personal entry under ``~/.config/autostart/`` can launch it
when you sign in. To remove it from startup, remove just that entry.

Create a new tool and put it in Settings
----------------------------------------

.. code-block:: text

   Build a Reading Mode switch. Save my current brightness and volume
   when I turn it on, dim the screen and mute the speakers. Restore the
   saved values when I turn it off. Let me open it from Settings and
   from the desktop menu.

The agent can write the tool in ``~/.local/bin/`` and add a desktop entry
under ``~/.config/erdos/settings.d/``. Close and reopen Settings to find
the tool under **Personal**. Ask it to handle a missing backlight or
disconnected audio device, then try the switch twice to check restoration.

For a different Settings layout, an agent can edit a personal executable
copy of ``/usr/bin/erdos-settings`` in ``~/.local/bin/``. Rename the copy
and reopen Settings to return to the packaged version.

Change Window Overview itself
-----------------------------

For a new way to **open** overview, ask for a gesture. For example, a
four-finger swipe up uses this entry in ``~/.config/erdos/gestures.conf``.

.. code-block:: ini

   [bindings]
   4_up = overview-show

Run ``labwc --reconfigure`` to try it. Restore the old binding or remove
your added line and reload to undo it.

You can also change **what overview does**. This is a larger project
because ErdOS draws the previews inside its window manager, labwc.

.. code-block:: text

   Add a workspace number to each live preview in Window Overview.
   Keep the white selection glow and the menu over the previews.
   Test with windows on two workspaces, then show me how to try the
   new build on my account and switch back.

Point the agent to the `ErdOS labwc fork <https://gitman.io/patx/labwc-erdos>`_
and the installed build information in ``/usr/share/erdos/labwc-build.json``.
Have it test the build in a separate session first. With the default
console login, a tested ``~/.local/bin/labwc`` can override the packaged
compositor for your account. If it fails, rename the personal binary from
a spare console and sign in again. A graphical login may use a different
executable path.

Build your own ErdOS installer
------------------------------

.. code-block:: text

   Make a bootable ErdOS 2 image for my workshop computers. Include my
   drawing apps, menu layout and shortcuts as defaults for new accounts.
   Leave out my personal files, credentials and Wi-Fi profiles. Test the
   live desktop and a fresh offline installation in a virtual machine.

For this project the agent needs the ErdOS 2 source tree. New-account
defaults live under ``config/includes.chroot/etc/skel/``. The
`build instructions <https://github.com/patx/erdos/blob/main/docs/building.md>`_
cover packages, the compositor and creating the ISO. Keep the changes in
your own branch so you can rebuild them against a later release.

Keep changes across updates
---------------------------

Personal settings stay in your home folder when ErdOS packages update.
Ask the agent to record what it changed and how to restore the originals.

.. list-table::
   :header-rows: 1

   * - Desktop feature
     - Personal file or directory
   * - Menu items and submenus
     - ``~/.config/labwc/menu.xml``
   * - Keyboard shortcuts and tiling
     - ``~/.config/labwc/rc.xml``
   * - Borders and colors
     - ``~/.config/labwc/themerc-override``
   * - Swipe actions
     - ``~/.config/erdos/gestures.conf``
   * - Super key and workspace behavior
     - ``~/.config/erdos/session.ini``
   * - Extra Settings entries
     - ``~/.config/erdos/settings.d/``
   * - Commands saved by Startup apps
     - ``~/.config/labwc/autostart``
   * - Individual startup launchers
     - ``~/.config/autostart/``

For system services, keep local configuration under ``/etc`` and ask
which service to disable or restore if you change your mind. Test startup,
login and locking again after major upgrades.

Personal copies of programs take priority over packaged updates when you
run them. Keep the source changes and rebuild or merge fixes as needed.
See :doc:`upgrades` for comparing your setup with newer defaults.
