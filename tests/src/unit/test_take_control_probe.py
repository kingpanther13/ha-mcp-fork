"""Throwaway proof: the installed frontend's own Take control, on the page."""
import json, pathlib, time
import hass_frontend
import pytest
from custom_components.ha_mcp_tools import page_scripts
from custom_components.ha_mcp_tools.card_page import FrontendPage
from custom_components.ha_mcp_tools.frontend_build import FrontendBuild

JS = r"""
var __taken = null;
function __take(p) {
  var sent = [];
  __taken = null;
  var api = { callWS: function (m) { sent.push(m); return Promise.resolve({ substituted_config: p.substituted }); } };
  var el = document.createElement('ha-' + p.domain + '-editor');
  if (typeof el._takeControl !== 'function') throw new Error('no _takeControl');
  el.hass = api; el.api = api; el.config = p.config;
  Promise.resolve(el._takeControl()).then(function () { __taken = { config: el.config, sent: sent }; },
    function (e) { __taken = { error: String(e) }; });
}
function __takenNow() { return __taken; }
"""


@pytest.mark.parametrize("domain", ["automation", "script"])
def test_probe(domain):
    root = pathlib.Path(hass_frontend.__file__).parent
    build = FrontendBuild(root)
    source = f"src/panels/config/{domain}/ha-{domain}-editor.ts"
    out = {"module": build.module_at(source)}
    page = FrontendPage(build)
    try:
        start = time.monotonic()
        modules = page._start(page_scripts.read_bundled(), {"editor": source}, 256 * 1024 * 1024)
        page._run("eval", JS)
        page._run("require", modules["editor"])
        page._settle_page()
        out["load_seconds"] = round(time.monotonic() - start, 1)
        own = {"id": "1", "alias": "Mine", "description": "d", "mode": "single", "variables": {"a": 1},
               "use_blueprint": {"path": "x/y.yaml", "input": {"b": 2}}}
        body = {"trigger": [{"platform": "state", "entity_id": "light.a"}], "action": [{"service": "light.turn_on"}]} if domain == "automation" else {"sequence": [{"service": "light.turn_on"}]}
        page._run("call", {"name": "__take", "argument": {"domain": domain, "config": own,
                  "substituted": {**body, "alias": "BP", "description": "bp", "mode": "restart"}}})
        page._settle_page()
        out["taken"] = page._run("call", {"name": "__takenNow", "argument": None})
    except Exception as err:
        out["error"] = repr(err)[:600]
    finally:
        page.close()
    raise AssertionError("PROOF " + json.dumps(out))
