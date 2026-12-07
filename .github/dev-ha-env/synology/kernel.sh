#!/usr/bin/env bash
set -euo pipefail
cd "$RUNNER_TEMP"
curl --fail --location --retry 3 --silent --show-error \
  'https://global.synologydownload.com/download/ToolChain/Synology%20NAS%20GPL%20Source/7.2-72806/geminilake/linux-4.4.x.txz' -o linux.txz
echo 'eb4f319363f61bea53ac01759bac91d1ff3562bc56963debd510f47704e7ecd8  linux.txz' | sha256sum -c -
tar xf linux.txz
cd linux-4.4.x
cp synoconfigs/geminilake .config
# Build in the guest disk and network drivers so no initramfs is needed.
scripts/config -e VIRTIO_PCI -e VIRTIO_BLK -e VIRTIO_NET -e DEVTMPFS_MOUNT \
  -e OVERLAY_FS -e IPV6 -e CGROUP_PIDS -e SERIAL_8250_CONSOLE -d DEBUG_INFO -d DEBUG_INFO_DWARF4 \
  --set-str SYSTEM_TRUSTED_KEYS ""
export LOCALVERSION=+
make olddefconfig > "$RUNNER_TEMP/kconfig.log"
make -j"$(nproc)" bzImage > "$RUNNER_TEMP/build.log" 2>&1 || {
  grep -Ei 'error:|undefined reference|no rule to make|fatal error' "$RUNNER_TEMP/build.log" | tail -50
  tail -25 "$RUNNER_TEMP/build.log"
  exit 1
}
make -s kernelrelease
