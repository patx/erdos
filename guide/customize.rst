Personalize your desktop
========================

Press :kbd:`Super+I` to open **Settings**. Select a section in the
sidebar. See :doc:`settings` for the full list. **Apply** saves pending edits on that page. **Undo changes**
discards pending edits. You can switch sections without losing a draft.

.. figure:: images/settings.png
   :alt: ErdOS Settings showing the sidebar, appearance controls and desktop background options.

   The sidebar groups controls by task. Scroll down for additional sections.

Appearance and window buttons
-----------------------------

Open **Appearance** to choose a background color or image, font, cursor,
icon theme and window style. New profiles show just the close button on
the left. Under **Window buttons**, enable minimize and maximize buttons
or move the controls to the right. Some apps draw their own title bars.
See :doc:`appearance` to restore the original wallpaper.

Keyboard, mouse and touchpad
----------------------------

* **Keyboard** controls layouts, repeat speed, delay and Caps Lock.
  Double-click a shortcut to edit it. Choose **Add shortcut**, select an
  installed app, enter a free key combination and apply.
* **Mouse** changes speed, acceleration, scrolling and handedness.
  **Touchpad** controls tapping, pointer speed and disabling the pad while
  typing or using an external mouse.
* **Gestures** changes swipe distance and three- or four-finger actions.
  Change the three-finger **click** under **Desktop menu** instead.
  See :doc:`shortcuts` for the original bindings.

Try :doc:`input` to set up multiple layouts and test a new gesture.

Start an app at login
---------------------

#. Open **Startup apps**, choose an application and add it.
#. Choose **Save**. Log out and back in to test it.
#. To stop the app starting automatically, remove its entry and save.
   The running copy remains open until you close it. See :doc:`session`.

Choose your language and time
-----------------------------

In **Language & region**, choose the language and regional formats,
apply the changes and sign in again. Keyboard layouts are separate.
Use **Date & time** to choose the time zone and enable automatic time.
The desktop menu uses a 12-hour clock. See :doc:`language` for translations and formats.

Keep personal changes
---------------------

Your shortcuts and menu live in ``~/.config/labwc/rc.xml`` and
``~/.config/labwc/menu.xml``. Personal gesture mappings live in
``~/.config/erdos/gestures.conf``. Back up these files before manual edits.
For a guided example, see :doc:`agent`. The installed reference at
``/usr/share/erdos/customize.md`` also covers custom tiling, startup
programs and additional Settings pages.
