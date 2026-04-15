from dataclasses import asdict, is_dataclass
from typing import Any, Dict, List, Union
from pathlib import Path
import os
from jinja2 import Environment, FileSystemLoader

from ..models import Source, LeakConfidence, Benchmark, AnalysisStatus
from ...accuracy import ComparisonResult

from .utils import (
    normalize_run_stats,
    format_max_rss,
    format_time,
    latex_escape,
    status_to_symbol,
)


class LatexExporter:
    def __init__(
        self,
        benchmarks: list[Benchmark] | None = None,  # List[ResultItem] or dict-like
        run_stats: Dict[
            str, Dict[str, Any]
        ] = {},  # {"bench": {"elapsed_time": ..., "max_rss": ...}, ...}
        template_dir: str | None = None,
    ):
        if template_dir is None:
            template_dir = os.path.join(Path(__file__).resolve().parent, "templates")

        if benchmarks is not None:
            self.benchmarks = benchmarks
        else:
            self.benchmarks = []
        self.run_stats: Dict[str, Dict[str, Any]] = normalize_run_stats(run_stats or {})

        self.env = Environment(
            loader=FileSystemLoader(searchpath=template_dir),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self.env.filters["latex"] = latex_escape

    # ---------- Public ----------

    def render_definitions(self) -> str:
        tpl = self.env.get_template("definitions.tex.j2")
        return tpl.render()

    def render_tables_main_page(self, tables: List[str], tables_rel_dir: str) -> str:
        tpl = self.env.get_template("report.tex.j2")
        _tabs = [os.path.join(tables_rel_dir, t) for t in tables]
        return tpl.render(tables=_tabs)

    def render_eval_comp_table(
        self,
        evaluations: Dict[str, List[ComparisonResult]],
        template_name: str = "evaluation-comp.tex.j2",
        caption: str = "Comparison of the evaluation of the tools",
        label: str = "eval-table",
    ) -> str:
        rows = {}
        for tool, evals in evaluations.items():
            to_sum = []
            for e in evals:
                tp = e.metrics.tp
                tp_proven = len(
                    list(filter(lambda x: x.confidence == LeakConfidence.Proven, e.tp))
                )
                fp = e.metrics.fp
                total = e.metrics.fp + e.metrics.tp
                fn = e.metrics.fn
                to_sum.append((tp, tp_proven, fp, fn, total))
            _sum = [sum(x) for x in zip(*to_sum)]
            rows[tool] = _sum
        tpl = self.env.get_template(template_name)
        return tpl.render(rows=rows, caption=caption, label=label)

    def render_evaluation_table(
        self,
        evaluations: List[ComparisonResult],
        template_name: str = "evaluation.tex.j2",
        caption: str = "Evaluation",
        label: str = "eval-table",
    ) -> str:
        rows = []
        tpl = self.env.get_template(template_name)
        for e in evaluations:
            tp = e.metrics.tp
            tp_proven = len(
                list(filter(lambda x: x.confidence == LeakConfidence.Proven, e.tp))
            )
            fp = e.metrics.fp
            total = e.metrics.fp + e.metrics.tp
            fn = e.metrics.fn
            rows.append(
                {
                    "benchmark": e.benchmark,
                    "tp": tp,
                    "tp_proven": tp_proven,
                    "fp": fp,
                    "fn": fn,
                    "total": total,
                }
            )
        rows = sorted(rows, key=lambda x: x["benchmark"])
        return tpl.render(rows=rows, caption=caption, label=f"tab:{label}")

    def render_summary_table(
        self,
        benchmarks: List[Benchmark],
        gt_analysis_statuses: Dict[str, AnalysisStatus],
        template_name: str = "summary-results.tex.j2",
        caption: str = "Summary of the results",
        label: str = "summary-table",
        precision_time: int = 2,
    ) -> str:
        rows = []
        for bench in benchmarks:
            b_name = bench.binary
            rs = self.run_stats.get(b_name, {})
            t = format_time(rs.get("elapsed_time"), precision_time)
            m = format_max_rss(rs.get("max_rss"))
            count = len(bench.results)
            gts = gt_analysis_statuses.get(b_name)
            if gts is None:
                gts = "?"
            else:
                gts = gts.value
            rows.append(
                {
                    "benchmark": b_name,
                    "count": count,
                    "T": t,
                    "M": m,
                    "S": status_to_symbol(bench.analysis_status),
                    "GtS": status_to_symbol(gts),
                }
            )
        rows = sorted(rows, key=lambda x: x["benchmark"])
        tpl = self.env.get_template(template_name)
        return tpl.render(rows=rows, caption=caption, label=f"tab:{label}")

    def render_detailed_table(
        self,
        template_name: str = "detailed-results.tex.j2",
        caption: str = "Detailed results",
        label: str = "detailed-results",
    ) -> str:
        rows = self._aggregate_rows_detailed()
        rows = dict(sorted(rows.items()))
        tpl = self.env.get_template(template_name)
        return tpl.render(items=rows, caption=caption, label=f"tab:{label}")

    # ---------- Internals ----------
    @staticmethod
    def _to_dict(obj: Union[Dict[str, Any], Any]) -> Dict[str, Any]:
        if isinstance(obj, dict):
            return obj
        if is_dataclass(obj):
            return asdict(obj)  # type: ignore
        # Fallback: attribute access (ResultItem-like)
        return {
            "binary_file": getattr(obj, "binary_file"),
            "binary_address": getattr(obj, "binary_address", None),
            "type": getattr(obj, "type", None),
            "color": getattr(obj, "color", None),
            "source": getattr(obj, "source", None),
        }

    def _aggregate_rows_summary(self, precision_time: int) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for bench in self.benchmarks:
            b_name = bench.binary
            rs = self.run_stats.get(b_name, {})
            t = format_time(rs.get("elapsed_time"), precision_time)
            m = format_max_rss(rs.get("max_rss"))
            count = len(bench.results)
            rows.append(
                {
                    "benchmark": b_name,
                    "count": count,
                    "T": t,
                    "M": m,
                    "status": bench.analysis_status,
                }
            )
        return rows

    def _aggregate_rows_detailed(self):
        rows: Dict[str, List] = {}

        for bench in self.benchmarks:
            sub_row = []
            for res in bench.vulnerable_source_lines():
                source_dict = {}
                source_dict["line"] = res.line
                source_dict["file"] = res.file
                source_dict["color"] = res.confidence.value
                source_dict["type"] = res.type.value
                source_dict["nb_occ"] = res.nb_occ
                sub_row.append(source_dict)
            rows[bench.binary] = sub_row
        return rows

    @staticmethod
    def _source_as_dict(source: Source | None):
        if source is None:
            return {
                "file": "?",
                "line": "?",
            }
        else:
            return asdict(source)
