Advanced networking
===================

Edit a saved connection
-----------------------

Open **Settings → Network → Advanced network settings**. Select a saved
Wi-Fi or Ethernet profile and choose **Edit network addresses**.

* Use automatic addressing (DHCP) when the router assigns addresses.
* For a fixed IPv4 address, get the address, prefix length, gateway and
  DNS servers from the person managing the network. Record your current
  settings before changing them.

Save and reconnect the profile. If you lose access, restore the previous
values and reconnect. Changes affect the selected profile.

Work or school Wi-Fi
--------------------

Choose **Connect to work or school Wi-Fi**. The built-in form supports
PEAP with MSCHAPv2. Ask the network administrator for the identity format,
CA certificate and authentication server domain. Select the supplied
certificate and enter the domain exactly. Expect to enter the password
again on reconnection.

For other methods, get the organization's NetworkManager connection
instructions. To check devices and active profiles without changing them,
open :doc:`terminal` and run

.. code-block:: console

   $ nmcli device status
   $ nmcli connection show --active

Open a network share
--------------------

Open Burrow with :kbd:`Super+E`, select the location bar and enter the
address supplied by the server owner. For example, use
``smb://server/share`` for an SMB share or ``sftp://user@server/`` for
SFTP. Replace the example names with your own. Enter credentials in the
prompt rather than saving a password in the address.
