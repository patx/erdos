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
