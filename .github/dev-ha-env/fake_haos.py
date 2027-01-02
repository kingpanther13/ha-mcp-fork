"""Turn the booted HAOS VM's Core 2027.1.0b0 into a 2027.1.0 (throwaway)."""
import sys
sys.path[:0] = ["tests/src", "tests"]
from haos_runtime import ssh_exec

SCRIPT = r'''set -ex
docker exec homeassistant sed -i 's/^PATCH_VERSION: Final = "0b0"/PATCH_VERSION: Final = "0"/' /usr/src/homeassistant/homeassistant/const.py
docker exec homeassistant python3 -c 'from homeassistant.const import __version__ as v; print(v); assert v == "2027.1.0"'
IMG=$(docker inspect -f '{{.Config.Image}}' homeassistant)
docker commit --change 'LABEL io.hass.version=2027.1.0' homeassistant "${IMG%:*}:2027.1.0"
docker exec hassio_supervisor grep -n version /data/homeassistant.json
docker exec hassio_supervisor sed -i 's/"version": "2027.1.0b0"/"version": "2027.1.0"/' /data/homeassistant.json
docker exec hassio_supervisor grep -n version /data/homeassistant.json
docker kill hassio_supervisor && docker rm -f homeassistant
sleep 150
docker ps --format '{{.Names}} {{.Image}} {{.Status}}'
'''
print(ssh_exec(["sh", "-c", SCRIPT], timeout=300).stdout)
