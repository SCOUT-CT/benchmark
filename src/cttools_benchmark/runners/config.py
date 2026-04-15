from pathlib import Path
from typing import Optional

from confz import BaseConfig
from pydantic import Field, field_validator

class DockerVolumeConfig(BaseConfig):
    src: str
    dst: str

class DockerConfig(BaseConfig):
    image: str
    volumes: list[DockerVolumeConfig]
    dockerfile: str
    build_ctx: str
    working_dir: str

class TargetsConfig(BaseConfig):
    src_main_dir: str
    build_dir: str

class StageConfig(BaseConfig):
    output_dir: Optional[Path] = Field(default=None, description="Path to file")
    cmd: str
    docker: DockerConfig

    @field_validator("output_dir", mode="before")
    @classmethod
    def _file_as_path(cls, v):
        if v in ("", None):
            return None
        p = Path(v).expanduser()
        return p


class RunnerConfig(BaseConfig):
    build: StageConfig
    setup: StageConfig | None
    run: StageConfig
    targets: TargetsConfig
