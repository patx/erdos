# Start the desktop only after a local login on tty1.
if [ -n "${BASH_VERSION:-}" ] && [ -f "$HOME/.bashrc" ]; then
    . "$HOME/.bashrc"
fi
if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -z "${DISPLAY:-}" ] && [ "$(tty)" = /dev/tty1 ] && [ "$(id -u)" -ne 0 ]; then
    # A 2D-only virtio display can draw directly without loading Mesa's software 3D driver.
    set -- /sys/class/drm/card*/dev
    if [ "$#" -eq 1 ] && [ -z "${WLR_RENDERER+x}${WLR_RENDERER_FORCE_SOFTWARE+x}" ] \
        && [ -z "${WLR_BACKENDS+x}${WLR_DRM_DEVICES+x}${WLR_RENDER_DRM_DEVICE+x}" ]; then
        for gpu in "${1%/dev}"/device/virtio*; do
            [ -r "$gpu/features" ] && [ "$(cat "$gpu/device")" = 0x0010 ] || continue
            IFS= read -r features < "$gpu/features" || continue
            # Device feature bits 0–23, allowing only EDID (1) and resource UUID (2).
            case "$features" in
                0[01][01]000000000000000000000*) export WLR_RENDERER=pixman ;;
            esac
        done
    fi
    exec labwc
fi
