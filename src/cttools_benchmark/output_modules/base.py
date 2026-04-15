from abc import ABC, abstractmethod
from glob import glob
from typing import List, Dict
import json
import os
from pathlib import Path
import logging

from .models import (
    ResultItem,
    Source,
    RunStats,
    RunStatsSchema,
    Benchmark,
    BenchmarkSchema
)
from ..locator import SourceCodeLocator
from ..app_config import AppConfig
from ..common_config import CommonConfig


logger = logging.getLogger(CommonConfig().logging.LOGGER_NAME)


class ResultsParserBase(ABC):
    """

    Args:
        ABC (_type_): _description_
    """

    RESULT_PREFIX = ""
    RESULT_EXT = ""

    def __init__(self, app_config: AppConfig):
        self.locator = SourceCodeLocator()
        self._benchmarks: Dict[str, List[ResultItem]] = {}
        self.tool = app_config.tool
        self.binaries = set()
        self.bench_metadata = {}
        self._run_stats: Dict[str, RunStats] = {}
        self._app_config: AppConfig = app_config
        self._analysis_status: Dict[str, str] = {}

    def load(self, res_fldr: str):
        dict_files_tuples = self.find_files(res_fldr)
        for k, ft in dict_files_tuples.items():
            # the target's binary must be loaded first, because it is accessed by load_raw_result
            if ft[4] is not None:
                self.locator.add_binary(ft[4])
            else:
                logger.warning(f"Target binary file not found for {k}")
            self.load_raw_result(self.read_results_file(ft[0]), benchmark=k)
            self.load_run_stats(self.read_run_stats(ft[1]))
            self.load_stdout_file(k, self.read_stderr_file(ft[2]))
            self.load_stderr_file(k, self.read_stdout_file(ft[3]))
            self.load_metadata_file(k, self.read_metadata_file(ft[5]))

    def find_files(
        self,
        res_fldr: str,
    ) -> Dict[
        str,
        tuple[str | None, str | None, str | None, str | None, str | None, str | None],
    ]:
        bench_dirs = [
            entry.path
            for entry in os.scandir(os.path.join(res_fldr, self.tool))
            if entry.is_dir()
        ]
        out = {}
        for dir in bench_dirs:
            benchmark = Path(dir).name
            res_file = self._get_path_if_exists(
                dir, f"{self.RESULT_PREFIX}*{self.RESULT_EXT}"
            )
            run_stat = self._get_path_if_exists(dir, "run_stats.json")
            stderr = self._get_path_if_exists(dir, "stderr.txt")
            stdout = self._get_path_if_exists(dir, "stdout.txt")
            bin_file = self._get_path_if_exists(dir, benchmark)
            meta_file = self._get_path_if_exists(dir, "metadata.json")
            out[benchmark] = (res_file, run_stat, stdout, stderr, bin_file, meta_file)
        return out

    @abstractmethod
    def _extract_analysis_statuses(self): ...

    @abstractmethod
    def find_results_files(self, res_fld: str) -> List[str]: ...

    @abstractmethod
    def load_raw_result(self, data: Dict, benchmark: str): ...

    @abstractmethod
    def load_stdout_file(self, benchmark: str, file_lines: List[str]): ...

    @abstractmethod
    def load_stderr_file(self, benchmark: str, file_lines: List[str]): ...

    @abstractmethod
    def load_container_output_file(self, file_lines: List[str]): ...

    def load_metadata_file(self, benchmark: str, content: Dict | None):
        if content is None:
            logger.info(f"No metadata file for {self.tool}:{benchmark}")
        else:
            raise NotImplementedError

    def load_run_stats(self, run_stats: Dict | None) -> None:
        if run_stats is None:
            return
        test_case: str = run_stats["test_case"]
        del run_stats["test_case"]
        self._run_stats[test_case] = RunStatsSchema.load(run_stats)  # type: ignore

    @abstractmethod
    def read_results_file(self, path: str | None) -> Dict: ...

    def read_metadata_file(self, path: str | None) -> Dict | None:
        if path is None:
            return None
        with open(path) as f:
            out = json.load(f)
            return out

    def read_ouput_file(self, path: str) -> List[str]:
        with open(path) as f:
            return f.readlines()

    def read_stdout_file(self, path: str | None) -> List[str]:
        if path is None:
            return []
        with open(path) as f:
            return f.readlines()

    def read_stderr_file(self, path: str | None) -> List[str]:
        if path is None:
            return []
        with open(path) as f:
            return f.readlines()

    def read_run_stats(self, path: str | None) -> Dict | None:
        if path is None:
            return None
        with open(path) as f:
            out = json.load(f)
            out["test_case"] = Path(path).parent.name
            return out

    def get_source(self, benchmark: str, bin_address) -> Source | None:
        locator = self.locator
        fullpath, funcname, file, line = locator.find_location_in_source_code(
            benchmark, bin_address
        )
        if fullpath is not None:
            path = self._lib_file_rel_path(fullpath, "bench-libs")
        else:
            path = fullpath
        if funcname is not None and file is not None and line is not None:
            return Source(
                file=file,
                line=line,
                fullpath=path,  # type: ignore
                funcname=funcname,
            )
        return None

    @property
    def benchmarks(self) -> List[Benchmark]:
        self._extract_analysis_statuses()
        out = [
            Benchmark(binary=binary, results=results, analysis_status="not_set")
            for binary, results in self._benchmarks.items()
        ]
        for b in out:
            b.analysis_status = self._analysis_status[b.binary]
            res_sortable = list(set(filter(lambda x: x.source is not None, b.results)))
            res_not_sortable = list(filter(lambda x: x.source is None, b.results))
            res_sortable.sort(key=lambda x: (x.source.file, x.source.line)) # type: ignore
            b.results = list(res_sortable) + res_not_sortable
        
        return out


    @property
    def formated_results(self) -> Dict:
        # out = ResultItemSchema.dump(self.items, many=True)
        # _sorted = sorted(out, key=lambda d: d["binary_file"])
        out = BenchmarkSchema.dump(self.benchmarks, many=True)
        return out  # type: ignore
    
    @property
    def run_stats(self) -> Dict:
        out = {}
        for k, stat in self._run_stats.items():
            out[k] = RunStatsSchema.dump(stat)
        return out

    @staticmethod
    def _get_path_if_exists(path, file):
        p = os.path.join(path, file)
        _f = glob(p)
        if len(_f) != 0:
            return _f[0]
        else:
            return None

    @staticmethod
    def _lib_file_rel_path(fullpath: str, libs_path: str):
        _fp = Path(fullpath)
        _lp = Path(libs_path).name
        index = None
        for i, p in enumerate(_fp.parts):
            if p == _lp:
                index = i
                break
        if index is None:
            return fullpath
        else:
            return os.path.join(*_fp.parts[index:])
