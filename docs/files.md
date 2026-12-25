# Files and logs

<!-- agent-hint
covers: installed files, systemd units, udev rules and log files
source: install.sh, ovos-audio-setup, autoconfigure_soundcard.service, combine_sinks.service, soundcard-autoconfigure, combine-sinks, usb-autovolume
generated: no
verify: python3 docs/check_examples.py
see: menu.md
-->

This page lists the files that the tools put on your system, and the files to read when there is no audio.

## Installed files

| File in the repository | Installed as |
|------------------------|--------------|
| `ovos-audio-setup` | `/usr/local/bin/ovos-audio-setup` |
| `soundcard-autoconfigure` | `/usr/libexec/soundcard-autoconfigure` |
| `combine-sinks` | `/usr/libexec/combine-sinks` |
| `usb-autovolume` | `/usr/libexec/usb-autovolume` |
| `lib/audio-utils.sh` | `/usr/libexec/ovos-audio-utils.sh` |
| `autoconfigure_soundcard.service` | `/etc/systemd/system/autoconfigure_soundcard.service` |
| `combine_sinks.service` | `/etc/systemd/system/combine_sinks.service` |

`install.sh` does not install `switch-on-connect.conf` and `echo-cancel.conf`.

## systemd units

Both units are `oneshot` units that run as UID 1000 and stay active after a successful run.

| Unit | Program | Seconds before a retry |
|------|---------|------------------------|
| `autoconfigure_soundcard.service` | `/usr/libexec/soundcard-autoconfigure` | 10 |
| `combine_sinks.service` | `/usr/libexec/combine-sinks` | 5 |

The unit files do not declare a conflict with each other. [Menu choices 2 and 5](menu.md) each disable the other unit if it is active.

## udev rules

| File in `/etc/udev/rules.d/` | Menu choice | Events | Program |
|------------------------------|-------------|--------|---------|
| `99-autoconfigure-sound.rules` | 3, ALSA only | `add\|remove` of a sound device | `/usr/libexec/soundcard-autoconfigure` |
| `99-usb-autovolume.rules` | 4 | `add` of a USB sound device | `/usr/libexec/usb-autovolume` |
| `99-usb-mergesinks.rules` | 5 | `add\|remove` of a USB sound device | `/usr/libexec/combine-sinks` |

## Logs

| Log file | Written by |
|----------|------------|
| `/tmp/autosoundcard.log` | `soundcard-autoconfigure` |
| `/tmp/autovolume-usb.log` | `usb-autovolume` |
| `/tmp/autosink.log` | `combine-sinks` |

For a unit, also read the journal:

```bash
journalctl -u autoconfigure_soundcard.service
```

---
[← Prev](usb-and-combined-sinks.md) · [Home](index.md)
