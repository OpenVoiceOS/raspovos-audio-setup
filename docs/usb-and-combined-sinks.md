# USB volume and combined output

<!-- agent-hint
covers: what usb-autovolume and combine-sinks do
source: usb-autovolume, combine-sinks, lib/audio-utils.sh, combine_sinks.service
generated: no
verify: python3 docs/check_examples.py
see: menu.md, files.md
-->

This page tells you what happens to a USB soundcard when you connect it, and how the combined output works.

## USB auto-volume

[Choice 4](menu.md#choice-4-usb-auto-volume) starts `usb-autovolume` when you connect a USB soundcard. The script does these steps:

1. It waits 1 second.
2. It takes the card number from the udev event. Without a udev event, it takes the USB card in `aplay -l`. If `aplay -l` lists two or more USB playback devices, the script then stops with `Error: Invalid soundcard number`. Issue [#2](https://github.com/OpenVoiceOS/raspovos-audio-setup/issues/2) covers several USB soundcards.
3. It takes the first `amixer` control whose line holds `Master`, `Speaker`, `Headphone`, `Front`, `Output` or `PCM`.
4. It sets that control to 85%.

The script stops with an error when no control matches. The volume is the constant `DEFAULT_VOLUME` in the script. There is no setting for it.

## Combined output

`combine-sinks` makes one sink, `auto_combined`, that plays through all the other sinks. It needs PipeWire or PulseAudio, because it uses `pactl`. [Choice 5](menu.md#choice-5-combined-output) starts it at boot and on USB sound events.

The script does these steps:

1. When root runs it, it starts itself again as the user with UID 1000.
2. When the `auto_null` sink exists, it waits 3 seconds.
3. It lists the sinks, without `auto_null` and `auto_combined`.
4. With two or more sinks, it unloads `module-combine-sink` and loads it with those sinks.
5. It makes `auto_combined` the default sink, with `wpctl` on PipeWire and with `pactl` otherwise.

With one sink, the script logs `No sinks found to combine` and changes nothing. With no sink, it exits with an error. When the script runs from `combine_sinks.service`, the unit starts it again after 5 seconds.

---
[← Prev](soundcard-selection.md) · [Home](index.md) · [Next →](files.md)
