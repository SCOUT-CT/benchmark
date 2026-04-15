from typing import Dict, Type

from .config import RunnerConfig
from .base import RunnerBase

_REGISTRY: Dict[str, Type[RunnerBase]] = {}

def register_runner(tool: str):
    def _wrap(cls: Type[RunnerBase]) -> Type[RunnerBase]:
        _REGISTRY[tool] = cls
        return cls
    return _wrap

def create_runner(cfg: RunnerConfig, tool: str, tool_dir: str) -> RunnerBase:
    try:
        cls = _REGISTRY[tool]
    except KeyError:
        raise ValueError(f"No runner registered for tool={tool}")
    return cls(cfg=cfg, tool=tool, tool_dir=tool_dir)