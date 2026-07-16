from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal


SentimentLabel = Literal["positive", "neutral", "negative"]


@dataclass
class ColumnMapping:
    review: str
    rating: str | None = None
    product: str | None = None
    customer: str | None = None
    date: str | None = None


@dataclass
class KeywordCount:
    word: str
    count: int


@dataclass
class CategoryKeywordStats:
    category: str
    total: int
    positive: int
    negative: int


@dataclass
class SentimentSummary:
    positive: int
    neutral: int
    negative: int
    avg_score: float
    mismatch_count: int


@dataclass
class ModelReport:
    product: str
    review_count: int
    avg_rating: float | None
    sentiment: SentimentSummary
    top_positive_keywords: list[KeywordCount]
    top_negative_keywords: list[KeywordCount]
    sample_positive: list[str]
    sample_negative: list[str]


@dataclass
class AnalysisResult:
    total_reviews: int
    column_mapping: ColumnMapping
    rating_distribution: dict[int, int]
    avg_rating: float | None
    sentiment: SentimentSummary
    frequent_keywords: list[KeywordCount]
    positive_keywords: list[KeywordCount]
    negative_keywords: list[KeywordCount]
    category_keywords: list[CategoryKeywordStats]
    model_reports: list[ModelReport] = field(default_factory=list)
    sample_positive: list[str] = field(default_factory=list)
    sample_negative: list[str] = field(default_factory=list)
