#!/bin/sh
# Runs a command without network and without the home folder. Only audio/ can be written.
cd "$(dirname "$0")" && mkdir -p audio
exec bwrap --unshare-all --die-with-parent --ro-bind /usr /usr --ro-bind /etc /etc --symlink usr/bin /bin --symlink usr/lib /lib \
  --symlink usr/lib64 /lib64 --proc /proc --dev /dev --tmpfs /tmp --tmpfs /home --ro-bind-try "$HOME/.local/share/uv" "$HOME/.local/share/uv" \
  --ro-bind "$PWD" "$PWD" --bind "$PWD/audio" "$PWD/audio" --setenv HOME /tmp --setenv PYTHONDONTWRITEBYTECODE 1 --chdir "$PWD" "$@"
