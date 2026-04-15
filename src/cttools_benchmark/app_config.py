from confz import BaseConfig

from .runners.config import RunnerConfig, DockerConfig

class AppConfig(BaseConfig):
    tool: str
    tool_dir: str
    tool_name_formated: str
    runner: RunnerConfig

class LatexConfig(BaseConfig):
    docker: DockerConfig