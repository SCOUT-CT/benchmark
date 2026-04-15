from glob import glob
import os
from typing import Dict, List
import json5

from .models import YaCTTResultItemSchema, YaCTTResultItem, YaCTTMetadataSchema
from ..registry import register_parser
from ..base import ResultsParserBase


@register_parser("ya-cttool")
class YaCTToolParser(ResultsParserBase):
    
    def _extract_analysis_statuses(self):
        for ben in self._benchmarks.keys():
            end = self.bench_metadata[ben].end
            nb_leaks = len(self._benchmarks[ben])
            if end == "NoInterrupt" and nb_leaks == 0:
                self._analysis_status[ben] = "secure"
            elif end == "NoInterrupt" and nb_leaks > 0:
                self._analysis_status[ben] = "insecure"
            else:
                self._analysis_status[ben] = "unknown"
    
    def find_results_files(self, res_fld: str) -> list[str]:
        pattern = os.path.join(
            res_fld, self.tool, "*", f"{self.RESULT_PREFIX}*{self.RESULT_EXT}"
        )
        return glob(pattern)

    def load_raw_result(self, data: dict, benchmark: str):
        res: list[YaCTTResultItem] = YaCTTResultItemSchema.load(data, many=True)  # type: ignore
        out = [r.to_cttbench_res_item() for r in res]
        self.binaries.add(benchmark)
        self._benchmarks[benchmark] = out

    def load_metadata_file(self, benchmark: str, content: Dict | None):
        self.bench_metadata[benchmark] = YaCTTMetadataSchema.load(content) # type: ignore

    def read_results_file(self, path: str | None) -> dict:
        if path is None:
            raise ValueError("Path is None.")
        with open(path, "rb") as f:
            data = json5.load(f)
        return data

    def load_container_output_file(self, file_lines: List[str]):
        raise NotImplementedError

    def load_stderr_file(self, benchmark: str, file_lines: List[str]):
        return

    def load_stdout_file(self, benchmark: str, file_lines: List[str]):
        return

    RESULT_PREFIX = "leaks_results"
    RESULT_EXT = ".json"
