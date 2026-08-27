from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

SignalType = Literal[
    "trend",
    "competitor_review",
    "competitor_price",
    "supply_cost",
    "logistics",
    "social_trend",
]

RegionType = Literal["foreign", "china_supply", "china_demand"]
CategoryType = Literal["laptop", "tablet", "phone"]


class AnalysisObject(BaseModel):
    id: str
    market: str
    region: RegionType
    category: str
    asins: list[str] = Field(default_factory=list)
    required_signals: list[SignalType] = Field(default_factory=list)
    data_sources: dict[str, str] = Field(default_factory=dict)


class SubQuestion(BaseModel):
    id: str
    question: str
    uses_objects: list[str] = Field(default_factory=list)
    focus: list[str] = Field(default_factory=list)
    required_signals: list[SignalType] = Field(default_factory=list)


class AnalysisPlan(BaseModel):
    topic: str
    target_markets: list[str] = Field(default_factory=list)
    supply_market: str = "CN"
    analysis_objects: list[AnalysisObject] = Field(default_factory=list)
    sub_questions: list[SubQuestion] = Field(default_factory=list)


class Signal(BaseModel):
    signal_type: SignalType
    source: str
    market: str
    status: Literal["available", "partial", "missing"] = "available"
    timestamp: str = ""
    value: dict[str, Any] = Field(default_factory=dict)
    evidence_snippets: list[str] = Field(default_factory=list)
    confidence: float = 0.0


class ObjectContextPack(BaseModel):
    object_id: str
    market: str
    region: RegionType
    category: str
    signals: list[Signal] = Field(default_factory=list)
    summary_facts: list[str] = Field(default_factory=list)
    data_quality: dict[str, int] = Field(default_factory=dict)


class FusionScore(BaseModel):
    object_id: str
    market: str
    trend: int = 0
    competition: int = 0
    supply: int = 0
    total: int = 0


class SubQuestionAnswer(BaseModel):
    sub_question_id: str
    question: str
    answer: str
    evidence: list[str] = Field(default_factory=list)


class PlaybookResult(BaseModel):
    topic: str
    plan: AnalysisPlan
    object_packs: list[ObjectContextPack]
    fusion_scores: list[FusionScore]
    sub_answers: list[SubQuestionAnswer]
    conclusion: str
    playbook_markdown: str
