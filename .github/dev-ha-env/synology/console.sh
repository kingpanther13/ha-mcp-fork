#!/usr/bin/env bash
set -euo pipefail
sudo useradd --create-home --shell /bin/bash --groups kvm vmdev
# Only the dedicated ephemeral key can authenticate to this separate sshd.
sudo passwd -d vmdev >/dev/null
sudo chmod 755 /home/vmdev
sudo install -o vmdev -g vmdev -m 700 -d /home/vmdev/.ssh
sudo install -o vmdev -g vmdev -m 600 .github/dev-ha-env/synology/dev.pub /home/vmdev/.ssh/authorized_keys
sudo mkdir -p /run/sshd
sudo ssh-keygen -A
sudo /usr/sbin/sshd -f /dev/null -p 2220 -o ListenAddress=127.0.0.1 -o PermitRootLogin=no -o AllowUsers=vmdev -o AuthenticationMethods=publickey -o PasswordAuthentication=no -o PidFile=/run/sshd-vmdev.pid
echo "$PUBLIC_KEY" | base64 -d > "$RUNNER_TEMP/url-key.pem"
curl -fsSL --retry 3 https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o cloudflared
chmod +x cloudflared
source .github/dev-ha-env/tunnels.sh
start_tunnel ha http://127.0.0.1:8123
start_tunnel mcp http://127.0.0.1:9584
start_tunnel console ssh://127.0.0.1:2220
mkdir -p out
printf 'HA: %s\nMCP: %s\nConsole: %s\n' "$(cat tunnel-ha.url)" "$(cat tunnel-mcp.url)" "$(cat tunnel-console.url)" | openssl pkeyutl -encrypt -pubin -inkey "$RUNNER_TEMP/url-key.pem" -pkeyopt rsa_padding_mode:oaep -out out/dev-ha-env-urls.enc
