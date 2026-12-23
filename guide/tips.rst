Tips and tricks
===============

.. _app-shortcut:

Give a favorite app a shortcut
------------------------------

Open **Settings → Keyboard → Add shortcut**. Select an installed app,
assign an unused key combination and choose **Apply**. Try the shortcut
from the desktop. If you use a separate launcher such as Rofi, you can
bind its launch command with **Custom command…** instead.

Open the menu over a window
---------------------------------

When a maximized app covers the wallpaper, press :kbd:`Super+Space` to
open the desktop menu at the pointer. The same shortcut works over
:doc:`overview`. Use :kbd:`Super+Space` again to return to the previews.

Save a screenshot for a bug report
----------------------------------

Press :kbd:`Shift+Print Screen` and drag around the relevant area.
Open ``~/Pictures/Screenshots/`` in Burrow. Check the picture for private
details before sharing it.

Compare menu versions
---------------------

The default menu is a useful reference if your personal menu predates a
feature. In a terminal, run

.. code-block:: bash

   diff -u /etc/skel/.config/labwc/menu.xml ~/.config/labwc/menu.xml

The output shows differences without modifying either file. Lines beginning
with a minus belong to the default version and plus lines belong to your
copy. See :doc:`agent` for help merging a change into your personal menu.
