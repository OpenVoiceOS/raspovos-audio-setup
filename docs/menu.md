# The menu

<!-- agent-hint
covers: the choices of ovos-audio-setup and the changes that each one makes
source: ovos-audio-setup, lib/audio-utils.sh, switch-on-connect.conf, echo-cancel.conf
generated: no
verify: python3 docs/check_examples.py
see: files.md, soundcard-selection.md
-->

This page tells you what each choice of `ovos-audio-setup` changes. In the paths, `~` is the home folder of the user with UID 1000.

Run `ovos-audio-setup` to see the list, or `ovos-audio-setup <choice>` to run one choice.

| Choice | Menu text |
|--------|-----------|
| 1 | `Manually select default soundcard` |
| 2 | `Enable soundcard-autoselect - select default soundcard (on boot)` |
| 3 | `Enable switch-on-connect - if a new soundcard is connected automatically switch to it` |
| 4 | `Enable USB auto-volume - set default volume for USB cards on connection` |
| 5 | `Enable combine-sinks - output audio trough all outputs at once` |
| 6 | `Enable echo cancellation` |
| 7 | `Revert changes - you will be prompted to interactively revert the above actions` |
| 8 | `Exit` |

The script has no `--help` option. For an argument that is not a choice, it prints `Invalid choice.` and the list, and it exits with status 1. At the end of a choice, it runs `sudo udevadm control --reload`.

## Sound server detection

Several options depend on the sound server. The script uses the first match in this order:

1. A `pipewire` process runs: PipeWire.
2. A `pulseaudio` process runs: PulseAudio.
3. The `pipewire` command exists: PipeWire.
4. The `pulseaudio` command exists: PulseAudio.
5. The `aplay` and `amixer` commands exist: ALSA.

## Choice 1: select a soundcard

The script prints the output of `aplay -l` and asks for a card number. It replaces `~/.asoundrc` with these lines:

```text
defaults.pcm.card <number>
defaults.ctl.card <number>
```

This choice does not set the default sink of PipeWire or PulseAudio. If `autoconfigure_soundcard.service` or `combine_sinks.service` is active, the script asks to disable it.

## Choice 2: select at boot

The script stops and disables `combine_sinks.service` if it is active, and it removes the udev rule of that unit. It does not remove an `auto_combined` sink that exists.

Then it runs `sudo systemctl enable --now autoconfigure_soundcard.service`. This enables the [soundcard selection](soundcard-selection.md) at each boot. It also starts the selection at once if the unit is not active. To run the selection again, use `sudo systemctl restart autoconfigure_soundcard.service`. With ALSA only, the udev rule of choice 3 can cause this run to fail. See [soundcard selection](soundcard-selection.md). This choice adds no udev rule, so a soundcard that you connect later does not start the selection.

## Choice 3: switch on connect

| Sound server | What the script does |
|--------------|----------------------|
| PipeWire | It copies `/usr/share/ovos/pipewire/switch-on-connect.conf` to `~/.config/pipewire/pipewire-pulse.conf.d/` and runs `pw-cli reload`. The file loads `module-switch-on-connect`. |
| PulseAudio | It loads `module-switch-on-connect` and `module-switch-on-port-available` into the server that runs. It saves no file, so run this choice again after the server restarts. |
| ALSA | It adds a udev rule that runs `soundcard-autoconfigure` when a sound device appears or goes away. |

With PipeWire, the script stops with `Failed to copy switch-on-connect configuration` when the source file is missing. The [README](../README.md#after-the-install) tells you how to copy it.

`pw-cli` has no `reload` command, so the script does not apply a change of a PipeWire file. With PipeWire, restart the system after choice 3, after choice 6, and after you revert one of them.

## Choice 4: USB auto-volume

The script adds a udev rule that runs [usb-autovolume](usb-and-combined-sinks.md#usb-auto-volume) when you connect a USB soundcard.

## Choice 5: combined output

The script first stops and disables `autoconfigure_soundcard.service` if it is active. With PipeWire or PulseAudio, it enables and starts `combine_sinks.service`. It also adds a udev rule that runs [combine-sinks](usb-and-combined-sinks.md#combined-output) when a USB sound device appears or goes away.

With ALSA only, the script prints an error and enables nothing. The automatic selection stays disabled. Issue [#8](https://github.com/OpenVoiceOS/raspovos-audio-setup/issues/8) tracks ALSA support.

## Choice 6: echo cancellation

With PipeWire, the script copies `/usr/share/ovos/pipewire/echo-cancel.conf` to `~/.config/pipewire/pipewire.conf.d/` and runs `pw-cli reload`. Restart the system to apply the file. The script prints `Echo cancellation enabled for PipeWire.` even when the copy fails, so copy the source file first.

The file loads the PipeWire echo cancel module with the WebRTC engine in monitor mode. It defines the virtual source `source_ec`, with the description `Echo-cancelled source`. The script does not make this source the default source.

With PulseAudio, the script does these steps:

1. It loads `module-echo-cancel` with `aec_method=webrtc`, the source `echocancel` and the sink `echocancel_sink`.
2. It makes that source and that sink the defaults with `pacmd`.
3. It adds `load-module module-echo-cancel aec_method=webrtc` to `~/.config/pulse/default.pa`. It creates the file if the file is missing.

The saved line has no source name and no sink name.

PulseAudio reads `~/.config/pulse/default.pa` in place of `/etc/pulse/default.pa`. A file that holds only the echo cancel line stops the load of the usual modules. Then there is no audio after a restart of PulseAudio. If you have no `~/.config/pulse/default.pa`, run this command before choice 6:

```bash
mkdir -p ~/.config/pulse && cp /etc/pulse/default.pa ~/.config/pulse/
```

If choice 6 made the file and you did not copy the system file first, delete `~/.config/pulse/default.pa`. Choice 7 removes only the echo cancel line, and an empty file also replaces the system file.

With ALSA only, the script prints an error. Issue [#15](https://github.com/OpenVoiceOS/raspovos-audio-setup/issues/15) tracks ALSA echo cancellation.

## Choice 7: revert changes

The script asks a `y/n` question for each of these items, in this order:

| Item | What `y` does |
|------|---------------|
| ALSA configuration | PipeWire or PulseAudio: replaces `~/.asoundrc` with a file that sends ALSA audio to the sound server. ALSA: removes `~/.asoundrc` and restores `~/.asoundrc.bak` if it exists. |
| Switch on connect | PipeWire: removes the copied file and runs `pw-cli reload`. PulseAudio: unloads the two modules and removes their lines from `default.pa`. ALSA: removes the udev rule. |
| Soundcard auto-select | Stops and disables `autoconfigure_soundcard.service`. |
| Combined sinks | Stops and disables `combine_sinks.service` and removes its udev rule. |
| USB auto volume | Removes the udev rule. |
| Echo cancellation | PipeWire: removes the copied file and runs `pw-cli reload`. PulseAudio: unloads the module and removes its line from `default.pa`. ALSA: prints an error. |

The script stops and disables a unit only when the unit is active. A unit whose script fails is not active, so it stays enabled and systemd starts it again. Stop and disable it with `sudo systemctl disable --now <unit>`.

---
[Home](index.md) · [Next →](soundcard-selection.md)
