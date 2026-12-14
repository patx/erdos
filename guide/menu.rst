Desktop menu
============

Use the desktop menu to **start something new**. To return to something
already running, open :doc:`overview`.

.. figure:: images/desktop-menu.png
   :alt: ErdOS menu with app launchers, workspaces, status rows and power actions.

   This virtual machine has no Wi-Fi adapter or audio output. On a laptop, the menu can also show Wi-Fi signal and battery status.

Open the menu
-------------

* **Keyboard** — Press :kbd:`Super+Space` or the Menu key.
* **Mouse** — Right-click the wallpaper. Inside an app, right-click usually
  opens that app’s own menu. Hold :kbd:`Super` while right-clicking to
  request the desktop menu if that shortcut is enabled.
* **Touchpad** — Click with three fingers when the menu gesture is enabled.
  A three-finger tap also needs tap-to-click.

The menu appears at the pointer. Click an item, or use :kbd:`Up` and
:kbd:`Down` to highlight it and :kbd:`Enter` to select it. Use
:kbd:`Right` to enter a submenu and :kbd:`Left` to go back.
Press :kbd:`Super+Space` again or press :kbd:`Escape` to close the menu.
In :doc:`overview`, both shortcuts return you to the same window preview.

Find and launch an app
----------------------

The first four entries launch your default terminal, browser, file manager
and text editor. **Settings** opens the desktop controls.

* Choose **Applications** to browse installed programs by category.
* Choose **Workspaces** to find windows by workspace. For a visual list
  of open windows, tap :kbd:`Super` instead.

Read the status rows
--------------------

Select a row to open its Settings page. Reopen the menu to refresh the
readings.

.. list-table::
   :header-rows: 1

   * - Example
     - What it means
     - Opens
   * - 9:42 AM · 04/16/26
     - Local time and date
     - Date & time
   * - Wi-Fi: Home · 87%
     - Network name and signal strength
     - Network
   * - Volume: 54%
     - Current output level, or **Muted**
     - Sound
   * - Battery: 82% · Charging
     - System battery level and charging state
     - Power

Wi-Fi strength does not measure internet speed. The Wi-Fi and battery
rows can be absent on machines without those devices.

End your session
----------------

Save your files first. **Logout** returns to the console sign-in prompt.
**Reboot** restarts the computer. **Power off** shuts it down.

Change the menu
---------------

Press :kbd:`Super+I` and choose **Desktop menu**. Add an installed app
or a custom command, move an entry, or remove one. Choose **Apply**, then
reopen the menu. Removing a launcher leaves the app installed.

If you prefer middle-click on the touchpad, turn off **Open menu with a
three-finger click**. A physical mouse’s middle button is independent.
For the menu over the grid of windows, see :ref:`overview-menu`.

Put a favorite app near the top
-------------------------------

.. figure:: images/menu-edit.png
   :alt: Desktop menu settings showing the two mouse and touchpad options, item list and editing buttons.

   A status row can be listed here even when the device it describes is absent.

#. Choose **Add app**, select the application and give it a short **Name**.
   Leave the field empty to use the application’s own name.
#. Choose **Done**. Select the new entry and use **Up** or **Down** to
   position it. Choose **Add divider** if you want a separator.
#. Choose **Apply** and reopen the desktop menu. Launch the app to
   check the result.
#. To undo the addition, select that row, choose **Delete** and apply.
   The automatic **Applications** list still includes the installed app.

For a launcher that opens a specific page, try :doc:`agent-project`.
To launch a program when you sign in instead, use :doc:`session`.
