from __future__ import annotations

from typing import Any, Dict
from pathlib import Path
import os

from jinja2 import Environment, FileSystemLoader

from .utils import normalize_run_stats, format_max_rss, format_time, latex_escape, status_to_symbol
from ..models import Benchmark


class LatexMultiExporter:
    def __init__(
        self,
        bech_sets: Dict[str, list[Benchmark]],
        run_stats: Dict[str, Dict[str, Any]],
        tools_names: Dict[str, str],
        bench_true_vuln_nb: Dict[str, int],
        bench_true_analyses_statuses: Dict[str, str]
    ):
        template_dir = os.path.join(Path(__file__).resolve().parent, "templates")
        self.items = bech_sets
        self.bench_true_vuln_nb = bench_true_vuln_nb
        self.bench_true_analyses_statuses = bench_true_analyses_statuses
        self.run_stats: Dict[str, Dict[str, Any]] = normalize_run_stats(run_stats or {})
        self.env = Environment(
            loader=FileSystemLoader(searchpath=template_dir),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self.env.filters["latex"] = latex_escape
        self.env.filters["an_satus"] = status_to_symbol
        self.tools_names = tools_names

    def render_perf_comp_table(
        self,
        template_name: str = "perf-comparison.tex.j2",
        precision_time: int = 2,
    ) -> str:
        rows = {}
        for tool_benchs in self.items.values():
            for bench in tool_benchs:
                rows[bench.binary] = {}
        for tool, benchs in self.items.items():
            _benchs = {b.binary: b for b in benchs}
            for bench in rows.keys():
                b = _benchs.get(bench)
                if b is None:
                    rows[bench][tool] = {}
                else:
                    stats = self.run_stats[tool][bench]
                    k = self.tools_names[tool]
                    rows[bench][k] = {
                        "T": format_time(stats["elapsed_time"], precision_time),
                        "M": format_max_rss(stats["max_rss"]),
                    }
        tpl = self.env.get_template(template_name)
        rows = dict(sorted(rows.items()))
        return tpl.render(tools=self.tools_names.values(), rows=rows)

    def render_compv2_table(
        self,
        template_name: str = "comparisonv2.tex.j2",
        precision_time: int = 2,
    ) -> str:
        rows = {}
        for tool_benchs in self.items.values():
            for bench in tool_benchs:
                rows[bench.binary] = {}
        for tool, benchs in self.items.items():
            _benchs = {b.binary: b for b in benchs}
            for bench in rows.keys():
                b = _benchs.get(bench)
                if b is None:
                    rows[bench][tool] = {}
                else:
                    stats = self.run_stats[tool][bench]
                    k = self.tools_names[tool]
                    rows[bench][k] = {
                        "T": format_time(stats["elapsed_time"], precision_time),
                        "M": format_max_rss(stats["max_rss"]),
                        "V": len(b.results),
                        "S": status_to_symbol(b.analysis_status)
                    }
        tpl = self.env.get_template(template_name)
        rows = dict(sorted(rows.items()))
        return tpl.render(
            tools=self.tools_names.values(),
            rows=rows,
            bench_true_vuln_nb=self.bench_true_vuln_nb,
            ana_stat=self.bench_true_analyses_statuses
        )
