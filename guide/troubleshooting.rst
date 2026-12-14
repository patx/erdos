Troubleshooting
===============

I see a blank desktop after signing in
--------------------------------------

Press :kbd:`Super+Space`. If the :doc:`menu` appears, the desktop is
running. Open an app, then tap :kbd:`Super` to check :doc:`overview`.
If you are still at a text console, check that you signed in locally on
the first console using a regular account.

My touchpad click opens the wrong menu
--------------------------------------

Open **Settings → Desktop menu** and check the three-finger click option.
Under **Touchpad**, check tap-to-click for taps and clickfinger support
for physical clicks. Try :kbd:`Super+Space` while you test. Three-finger
swipes have separate settings.

.. _missing-firmware:

Wi-Fi worked from USB but the adapter is missing
------------------------------------------------

Check that the adapter is connected and enabled. Restart with the adapter
attached and compare **Settings → Network** with the live session.
The live image has the full firmware set. A standard installation keeps
packages based on hardware detected at installation time.

If you have a working connection, such as Ethernet, you can restore the
bundled firmware families. Review the extra disk space before confirming.

.. code-block:: bash

   sudo apt update
   sudo apt install firmware-amd-graphics firmware-intel-graphics \
     firmware-sof-signed firmware-iwlwifi firmware-atheros \
     firmware-brcm80211 firmware-mediatek firmware-realtek

Reboot and check the adapter again. For a future installation on removable
hardware, see :doc:`install`.

The screen went blank after a display change
--------------------------------------------

Wait for the 15-second trial to expire without confirming. Once the old
layout returns, change one setting at a time. See :doc:`hardware`.

Package lists will not refresh
------------------------------

Check internet access and **Settings → Date & time**. Read the first error
from ``sudo apt update``. If it persists, record the exact message and
your installed version. Keep signature verification enabled.
See :doc:`contributing` for reporting a reproducible issue.

The menu stopped opening after an edit
--------------------------------------

Press :kbd:`Super+Enter`. Run ``erdos-menu`` in the terminal. It should
print menu XML. If an error mentions a line and column, open your
``~/.config/labwc/menu.xml`` in Twig and use :kbd:`Ctrl+J` to inspect
the line. Check the line just before it as well.

If your account has no menu file, ErdOS can use the example under
``/etc/skel/.config/labwc/menu.xml``. If you have a broken personal
copy, save it separately before restoring a :doc:`backup <backups>`.
Settings may also have kept ``menu.xml.previous`` alongside it. Compare
that copy before deciding which one to restore. Close and reopen the menu.

An app opens twice at login
---------------------------

Check :doc:`session` for a duplicate entry. An application can also
have its own option to start at login. Disable one method at a time
and test after signing out and back in.

Sound goes to the wrong device
------------------------------

Open **Settings → Sound**. Check the selected playback device and mute
switch. If you just plugged in a monitor, its HDMI audio output can
appear alongside your speakers. Apply or discard pending edits before
refreshing the list. Check the volume and mute button in the app too.

.. _console-recovery:

Recover from a failed desktop startup
-------------------------------------

If a custom startup command or personal labwc build stops the desktop
from opening, try :kbd:`Ctrl+Alt+F2`. Sign in at the second console with
your normal account. It is normal for this console to stay in text mode.

#. Run ``ls -la ~/.config/labwc``. Identify the file you last changed.
   Compare it with the copy you saved before editing. If you changed a
   startup launcher, also check ``~/.config/autostart``.
#. Restore just the affected file from your own backup. If you installed
   a personal compositor, see :doc:`agent` for returning to the packaged
   version. Keep your changed copy for diagnosis.
#. Type ``exit`` to sign out of the spare console. Try :kbd:`Ctrl+Alt+F1`
   to return to the first console. A running desktop may still contain
   unsaved work. Save it before logging out and signing back in.

If the problem persists, record the last visible error and whether
the :doc:`live desktop <live>` starts. Include those details in :doc:`contributing`.
