import os
import shutil

from .base import RunnerBase
from .registry import register_runner

@register_runner("microwalk")
class MicrowalkRunner(RunnerBase):
    """_summary_
    TODO: descr
    Args:
        RunnerBase (_type_): _description_
    """

    def collect_results(self, dest: str, target_name: str):
        f_base_name = f"call-stacks-{target_name}"
        out_dir: str = self.cfg.run.output_dir  # type: ignore
        src = os.path.join(self.tool_dir, out_dir)
        for ext in [".json", ".txt"]:
            shutil.copy2(os.path.join(src, f"{f_base_name}{ext}"), dest)
        shutil.copy2(os.path.join(src, "run_stats.json"), dest)