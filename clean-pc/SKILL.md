---
name: clean-pc
description: Cleans my Arch PC without breaking it. Use for "clean my pc", "free space", "nuke unused apps", unused packages or running services, leftover settings of removed apps, caches, or uninstalling an app completely.
---

# Clean PC

Work in this order: apps and services, leftovers, caches, check. Look first, then show me a table with sizes and reasons, and let me pick. If I name some items from your list, remove only those.

## Rules

- I run everything with `sudo` myself. Give me one block to copy, and say what each odd flag does.
- Never remove without asking about it by name: Bun's cache (it saves me time), the Rust toolchain, Ollama models, FreeBSD files, anything for HDMI, SSH, Tailscale.
- Never open `~/gdrive`. It is a network drive, so `find` and `du` need `-xdev`.
- Before deleting a folder, look inside. Name anything that is mine (notes, chats, browser history, VM settings) and say it can't be undone.
- Notes and sync folders: stop the sync service first, then move the folder. Otherwise the move syncs as a delete. Count files before and after.

## 1. Apps and services

- File access times lie: updates and scans touch every file. Use these for "last use": the newest file in the app's own folders in `~/.config`, `~/.local/share` and `~/.cache`, `~/.bash_history`, and `~/.local/state/tofi-drun-history` (old counts).
- A tool I never type can still be needed. Search `~/ac` and `~/uni` for files that need it (`*.tex`, `*.ino`, `pom.xml`), and my scripts, keybindings and skills for its name. Agents use tools too.
- Services: list enabled and running ones, system and `--user`, with `MemoryCurrent`.
- Dry run every removal and read the whole list, not only the names I gave:

```bash
pacman -Rsp --print-format '%n %s' NAME...
```

It once wanted `python-pandas` (the latex skill needs it) and `ddcutil` (my brightness keys). Save such a helper first:

```bash
sudo pacman -D --asexplicit HELPER...
sudo systemctl disable --now SERVICE
sudo pacman -Rns NAME...
```

`-n` drops the settings in `/etc`. It never touches my home folder, so step 2 is always needed.

## 2. Leftovers

- Compare every folder in `~/.config`, `~/.local/share`, `~/.local/state`, `~/.cache` and `~/.*` with what is installed. Check with `type -P` and `pacman -Q`. Names differ, and not sure means keep.
- System files no package owns: compare `/etc`, `/opt`, `/usr/local`, `/usr/share`, `/var/lib`, `/var/log`, `/var/cache` with `pacman -Qlq`. Most hits in `/etc` are normal, like `fonts/conf.d` and `ssh_host_*`.
- Before `rm`: the app is really gone (`pacman -Q`), nothing has the folder open, and `git -C ~ ls-files` doesn't list it.

## 3. Caches

- Check first that no build or install is running and that nothing in `~/.cache/yay` was edited by hand. A changed `pkgver` is normal.
- Safe: `~/.cache/yay/*`, `pip cache purge`, `npm cache clean --force`, `go clean -cache`. Leave `~/.npm/_npx`: running tools live there.
- `~/.cache` also holds a browser profile with logins, `claude-pw-profile`, and `rclone`, which can hold Drive files that are not uploaded yet. Leave both.
- Look inside the trash before emptying it, and close an app before clearing its cache.
- Pacman: `sudo paccache -rk2`. Use `-rk1` only after a reboot into the new kernel works. Not `pacman -Sc`.

## 4. Check

Run `pacman -Dk`, `pacman -Qdtq`, `systemctl --failed` (also `--user`), `hyprctl configerrors` and `df -h /`. Tell me the space freed, measured with `df`, not added up. If a reboot is next, check that `dkms status` lists the installed kernel.

Write what was removed, and how to get it back, in `~/tmp/machine-changes.md`.
