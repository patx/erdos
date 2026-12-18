Accounts and passwords
======================

The account you create during installation owns your personal files and
can approve administrative tasks with ``sudo``. Each user has a separate
home directory, desktop menu, shortcuts and app preferences. Installed
system packages are shared.

Manage accounts in Settings
---------------------------

Press :kbd:`Super+I` and select **Accounts**. Version ``2.0.0+2`` of
``erdos-desktop`` adds this page. If your version of Settings
doesn't have this page, as on the original 2.0.0 ISO, follow the
:ref:`command-line instructions <create-account>` below.

.. figure:: images/accounts.png
   :alt: Accounts in Settings with the standard user sam selected and controls to grant access or remove the login.

   Select a local account to see whether it has administrator access.

**Change password** always changes your own password, whichever account
you selected. Enter passwords at the terminal prompts. Nothing appears
as you type. Only administrators can manage other accounts.

Add a standard user
~~~~~~~~~~~~~~~~~~~

#. Under **New account**, enter a lowercase username such as ``sam``.
#. Choose **Add account**. Enter your administrator password if asked.
#. At **New password**, have the new user enter their password twice.
   Press :kbd:`Enter` to skip optional details and confirm the information.
#. Check that the new account appears as **Standard**. Choose
   **Refresh accounts** to pick up changes made outside Settings.

Change administrator access
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Select another account and choose **Grant access** or **Revoke access**.
Check the username before confirming. This changes membership in the
``sudo`` group. Administrators can install software, read other users’
files and manage accounts. Have the user sign out of all sessions and
sign back in for the change to take effect.

You cannot revoke your own access or remove your own login here. To
hand over administration, grant access to another user and verify they
can use ``sudo`` before making changes from that account.

Remove a login and keep its files
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Back up important files and have the user sign out of all sessions first.
Select the account, choose **Remove account** and type the exact username
to confirm. Read the terminal output before closing it.

Settings moves the home folder into a protected directory under ``/home``.
For example, the terminal might show ``/home/.retained-sam-abc123/sam``.
An administrator can recover the files there. **The files still use disk
space.** Files outside the home folder stay in their original locations.

Check which account you are using
---------------------------------

Open :doc:`Sakura <sakura>` and run ``whoami``. The result is the username
you type at the console. Run ``id -nG`` to list the groups your current
session belongs to. Group changes such as printer administration access
take effect after you sign out and back in.

Change your password
--------------------

#. In a terminal on the installed system, run ``passwd`` as yourself.
#. Enter your current password. Type the new password twice when
   prompted. There are no dots or letters on screen as you type.
#. Wait for confirmation. If the change fails, read the message
   before trying again. Check Caps Lock and the :doc:`keyboard layout <input>`.

The public ``user`` and ``live`` credentials belong to the USB session.
Keep your installed account password private.

.. _create-account:

Create an account from the command line
---------------------------------------

Sign in to the **installed system** using the administrator account
you created during installation. Press :kbd:`Super+Enter` to open
Sakura. The example below creates a standard user named ``sam``.
Replace ``sam`` in each command with your chosen username. Use a short
lowercase name without spaces.

#. Check whether the name is already in use.

   .. code-block:: bash

      id sam

   If you see a user ID and groups, choose a different name. If the
   command reports **no such user**, continue.

#. Create the account.

   .. code-block:: bash

      sudo adduser sam

#. If ``sudo`` asks for a password, enter **your administrator password**.
   At **New password**, have the new user enter **their own password**,
   then enter it again to confirm. Typed passwords stay invisible.
#. If prompted for a full name or contact details, enter the information
   you want to keep. Press :kbd:`Enter` to skip optional fields. Check
   the answers before confirming.
#. Run ``id sam`` again. This time you should see the account’s user ID
   and groups. You can also check the home folder with ``ls -ld /home/sam``.

The `Debian adduser tool <https://manpages.debian.org/testing/adduser/adduser.8.en.html>`_
sets up the new home folder using the defaults in ``/etc/skel/``.
The new account gets the standard ErdOS desktop. Your personal shortcuts,
browser profile and menu edits stay in your own home folder. The command
above does not grant administrator access on a standard Frigate installation.

Test the new desktop
--------------------

Save your work and choose **Logout** from the :doc:`menu`. At the first
console, have the new user sign in with their username and password.
Press :kbd:`Super+Space` to check the menu. Open Sakura and run

.. code-block:: bash

   whoami
   echo "$HOME"

For this example the answers should be ``sam`` and ``/home/sam``. If
you created the account in a live USB session, it disappears at reboot.

Leave a shared computer
-----------------------

The default desktop has no screen locker. Log out before leaving the
computer unattended. A :ref:`graphical-login` lets you choose an account
at startup. A :ref:`screen locker <idle-lock>` lets you protect a running session
while keeping your windows open.
