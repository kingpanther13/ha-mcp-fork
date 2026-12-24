"""Throwaway proof: the options check and Take control on the next frontend release."""
import json, subprocess, sys
import pytest
from custom_components.ha_mcp_tools.blueprint_take_control import take_control
from custom_components.ha_mcp_tools.entity_settings import offered_by_ui
from custom_components.ha_mcp_tools.frontend_build import FrontendBuild


@pytest.fixture(scope="module")
def build(tmp_path_factory):
    root = tmp_path_factory.mktemp("frontend")
    code = (
        "import io, json, sys, urllib.request as u, zipfile\n"
        "m = json.load(u.urlopen('https://pypi.org/pypi/home-assistant-frontend/20261223.0/json'))\n"
        "w = next(x['url'] for x in m['urls'] if x['filename'].endswith('.whl'))\n"
        "zipfile.ZipFile(io.BytesIO(u.urlopen(w).read())).extractall(sys.argv[1])\n"
    )
    subprocess.run([sys.executable, "-c", code, str(root)], check=True)
    return FrontendBuild(root / "hass_frontend")


def core(raw):
    m = json.loads(raw)
    if m["type"] == "weather/convertible_units":
        return json.dumps({"units": {"temperature_unit": ["C", "F"], "wind_speed_unit": ["kmh", "mph"], "pressure_unit": ["hPa"], "visibility_unit": ["km"], "precipitation_unit": ["mm"]}})
    return json.dumps({"units": ["K", "C", "F"]}) if m["type"].endswith("convertible_units") else "null"


@pytest.mark.parametrize("device", [None, "d1"])
@pytest.mark.parametrize("domain", ["number", "weather", "lock", "light"])
def test_editor(build, domain, device):
    eid = f"{domain}.x"
    attrs = {"number": {"unit_of_measurement": "C", "device_class": "temperature"}, "weather": {"temperature_unit": "C", "wind_speed_unit": "kmh"}}.get(domain, {})
    entry = {"entity_id": eid, "id": "1", "name": None, "icon": None, "original_name": "X", "has_entity_name": False, "device_id": device, "area_id": None, "labels": [], "aliases": [], "options": {}, "platform": "test", "disabled_by": None, "hidden_by": None, "device_class": None, "original_device_class": attrs.get("device_class"), "original_icon": None, "config_entry_id": None, "categories": {}, "capabilities": {}, "unique_id": "u"}
    data = {"entry": entry, "states": {eid: {"entity_id": eid, "state": "20", "attributes": attrs}}, "devices": {"d1": {"id": "d1", "name": "Box", "name_by_user": None, "area_id": "a"}} if device else {}, "areas": {"a": {"area_id": "a", "name": "A"}}}
    got = offered_by_ui(build, data, core)
    want = {"number": {"unit_of_measurement": ["K", "C", "F"]}, "lock": {}, "light": {}}
    if domain == "weather":
        assert set(got["offered"]) == {"temperature_unit", "wind_speed_unit", "pressure_unit", "visibility_unit", "precipitation_unit"}
    else:
        assert got["offered"] == want[domain]


def test_take(build):
    got = take_control(build, "automation", {"id": "1", "alias": "M", "use_blueprint": {"path": "x"}}, {"triggers": [], "actions": [], "mode": "restart"})
    assert (got["alias"], got["mode"]) == ("M", "restart") and "use_blueprint" not in got
