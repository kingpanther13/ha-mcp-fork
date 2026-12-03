#!/usr/bin/env bash
set -euo pipefail
# Only QEMU's host loopback can reach this test listener. The disposable
# identity can request exactly the test script, with no shell or forwarding.
work="$RUNNER_TEMP/issue3291-ssh"
mkdir -m 0700 "$work"
sudo apt-get install -y --no-install-recommends openssh-server
sudo useradd --create-home --shell /bin/sh --password '*' pi3291
sudo install -d -m 0755 /run/sshd
ssh-keygen -q -t ed25519 -N '' -f "$work/host"
ssh-keygen -q -t ed25519 -N '' -f "$work/client"
sudo install -m 0644 "$work/client.pub" /etc/ssh/issue3291-authorized
receipt=$(openssl rand -hex 12)
echo "$receipt" > "$work/expected"
cat > "$work/update.sh" <<'SCRIPT'
#!/bin/sh
set -eu
if [ "${SSH_ORIGINAL_COMMAND:-}" = fixture-healthcheck ]; then
    echo "Fixture ready"
    exit 0
fi
test "${SSH_ORIGINAL_COMMAND:-}" = ./update.sh || exit 64
printf 'CONFIRM-%s\n' "$(cat /home/pi3291/challenge)"
IFS= read -r reply
test "$reply" = "$(cat /home/pi3291/challenge)" || exit 65
cat /home/pi3291/job-id >> /home/pi3291/completed
printf 'COMPLETED-%s\n' "$(cat /home/pi3291/job-id)"
SCRIPT
openssl rand -hex 8 > "$work/challenge"
sudo install -m 0644 "$work/challenge" /home/pi3291/challenge
sudo install -m 0755 "$work/update.sh" /home/pi3291/update.sh
sudo install -m 0644 "$work/expected" /home/pi3291/job-id
sudo chmod 0711 /home/pi3291
sudo install -o pi3291 -g pi3291 -m 0644 /dev/null /home/pi3291/completed
cat > "$work/sshd_config" <<EOF
Port 40291
ListenAddress 127.0.0.1
PidFile $work/sshd.pid
HostKey $work/host
AllowUsers pi3291
AuthorizedKeysFile /etc/ssh/issue3291-authorized
AuthenticationMethods publickey
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
DisableForwarding yes
PermitTTY no
ForceCommand /home/pi3291/update.sh
EOF
sudo /usr/sbin/sshd -f "$work/sshd_config" -E "$work/sshd.log"
read -r key_type pub _ < "$work/host.pub"
printf '[10.0.2.2]:40291,[127.0.0.1]:40291 %s %s\n' "$key_type" "$pub" > "$work/known_hosts"
ssh -p 40291 -i "$work/client" -o BatchMode=yes -o IdentitiesOnly=yes \
    -o StrictHostKeyChecking=yes -o UserKnownHostsFile="$work/known_hosts" \
    pi3291@127.0.0.1 fixture-healthcheck
python "$(dirname "$0")/issue3291_job.py" "$work"
guestfish --rw -a /tmp/haos-test-image.qcow2 -m /dev/sda8 <<EOF
mkdir-p /supervisor/homeassistant/.ha_mcp
upload $work/tool_policy.json /supervisor/homeassistant/.ha_mcp/tool_policy.json
mkdir-p /supervisor/share/issue3291
chmod 0700 /supervisor/share/issue3291
upload $work/client /supervisor/share/issue3291/client
chmod 0600 /supervisor/share/issue3291/client
upload $work/known_hosts /supervisor/share/issue3291/known_hosts
EOF
