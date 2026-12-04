"""Whether a flow's answer came back refused."""

from typing import Any


def _rejected_on_submit(
    step: dict[str, Any], submitted_form: dict[str, Any] | None
) -> bool:
    """Whether ``step`` is the form just submitted, back with ``errors``.

    A form's first render can carry advisory errors and still accept the
    submit (KNX's routing step opens with ``no_router_discovered``).
    """
    return (
        bool(step.get("errors"))
        and submitted_form is not None
        and submitted_form.get("step_id") == step.get("step_id")
    )
