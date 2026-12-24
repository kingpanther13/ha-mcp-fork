"""Throwaway proof: what the installed frontend's entity settings editor offers and sends."""
import json, pathlib, time
import hass_frontend
import pytest
from homeassistant.components.number.const import DEVICE_CLASS_UNITS, UNIT_CONVERTERS
from homeassistant.components.weather.websocket_api import VALID_UNITS
from custom_components.ha_mcp_tools import page_scripts
from custom_components.ha_mcp_tools.card_page import FrontendPage
from custom_components.ha_mcp_tools.frontend_build import FrontendBuild

JS = r"""
var __ed = null, __sent = [], __asked = [], __log = [];
function __openEditor(p) {
  var key = function (k) { return k; };
  var callWS = function (m) {
    if (m.type === 'config/entity_registry/update') { __sent.push(m); return new Promise(function () {}); }
    __asked.push(m);
    var a = JSON.parse(__core(JSON.stringify(m)));
    return a === null ? Promise.reject(new Error('unanswered ' + m.type)) : Promise.resolve(a);
  };
  var hass = { callWS: callWS, localize: key, states: p.states, devices: {}, areas: {}, entities: {}, floors: {}, labels: {},
    config: { components: [] }, locale: { language: 'en', number_format: 'language' }, language: 'en',
    loadBackendTranslation: function () { return Promise.resolve(key); }, formatEntityName: key, user: { is_admin: true } };
  var ha = document.querySelector('home-assistant');
  if (!ha) { ha = document.createElement('home-assistant'); document.body.appendChild(ha); }
  __ed = document.createElement('entity-registry-settings-editor');
  __ed.hass = hass; __ed.api = hass; __ed.entry = p.entry;
  (ha.shadowRoot || ha.attachShadow({ mode: 'open' })).appendChild(__ed);
  __ed.updateComplete.then(null, function (e) { __log.push('UPDATE ' + String(e) + ' ' + String(e && e.stack).slice(0, 900)); });
}
// Every element of the editor's template with its bound properties and events.
function __bound(result, out) {
  if (Array.isArray(result)) { result.forEach(function (r) { __bound(r, out); }); return out; }
  if (!result || !result.strings || !result.values) return out;
  var tag = null, current = null;
  result.strings.forEach(function (s, i) {
    var tags = s.match(/<([a-z][a-z0-9-]*)(?![^<]*<[a-z])/g);
    if (tags) { current = { tag: tags[tags.length - 1].slice(1), props: {} }; out.push(current); }
    if (i >= result.values.length) return;
    var name = s.match(/([.@?]?[A-Za-z-]+)=["']?$/);
    if (name && current) current.props[name[1]] = result.values[i];
    else __bound(result.values[i], out);
  });
  return out;
}
function __template() {
  return __bound(__ed.render(), []).filter(function (e) { return Object.keys(e.props).length; }).map(function (e) {
    return e.tag + ' ' + Object.keys(e.props).join(',') + (e.props['.options'] ? ' ' + JSON.stringify(e.props['.options']).slice(0, 200) : ''); });
}
function __chooseBound(p) {
  var s = __bound(__ed.render(), []).filter(function (e) { return e.props['.options'] && e.props['@selected']; })[p.index];
  s.props['@selected'].call(__ed, { detail: { value: p.value }, target: {}, stopPropagation: function () {} });
  __sent = [];
  __ed.updateEntry().then(null, function (e) { __log.push('SAVE ' + String(e) + ' ' + String(e && e.stack).slice(0, 600)); });
}
function __controls() {
  var root = __ed.shadowRoot || __ed.renderRoot;
  return Array.from(root ? root.querySelectorAll('*') : []).map(function (e) {
    return e.localName + (e.options ? ':' + JSON.stringify(e.options).slice(0, 160) : ''); }).filter(function (n) { return n.indexOf('ha-') === 0; });
}
function __choose(p) {
  var root = __ed.shadowRoot || __ed.renderRoot;
  var s = root.querySelectorAll('ha-select')[p.index];
  s.dispatchEvent(new CustomEvent('selected', { detail: { value: p.value } }));
  __sent = [];
  __ed.updateEntry().then(null, function (e) { __log.push(String(e) + (e && e.stack || '').slice(0, 300)); });
  return null;
}
function __sentNow() { return { sent: __sent, log: __log, asked: __asked }; }
"""


def core(raw):
    m = json.loads(raw)
    if m["type"] == "number/device_class_convertible_units":
        dc = m["device_class"]
        return json.dumps({"units": sorted((u for u in DEVICE_CLASS_UNITS[dc] if u), key=str.casefold)} if dc in UNIT_CONVERTERS else {"units": []})
    if m["type"] == "weather/convertible_units":
        return json.dumps({"units": {k: sorted(v) for k, v in VALID_UNITS.items()}})
    return "null"


@pytest.mark.parametrize("domain", ["number", "weather"])
def test_probe(domain):
    out = {}
    build = FrontendBuild(pathlib.Path(hass_frontend.__file__).parent)
    page = FrontendPage(build)
    try:
        t = time.monotonic()
        modules = page._start(page_scripts.read_bundled(), {"editor": "src/panels/config/entities/entity-registry-settings-editor.ts"}, 256 * 1024 * 1024)
        page._context_call("add_callable", "__core", core)
        page._run("eval", JS)
        page._run("require", modules["editor"])
        page._settle_page()
        out["load"] = round(time.monotonic() - t, 1)
        eid = f"{domain}.x"
        attrs = {"unit_of_measurement": "°C", "device_class": "temperature"} if domain == "number" else {"temperature_unit": "°C", "wind_speed_unit": "km/h", "pressure_unit": "hPa", "precipitation_unit": "mm", "visibility_unit": "km"}
        entry = {"entity_id": eid, "id": "1", "name": None, "icon": None, "original_name": "X", "has_entity_name": False, "device_id": None, "area_id": None, "labels": [], "aliases": [], "options": {domain: {"kept": 1}}, "platform": "test", "disabled_by": None, "hidden_by": None, "device_class": None, "original_device_class": attrs.get("device_class"), "original_icon": None, "config_entry_id": None, "categories": {}, "capabilities": {}, "unique_id": "u"}
        page._run("call", {"name": "__openEditor", "argument": {"entry": entry, "states": {eid: {"entity_id": eid, "state": "20", "attributes": attrs}}}})
        page._settle_page()
        out["controls"] = page._run("call", {"name": "__controls", "argument": None})[:30]
        out["log"] = page._run("call", {"name": "__sentNow", "argument": None})["log"]
        out["template"] = page._run("call", {"name": "__template", "argument": None})
        page._run("call", {"name": "__chooseBound", "argument": {"index": 0, "value": "°F" if domain == "number" else "in"}})
        page._settle_page()
        out["now"] = page._run("call", {"name": "__sentNow", "argument": None})
        out["total"] = round(time.monotonic() - t, 1)
    except Exception as err:
        out["error"] = repr(err)[:900]
        try:
            out["now"] = page._run("call", {"name": "__sentNow", "argument": None})
        except Exception:
            pass
    finally:
        page.close()
    raise AssertionError("PROOF " + json.dumps(out))
