#!/usr/bin/env bash
set -e
install -Dm644 70-xone-gui.rules /etc/udev/rules.d/70-xone-gui.rules
getent group xone-led >/dev/null || groupadd xone-led
usermod -aG xone-led "${SUDO_USER:-$USER}"
udevadm control --reload
udevadm trigger --subsystem-match=leds --action=add
echo "Done! You may need to log out and back in for the group change to take effect."
