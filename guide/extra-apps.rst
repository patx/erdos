Add apps for everyday tasks
===========================

Start with the four :doc:`default applications <apps>`. Firefox can
display a PDF or an image, and Twig can edit plain text. For other tasks
you can install individual Debian packages through :doc:`APT <software>`.
The examples below are optional additions.

Choose a program
----------------

.. list-table::
   :header-rows: 1

   * - Task
     - Application
     - Package to inspect
   * - Write a formatted document
     - LibreOffice Writer
     - ``libreoffice-writer``
   * - Work with a spreadsheet
     - LibreOffice Calc
     - ``libreoffice-calc``
   * - Read mail in a desktop app
     - Thunderbird
     - ``thunderbird``
   * - Play audio and video files
     - VLC
     - ``vlc``
   * - Browse photos
     - Eye of GNOME
     - ``eog``
   * - Open ZIP archives
     - Archive Manager
     - ``file-roller``

Try an archive manager
----------------------

#. Open :doc:`sakura` and run ``sudo apt update``. Read any errors
   before continuing.
#. Run ``apt show file-roller`` to check the description. Then run
   ``sudo apt install file-roller``. Review the additional dependencies
   and required space. You can decline at the prompt.
#. In Burrow, right-click a ZIP file, choose **Open With…** and select
   Archive Manager. Review the contents and extract them into a new
   folder so you can check the results before merging files.
#. Reopen **Applications** from the desktop menu to find the installed
   launcher. To add a top-level entry, see :doc:`menu`.

For another app, substitute its package name in the inspection and
installation commands. A package can bring in related components.
The size shown for a single package can be much smaller than the total
change APT proposes.

If you remove an app later, first switch away from any :doc:`default
or startup entry <session>` that uses it. Keep your documents backed up
independently of the program.
