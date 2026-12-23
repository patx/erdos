Keyboard shortcuts and gestures
===============================

These are the defaults for a new profile. Review or edit them in
**Settings → Keyboard** and **Settings → Gestures**.

After updating to desktop 2.2.1, sign out and back in. The new workspace
keys apply automatically if your keyboard section still matches the
Frigate 2.2 defaults. If you customized it, your bindings stay in place.
To adopt the new keys, check for conflicts in **Settings → Keyboard**.
In ``~/.config/labwc/rc.xml``, use ``W-1`` for ``GoToDesktop`` and ``W-S-1``
for ``SendToDesktop`` with ``<follow>yes</follow>`` for workspace 1.
Repeat for 2–9, then run ``labwc --reconfigure``.

Desktop and apps
----------------

.. list-table::
   :header-rows: 1

   * - Keys
     - Action
   * - Power button (short press)
     - Open the :doc:`power-off confirmation <menu>` on the unlocked desktop
   * - :kbd:`Super` (tap)
     - Open or close :doc:`overview`
   * - :kbd:`Super+Space`
     - Open or close the :doc:`menu`, including in overview
   * - :kbd:`Super+I`
     - Settings
   * - :kbd:`Super+Enter`
     - Terminal
   * - :kbd:`Super+E`
     - File manager
   * - :kbd:`Super+T`
     - Text editor
   * - :kbd:`Super+B`
     - Browser

Installing the :ref:`screen locker <idle-lock>` through **Settings → Power**
adds :kbd:`Super+L` to lock immediately if that shortcut is free.
Change the ``erdos-lock`` entry in **Keyboard** to use another shortcut.

Windows and workspaces
----------------------

.. list-table::
   :header-rows: 1

   * - Keys
     - Action
   * - :kbd:`Super+Tab`
     - Cycle windows on this workspace. Add Shift to reverse.
   * - :kbd:`Super+Ctrl+Left / Right`
     - Previous or next window
   * - :kbd:`Super+Left / Right`
     - Snap to the left or right half
   * - :kbd:`Super+Up / Down`
     - Maximize or restore
   * - :kbd:`Super+H`
     - Minimize
   * - :kbd:`Super+Q` or :kbd:`Alt+F4`
     - Close the focused window
   * - :kbd:`Super+Shift+O`
     - Show the Workspaces menu
   * - :kbd:`Super+1–9`
     - Switch to the numbered workspace
   * - :kbd:`Super+Shift+1–9`
     - Move the focused window there and follow it
   * - :kbd:`Super+keypad 7 / 9 / 1 / 3`
     - Tile to the corresponding corner

Screenshots
-----------

* **Full screen** — :kbd:`Print Screen` or :kbd:`Super+Ctrl+S`
* **Focused window** — :kbd:`Alt+Print Screen` or :kbd:`Super+Alt+S`
* **Selected area** — :kbd:`Shift+Print Screen` or :kbd:`Super+Shift+S`,
  then drag a rectangle.

Look in ``~/Pictures/Screenshots/`` for the PNG files. See :doc:`screenshots` for
selecting an area and assigning a swipe.

Touchpad
--------

* **Three-finger click** opens the menu when enabled.
* **Three fingers up / down** open or close overview.
* **Three fingers left / right** select the previous or next window.
* **Four fingers left / right** move to the next or previous workspace.
* **Four fingers up / down** are available for your own actions.

Volume, mute, microphone mute and brightness keys work on supported
hardware. Some laptops require holding :kbd:`Fn`.
