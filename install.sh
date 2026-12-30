#!/usr/bin/env bash
# SOULGRUB installer — safe, reversible, backs up your GRUB config first.
set -euo pipefail

THEME_NAME="soulgrub"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY_RUN=0
[ "${1:-}" = "--dry-run" ] && DRY_RUN=1

run() {
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '[dry-run] %s\n' "$*"
    else
        "$@"
    fi
}

if [ "$DRY_RUN" -eq 0 ] && [ "$(id -u)" -ne 0 ]; then
    echo "🔥 Run me with sudo: sudo ./install.sh" >&2
    exit 1
fi

# Detect GRUB layout (Debian/Ubuntu/Arch: /boot/grub, Fedora/RHEL: /boot/grub2)
GRUB_DIR=""
for d in /boot/grub /boot/grub2; do
    if [ -d "$d" ]; then GRUB_DIR="$d"; break; fi
done
if [ -z "$GRUB_DIR" ]; then
    # Dry-run on a machine without GRUB still shows the plan.
    if [ "$DRY_RUN" -eq 1 ]; then GRUB_DIR="/boot/grub"; else
        echo "No /boot/grub or /boot/grub2 found. Is GRUB2 installed?" >&2; exit 1
    fi
fi
DEST="$GRUB_DIR/themes/$THEME_NAME"
DEFAULTS="/etc/default/grub"
STAMP="$(date +%Y%m%d%H%M%S)"

echo "⚔️  Installing SOULGRUB to $DEST"

# 1) Backup /etc/default/grub (never overwrite an existing backup)
if [ -f "$DEFAULTS" ]; then
    run cp -a "$DEFAULTS" "$DEFAULTS.soulgrub-backup-$STAMP"
    echo "   backup: $DEFAULTS.soulgrub-backup-$STAMP"
fi

# 2) Copy theme files
run mkdir -p "$DEST/icons"
for f in theme.txt background.png select_c.png select_n.png select_s.png \
         select_e.png select_w.png select_ne.png select_nw.png select_se.png \
         select_sw.png terminal_c.png terminal_n.png terminal_s.png \
         terminal_e.png terminal_w.png terminal_ne.png terminal_nw.png \
         terminal_se.png terminal_sw.png; do
    run install -m 0644 "$SRC_DIR/$f" "$DEST/$f"
done
for icon in "$SRC_DIR"/icons/*.png; do
    run install -m 0644 "$icon" "$DEST/icons/$(basename "$icon")"
done

# 3) Generate serif .pf2 fonts if grub-mkfont is available (optional;
#    without them GRUB falls back to its built-in font gracefully)
MKFONT="$(command -v grub-mkfont || command -v grub2-mkfont || true)"
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
if [ -n "$MKFONT" ] && [ -f "$SERIF" ]; then
    run "$MKFONT" -s 20 -o "$DEST/dejavuserif20.pf2" "$SERIF" || true
    run "$MKFONT" -s 16 -o "$DEST/dejavuserif16.pf2" "$SERIF" || true
    run "$MKFONT" -s 14 -o "$DEST/dejavuserif14.pf2" "$SERIF" || true
    [ -f "$SERIF_B" ] && run "$MKFONT" -s 20 -o "$DEST/dejavuserifbold20.pf2" "$SERIF_B" || true
    [ -f "$SERIF_B" ] && run "$MKFONT" -s 18 -o "$DEST/dejavuserifbold18.pf2" "$SERIF_B" || true
fi

# 4) Point GRUB_THEME at the theme (replace old line or append)
if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] set GRUB_THEME=\"$DEST/theme.txt\" in $DEFAULTS"
elif [ -f "$DEFAULTS" ]; then
    if grep -q '^GRUB_THEME=' "$DEFAULTS"; then
        sed -i "s|^GRUB_THEME=.*|GRUB_THEME=\"$DEST/theme.txt\"|" "$DEFAULTS"
    else
        printf '\nGRUB_THEME="%s/theme.txt"\n' "$DEST" >> "$DEFAULTS"
    fi
    # Graphical menu must not be hidden by a zero timeout style
    if grep -q '^GRUB_TIMEOUT_STYLE=hidden' "$DEFAULTS"; then
        sed -i 's|^GRUB_TIMEOUT_STYLE=hidden|GRUB_TIMEOUT_STYLE=menu|' "$DEFAULTS"
    fi
fi

# 5) Regenerate grub.cfg
if command -v update-grub >/dev/null 2>&1; then
    run update-grub
elif command -v grub-mkconfig >/dev/null 2>&1; then
    run grub-mkconfig -o "$GRUB_DIR/grub.cfg"
elif command -v grub2-mkconfig >/dev/null 2>&1; then
    run grub2-mkconfig -o "$GRUB_DIR/grub.cfg"
else
    echo "⚠️  No update-grub/grub-mkconfig found — regenerate grub.cfg manually." >&2
fi

echo "🔥 BONFIRE LIT. Reboot and choose your fate, Ashen One."
echo "   Undo anytime with: sudo ./uninstall.sh"
