import tomllib
from glob import glob
import os
from pathlib import Path
from typing import List, Dict

from .output_parser import BinsecTerminalOutputParser as BTOParser
from ..registry import register_parser
from ..base import ResultsParserBase
from ..models import LeakType, ResultItem, LeakConfidence
from ...app_config import AppConfig

@register_parser("binsec")
class BinsecParser(ResultsParserBase):

    def __init__(self, app_config: AppConfig):
        super().__init__(app_config)
        self.parsed_outputs = {
            "error": [],
            "info": [],
            "warning": [],
            "result": []
        }
        self.bto_parser: Dict[str, BTOParser]  = {}

    def _extract_analysis_statuses(self):
        for ben in self._benchmarks.keys():
            bto_parser = self.bto_parser.get(ben)
            if bto_parser is None:
                self._analysis_status[ben] = "not_found"
            else:
                status = bto_parser.extract_program_status()
                self._analysis_status[ben] = status or "not_found"
    
    def find_results_files(self, res_fld: str) -> list[str]:
        pattern = os.path.join(
            res_fld, self.tool, "*", f"{self.RESULT_PREFIX}*{self.RESULT_EXT}"
        )
        return glob(pattern)
    
    def load_raw_result(self, data: dict, benchmark: str):
        root = data['CT report']
        leaks = root.get('Insecurity models')
        if leaks is None:
            leaks = []
        leaks_addr = root['Instructions status']['insecure']
        items = []
        self.binaries.add(benchmark)
        for addr in leaks_addr:
            leak_info: dict  = leaks[addr]
            if leak_info.get('memory') is not None:
                l_type = LeakType.Memory
            else:
                l_type = LeakType.Branching
            source = self.get_source(benchmark, int(addr, 16))
            res_it = ResultItem(
                binary_file=data['bin_file'],
                binary_address=int(addr, 16),
                type=l_type,
                confidence=LeakConfidence.NotProven,
                source=source
                )
            items.append(res_it)
        self._benchmarks[benchmark] = items
        self.bto_parser[benchmark] = BTOParser()

    def read_results_file(self, path: str|None) -> dict:
        if path is None:
            raise ValueError("Path is None.")
        with open(path, 'rb') as f:
            data = tomllib.load(f)
        bin_file = Path(path).parent.name
        data['bin_file'] = bin_file
        return data
    
    def load_container_output_file(self, file_lines: List[str]):
        raise NotImplementedError
    
    def load_stderr_file(self, benchmark: str, file_lines: List[str]):
        self.bto_parser[benchmark].load_output_files(stderr=file_lines)
        # parsed_out = BTOParser.parse_terminal_output(file_lines)
        # self.parsed_outputs['error'] += parsed_out['error']
        # self.parsed_outputs['warning'] += parsed_out['warning']
        # self.parsed_outputs['info'] += parsed_out['info']
        # self.parsed_outputs['result'] += parsed_out['result']

    def load_stdout_file(self, benchmark: str, file_lines: List[str]):
        self.bto_parser[benchmark].load_output_files(stdout=file_lines)
        # parsed_out = BTOParser.parse_terminal_output(file_lines)
        # self.parsed_outputs['error'] += parsed_out['error']
        # self.parsed_outputs['warning'] += parsed_out['warning']
        # self.parsed_outputs['info'] += parsed_out['info']
        # self.parsed_outputs['result'] += parsed_out['result']
    

    RESULT_PREFIX = ""
    RESULT_EXT = ".toml"