from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List

from marshmallow import fields, ValidationError
from marshmallow_dataclass import class_schema
from marshmallow_enum import EnumField


class HexInteger(fields.Field):
    """
    Marshmallow field that serializes int -> hex string
    and deserializes hex string -> int.
    """

    def _serialize(self, value, attr, obj, **kwargs):
        if value is None:
            return None
        if not isinstance(value, int):
            raise ValidationError("Expected int for HexInteger")
        return hex(value)  # e.g. "0x1a2b"

    def _deserialize(self, value, attr, data, **kwargs):
        if value is None:
            return None
        if isinstance(value, int):
            return value
        if isinstance(value, str):
            try:
                return int(value, 16)  # accepts "0x1a2b" or "1a2b"
            except ValueError as e:
                raise ValidationError("Invalid hex string") from e
        raise ValidationError("Expected hex string for HexInteger")


class Color(str, Enum):
    Red = "red"
    Orange = "orange"
    Unset = "unset"


class AnalysisStatus(str, Enum):
    Secure = "secure"
    Insecure = "insecure"
    Unknown = "unknown"


class LeakConfidence(str, Enum):
    Proven = "proven"
    NotProven = "not proven"

    @staticmethod
    def from_color(color: Color) -> "LeakConfidence":
        match color:
            case Color.Red:
                return LeakConfidence.Proven
            case Color.Orange | Color.Unset:
                return LeakConfidence.NotProven


class LeakType(str, Enum):
    Branching = "branching"
    Memory = "memory"


@dataclass(frozen=True, eq=True)
class RunStats:
    elapsed_time: float
    max_rss: int
    command: str = ""


@dataclass(frozen=True, eq=True)
class Source:
    file: str
    line: int
    fullpath: str
    funcname: str


@dataclass(frozen=True, eq=True)
class ResultItem:
    """
    A CT violation discovered by the analysis
    """

    binary_file: str
    binary_address: int = field(metadata={"marshmallow_field": HexInteger()})
    type: LeakType = field(
        metadata={"marshmallow_field": EnumField(LeakType, by_value=True)}
    )
    # color: Color = field(
    #     metadata={"marshmallow_field": EnumField(Color, by_value=True)}
    # )
    confidence: LeakConfidence = field(
        metadata={"marshmallow_field": EnumField(LeakConfidence, by_value=True)}
    )
    source: Source | None


@dataclass
class VulnerableSourceLine:
    type: LeakType
    confidence: LeakConfidence
    file: str
    line: str
    nb_occ: int


@dataclass
class Benchmark:
    binary: str
    analysis_status: str
    results: List[ResultItem]

    def vulnerable_source_lines(self) -> List[VulnerableSourceLine]:
        out: List[VulnerableSourceLine] = []
        for res in self.results:
            source_dict = self._source_as_dict(res.source)
            to_append = VulnerableSourceLine(
                type=res.type,
                confidence=res.confidence,
                file=source_dict["file"],
                line=source_dict["line"],
                nb_occ=1
            )
            other_occ = list(
                filter(
                    lambda x: x.file == to_append.file and x.line == to_append.line,
                    out,
                )
            )
            if len(other_occ) > 0:
                other_occ[0].nb_occ += 1
            else:
                out.append(to_append)
        return out

    @staticmethod
    def _source_as_dict(source: Source | None):
        if source is None:
            return {
                "file": "?",
                "line": "?",
            }
        else:
            return asdict(source)


RunStatsSchema = class_schema(RunStats)()
SourceSchema = class_schema(Source)()
BenchmarkSchema = class_schema(Benchmark)()
