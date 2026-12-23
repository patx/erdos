.. _find-a-setting:

Settings app
============

Press :kbd:`Super+I` or open the :doc:`menu` and choose **Settings**.
Use this app to change the desktop, connect devices, manage users and
install updates. To start it from :doc:`Husk <husk>`, run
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
* **Accounts**, **Power** and **Software updates** open a terminal for some actions.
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
     - :ref:`Set sleep and screen lock timers <idle-lock>` or :doc:`check battery health and lid actions <hardware>`.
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
     - :ref:`Check CPU, RAM and storage <current-usage>`, :doc:`check your version <upgrades>` or :doc:`collect a problem report <contributing>`.

If you add personal Settings tools, a **Personal** section can also appear.
See :doc:`agent` for an example.

.. _idle-lock:

Sleep and screen lock
---------------------

Open **Settings → Power**. Sleeping saves power. Locking keeps your
windows open and requires your password to get back in. You can use
either feature on its own or both together.

.. figure:: images/idle-setup.png
   :alt: Power with Sleep now, a disabled sleep timer and an optional screen lock installer.

   You can set a sleep timer without installing a screen locker.

**To save power**, turn on **Sleep after inactivity**, set the number
of minutes (1 to 1,440) and choose **Apply**. The same delay applies on
battery and external power. **Sleep now** suspends immediately. Both
controls appear on computers that support sleep. If another session is
signed in, the system may require approval to sleep. The timer cannot
answer a password prompt. Use **Sleep now** in that case.

**To require a password**, choose **Install…** beside **Screen lock**.
If the tools are already installed, the controls appear directly. If you
installed them while Settings was open, choose the refresh icon beside
**Install…**.

#. Save your work and choose **Lock now**. Type your account password and
   press :kbd:`Enter` to return to the desktop.
#. Turn on **Lock after inactivity** and set a delay (1 to 240 minutes)
   to lock the screen while the computer stays awake.
#. Turn on **Lock before sleep** to require a password on wake, even
   when you choose **Sleep now** or close the lid to suspend.
#. Choose **Apply**. Test your settings before leaving the computer unattended.

.. figure:: images/idle-options.png
   :alt: Power with separate sleep and lock timers and Lock before sleep enabled.

   Set the lock timer shorter than the sleep timer to lock first.

Expand **Lock screen appearance** to choose **Solid color**, **Blurred
wallpaper** or **Swaylock settings**. The blurred image uses your wallpaper
without capturing open windows. **Swaylock settings** uses your own
configuration or swaylock's defaults. Choose **Apply** before testing
the new look with **Lock now**.

New screen lock installs through Settings assign :kbd:`Super+L` to
``erdos-lock`` if the shortcut is free. You can change or remove it in
:doc:`Keyboard <input>`. Existing shortcuts stay as you set them.

**What gets installed?** The sleep timer uses **swayidle**. Screen locking
uses **swaylock** and shares the same idle monitor. If packages are
missing, follow the terminal prompts to install them. This requires
internet access and administrator privileges. Automatic sleep and locking
are off by default. Turning off both timers and **Lock before sleep**
stops the monitor for your account and leaves the packages installed.

If you already start swayidle yourself, keep these switches off to retain
your own rules. To switch to Settings, remove the old startup entry and
sign out and back in first.

.. _current-usage:

Check CPU, RAM and storage
--------------------------

Open **Settings → About**. The three bars under **Current usage**
refresh every three seconds while the page is visible. CPU usage
starts at **Measuring…** until the second reading arrives.

.. figure:: images/about-usage.png
   :alt: About showing CPU, RAM and Storage bars above the system information.

   In this example, CPU usage is 17%, RAM usage is 2.40 GiB and storage usage is 48 GiB.

* **CPU** shows the percentage of processor time in use across all cores.
  On a four-core system, one fully busy core and three idle cores give about 25%.
* **RAM** shows the memory in use after subtracting what Linux can make
  available to applications, including reusable cache.
* **Storage** covers the root filesystem (``/``). It includes installed
  apps and files stored there. A separate home partition or USB drive
  has its own capacity and is excluded.

Choose **Copy system information** to copy the displayed readings along
with your system details. **Refresh information** also updates the
hardware and software details below the bars.

If a page is missing
--------------------

Open **About** to check the desktop package version. For example,
**Accounts** was added in ``erdos-desktop 2.0.0+2``. On an older Frigate
installation, :doc:`install updates <software>`, close Settings and open
it again. To check the installed version in a terminal, run
``dpkg-query -W erdos-desktop``.
