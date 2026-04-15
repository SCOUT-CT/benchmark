import os
import shutil

from .base import RunnerBase
from .registry import register_runner

@register_runner("ya-cttool")
class YaCTToolRunner(RunnerBase):
    """_summary_
    TODO: descr
    Args:
        RunnerBase (_type_): _description_
    """
    
    def collect_results(self, dest: str, target_name: str):
        res_dir: str = self.cfg.run.output_dir  # type: ignore
        src = os.path.join(self.tool_dir, res_dir, target_name)
        _dest = os.path.join(dest)
        shutil.copytree(src, _dest,dirs_exist_ok=True)