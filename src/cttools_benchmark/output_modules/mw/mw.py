from glob import glob
import logging
import os
from typing import Iterable, Iterator, Any, Dict, List, Set
from typing_extensions import cast

import json5

from .models import CallStackDocument, CallStackDocumentSchema
from ..base import ResultsParserBase
from ..registry import register_parser
from ..models import LeakType, ResultItem, LeakConfidence
from ...common_config import CommonConfig

logger = logging.getLogger(CommonConfig().logging.LOGGER_NAME)


@register_parser("microwalk")
class MwParser(ResultsParserBase):
    """_summary_

    Args:
        ResultsParserBase (_type_): _description_
    """

    def _extract_analysis_statuses(self):
        for ben in self._benchmarks.keys():
            nb_leaks = len(self._benchmarks[ben])
            if nb_leaks > 0:
                self._analysis_status[ben] = "insecure"
            else:
                self._analysis_status[ben] = "unknown"

    def find_results_files(self, res_fld: str) -> list[str]:
        pattern = os.path.join(
            res_fld, self.tool, "*", f"{self.RESULT_PREFIX}*{self.RESULT_EXT}"
        )
        return glob(pattern)

    def load_raw_result(self, data: dict, benchmark: str):
        item = cast(CallStackDocument, CallStackDocumentSchema.load(data))
        leaks = self.callstack_to_results(item)
        self.binaries.add(benchmark)
        leaks = [
            ResultItem(
                binary_file=leak.binary_file,
                binary_address=leak.binary_address,
                type=leak.type,
                confidence=leak.confidence,
                source=self.locator.get_source(benchmark, leak.binary_address),
            )
            for leak in leaks
        ]
        self._benchmarks[benchmark] = leaks

    def load_stderr_file(self, benchmark: str, file_lines: List[str]):
        return

    def load_stdout_file(self, benchmark: str, file_lines: List[str]):
        return

    def load_container_output_file(self, file_lines: List[str]):
        raise NotImplementedError

    def read_results_file(self, path: str | None) -> Dict:
        if path is None:
            raise ValueError("Path is None")
        with open(path) as f:
            content = json5.load(f)
        return content

    RESULT_PREFIX = "call-stacks-"
    RESULT_EXT = ".json"

    def callstack_to_results(
        self, callstack_document: CallStackDocument
    ) -> List[ResultItem]:
        """
        Convert a CallStackDocument (as loaded by CallStackDocumentSchema)
        into a list of ResultItem. Duplicates are de-duplicated via dataclass eq=True.
        """
        roots = callstack_document.CallStack

        items: Set[ResultItem] = set()

        for node in _walk_nodes(roots):
            for leak in node.LeakageEntries:
                leak_type_raw = leak.Type.value
                leak_type = _TYPE_MAP.get(leak_type_raw)
                if leak_type is None:
                    logger.warning(f"Unknown leak type {leak_type_raw}.")
                    # Skip unknown leak types; alternatively map to a default:
                    # leak_type = LeakType.Branching
                    continue

                # source_file = _get(leak, "ImageName", "") or ""
                binary_file = leak.ImageName
                addr = int(leak.Offset)

                item = ResultItem(
                    binary_file=binary_file,
                    binary_address=addr,
                    type=leak_type,
                    confidence=LeakConfidence.Proven,  # per your instruction
                    source=None,
                )
                items.add(item)

        return sorted(items, key=lambda x: (x.binary_file, x.binary_address))


# Map JSON leak "Type" (string) -> LeakType
_TYPE_MAP: Dict[str, LeakType] = {
    "jump": LeakType.Branching,
    "memory access": LeakType.Memory,
}


def _walk_nodes(nodes: Iterable[Any]) -> Iterator[Any]:
    stack = list(nodes)
    while stack:
        n = stack.pop()
        yield n
        stack.extend(n.Children)
