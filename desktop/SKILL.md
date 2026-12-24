---
name: desktop
description: Changes my Linux desktop safely. Use for any change, bug or idea about Hyprland, Waybar, swaync, hyprlock, keybindings, the bar, notifications, wallpaper, cursor, fonts or tray icons.
---

# Desktop

Arch, Hyprland, Waybar and swaync, all in `~/.config`. My home folder is a git repo, so `git -C ~ diff -- .config` shows what changed.

## Before you change anything

- Read the file you will edit and the scripts it calls. Say in one line what you will change.
- **Hyprland config is Lua here** (`~/.config/hypr/*.lua`, `hl.` functions). Most examples online use the old format, and the Lua names changed between versions. Check a function in https://wiki.hypr.land or the `example/hyprland.lua` of the installed version (`hyprctl version`) before using it.
- Take a picture of the bar first, so you can compare.

## While you change it

- Touch only what I named. Once I asked for a nicer bell, every size in the bar changed and the bell was gone. Keep the sizes, spacing, order, colours and clicks that work.
- If I say "copy" or "exactly like", start from the real source and remove things. Don't rebuild it from memory.
- Don't add a daemon, a package or a new app when a config line or a small script does it. I care about RAM.
- Something that works in the terminal but not from a bar click or a keybinding usually has a different `PATH` or environment there. Use the full path.
- Think of every state: nothing playing, a very long title, muted, no network, second monitor, the other keyboard layout.
- Keep the old setup until the new one works, then remove all of it. Tell me every file you made outside `~/.config`.

## Reload and check

| Part | Reload | Check |
|---|---|---|
| Hyprland | `hyprctl reload` | `hyprctl configerrors` prints nothing |
| Waybar | `pkill -SIGUSR2 -x waybar` | `pgrep -x waybar` still finds it |
| swaync | `swaync-client -R && swaync-client -rs` | send one with `notify-send test` |

Then look at it. This takes only the bar, on the first monitor:

```bash
g=$(hyprctl layers -j | jq -r '[.[].levels[][]|select(.namespace=="waybar")][0]|"\(.x),\(.y) \(.w)x\(.h)"')
grim -g "$g" /tmp/bar.png
```

Open the picture and compare it with the first one. Everything I didn't mention must look the same. Don't take a picture of the whole screen unless I ask, because it shows my private things.

A clean reload doesn't prove a click or a key works. Run its command, and tell me which clicks and keys I should try myself.
