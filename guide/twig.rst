Twig text editor
================

Choose **Text Editor** from the :doc:`menu` or press :kbd:`Super+T`.
Twig opens one document per window. Its editing commands are available
from the keyboard, so you can start typing without finding a toolbar.

Write and save a note
---------------------

#. Type a heading, then a few lines. Try writing ``Check the tide on Friday.``
   and ``Pack the camera on Friday.`` on separate lines.
#. Press :kbd:`Ctrl+S`. Choose your home folder and save as ``notes.txt``.
   Look at the title to check the name.
#. Press :kbd:`Ctrl+N` to open a blank window. Tap :kbd:`Super` to switch
   back to your note. Close the blank window with :kbd:`Ctrl+W` when ready.
#. Open :doc:`burrow` and locate the saved file. To open it explicitly in
   Twig, right-click it and use **Open With…**.

To keep the original before making changes, use :kbd:`Ctrl+Shift+S` and
choose a different name. Check the name in the title bar before editing.

Find and replace text
---------------------

.. figure:: images/twig.png
   :alt: Twig with a short field note and the Find and Replace dialog open.

   Search within the current document. Another Twig window has its own document.

#. Press :kbd:`Ctrl+F` and enter ``Friday``. Use :kbd:`Ctrl+G` for the next
   match or :kbd:`Ctrl+Shift+G` for the previous one.
#. Press :kbd:`Ctrl+R` to focus the replacement field. Type ``Saturday``
   and press :kbd:`Enter` to replace the current occurrence.
#. Read both lines. Use :kbd:`Ctrl+Z` to undo a change or
   :kbd:`Ctrl+Shift+Z` to redo it. Save when the text is correct.

Edit a configuration file
-------------------------

Press :kbd:`Ctrl+O` to choose a file. If a program reports an error on
a particular line, press :kbd:`Ctrl+J` and enter its number. For indented
text, select lines and use :kbd:`Tab` or :kbd:`Shift+Tab` to change their
indentation. :kbd:`Ctrl+D` deletes the current or selected lines.

Make a :doc:`backup <backups>` before changing a working configuration.
If the file is read-only, use **Save As** to keep a working copy in your
home folder. Saving a copy leaves the active configuration unchanged.

Print or close
--------------

Use :kbd:`Ctrl+P` to print. See :doc:`printing` for printer setup.
:kbd:`Ctrl+W` closes one window. :kbd:`Ctrl+Q` quits Twig and can prompt
about several unsaved documents. Check each filename before discarding edits.
