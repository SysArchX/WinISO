#!/usr/bin/env bash
#
# Installs the WinISO runtime dependencies on Debian/Ubuntu, Fedora/RHEL,
# openSUSE and Arch Linux. Run it from the repository root:
#
#     sudo ./packaging/install-deps.sh
#
set -euo pipefail

if [ "$(id -u)" -ne 0 ]; then
    echo "Run this script as root (sudo ./packaging/install-deps.sh)." >&2
    exit 1
fi

if command -v apt-get >/dev/null 2>&1; then
    apt-get update
    apt-get install -y --no-install-recommends \
        python3 python3-wxgtk4.0 python3-termcolor p7zip-full parted \
        dosfstools ntfs-3g e2fsprogs util-linux coreutils findutils \
        grub2-common grub-pc-bin wimtools exfatprogs udftools
elif command -v dnf >/dev/null 2>&1; then
    dnf install -y \
        python3 python3-wxpython4 python3-termcolor p7zip-plugins parted \
        dosfstools ntfs-3g e2fsprogs util-linux coreutils findutils \
        grub2-tools grub2-pc-modules wimlib-utils exfatprogs udftools
elif command -v yum >/dev/null 2>&1; then
    yum install -y \
        python3 python3-wxpython4 python3-termcolor p7zip-plugins parted \
        dosfstools ntfs-3g e2fsprogs util-linux coreutils findutils \
        grub2-tools grub2-pc-modules wimlib-utils exfatprogs udftools
elif command -v zypper >/dev/null 2>&1; then
    zypper --non-interactive install \
        python3 python3-wxPython python3-termcolor p7zip-full parted \
        dosfstools ntfs-3g e2fsprogs util-linux coreutils findutils \
        grub2 wimlib exfatprogs udftools
elif command -v pacman >/dev/null 2>&1; then
    pacman -S --needed --noconfirm \
        python python-wxpython python-termcolor 7zip parted dosfstools \
        ntfs-3g e2fsprogs util-linux coreutils findutils \
        grub wimlib exfatprogs udftools
else
    echo "Unsupported package manager. Install these tools manually:" >&2
    echo "  python3 (>= 3.12), wxPython, termcolor, 7z/7zz, parted, dosfstools," >&2
    echo "  ntfs-3g, e2fsprogs, util-linux, coreutils, findutils," >&2
    echo "  and optionally grub, wimlib, exfatprogs, udftools and polkit." >&2
    exit 1
fi

echo "Dependencies installed."
