# Pi 4 image evidence

[Investigation](../README.md) · [Full version and license ledger](pi4-packages.csv)

Snapshot taken 19 December 2026. All binary observations come from **offline read-only inspection** of the [timestamped Qt image](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4/deploy/images/raspberrypi4-64/) and its sibling metadata. No downloaded program was executed. No firmware or image was written to a device.

| Artifact | SHA-256 observed |
| --- | --- |
| agl-ivi-demo-qt-raspberrypi4-64-20261028160218.wic.zst | `58b2a996b7eff0aad7bbd9f9ba5dd9528e91ef61266d672471e0be072d074f18` |
| .manifest | `eae2f58aa200ca0da805a78a2c7437f688f891b88025e610f85d0f4e06712a6d` |
| .spdx.json | `7fb59bcc0431d08e6542c8500ad8446ce68d67d4db5a3c4cdaa4855562fce2b1` |
| .testdata.json | `b7dcba88add3bc37a5c8ba1c843b6ac9b5f3172d6e2d68502cb9ca166ff5f58c` |
| [raspberrypi4_repo_default.xml](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4/raspberrypi4_repo_default.xml) | `959de1c36faa3188776e50918d9fdf4d5bbf3134712aca7f536e886fac915d13` |

The compressed WIC matched the [published checksum](https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4/deploy/images/raspberrypi4-64/agl-ivi-demo-qt-raspberrypi4-64-20261028160218.wic.zst.sha256sum). The other hashes identify inputs captured for this review. A same-site checksum does not authenticate a production release.

## Reproduce the package ledger

Run from this directory. The inventory helper reads local data only and rejects mismatched hashes. It joins each manifest name to a unique SPDX 3 install package, its generating recipe, layer and declared license. Architecture and full version come from the manifest.

```sh
set -eu
work=$(mktemp -d)
base=https://download.automotivelinux.org/AGL/release/vimba/22.0.1/raspberrypi4
image=agl-ivi-demo-qt-raspberrypi4-64-20261028160218
url=$base/deploy/images/raspberrypi4-64/$image
curl -fsSL "$url.manifest" -o "$work/pi.manifest"
curl -fsSL "$url.spdx.json" -o "$work/pi.spdx.json"
python3 inventory.py "$work/pi.manifest" "$work/pi.spdx.json" > "$work/ledger.csv"
cmp pi4-packages.csv "$work/ledger.csv"
```

**Result.** All 4,150 manifest names matched across 415 recipes. The SPDX graph contains 4,169 install package nodes. Excluding the 19 extra nodes avoids counting 17 locale packages, kuksa-can-provider-conf-example and weston-ini-conf as installed. The manifest includes weston-ini-conf-no-activate. Counts include split kernel modules, test and development packages. Use the separate unit observations below for service configuration.

## Reproduce the filesystem observations

Continue in the same shell with zstd, util-linux, mtools and e2fsprogs available. This optional step uses several GiB of temporary space. The offsets are specific to the verified image. Check the partition table before reading either filesystem.

```sh
curl -fsSL "$url.wic.zst" -o "$work/pi.wic.zst"
echo "58b2a996b7eff0aad7bbd9f9ba5dd9528e91ef61266d672471e0be072d074f18  $work/pi.wic.zst" | sha256sum -c -
zstd -dq "$work/pi.wic.zst" -o "$work/pi.wic"
fdisk -l "$work/pi.wic"
# 512-byte sectors. FAT starts at 8192, ext4 at 278528.
mtype -i "$work/pi.wic@@4194304" ::config.txt
dd if="$work/pi.wic" of="$work/rootfs.ext4" bs=1M skip=136 conv=sparse status=none
for path in /usr/lib/os-release /etc/xdg/weston/weston.ini.default-no-activate \
    /usr/lib/systemd/system/agl-compositor.service /usr/lib/systemd/system/homescreen.service \
    /usr/lib/systemd/system/launcher.service /usr/lib/systemd/system/agl-app@.service
do
    debugfs -R "cat $path" "$work/rootfs.ext4"
done
debugfs -R 'stat /usr/share/vss/vss.json' "$work/rootfs.ext4"
debugfs -R "dump /usr/share/vss/vss_6.0-agl.json $work/vss.json" "$work/rootfs.ext4"
sha256sum "$work/vss.json"
debugfs -R 'ls -l /etc/systemd/system/graphical.target.wants' "$work/rootfs.ext4"
debugfs -R 'ls -l /etc/systemd/system/pipewire.service.wants' "$work/rootfs.ext4"
for file in modules.builtin modules.dep
do
    debugfs -R "cat /usr/lib/modules/6.18.33-v8/$file" "$work/rootfs.ext4" > "$work/$file"
done
grep -Ei 'tipc|hid-multitouch|snd-usb-audio|vc4.ko|v3d.ko|rtl28xxu|rtl2832_sdr' "$work"/modules.*
```

## Service configuration observed

The system and user unit directories contained 164 and 10 regular service files respectively, excluding symlinks. The following entries are selected filesystem observations. First boot, generators, hardware conditions, drop-ins and runtime policy can change the active set.

| Location below /etc/systemd/system | Selected entries and significance |
| --- | --- |
| default.target | Points to graphical.target. |
| graphical.target.wants | agl-compositor, homescreen and launcher. The homescreen requires agl-compositor and applaunchd. Launcher requires homescreen and applaunchd. Both demo UI services restart on failure as agl-driver. |
| multi-user.target.wants | applaunchd, ConnMan, oFono, KUKSA Databroker, CAN provider and agl-vss-helper. Keep external buses disconnected. |
| default.target.wants | PipeWire, agl-service-radio, agl-service-hvac and agl-service-audiomixer. |
| pipewire.service.wants | wireplumber@audio, @bluetooth, @policy and @video-capture. The unqualified wireplumber.service points to /dev/null. |
| sockets.target.wants | gpsd.socket, mpd.socket, pipewire.socket and pipewire-manager.socket. Check activation on demand. |
| bluetooth.target.wants | bluetooth.service. Test negotiated profiles separately. |

The [launch template](https://git.automotivelinux.org/AGL/meta-agl/tree/meta-app-framework/recipes-core/applaunchd/applaunchd/agl-app@.service?id=ccb02d52238be73282b85e10099b3f4dd5b68467) runs the named application as agl-driver. The image provides aliases for dashboard, hvac, mediaplayer, messaging, navigation, phone, radio, settings, camera-gstreamer and the terminal. The compositor unit requires its socket and a virtual console. Confirm these dependencies before evaluating shell replacement or headless operation.
