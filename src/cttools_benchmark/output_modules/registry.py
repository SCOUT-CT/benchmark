from typing import Dict, Type

from .base import ResultsParserBase
from ..app_config import AppConfig

_REGISTRY: Dict[str, Type[ResultsParserBase]] = {}

def register_parser(tool: str):
    def _wrap(cls: Type[ResultsParserBase]) -> Type[ResultsParserBase]:
        _REGISTRY[tool] = cls
        return cls
    return _wrap

def create_parser(app_config: AppConfig) -> ResultsParserBase:
    try:
        cls = _REGISTRY[app_config.tool]
    except KeyError:
        raise ValueError(f"No runner registered for tool={app_config.tool}")
    return cls(app_config)