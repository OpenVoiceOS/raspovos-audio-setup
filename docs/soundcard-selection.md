# Soundcard selection

<!-- agent-hint
covers: how soundcard-autoconfigure selects and sets the default output card
source: soundcard-autoconfigure, lib/audio-utils.sh, autoconfigure_soundcard.service, test/audio-utils.bats
generated: no
verify: python3 docs/check_examples.py
see: menu.md, files.md
-->

This page tells you which soundcard `soundcard-autoconfigure` makes the default.

The script runs from `autoconfigure_soundcard.service` ([choice 2](menu.md#choice-2-select-at-boot)). With ALSA only, it also runs from the udev rule of [choice 3](menu.md#choice-3-switch-on-connect).

The udev rule runs the script as root. After that, `/tmp/autosoundcard.log` and the `~/.asoundrc` of the user with UID 1000 can belong to root. Then the script stops with an error when the service or a normal user runs it. To correct this, delete the two files with `sudo rm`. A later run from the udev rule can create them as root again.

You can also run the script yourself, as the user with UID 1000:

```bash
/usr/libexec/soundcard-autoconfigure
```

## Board name first

The script reads `/etc/OpenVoiceOS/i2c_platform`. If the file holds one of these words, the script looks for that card in the output of `aplay -l`:

| Word in the file | Card name in `aplay -l` |
|------------------|-------------------------|
| `WM8960` | `wm8960-soundcard` |
| `MARK1` | `snd_rpi_proto` |
| `HIFIBERRYPRO` | `snd_rpi_hifiberry_dacplus` |
| `GOOGLEVOICEKIT` | `snd_rpi_googlevoicehat` |

`ovos-i2csound` does not write `GOOGLEVOICEKIT`. You can write that word to the file yourself if you use that board. `ovos-i2csound` deletes the file each time it runs. Your word stays only on a system where `i2csound.service` does not run.

If the file names a card that `aplay -l` does not list, the script exits with an error and selects no card. The service then starts it again after 10 seconds.

For each other content, for example `SJ201V10` or `RESPEAKER4`, and for a missing file, the script uses the fallback order.

## Fallback order

The script takes the first step that finds a card:

1. **USB**: a card whose `aplay -l` line holds `usb`, in upper or lower case.
2. **Other card**: the first card whose line holds neither `bcm2835` nor `vc4-hdmi`.
3. **Headphones**: the first card whose line holds `bcm2835`. This is the step for the onboard headphone output.
4. **HDMI**: the first card whose line holds `vc4-hdmi`.

The line of some HATs holds `bcm2835-i2s`. Step 2 does not select such a card.

If no step finds a card, the script logs `Error: No suitable soundcard detected.` and changes nothing.

## Limit: two or more USB soundcards

Step 1 does not work when `aplay -l` lists two or more USB playback devices. The script logs a warning, and the text of the warning becomes part of the card number. With PipeWire, the script fails, and the service starts it again every 10 seconds. With ALSA only, the script writes the wrong card value to `~/.asoundrc`.

Connect one USB soundcard. If you need more than one, run `sudo systemctl disable --now autoconfigure_soundcard.service`. With ALSA only, if you enabled [choice 3](menu.md#choice-3-switch-on-connect), also run [choice 7](menu.md#choice-7-revert-changes). Answer `y` to the ALSA configuration question. Answer `y` to the switch on connect question, which removes the udev rule. The rule runs the script as root, so `~/.asoundrc` can belong to root, and choice 1 cannot write such a file. If `rm` asks to remove a write-protected file, answer `y`. Then set the default output with `wpctl` or `pactl`, or with [choice 1](menu.md#choice-1-select-a-soundcard) for ALSA only. Issue [#2](https://github.com/OpenVoiceOS/raspovos-audio-setup/issues/2) covers several USB soundcards.

## What the script writes

The script replaces `~/.asoundrc` of the user with UID 1000.

| Sound server | `~/.asoundrc` | Default sink |
|--------------|---------------|--------------|
| PipeWire | Sends ALSA audio to `pipewire` | `wpctl set-default` on the sink whose `api.alsa.pcm.card` is the card number |
| PulseAudio | Sends ALSA audio to `pulse` | None. See the text below the table |
| ALSA | Makes the card the default `hw` device | None |

With PulseAudio, the script does not set the default sink. It looks for the property `api.alsa.card`, which is a PipeWire name. PulseAudio names this property `alsa.card`. The script logs `Failed to map card number to output sink. Unable to set default sink.` Set the default sink yourself with `pactl set-default-sink <name>`.

---
[← Prev](menu.md) · [Home](index.md) · [Next →](usb-and-combined-sinks.md)
