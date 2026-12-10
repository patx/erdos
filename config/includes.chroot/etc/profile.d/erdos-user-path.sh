# Desktop menus, shortcuts and the console session share personal commands.
if [ "$(id -u)" -ne 0 ] && [ -n "${HOME:-}" ]; then
    case "$PATH" in
        "$HOME/.local/bin"|"$HOME/.local/bin":*) ;;
        *) export PATH="$HOME/.local/bin:$PATH" ;;
    esac
fi
