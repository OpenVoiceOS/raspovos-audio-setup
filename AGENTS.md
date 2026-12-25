# AGENTS.md

Shell scripts and systemd units that set up audio output on a Raspberry Pi that runs OpenVoiceOS. The repository holds no Python package.

## Map

| Path | Holds |
|------|-------|
| `ovos-audio-setup` | the menu; writes the udev rules and the user configuration |
| `soundcard-autoconfigure` | default output selection |
| `combine-sinks` | the `auto_combined` sink |
| `usb-autovolume` | volume of a USB soundcard |
| `lib/audio-utils.sh` | functions that `install.sh` and the four scripts above source |
| `install.sh` | copies the files to the system and starts the menu |
| `*.service` | the two systemd units |
| `switch-on-connect.conf`, `echo-cancel.conf` | PipeWire files that the menu copies from `/usr/share/ovos/pipewire/` |
| `test/` | bats tests, fixtures and stubs for `aplay`, `pactl` and `wpctl` |
| `docs/` | user pages and `check_examples.py` |

## Commands

Lint, as `.github/workflows/shellcheck.yml` runs it:

```bash
shellcheck --severity=error install.sh combine-sinks ovos-audio-setup soundcard-autoconfigure usb-autovolume lib/audio-utils.sh
```

Tests, as `.github/workflows/test.yml` runs them:

```bash
bats test/
```

Docs check, after a change to a menu text, a card name, a path, a unit or a udev rule:

```bash
python3 docs/check_examples.py
```

Both workflows run on a push to `dev` and on a pull request against `dev`.

## Rules

- ShellCheck must report no error in the six files above.
- The bats tests cover `lib/audio-utils.sh` only. They replace the audio commands with the stubs in `test/stubs/`.
- `get_card_number`, `pick_usb_card` and `select_fallback_card` must not stop a `set -euo pipefail` caller when nothing matches. Tests with the `strict mode` prefix check this.
- `log_message` writes to standard output. Its text goes into the result when a caller captures the output of the function.
- The fallback order is USB, other card, headphones, HDMI. Tests with the `priority` prefix check this.
- `detect_sound_server` looks for a running server before an installed one, and prefers PipeWire. Tests with the `detect_sound_server` prefix check a running PipeWire, the installed servers and ALSA. No test checks a running PulseAudio.
- The raspOVOS image has its own copies of `soundcard-autoconfigure` and `autoconfigure_soundcard.service`. A change here does not change the image.
