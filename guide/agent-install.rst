Install a coding agent
======================

A coding agent runs tools, reads files and can make changes you describe
in ordinary language. On ErdOS you can use one to change your own menu,
write a utility, build a new desktop session or work on the operating
system itself. You choose the agent and the service it connects to.

Use :doc:`Sakura <sakura>` on an installed Frigate desktop.
Choose **one** of the two examples, or use the Linux instructions for
a tool you already have. You can follow :doc:`agent-project` with either.

Before you install
------------------

* Check that the service is available to your account. Some require a
  subscription or bill for usage. Installing the program does not include
  a subscription.
* Use your normal desktop account. A terminal agent can read files and
  run commands with that account’s permissions. A hosted service can
  receive your prompts, file contents and command output. Keep passwords,
  keys and private documents out of the project.
* If you are using **Try ErdOS**, remember that the live password is
  public and changes disappear at reboot. Use your own installed account
  for sign-in credentials.

Prepare a terminal
------------------

Press :kbd:`Super+Enter`. The default installation includes Bash and
the certificate store. Use :doc:`APT <software>` to install curl, the download tool.

.. code-block:: bash

   sudo apt update
   sudo apt install curl

Create a private folder for the installer. Keep this terminal open.
The next examples assume you are still in that folder.

.. code-block:: bash

   mkdir -m 700 ~/agent-setup && cd ~/agent-setup

If the folder already exists, check its contents in Burrow. If it is yours
and you want to reuse it, run ``cd ~/agent-setup``. Run
``pwd`` and check that the path ends with ``/agent-setup``.

The examples save each installer as a file so you can read it first.
Check the vendor’s linked setup instructions for changes. Stop if the
download fails, shows a web page instead of a script or comes from an
unexpected address. Run the installer as yourself, without ``sudo``.

OpenCode
--------

OpenCode lets you choose among several providers. Check the
`official setup and CPU requirements <https://opencode.ai/docs/>`_
if you are installing on an older Intel or AMD computer.

#. Download the Linux installer and open it in Twig.

   .. code-block:: bash

      curl -fsSL https://opencode.ai/v2/install -o opencode-install.sh &&
        twig opencode-install.sh

#. After reviewing the file, close Twig. Run the installer.

   .. code-block:: bash

      bash opencode-install.sh

#. Open a **new** Sakura window and run ``opencode --version``.
   If the command is missing, try ``~/.opencode/bin/opencode --version``.
#. Start in a folder you control.

   .. code-block:: bash

      mkdir -p ~/DesktopLab && cd ~/DesktopLab && opencode

#. Inside OpenCode, enter ``/connect``, choose your provider and follow
   its sign-in instructions. Use ``/models`` to select a model you have
   access to. See the `provider guide <https://opencode.ai/docs/providers/>`_
   for the choices your provider supports.

Claude Code
-----------

Check the `Linux setup instructions <https://code.claude.com/docs/en/setup>`_
and `account requirements <https://code.claude.com/docs/en/quickstart>`_
before you start. These steps use the native installer.

#. Download the installer and inspect it in Twig.

   .. code-block:: bash

      curl -fsSL https://claude.ai/install.sh -o claude-install.sh &&
        twig claude-install.sh

#. Close Twig after review. Run the installer.

   .. code-block:: bash

      bash claude-install.sh

#. Open a new Sakura window. Run ``claude --version``. If necessary,
   try ``~/.local/bin/claude --version``.
#. Start Claude Code in your own working folder.

   .. code-block:: bash

      mkdir -p ~/DesktopLab && cd ~/DesktopLab && claude

#. Follow the first-run sign-in prompt in your browser. Return to the
   terminal when authentication completes. Use ``/help`` for available
   commands or ``/login`` to change accounts.

Check the connection
--------------------

Enter this request **inside the agent**, separate from the shell commands.

.. code-block:: text

   Show me the current working directory and explain what is in it.
   Stay in this directory. Do not change any files or install anything.

Check that the answer describes your ``DesktopLab`` folder. A new
folder can be empty. Review any requests to read other folders or run
commands. Choosing a working directory does not confine a program to it.

Open the agent from your desktop menu
--------------------------------------

After your first successful session, you can give the agent its own
launcher. Sakura supplies the terminal window so you can see prompts
and type replies.

#. In a fresh terminal, run ``command -v opencode`` or ``command -v claude``
   to find the installed program. Run ``cd ~/DesktopLab && pwd`` to get
   the full project path. If the first command prints nothing, check the
   full path under the installation steps above.
#. Try one of the following commands in Sakura. Replace **both** paths
   with yours. These examples use an account named ``sam``.

   .. code-block:: bash

      sakura -d /home/sam/DesktopLab -e /home/sam/.opencode/bin/opencode

   .. code-block:: bash

      sakura -d /home/sam/DesktopLab -e /home/sam/.local/bin/claude

#. Once it opens in the right folder, choose **Settings → Desktop menu
   → Add app**. Select **Custom command…** and paste the working command
   into **Command**. Give it a name, choose **Done** and **Apply**.
#. Open :doc:`menu` and try the new item. To remove the shortcut, select
   just that entry in Settings, choose **Delete** and apply. Your project
   and the installed agent stay in place.

For work on a different project, open that folder in :doc:`burrow`,
right-click the empty area and choose **Open in Terminal**. Check
``pwd`` before starting the agent.

If sign-in or startup fails
---------------------------

**The shell says “command not found”.**
   Try the full path shown above. If it works, the program is installed.
   Use that full path in place of the short command, or follow the
   installer’s instructions for adding its directory to your shell’s
   ``PATH``. Reopen Sakura after changing shell startup files.

**The browser did not open.**
   Check **Settings → Default apps → Web Browser**. If the terminal
   supplies a sign-in link, open it yourself in Firefox on this machine.
   Do not post the link or a one-time code in a support request.

**The program starts but requests fail.**
   Check your internet connection, clock, account access and selected
   model. A version number confirms that the program starts. A response
   to the test request confirms that the service is reachable.

**You want to change tools.**
   Your menu, scripts and other desktop changes remain on disk when you
   stop using an agent. Use the vendor's current instructions to update,
   sign out or remove a native installation. These two installers are
   separate from the ErdOS APT repository.

Next, :doc:`add a menu entry and undo it <agent-project>`.
