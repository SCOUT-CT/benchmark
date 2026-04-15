from dataclasses import dataclass, field
from enum import Enum

from marshmallow_dataclass import class_schema
from marshmallow_enum import EnumField

from ..models import HexInteger, ResultItem, Source, LeakType, LeakConfidence

# {"results_gen_time": 0.4338541030883789, "cfg": {"nodes": 59, "edges": 72}, "exploration_time": 0.4081258773803711, "end": "NoInterrupt"}

@dataclass
class YaCTTCFGField:
    nodes: int
    edges: int

@dataclass
class YaCTTMetadata:
    results_gen_time: float
    cfg: YaCTTCFGField
    exploration_time: float
    end: str

YaCTTMetadataSchema = class_schema(YaCTTMetadata)()

class YaCTTLeakType(str, Enum):
    Branching = "branching"
    Memory = "memory"

    def to_cttbench_type(self) -> LeakType:
        match self:
            case self.Branching:
                return LeakType.Branching
            case self.Memory:
                return LeakType.Memory


class YaCTTColor(str, Enum):
    Red = "red"
    Orange = "orange"
    Unset = "unset"

    def to_leak_confidence(self) -> "LeakConfidence":
        match self:
            case self.Red:
                return LeakConfidence.Proven
            case self.Orange | self.Unset:
                return LeakConfidence.NotProven


@dataclass
class YaCTTSource:
    file: str
    line: int
    fullpath: str
    funcname: str

    def to_cttbench_source(self) -> Source:
        return Source(
            file=self.file,
            line=self.line,
            fullpath=self.fullpath,
            funcname=self.funcname,
        )


@dataclass(frozen=True, eq=True)
class YaCTTResultItem:
    """
    A CT violation discovered by the analysis
    """

    binary_file: str
    binary_address: int = field(metadata={"marshmallow_field": HexInteger()})
    type: YaCTTLeakType = field(
        metadata={"marshmallow_field": EnumField(YaCTTLeakType, by_value=True)}
    )
    color: YaCTTColor = field(
        metadata={"marshmallow_field": EnumField(YaCTTColor, by_value=True)}
    )
    source: YaCTTSource | None

    def to_cttbench_res_item(self) -> ResultItem:
        if self.source is None:
            _s = None
        else:
            _s = self.source.to_cttbench_source()
        return ResultItem(
            binary_file=self.binary_file,
            binary_address=self.binary_address,
            type=self.type.to_cttbench_type(),
            confidence=self.color.to_leak_confidence(),
            source=_s,
        )

YaCTTResultItemSchema = class_schema(YaCTTResultItem)()
