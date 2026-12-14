Printers and print jobs
=======================

For a digital copy, try **Save to PDF** in :doc:`firefox` first.
For a physical printer, ErdOS can install CUPS, the service that
manages printers and their queues.

Enable printing
---------------

#. Connect to the internet. Turn on the printer and connect its USB
   cable, or join the printer’s network.
#. Open **Settings → Printing**. If **Manage…** is already available,
   skip to adding a printer.
#. Choose **Set up…**. The terminal refreshes the package lists and
   prompts you to install printer support. Read the package changes.
#. On success, save open documents before accepting the logout prompt.
   To stay signed in for now, type ``later`` and press :kbd:`Enter`.
   Sign out and back in before administering printers.

Add and test a printer
----------------------

Open **Printing → Manage…**. This opens the local CUPS interface at
``http://localhost:631/`` in your browser.

#. Under **Administration**, choose **Add Printer**. If the local
   service asks you to authenticate, use your own authorized account.
#. Select the printer by model and location. If a work printer is
   missing, ask for its connection address and driver information.
#. Give the queue a name you can recognize. Keep sharing disabled unless
   you intend other computers to use this computer as their print server.
#. Check the paper size. Open the printer’s queue and print a test page.
   Then try :kbd:`Ctrl+P` from Twig and select the same queue.

A document is stuck
-------------------

Open **Manage… → Jobs**. Check which printer received the job. Cancel
your duplicate jobs before retrying. Check the paper, connection and
printer display. If the queue is paused, clear the underlying problem
before resuming it.

If the management page fails to open, return to **Printing** and let
Settings check the local service. A network printer can be offline
while the local management page is still available.

The `CUPS administration guide <https://openprinting.github.io/cups/doc/admin.html>`_
also describes the local interface and tools for managing queues.
