#!/usr/bin/env bash
set -euo pipefail
scratch="$RUNNER_TEMP/synology-ha"
mkdir -p "$scratch"
image=ghcr.io/home-assistant/home-assistant:2026.12.0
docker pull "$image"
docker build -t synology-kernel-guest - <<'DOCKER'
FROM alpine:3.17
RUN apk add --no-cache docker bash dropbear
DOCKER
truncate -s 16G "$scratch/disk.img"
mkfs.ext4 -q -F -O '^metadata_csum_seed' "$scratch/disk.img"
mkdir "$scratch/root"
sudo mount -o loop "$scratch/disk.img" "$scratch/root"
guest=$(docker create synology-kernel-guest)
docker export "$guest" | sudo tar -xf - -C "$scratch/root"
docker save "$image" | sudo tee "$scratch/root/ha.tar" >/dev/null
sudo install -m 755 .github/dev-ha-env/synology/guest-init "$scratch/root/guest-init"
python3 .github/dev-ha-env/synology/seed.py "$scratch/config"
sudo cp -a "$scratch/config" "$scratch/root/config"
sudo install -d -m 700 "$scratch/root/root/.ssh"
sudo install -m 600 .github/dev-ha-env/synology/dev.pub "$scratch/root/root/.ssh/authorized_keys"
sudo umount "$scratch/root"
sudo mv "$scratch/disk.img" /home/vmdev/disk.img
sudo chown vmdev:vmdev /home/vmdev/disk.img
sudo install -m 644 "$RUNNER_TEMP/linux-4.4.x/arch/x86/boot/bzImage" /home/vmdev/bzImage
sudo install -o vmdev -g vmdev -m 755 .github/dev-ha-env/synology/start-vm /home/vmdev/start-vm
curl -fsSL --retry 3 https://global.synologydownload.com/download/DSM/release/7.0.1/42218/DSM_VirtualDSM_42218.pat -o "$scratch/synology.pat"
tar -xOf "$scratch/synology.pat" rd.gz | sudo tee /home/vmdev/syno.rd >/dev/null
sudo -u vmdev -H /home/vmdev/start-vm
for i in $(seq 1 90); do
  if grep -q 'HA_CONTAINER: 4.4.302+' /home/vmdev/serial.log && curl -fsS --max-time 3 http://127.0.0.1:8123/ >/dev/null 2>&1; then
    grep '^HA_CONTAINER:' /home/vmdev/serial.log
    exit 0
  fi
  sleep 5
done
echo "Guest console available to diagnose boot."
