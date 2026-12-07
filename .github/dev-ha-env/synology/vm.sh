#!/usr/bin/env bash
set -euo pipefail
scratch="$RUNNER_TEMP/synology-ha"
mkdir -p "$scratch"
image=ghcr.io/home-assistant/home-assistant:2026.12.0
docker pull "$image"
docker build -t synology-kernel-guest - <<'DOCKER'
FROM alpine:3.17
RUN apk add --no-cache docker bash
DOCKER
truncate -s 16G "$scratch/disk.img"
mkfs.ext4 -q -F -O '^metadata_csum_seed,^orphan_file' "$scratch/disk.img"
mkdir "$scratch/root"
sudo mount -o loop "$scratch/disk.img" "$scratch/root"
guest=$(docker create synology-kernel-guest)
docker export "$guest" | sudo tar -xf - -C "$scratch/root"
docker save "$image" | sudo tee "$scratch/root/ha.tar" >/dev/null
sudo install -m 755 .github/dev-ha-env/synology/guest-init "$scratch/root/guest-init"
python3 .github/dev-ha-env/synology/seed.py "$scratch/config"
sudo cp -a "$scratch/config" "$scratch/root/config"
sudo umount "$scratch/root"
sudo qemu-system-x86_64 -enable-kvm -cpu host -m 5120 -smp 2 -display none -no-reboot \
  -serial "file:$scratch/serial.log" -daemonize -pidfile "$scratch/qemu.pid" \
  -kernel "$RUNNER_TEMP/linux-4.4.x/arch/x86/boot/bzImage" \
  -append 'root=/dev/vda rw rootwait console=ttyS0 init=/guest-init loglevel=4' \
  -drive "file=$scratch/disk.img,format=raw,if=virtio" \
  -netdev user,id=lan,hostfwd=tcp:127.0.0.1:8123-:8123,hostfwd=tcp:127.0.0.1:9584-:9584 -device virtio-net-pci,netdev=lan
for i in $(seq 1 180); do
  if sudo grep -q '^HA_CONTAINER: 4.4.302+' "$scratch/serial.log" && curl -fsS --max-time 3 http://127.0.0.1:8123/ >/dev/null 2>&1; then
    sudo grep '^HA_CONTAINER:' "$scratch/serial.log"
    exit 0
  fi
  if sudo grep -q 'Kernel panic' "$scratch/serial.log"; then break; fi
  sleep 5
done
sudo tail -100 "$scratch/serial.log"
exit 1
