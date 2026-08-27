from __future__ import annotations

import csv
import re
from collections import Counter
from datetime import date
from pathlib import Path

from core.models import Signal
from signals.base import BaseAdapter
from signals.trend_adapter import normalize_category

NEGATIVE_HINTS = (
    "slow",
    "battery",
    "heat",
    "crash",
    "broken",
    "lag",
    "screen",
    "充电",
    "发热",
    "卡顿",
    "续航",
    "屏幕",
)


class ReviewAdapter(BaseAdapter):
    signal_type = "competitor_review"

    def fetch(self, market: str, category: str, asins: list[str] | None = None, **kwargs) -> Signal:
        category_key = normalize_category(category)
        csv_path = self.samples_dir / f"{market.lower()}_reviews.csv"
        rows = self._read_rows(csv_path, market, category_key, asins or [])

        if not rows:
            return Signal(
                signal_type="competitor_review",
                source="amazon_review_csv",
                market=market,
                status="missing",
                value={"message": f"未找到 {market}/{category_key} 评论数据"},
                confidence=0.0,
            )

        ratings = [float(r["rating"]) for r in rows if r.get("rating")]
        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0
        pain_clusters = self._extract_pain_clusters(rows)

        return Signal(
            signal_type="competitor_review",
            source="amazon_review_csv",
            market=market,
            status="available",
            timestamp=str(date.today()),
            value={
                "category": category_key,
                "review_count": len(rows),
                "avg_rating": avg_rating,
                "pain_clusters": pain_clusters,
                "asins": sorted({r.get("asin", "") for r in rows if r.get("asin")}),
            },
            evidence_snippets=[row["body"][:160] for row in rows[:3]],
            confidence=0.88,
        )

    def _read_rows(
        self, csv_path: Path, market: str, category: str, asins: list[str]
    ) -> list[dict[str, str]]:
        if not csv_path.exists():
            return []
        rows: list[dict[str, str]] = []
        with csv_path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("market", "").upper() != market.upper():
                    continue
                if normalize_category(row.get("category", "")) != category:
                    continue
                if asins and row.get("asin") not in asins:
                    continue
                rows.append(row)
        return rows

    def _extract_pain_clusters(self, rows: list[dict[str, str]], top_k: int = 5) -> list[dict[str, str | int]]:
        counter: Counter[str] = Counter()
        for row in rows:
            body = (row.get("body") or "").lower()
            for hint in NEGATIVE_HINTS:
                if hint in body:
                    counter[hint] += 1
        return [{"theme": theme, "count": count} for theme, count in counter.most_common(top_k)]
