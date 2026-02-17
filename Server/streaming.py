import json
from typing import Any, Dict


def _safe(value: Any):
    try:
        json.dumps(value)
        return value
    except Exception:
        return str(value)


def serialize_event(event: Dict[str, Any]) -> Dict[str, Any]:
    """Serialize normal graph updates"""
    out: Dict[str, Any] = {}

    for k, v in event.items():
        out[k] = _safe(v)

    return out


import json
from typing import Any, Dict

def _safe(value: Any):
    try:
        json.dumps(value)
        return value
    except Exception:
        return str(value)

def serialize_interrupt(interrupt_obj: Any) -> Dict[str, Any]:
    # Best effort: show something useful
    if isinstance(interrupt_obj, dict):
        return {k: _safe(v) for k, v in interrupt_obj.items()}

    if hasattr(interrupt_obj, "value"):
        return {"value": _safe(interrupt_obj.value)}

    return {"value": _safe(interrupt_obj)}