# Desktop implementation

The compositor is built from pinned sources in `vendor/labwc` and
`vendor/wlroots`. `scripts/build-helpers.sh` builds it with a static wlroots
library, GLES2/pixman rendering and no animated effects. Runtime actions,
gestures and dynamic workspaces live in `vendor/labwc/src/erdos.c` and its
small integration call sites. Old X11 helpers and Skippy are removed.

## Terminal Polkit agent

`erdos-polkit-agent.c` is the default authentication agent for ErdOS.
It opens the system terminal only when Polkit requests authentication and
uses Polkit's text listener to handle the password prompt. The request travels
over a private Unix socket. The password is entered in the terminal and handled
by the Polkit library.

To build it on Debian 13, install the compiler, `pkg-config`,
`libpolkit-agent-1-dev`, and `libglib2.0-dev`. From the repository root, run:

```sh
prototype_dir=$(mktemp -d)
cc -O2 -Wall -Wextra -o "$prototype_dir/erdos-polkit-agent" helpers/erdos-polkit-agent.c \
    $(pkg-config --cflags --libs polkit-agent-1 polkit-gobject-1 gio-2.0)
```

Run the development binary in a disposable desktop session with no authentication
agent running. Polkit accepts one agent per session. Request authentication from
a terminal in that session.

```sh
"$prototype_dir/erdos-polkit-agent" &
agent=$!
pkcheck --action-id org.freedesktop.policykit.exec --process "$$" --allow-user-interaction
kill "$agent"
```

Repeat the check and close the prompt terminal to test cancellation. When
finished, remove the test binary and its temporary directory.
