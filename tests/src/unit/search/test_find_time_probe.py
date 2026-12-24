"""Throwaway measurement: how long the frontend's search over 5000 entities takes."""
import json, time
from homeassistant.util.json import json_loads


async def test_measure(hass, search_definitions):
    for n in range(5000):
        hass.states.async_set(f"light.lamp_{n}", "on", {"friendly_name": f"Lamp {n}"})
    home = {"states": {s.entity_id: json_loads(s.as_dict_json) for s in hass.states.async_all()}, "entities": {}, "devices": {}, "areas": {}, "floors": {}, "language": "en", "translationMetadata": {"translations": {}}}
    out = []
    for _ in range(6):
        d = time.monotonic() + 60
        w, c = time.monotonic(), time.process_time()
        search_definitions.search.use(d, lambda page: page.find(home, {}, "lamp", d))
        out.append([round(time.monotonic() - w, 3), round(time.process_time() - c, 3)])
    raise AssertionError("PROOF " + json.dumps(out))
