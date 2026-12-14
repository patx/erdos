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
* **Accounts** and **Software updates** open a terminal for some actions.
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

If a page is missing
--------------------

Open **About** to check the desktop package version. For example,
**Accounts** was added in ``erdos-desktop 2.0.0+2``. On an older Frigate
installation, :doc:`install updates <software>`, close Settings and open
it again. To check the installed version in a terminal, run
``dpkg-query -W erdos-desktop``.
