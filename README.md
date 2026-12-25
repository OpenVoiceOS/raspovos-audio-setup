# raspovos-audio-setup

<!-- agent-hint
covers: what the repository does, how to install it, how to start the menu, where the pages are
source: install.sh, ovos-audio-setup, lib/audio-utils.sh
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

Shell scripts and systemd units that set up audio on a Raspberry Pi that runs [OpenVoiceOS](https://github.com/OpenVoiceOS). Use them to select the default soundcard and to set the volume of a USB soundcard. You can also play audio through all outputs at the same time, and turn on echo cancellation.

[ovos-i2csound](https://github.com/OpenVoiceOS/ovos-i2csound) is a companion project. It detects I2C sound boards (HATs) at boot and writes the board name to `/etc/OpenVoiceOS/i2c_platform`. The `soundcard-autoconfigure` script reads that file.

The [raspOVOS](https://github.com/OpenVoiceOS/raspOVOS) image does not install this repository. The image has its own copy of `soundcard-autoconfigure` and of `autoconfigure_soundcard.service`.

## Install

You need these items:

- a Debian-based system with systemd (`install.sh` installs packages with `apt-get`)
- a user with UID 1000 who can use `sudo`

```bash
git clone https://github.com/OpenVoiceOS/raspovos-audio-setup.git
cd raspovos-audio-setup
sudo bash install.sh
```

`install.sh` does these steps:

1. It copies the scripts and the two systemd units to the system.
2. If the sound server is not PipeWire, it asks to install PipeWire. If you answer `y` on a system with PulseAudio, it first removes the `pulseaudio` package with `apt-get purge`. On each `y` answer, it moves an existing `~/.asoundrc` of the user with UID 1000 to `~/.asoundrc.bak` and writes a new file.
3. If `/etc/systemd/system/i2csound.service` is missing, it asks to install `ovos-i2csound`.
4. It starts the menu.

It enables no unit of this repository and adds none of its udev rules. The menu does that. If you answer `y` to the `ovos-i2csound` question, `install.sh` enables `i2csound.service` and copies the udev rule file `99-i2c.rules`. Select `8` to leave the menu that `install.sh` starts. That menu runs as root, and some options act on the sound server of the user who runs them.

### After the install

With PipeWire, menu options 3 and 6 copy a file from `/usr/share/ovos/pipewire/`. `install.sh` does not put the files there. Copy them from the repository folder:

```bash
sudo mkdir -p /usr/share/ovos/pipewire
sudo cp switch-on-connect.conf echo-cancel.conf /usr/share/ovos/pipewire/
```

If `install.sh` installed `ovos-i2csound`, create the folder for the board name. `ovos-i2csound` writes the name only when the folder exists:

```bash
sudo mkdir -p /etc/OpenVoiceOS
```

Then restart the system.

If `install.sh` installed PipeWire, it wrote `~/.asoundrc` with the name of the previous sound server. After the restart, run `ovos-audio-setup 7` and answer `y` to the ALSA reset. The reset writes the name of the sound server that it detects.

## Use

Run `ovos-audio-setup` as the user with UID 1000, without `sudo`. The script calls `sudo` when it needs root. It shows this list and asks for a choice:

```text
Usage: /usr/local/bin/ovos-audio-setup [choice]
Choices:
1) Manually select default soundcard
2) Enable soundcard-autoselect - select default soundcard (on boot)
3) Enable switch-on-connect - if a new soundcard is connected automatically switch to it
4) Enable USB auto-volume - set default volume for USB cards on connection
5) Enable combine-sinks - output audio trough all outputs at once
6) Enable echo cancellation
7) Revert changes - you will be prompted to interactively revert the above actions
8) Exit
```

To skip the question, give the choice as the argument, for example `ovos-audio-setup 2`.

## Documentation

| Page | What you get there |
|------|--------------------|
| [The menu](docs/menu.md) | What each menu option changes on the system |
| [Soundcard selection](docs/soundcard-selection.md) | Which soundcard becomes the default, and its limits |
| [USB volume and combined output](docs/usb-and-combined-sinks.md) | What the two other scripts do |
| [Files and logs](docs/files.md) | Installed files, systemd units, udev rules and log files |
| [OVOS technical manual: i2c sound and audio setup](https://openvoiceos.github.io/beta-technical-manual/i2c-sound/) | How this repository fits with board detection |

## Credits

Developed by [TigreGotico](https://tigregotico.pt) for OpenVoiceOS under the [ILENIA](https://proyectoilenia.es) project.

<img src="img.png" width="128"/>

> This work was funded by the Ministerio para la Transformación Digital y de la Función Pública and Plan de
> Recuperación, Transformación y Resiliencia - Funded by EU – NextGenerationEU within the framework of the project
> [ILENIA](https://proyectoilenia.es)
> with reference 2022/TL22/00215337

## License

[Apache License 2.0](LICENSE)
