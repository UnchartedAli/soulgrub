# ⚔️ SOULGRUB — a Dark Souls GRUB2 theme

![License: MIT](https://img.shields.io/badge/license-MIT-orange)
![GRUB2](https://img.shields.io/badge/GRUB2-theme-black)
![Stars](https://img.shields.io/github/stars/UnchartedAli/soulgrub?style=social)

**Every boot is a respawn.** SOULGRUB turns your GRUB2 boot menu into a
bonfire: a coiled sword in the ash, rising embers, a pale moon, and an
ember-lit menu where you choose your fate, Ashen One.

![SOULGRUB preview](assets/preview.png)

> Preview is a faithful mockup rendered from the theme's own artwork and
> geometry. All art is original and procedurally generated
> (`tools/make_assets.py`) — no game screenshots or assets.

## Features

- 🔥 Original bonfire artwork: coiled sword, layered flames, embers, ash,
  mist, pale moon, film grain (1920×1080, stretches to your resolution)
- 🟠 Ember highlight on the selected entry, dark translucent menu panel
- ⏳ Countdown progress bar — *"Booting in %d seconds… Enter: light the bonfire"*
- 💀 `YOU DIED — press Enter to be reborn.` footer
- 🐧 OS icons for Arch, Ubuntu, Debian, Fedora, Windows, openSUSE, Manjaro,
  Mint, Gentoo, Void, NixOS, Kali, Pop!_OS, EndeavourOS, UEFI, memtest…
- 🛡️ Safe installer: backs up `/etc/default/grub` first, detects
  `/boot/grub` vs `/boot/grub2`, regenerates `grub.cfg`, fully reversible

## Install

One line:

```sh
git clone https://github.com/UnchartedAli/soulgrub.git && cd soulgrub && sudo ./install.sh
```

Or step by step:

```sh
git clone https://github.com/UnchartedAli/soulgrub.git
cd soulgrub
./install.sh --dry-run   # see exactly what would happen first
sudo ./install.sh
```

Then reboot. Praise the sun. ☀️

### Manual install

```sh
sudo mkdir -p /boot/grub/themes/soulgrub
sudo cp -r theme.txt background.png select_*.png terminal_*.png icons \
    /boot/grub/themes/soulgrub/
echo 'GRUB_THEME="/boot/grub/themes/soulgrub/theme.txt"' | sudo tee -a /etc/default/grub
sudo update-grub        # Debian/Ubuntu
# sudo grub-mkconfig -o /boot/grub/grub.cfg      # Arch
# sudo grub2-mkconfig -o /boot/grub2/grub.cfg    # Fedora/RHEL
```

## Uninstall

```sh
sudo ./uninstall.sh
```

Restores the newest `/etc/default/grub` backup the installer made, removes
the theme directory and regenerates `grub.cfg`.

## Customize

- **Regenerate the art** (different seed/mood): edit and run
  `python3 tools/make_assets.py` (needs Pillow).
- **Menu position/size, colors, fonts**: edit `theme.txt` — geometry is in
  percent, so it scales across resolutions.
- **Fonts**: the installer generates DejaVu Serif `.pf2` fonts with
  `grub-mkfont` when available; otherwise GRUB falls back to its built-in
  font and everything still works.
- **Icons** are matched by GRUB `--class` name (`icons/arch.png`,
  `icons/windows.png`, …). Drop in your own 48×48 PNGs to replace them.

## Requirements

GRUB2 with graphical menu support (`gfxmenu`), which is the default on
Ubuntu, Debian, Arch, Fedora, Manjaro and most other distros.

## License

MIT — see [LICENSE](LICENSE). Fan-made tribute; not affiliated with FromSoftware.
