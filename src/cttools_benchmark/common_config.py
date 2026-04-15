from typing import Optional, ClassVar
from enum import Enum

from confz import BaseConfig, FileSource, EnvSource
from pydantic import field_validator

class LogLevel(str, Enum):
    CRITICAL = "CRITICAL"
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"
    DEBUG = "DEBUG"
    NOTSET = "NOTSET"


class LoggingConfig(BaseConfig):
    file_level: Optional[LogLevel] = None
    stream_level: Optional[LogLevel] = None

    @field_validator("file_level", "stream_level", mode="before")
    @classmethod
    def _coerce_level(cls, v):
        if v in ("", None):
            return None
        if isinstance(v, str):
            name = v.strip().upper()
            try:
                return LogLevel[name]
            except KeyError:
                raise ValueError(f"Invalid log level: {v!r}")
        raise ValueError(f"Invalid log level type: {type(v).__name__}")
    
    LOGGER_NAME: ClassVar[str] = "cttbench"

class CommonConfig(BaseConfig):
    targets: list[str]
    logging: LoggingConfig
    libs_dir: str
    container_libs_dir: str
    tools_dir: str
    truth_src: str
    CONFIG_SOURCES = [FileSource(file="config/common.yaml")]

class EnvConfig(BaseConfig):
    app_uid: int

    CONFIG_SOURCES = [EnvSource(allow=['APP_UID'])]