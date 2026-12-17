"""Put one defect back into the PR's code (review of #3376); fails if the target text is gone."""
import sys
from pathlib import Path

M = {
    "not_supported": ("src/ha_mcp/client_error_responses.py",
        'code in ("service_validation_error", "not_supported")',
        'code in ("service_validation_error",)'),
    "hyphen": ("src/ha_mcp/client_error_responses.py",
        'code = code.replace("-", "_") if code is not None else None',
        'code = code'),
    "reply_translation": ("src/ha_mcp/tools/helpers.py",
        'translation_domain=result.get("translation_domain"),\n        translation_key=result.get("translation_key"),',
        'translation_domain=None,\n        translation_key=None,'),
    "client_error_flag": ("src/ha_mcp/client/ws_command.py",
        '"client_error": True,', ''),
    "no_answer_unwrapped": ("src/ha_mcp/client/ws_command.py",
        "    except NO_ANSWER_ERRORS as e:\n        _no_answer(message, e)\n    except HomeAssistantCommandError as e:\n        _log_refusal(message, e, expected_error_codes)\n        raise",
        "    except HomeAssistantCommandError as e:\n        _log_refusal(message, e, expected_error_codes)\n        raise"),
    "render_code_overwritten": ("src/ha_mcp/client/ws_command.py",
        'reply.get("error_code") or "template_error"', '"template_error"'),
    "warning_format": ("src/ha_mcp/tools/helpers.py",
        "(Core code: {err.code or 'none'})", "[{err.code or 'none'}]"),
}
name = sys.argv[1]
if name == "none":
    sys.exit(0)
path, old, new = M[name]
p = Path(path)
text = p.read_text()
assert text.count(old) == 1, (name, text.count(old))
p.write_text(text.replace(old, new))
print(f"mutated {name} in {path}")
