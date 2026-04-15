from dataclasses import is_dataclass, asdict
from typing import Any, Dict
import math


def status_to_symbol(status: str):
    match status:
        case 'secure':
            return "\\CIRCLE"
        case 'insecure':
            return "\\Circle"
        case 'unknown':
            return '\\LEFTcircle'
        case _ :
            return '\\LEFTcircle'

def normalize_run_stats(rs: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for k, v in rs.items():
        key = str(k)
        if isinstance(v, dict):
            out[key] = v
        elif is_dataclass(v):
            out[key] = asdict(v)  # type: ignore  # noqa: F821
        else:
            out[key] = {
                "elapsed_time": getattr(v, "elapsed_time", None),
                "max_rss": getattr(v, "max_rss", None),
                "command": getattr(v, "command", None),
            }
    return out


def format_max_rss(value: Any) -> str:
    """
    Pretty print memory. Treat the number as KiB and convert it in MiB
    """
    if value is None:
        return "--"
    try:
        n = float(value)
    except (TypeError, ValueError):
        return "--"

    n = n / 1024.0

    return f"{n:.0f}"



def format_time(value: Any, precision: int, timeout: float = 3600.0) -> str:
    if value is None:
        return "--"
    try:
        f = float(value)
        if math.isnan(f):
            return "--"
        if f >= timeout - 2:
            return "\\faHourglass"
        elif f > 1:
            return f"{f:.0f}"
        else:
            return f"{f:.{precision}f}"
    except (TypeError, ValueError):
        return "--"


def latex_escape(s: Any) -> str:
    if s is None:
        return ""
    text = str(s)
    repl = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(repl.get(ch, ch) for ch in text)
