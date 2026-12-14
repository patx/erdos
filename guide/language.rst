Language, region and clock
==========================

To change the language in an app, use **Language & region**. If the
letters you type are wrong, start with :doc:`input`. If the hour is
wrong but the minutes are correct, start with **Date & time**.

Choose language and regional formats
------------------------------------

.. figure:: images/language.png
   :alt: Language and region selectors with the section for downloading translations below them.

   Language and region can differ. You can read menus in one language and use another region’s currency format.

#. Press :kbd:`Super+I` and choose **Language & region**.
#. Type a language or country and choose a matching entry from the list
   for both **Language** and **Region**. Region controls formats such
   as dates, numbers and currency.
#. Choose **Apply**. Review the terminal prompt and enter your account
   password if requested. The change affects all users.
#. Save your work, sign out and back in. Reopen an app to check it.

If an app stays in English, connect to the internet and expand
**App translations and other options**. Choose **Download app translations…**
and follow the terminal prompts. Some programs have their own language
settings. Firefox language packs and extra fonts are separate. ErdOS
Settings and the desktop menu keep their English labels.

Set the clock
-------------

Select the clock row of the :doc:`menu` to open **Date & time**.
Enter a nearby city in your time zone, choose the matching entry and
check the preview before applying. This is a system-wide setting.

Enable **Automatic time** and apply. With a working connection, wait
for the synchronization status to update. Reopen the menu to see the
new reading. The menu uses a 12-hour clock.

If the clock is still wrong, open Sakura and run ``timedatectl status``.
Check the time zone and whether the clock is synchronized. A computer
can have the correct time zone while still waiting for a time server.
