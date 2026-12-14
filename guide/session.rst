Default apps and startup
========================

Choose **Default apps** to change which program a shortcut opens.
Choose **Startup apps** to open a program automatically when you sign in.
Adding an entry to the :doc:`menu` simply gives you another place to
launch it.

Change what opens a file or link
--------------------------------

.. figure:: images/defaults.png
   :alt: Default apps showing the terminal, browser, file manager and text editor choices.

   The same four choices drive the standard launchers and their shortcuts.

#. :doc:`Install <software>` the new program first.
#. Open **Settings → Default apps** and choose **Refresh application list**.
#. Pick a program and choose **Apply**. Open a new window using the
   relevant shortcut. Existing windows keep running.

.. list-table::
   :header-rows: 1

   * - Role
     - Shortcut
     - What else to test
   * - Terminal
     - :kbd:`Super+Enter`
     - **Terminal** in the menu
   * - Web Browser
     - :kbd:`Super+B`
     - A web link from another app
   * - File Manager
     - :kbd:`Super+E`
     - A folder opened from another app
   * - Text Editor
     - :kbd:`Super+T`
     - A plain text file in Burrow

A launcher that names a particular app directly will keep opening that
app. If only one type of document needs a different program, try
**Open With…** in Burrow first.

Open an app at sign-in
----------------------

.. figure:: images/startup.png
   :alt: Startup apps showing the application picker, list and advanced startup commands.

   The list starts empty on this account. The desktop also has its own startup commands.

#. Choose **Settings → Startup apps → App to start**. Pick an installed
   app, such as Burrow, and choose **Add app**.
#. Check that the app appears once in the list and choose **Save**.
   Save any documents, log out and sign back in.
#. To undo this, select the entry, choose **Remove selected app** and
   save. The current window stays open until you close it.

If the app opens twice, check for a separate startup switch on the same
page and the app’s own preferences. **Advanced startup commands** shows
the login script at ``~/.config/labwc/autostart``. Keep the existing
ErdOS session lines. Personal desktop entries can also live in
``~/.config/autostart/``. See :doc:`agent-workflow` for testing a
custom program before adding it to startup.
