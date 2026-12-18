.. _find-a-setting:

Settings app
============

Press :kbd:`Super+I` or open the :doc:`menu` and choose **Settings**.
Use this app to change the desktop, connect devices, manage users and
install updates. To start it from :doc:`Sakura <sakura>`, run
``erdos-settings``.

.. figure:: images/settings.png
   :alt: Settings with a list of pages on the left and Appearance controls on the right.

   Choose a page on the left. Scroll on the right to see all of its controls.

Find a control
--------------

Settings normally opens on **Appearance**. The sidebar scrolls separately
from the controls. To reach **Software updates** or **About**, move the
pointer over the sidebar and scroll down.

To use the keyboard, press :kbd:`Tab` or :kbd:`Shift+Tab` to move focus.
Use the arrow keys in a list, :kbd:`Space` to toggle a switch and
:kbd:`Enter` to activate a button.

Try a change and undo it
------------------------

#. Select **Mouse** and note the current **Pointer speed**.
#. Move the slider a little. **Undo changes** and **Apply** appear
   when you have a pending edit.
#. Choose **Undo changes**. Check that the slider returns to its
   original position and the buttons disappear.
#. Move it again and choose **Apply**. Move your mouse across the
   desktop to test the new speed. For a laptop trackpad, use the
   separate **Touchpad** page.
#. To restore a value after applying, set it back and apply again.

Change one page at a time
-------------------------

**Apply** saves the changes on the page you are viewing. **Undo changes**
discards edits on that page that you have not applied. If you switch pages
before applying, return to the original page to finish. Write down the
original value when experimenting so you can set it again later.

If you close Settings with pending edits, choose **Cancel** to
return to them. **Discard and close** discards the unsaved edits. If a message says
that some changes were applied, check which edits remain before retrying.

Some pages work differently.

* **Startup apps** uses **Save**. Test the program at your next sign-in.
* **Displays** gives you a timed test. If you lose the picture, wait
  for the previous display settings to return.
* **Accounts**, **Idle & Lock** and **Software updates** open a terminal for some actions.
  Read the prompts and wait for the result. **Undo changes** cannot
  reverse a completed account or package operation.

Choose a page
-------------

.. list-table::
   :header-rows: 1
   :widths: 37 63

   * - In the sidebar
     - What you can do
   * - Network
     - :doc:`Connect to Wi-Fi <network>` or :doc:`edit IP addresses <advanced-network>`.
   * - Bluetooth
     - :doc:`Pair headphones and reconnect a device <network>`.
   * - Displays
     - :doc:`Change scale and arrange monitors <hardware>`.
   * - Sound
     - :doc:`Select speakers and a microphone <hardware>`.
   * - Power
     - :doc:`Check battery health and choose lid actions <hardware>`.
   * - Idle & Lock
     - :ref:`Install optional screen locking and set an idle timer <idle-lock>`.
   * - Appearance
     - :doc:`Set a background, font and window buttons <appearance>`.
   * - Default apps
     - :doc:`Change what opens files and links <session>`.
   * - Touchpad
     - :doc:`Change tapping and scrolling <input>`.
   * - Mouse
     - :doc:`Adjust pointer speed and swap buttons <input>`.
   * - Keyboard
     - :doc:`Switch layouts or edit an app shortcut <input>`.
   * - Workspaces
     - :doc:`Set a workspace count <workspaces>` or change how :doc:`overview` opens.
   * - Gestures
     - :doc:`Assign an action to a swipe <input>`.
   * - Desktop menu
     - :doc:`Reorder launchers or change the menu gesture <menu>`.
   * - Accounts
     - :doc:`Change your password or manage local users <accounts>`.
   * - Startup apps
     - :doc:`Choose programs to run at sign-in <session>`.
   * - Printing
     - :doc:`Set up a printer or inspect the queue <printing>`.
   * - Date & time
     - :doc:`Set the clock and time zone <language>`.
   * - Language & region
     - :doc:`Choose a language and regional formats <language>`.
   * - Software updates
     - :doc:`Refresh package lists, install updates or free space <software>`.
   * - About
     - :doc:`Check your version <upgrades>` or :doc:`collect a problem report <contributing>`.

If you add personal Settings tools, a **Personal** section can also appear.
See :doc:`agent` for an example.

.. _idle-lock:

Idle & Lock
-----------

Screen locking is optional. Open **Settings → Idle & Lock**. If you already
have both tools, the controls appear immediately. Otherwise, the page lists
what is missing. **swaylock** locks the screen and **swayidle** watches for
inactivity or sleep.

.. figure:: images/idle-setup.png
   :alt: Idle & Lock listing swaylock and swayidle as missing, with Install and Check again buttons.

   Settings lists only the tools you still need.

#. Choose **Install…** and follow the terminal prompts. You need an internet
   connection and administrator access. Settings asks APT for just the missing
   tools and skips recommended extras. If you installed them in another
   terminal, choose **Check again**.
#. Choose **Swaylock settings** to use your existing configuration or
   swaylock's defaults. For **Solid color**, pick a color. **Blurred wallpaper**
   uses the desktop wallpaper without capturing your windows.
#. Choose **Apply** after making changes. Save your work and choose
   **Lock now** to test the saved appearance. Type your account password
   and press :kbd:`Enter` to return to your desktop.
#. Turn on **Lock when idle** and choose a delay from 1 to 240 minutes.
   **Lock before sleep** works independently. Choose **Apply**, then test
   each option you enabled. For example, set a one-minute delay, leave the
   keyboard and mouse alone and check for the password prompt.

.. figure:: images/idle-options.png
   :alt: Lock screen controls with blurred wallpaper, a five-minute timer and lock before sleep selected.

   In this example the screen locks after five minutes or before sleep.

**Install…** also assigns :kbd:`Ctrl+L` to ``erdos-lock`` for your account
if the desktop shortcut is free. It works even with both switches off.
This takes priority over app shortcuts, including the address bar in
Firefox and Burrow. To use :kbd:`Ctrl+L` in apps again, change or remove
the ``erdos-lock`` entry in **Settings → Keyboard**. Detecting tools
installed outside Settings leaves your shortcuts unchanged.

Both switches start off. Turning both off and choosing **Apply** stops the
idle monitor started by Settings. The packages stay installed and you can
still use **Lock now** or assign the command ``erdos-lock`` to a shortcut
in :doc:`Keyboard <input>`.

These choices apply to your account. Settings leaves your swaylock and
swayidle files alone. If you already start swayidle yourself, keep both
switches off to continue using your own rules. To switch to Settings,
remove your old startup entry and sign out and back in first.

If a page is missing
--------------------

Open **About** to check the desktop package version. For example,
**Accounts** was added in ``erdos-desktop 2.0.0+2``. On an older Frigate
installation, :doc:`install updates <software>`, close Settings and open
it again. To check the installed version in a terminal, run
``dpkg-query -W erdos-desktop``.
