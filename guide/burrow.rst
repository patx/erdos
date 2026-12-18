Burrow file manager
===================

Press :kbd:`Super+E` or choose **File Manager** in the :doc:`menu`.
Burrow opens your home folder. A new account may have very few folders.
You can make the ones you need as you go.

.. figure:: images/burrow.png
   :alt: Burrow showing the Home and Trash sidebar and folders in Grid View.

   Home shows your own files. The folders in this example were created by the user.

Make a folder and keep it handy
-------------------------------

#. Choose **Home** in the sidebar. Right-click a blank area of the file
   view and choose **New Folder…**. Enter ``Projects``.
#. Right-click **Projects** and choose **Add Bookmark**, or drag the
   folder to the sidebar. Drag the bookmark up or down to change its order.
#. Open another folder, then click **Projects** in the sidebar to return.
   Right-click the bookmark and choose **Remove Bookmark** when you no
   longer need the shortcut. The folder stays in your home directory.

Use the toolbar menu to switch between **Grid View** and **List View**.
Use :kbd:`Ctrl+=` and :kbd:`Ctrl+-` to change the size of items.

Go directly to a location
--------------------------

Select the location bar, type a path and press :kbd:`Enter`. Try ``/usr/share/erdos``
to see files supplied with the desktop. Return to **Home** and press
:kbd:`Ctrl+H` to reveal names beginning with a dot. Open ``.config``
to find your desktop settings. Press :kbd:`Ctrl+H` again to hide them.

For a shared folder, enter a server address instead. See
:doc:`advanced-network`. To run a command in the current folder,
right-click empty space and choose **Open in Terminal**.

Open, rename and move files
---------------------------

* Double-click a file to open it in its usual application. For a one-time
  choice, right-click it and choose **Open With…**. You can select several
  files and right-click one of the selected files to open them together.
* Select a file and press :kbd:`F2` to rename it. Keep the extension
  when renaming a document, for example ``notes.txt`` to ``trip.txt``.
* Press :kbd:`Ctrl+C` to copy or :kbd:`Ctrl+X` to move. Open the destination
  and press :kbd:`Ctrl+V`. For an important transfer between drives, copy
  first and check the new file before removing the original.

Use a removable drive
---------------------

Connect the drive and choose its entry in the sidebar. Check the drive’s
contents before pasting. Wait for copying to finish and open a copied
file from the drive. Close files and terminal windows using the drive,
then use the eject button beside the device. If it is busy, check
:doc:`overview` for another window using it and try again.

Recover a file from Trash
-------------------------

Select a disposable local file and press :kbd:`Delete`. Choose **Trash**
in the sidebar, right-click the file and choose **Restore**. Look in the
original folder. If that folder has been moved, check the error message
and recreate the original folder before trying again.

.. warning::

   **Delete Permanently** and **Empty Trash** remove the recovery copy.
   Some removable drives and network locations do not support Trash.
   Read the prompt before agreeing to a deletion.

For a separate copy you can recover even if a drive fails, see :doc:`backups`.
