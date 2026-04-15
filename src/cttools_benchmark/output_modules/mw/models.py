from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List

# pip install marshmallow marshmallow-enum marshmallow-dataclass
from marshmallow_dataclass import class_schema
from marshmallow_enum import EnumField


class LeakageType(Enum):
    JUMP = "jump"
    MEM = "memory access"
    # add more when needed, e.g. CALL = "call", MEM = "mem", ...


@dataclass
class StatsBase:
    Mean: float
    StandardDeviation: float
    Minimum: float
    Maximum: float


@dataclass
class StatsWithScore(StatsBase):
    Score: float
    ScoreStandardDeviation: float


@dataclass
class LeakageEntry:
    ImageName: str
    Offset: int
    Type: LeakageType = field(
        metadata={"marshmallow_field": EnumField(LeakageType, by_value=True)}
    )

    NumberOfCalls: int

    TreeDepth: StatsBase
    MutualInformation: StatsBase
    ConditionalGuessingEntropy: StatsWithScore
    MinimumConditionalGuessingEntropy: StatsWithScore


@dataclass
class CallStackNode:
    CallStackId: str

    SourceInstructionImageName: str
    SourceInstructionOffset: int
    SourceInstructionFormatted: str

    TargetInstructionImageName: str
    TargetInstructionOffset: int
    TargetInstructionFormatted: str

    LeakageEntries: List[LeakageEntry] = field(default_factory=list)
    Children: List["CallStackNode"] = field(default_factory=list)  # recursive


@dataclass
class CallStackDocument:
    CallStack: List[CallStackNode]


# ----- Marshmallow schemas generated from dataclasses -----
StatsBaseSchema = class_schema(StatsBase)()
StatsWithScoreSchema = class_schema(StatsWithScore)()
LeakageEntrySchema = class_schema(LeakageEntry)()
CallStackNodeSchema = class_schema(CallStackNode)()
CallStackDocumentSchema = class_schema(CallStackDocument)()
