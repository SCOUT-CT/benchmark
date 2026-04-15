from dataclasses import dataclass, field
from glob import glob
import os
from typing import List, Dict
from typing_extensions import cast
import json
import logging

from marshmallow_dataclass import class_schema
from marshmallow_enum import EnumField
from marshmallow import EXCLUDE, fields

from ..output_modules.models import ResultItem, LeakType, Benchmark
from ..common_config import CommonConfig
from ..output_modules.models import AnalysisStatus

logger = logging.getLogger(CommonConfig().logging.LOGGER_NAME)


@dataclass
class Metrics:
    tp: int
    fp: int
    fn: int


@dataclass(frozen=True, eq=True)
class ComparedFields:
    source_file: str
    line: int
    # type: LeakType = field(
    #     metadata={"marshmallow_field": EnumField(LeakType, by_value=True)}
    # )

    @staticmethod
    def from_result_item(result_item: ResultItem) -> "ComparedFields":
        """_summary_

        Args:
            result_item (ResultItem): _description_

        Returns:
            Self: _description_
        """

        if result_item.source is None:
            raise ValueError("Source is None")

        s = result_item.source
        return ComparedFields(
            source_file=s.file,
            line=s.line,
            # type=result_item.type,
        )


ComparedFieldsSchemaCls = class_schema(ComparedFields)


@dataclass
class TruthFile:
    benchmark: str
    analysis_status: AnalysisStatus = field(
        metadata={
            "marshmallow_field": EnumField(AnalysisStatus, by_value=True)
        }
    )
    results: List[ComparedFields] = field(
        metadata={
            "marshmallow_field": fields.List(
                fields.Nested(ComparedFieldsSchemaCls, unknown=EXCLUDE)
            )
        }
    )


@dataclass
class ComparisonResult:
    benchmark: str
    metrics: Metrics
    tp: List[ResultItem]
    fp: List[ResultItem]
    fn: List[ComparedFields]


TruthFileSchema = class_schema(TruthFile)(unknown=EXCLUDE)
ComparisonResultSchema = class_schema(ComparisonResult)()


class Evaluator:
    """_summary_"""

    def __init__(self, truth_dir: str):
        self.truth_dir = truth_dir
        t_files = self._find_truth_files(truth_dir)
        self.truth_sources: Dict[str, List[ComparedFields]] = {}
        self.gt_analysis_statuses: Dict[str, AnalysisStatus] = {}
        if len(t_files) == 0:
            logger.warning("No source of truth found.")
    
        for file in t_files:
            with open(file) as f:
                data = json.load(f)
            t_obj: TruthFile = cast(TruthFile, TruthFileSchema.load(data))
            _res = [
                ComparedFields(
                    source_file=r.source_file,
                    line=r.line,
                    # type=r.type,
                )
                for r in t_obj.results
            ]
            self.truth_sources[t_obj.benchmark] = _res
            self.gt_analysis_statuses[t_obj.benchmark] = t_obj.analysis_status

    
    def true_vuln_nb_all(self):
        return {k:len(res) for (k, res) in self.truth_sources.items()}
    
    def true_analyses_statuses(self):
        return {k:v.value for (k,v) in self.gt_analysis_statuses.items()}

    def compare(self, benchmark: Benchmark) -> ComparisonResult | None:
        t_src = self.truth_sources.get(benchmark.binary)

        if t_src is None:
            logger.warning(f"No source of truth available for {benchmark.binary}")
            return

        res_set: set[ComparedFields] = set()
        maping: Dict[ComparedFields, ResultItem] = {}
        res_no_source: List[ResultItem] = []

        for res in benchmark.results:
            try:
                to_compare = ComparedFields.from_result_item(res)
                maping[to_compare] = res
                res_set.add(to_compare)
            except ValueError:
                res_no_source.append(res)

        truth = set(t_src)

        tp = truth.intersection(res_set)
        fp = res_set - truth
        fn = truth - res_set

        fp_list = [maping[i] for i in fp] + res_no_source

        return ComparisonResult(
            benchmark=benchmark.binary,
            metrics=Metrics(len(tp), len(fp_list), len(fn)),
            tp=[maping[i] for i in tp],
            fp=fp_list,
            fn=list(fn),
        )

    @staticmethod
    def _find_truth_files(truth_dir):
        return glob(os.path.join(truth_dir, "*", "*.json"))
