Wi-Fi, Bluetooth and printing
=============================

Join Wi-Fi
----------

#. Press :kbd:`Super+Space` and select the Wi-Fi row, or open
   **Settings → Network**.
#. Turn on Wi-Fi and choose **Scan for networks**. Select your network
   and enter its password if required.
#. Choose **Connect**. Check the connection and internet indicators.
   A connected network can still require a sign-in page in your browser.

Expand **Saved networks**, select a network and choose **Connect saved network**.
Use **Disconnect Wi-Fi** to leave the current connection. Choose
**Refresh status** to check the connection again. For static addresses
and enterprise authentication, see :doc:`advanced-network`.

Connect Bluetooth headphones
----------------------------

#. Put the headphones in pairing mode. Open **Settings → Bluetooth**,
   enable the adapter and scan.
#. Select your headphones. Pair them and confirm any matching code.
   Connect the device once it appears in the paired list.
#. Open **Sound** and select the headphones as the output. If they
   are missing, use **Refresh devices**. See :doc:`hardware`.

Disconnecting keeps the pairing. Forgetting the device means you will
need to pair it again.

Add a printer
-------------

Printing support is optional. Connect to the internet and open
**Settings → Printing**. Choose **Set up…** to install and enable CUPS.
Read the terminal prompts and enter your account password when requested.

Save your work and sign out after setup so your account gains printer
administration access. Sign back in, return to **Printing** and choose
**Manage…**. Add the printer in the browser and print a test page before
trying it from an application. For the queue and test page, see :doc:`printing`.

Use an Ethernet cable
---------------------

Connect the cable to your computer or dock. Open **Network** and choose
**Refresh status**. On a typical home network, the router supplies an
address automatically. If Wi-Fi is also connected, use ``nmcli device status``
in Sakura to check each device separately. For a network that requires a
fixed address, see :doc:`advanced-network`.
