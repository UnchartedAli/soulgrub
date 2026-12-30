#!/usr/bin/env bash
# SOULGRUB uninstaller — restores your previous GRUB config.
set -euo pipefail

THEME_NAME="soulgrub"
DEFAULTS="/etc/default/grub"
DRY_RUN=0
[ "${1:-}" = "--dry-run" ] && DRY_RUN=1

run() {
    if [ "$DRY_RUN" -eq 1 ]; then printf '[dry-run] %s\n' "$*"; else "$@"; fi
}

if [ "$DRY_RUN" -eq 0 ] && [ "$(id -u)" -ne 0 ]; then
    echo "Run me with sudo: sudo ./uninstall.sh" >&2; exit 1
fi

GRUB_DIR=""
for d in /boot/grub /boot/grub2; do
    [ -d "$d" ] && { GRUB_DIR="$d"; break; }
done
[ -n "$GRUB_DIR" ] || GRUB_DIR="/boot/grub"
DEST="$GRUB_DIR/themes/$THEME_NAME"

# Restore the newest backup install.sh made, if any.
LATEST_BACKUP="$(ls -t "$DEFAULTS".soulgrub-backup-* 2>/dev/null | head -n1 || true)"
if [ -n "$LATEST_BACKUP" ]; then
    echo "Restoring $LATEST_BACKUP -> $DEFAULTS"
    run cp -a "$LATEST_BACKUP" "$DEFAULTS"
elif [ -f "$DEFAULTS" ] && [ "$DRY_RUN" -eq 0 ]; then
    echo "No backup found; removing the GRUB_THEME line instead."
    sed -i "\|^GRUB_THEME=\"$DEST/theme.txt\"|d" "$DEFAULTS"
fi

# Remove theme files (only our own directory).
case "$DEST" in
    /boot/grub/themes/soulgrub|/boot/grub2/themes/soulgrub)
        run rm -rf "$DEST" ;;
    *) echo "Refusing to delete unexpected path: $DEST" >&2; exit 1 ;;
esac

if command -v update-grub >/dev/null 2>&1; then
    run update-grub
elif command -v grub-mkconfig >/dev/null 2>&1; then
    run grub-mkconfig -o "$GRUB_DIR/grub.cfg"
elif command -v grub2-mkconfig >/dev/null 2>&1; then
    run grub2-mkconfig -o "$GRUB_DIR/grub.cfg"
fi

echo "💀 YOU DIED. SOULGRUB removed; your old boot menu is back."
