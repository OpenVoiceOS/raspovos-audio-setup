#!/usr/bin/env python3
"""Compare the tables and lists of the docs with the shell sources. Standard library only."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def compare(label, documented, source):
    print(f"{label}: {len(documented)} documented, {len(source)} in source")
    if documented != source or not source:
        failures.append(label)
        print(f"  DIFF documented: {documented}\n  DIFF source:     {source}")


def table(page, first_header):
    """Rows of the table whose first header cell is first_header, without backticks."""
    rows, inside = [], False
    for line in read(page).splitlines():
        cells = [c.strip().replace("`", "").replace("\\|", "|")
                 for c in re.split(r"(?<!\\)\|", line)[1:-1]]
        if not cells:
            inside = False
        elif cells[0] == first_header:
            inside = True
        elif inside and not set(cells[0]) <= set("-"):
            rows.append(cells)
    return rows


menu = read("ovos-audio-setup")
lib = read("lib/audio-utils.sh")
auto = read("soundcard-autoconfigure")
install = read("install.sh")

usage = re.findall(r'echo "(.*)"', re.search(r"^usage\(\) \{(.*?)^\}", menu, re.S | re.M).group(1))
block = re.search(r"```text\n(Usage:.*?)\n```", read("README.md"), re.S).group(1).splitlines()
compare("README usage block", block,
        [line.replace("$0", "/usr/local/bin/ovos-audio-setup") for line in usage])
compare("menu choices", [f"{n}) {text}" for n, text in table("docs/menu.md", "Choice")],
        [line for line in usage if re.match(r"\d\)", line)])

names = dict(re.findall(r'^(\w+)="([^"]*)"', lib, re.M))
hints = re.findall(r'^    \*(\w+)\*\)\n(?:(?!;;).)*?setup_named_card "[^"]*" "\$(\w+)"', auto, re.S | re.M)
compare("board names", table("docs/soundcard-selection.md", "Word in the file"),
        [[word, names[var]] for word, var in hints])

paths = dict(re.findall(r'\[(\w+)\]="\$\(dirname "\$\(readlink -f "\$0"\)"\)/([^"]+)"', install))
dirs = dict(re.findall(r'^(\w+_DIR)="([^"]+)"', install, re.M))
installed = []
for var, target in re.findall(r'^install_file "\$\{PATHS\[(\w+)\]\}" "\$([^"]+)"', install, re.M):
    directory, _, filename = target.partition("/")
    installed.append([paths[var], f"{dirs[directory]}/{filename or paths[var]}"])
compare("installed files", sorted(table("docs/files.md", "File in the repository")), sorted(installed))

units = []
for unit in sorted(p.name for p in ROOT.glob("*.service")):
    text = read(unit)
    units.append([unit, re.search(r"^ExecStart=(.*)$", text, re.M).group(1),
                  re.search(r"^RestartSec=(\d+)$", text, re.M).group(1)])
compare("systemd units", table("docs/files.md", "Unit"), units)

files = dict(re.findall(r'^(UDEV_\w+_FILE)="/etc/udev/rules.d/([^"]+)"', menu, re.M))
functions = dict(re.findall(r"^(\w+)\(\)\s*\{(.*?)^\}", menu, re.S | re.M))
case = re.search(r"^case \$choice in\n(.*?)^esac", menu, re.S | re.M).group(1)
choices = re.findall(r"^(\d)\)\n(.*?);;", case, re.S | re.M)


def choice_that_writes(file_var):
    """Menu choices whose functions write the udev rule file with tee."""
    return ",".join(number for number, body in choices
                    if any(f'tee "${file_var}"' in functions.get(name, "")
                           for name in re.findall(r"^\s+(\w+)$", body, re.M)))


rules = []
for rule_var, file_var in (("UDEV_SOUNDCARD_AUTOSELECT_RULE", "UDEV_SOUNDCARD_AUTOSELECT_RULE_FILE"),
                           ("UDEV_USB_AUTO_VOLUME_RULE", "UDEV_USB_AUTO_VOLUME_RULE_FILE"),
                           ("UDEV_USB_MERGE_SINKS_RULE", "UDEV_USB_MERGE_SINKS_FILE")):
    rule = re.search(rf"^{rule_var}='(.*)'$", menu, re.M).group(1)
    usb = "USB " if 'ENV{ID_BUS}=="usb"' in rule else ""
    rules.append([files[file_var],
                  choice_that_writes(file_var),
                  f'{re.search(r"ACTION==.([a-z|]+)", rule).group(1)} of a {usb}sound device',
                  re.search(r'RUN\+="([^"]+)"', rule).group(1)])
compare("udev rules", [[r[0], r[1].split(",")[0], r[2], r[3]]
                       for r in table("docs/files.md", "File in /etc/udev/rules.d/")], rules)

logs = []
for script in ("soundcard-autoconfigure", "usb-autovolume", "combine-sinks"):
    logs.append([re.search(r'^LOG_FILE="([^"]+)"', read(script), re.M).group(1), script])
compare("log files", table("docs/files.md", "Log file"), logs)

volume_script = read("usb-autovolume")
page = read("docs/usb-and-combined-sinks.md")
compare("USB volume", re.findall(r"sets that control to (\d+)%", page),
        re.findall(r"DEFAULT_VOLUME=(\d+)", volume_script))
step = re.search(r"control whose line holds (.*)\.", page).group(1)
compare("mixer controls", re.findall(r"`(\w+)`", step),
        re.search(r"grep -i '([^']+)'", volume_script).group(1).split("\\|"))

print(f"checks failed: {len(failures)}")
sys.exit(1 if failures else 0)
