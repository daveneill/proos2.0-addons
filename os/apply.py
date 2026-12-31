#!/usr/bin/env python3
"""ProOS's own system build (register 2149, ledger W18 step 3): applied to a checkout of the platform's open-source
operating-system build. Every change asserts it found what it changes — a new upstream release that moved something
stops the build instead of building something else."""
import os
import re
import shutil
import sys

HAOS = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
VERSION_URL = "https://raw.githubusercontent.com/daveneill/proos2.0-addons/main/os/{channel}.json"


def edit(rel, pairs):
    p = os.path.join(HAOS, rel)
    s = open(p, encoding="utf-8").read()
    for old, new in pairs:
        assert s.count(old) == 1, "%s: expected one %r" % (rel, old)
        s = s.replace(old, new)
    open(p, "w", encoding="utf-8").write(s)


# 1. The name: ProOS (the OS id stays "haos" — the Supervisor reads it to know what it runs on)
edit("buildroot-external/meta", [('HAOS_NAME="Home Assistant OS"', 'HAOS_NAME="ProOS"')])

# 2. Each board: ProOS's hostname, greeting, version file and the preloaded ProOS Core
for board in ("rpi5_64", "generic_x86_64"):
    rel = "buildroot-external/configs/%s_defconfig" % board
    p = os.path.join(HAOS, rel)
    s = open(p, encoding="utf-8").read()
    s = re.sub(r'^BR2_TARGET_GENERIC_HOSTNAME=.*$', 'BR2_TARGET_GENERIC_HOSTNAME="proos"', s, count=1, flags=re.M)
    s = re.sub(r'^BR2_TARGET_GENERIC_ISSUE=.*$', 'BR2_TARGET_GENERIC_ISSUE="ProOS"', s, count=1, flags=re.M)
    assert 'BR2_TARGET_GENERIC_HOSTNAME="proos"' in s and "BR2_PACKAGE_HASSIO=y" in s, rel
    s = s.rstrip("\n") + '\nBR2_PACKAGE_HASSIO_VERSION_URL="%s"\nBR2_PACKAGE_HASSIO_EXTRA_IMAGES="proos_core"\n' % VERSION_URL
    open(p, "w", encoding="utf-8").write(s)

# 3. The data partition carries ProOS's own platform (not the platform's "landing page"), ProOS Core 2.0, and the
#    first start's configuration — so the box never shows a platform page and downloads nothing to get going.
edit("buildroot-external/package/hassio/hassio.mk", [
    ("""jq '.core = "landingpage"'""",
     """jq --arg m '$(call qstrip,$(BR2_PACKAGE_HASSIO_MACHINE))' '.core = .homeassistant[$$m]'"""),
])
edit("buildroot-external/package/hassio/create-data-partition.sh", [
    ('truncate --size="1280M" "${data_img}"', 'truncate --size="6144M" "${data_img}"'),
    ("""# Tear down docker and unmount the data partition before shrinking""",
     """# ProOS (register 2149): the platform's configuration for the first start — ProOS's first boot, theme and settings
sudo mkdir -p "${data_dir}/supervisor/homeassistant"
sudo cp -a /build/proos_seed/homeassistant/. "${data_dir}/supervisor/homeassistant/"
sudo chown -R 0:0 "${data_dir}/supervisor/homeassistant"

# ProOS (register 2152): tell the platform's Supervisor that ProOS's own platform is ALREADY INSTALLED and is the
# image to keep (override_image, as 'ha core options --image' sets). Confirmed in Supervisor 2026.12.4's source: it
# ignores the custom version file (that support is only in its unreleased next version), so without this it
# treats the box as empty, shows its own 'Preparing' page and downloads the stock platform.
# 2281 (31 Dec): every ProOS platform tag now carries its screens build (e.g. 2026.12.2-11t), which the old pattern
# skipped, so the Pi build of 28 Dec stopped here. A plain tag is preferred; otherwise the screens-build tag.
proos_refs=$(docker exec "${container}" docker images --format '{{.Repository}}:{{.Tag}}' | grep -- '-proos:')
proos_ref=$(echo "${proos_refs}" | grep -vE -- '-[0-9]+[a-z]+$' | head -1)
[ -n "${proos_ref}" ] || proos_ref=$(echo "${proos_refs}" | head -1)
[ -n "${proos_ref}" ] || { echo "ProOS platform image not preloaded"; exit 1; }
jq -n --arg img "${proos_ref%:*}" --arg ver "${proos_ref##*:}" '{version: $ver, image: $img, override_image: true}' > "${build_dir}/proos_homeassistant.json"
cat "${build_dir}/proos_homeassistant.json"
sudo cp "${build_dir}/proos_homeassistant.json" "${data_dir}/supervisor/homeassistant.json"

# Tear down docker and unmount the data partition before shrinking"""),
])
# 4. Register 2171 (Dave 27 Dec 19:08, and 13:40 "platform screens must never exist"): the box's own screen. A G-Flip
#    with a monitor showed the platform's command-line tool — its name and logo ASCII-art, "Welcome to the Home
#    Assistant command line interface" (seen on the test machine, 2169). That screen is package/ha-cli/haos-cli
#    (run by ha-cli@.service on the console) ending in "ha repl". ProOS's box shows ProOS's own screen instead: the
#    name, the box's address, what to do next. No command line on the console (installers never use a terminal —
#    Dave 26 Dec 21:53); the tool itself stays installed for the system's own use.
cli = os.path.join(HAOS, "buildroot-external/package/ha-cli/haos-cli")
assert "ha repl" in open(cli, encoding="utf-8").read(), "haos-cli moved"
shutil.copyfile(os.path.join(HERE, "console", "proos-console"), cli)
os.chmod(cli, 0o755)

# 5. Register 2172 (seen on the test machine 27 Dec 21:00, picture console_001): while the box starts, the monitor
#    scrolled the system's start-up messages ("Mounted HAOS overlay partition" …) and the boot menu showed for a second.
#    ProOS's box starts quietly: the kernel and the service manager keep their messages off the screen (the standard
#    quiet / loglevel / systemd.show_status settings, in the board's own cmdline.txt that the boot menu reads), and the
#    boot menu stays hidden unless a key is held. The messages are still kept in the system's log.
edit("buildroot-external/board/pc/generic-x86-64/cmdline.txt",
     [("console=tty0", "console=tty0 quiet loglevel=3 systemd.show_status=false rd.udev.log_level=3 vt.global_cursor_default=0")])
edit("buildroot-external/board/pc/grub.cfg", [("set timeout=1\n", "set timeout=1\nset timeout_style=hidden\n")])

dst = os.path.join(HAOS, "proos_seed")
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(os.path.join(HERE, "seed"), dst)
print("ProOS applied to", HAOS)
