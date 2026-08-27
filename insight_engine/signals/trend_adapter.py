from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from core.models import Signal
from signals.base import BaseAdapter

CATEGORY_ALIASES = {
    "电脑": "laptop",
    "笔记本": "laptop",
    "laptop": "laptop",
    "computer": "laptop",
    "平板": "tablet",
    "tablet": "tablet",
    "手机": "phone",
    "phone": "phone",
    "smartphone": "phone",
}


def normalize_category(category: str) -> str:
    key = category.strip().lower()
    return CATEGORY_ALIASES.get(key, CATEGORY_ALIASES.get(category.strip(), key))


class TrendAdapter(BaseAdapter):
    signal_type = "trend"

    def fetch(self, market: str, category: str, **kwargs) -> Signal:
        category_key = normalize_category(category)
        csv_path = self.samples_dir / f"{market.lower()}_trends.csv"
        rows = self._read_rows(csv_path, market, category_key)

        if not rows:
            return Signal(
                signal_type="trend",
                source="google_trends_csv",
                market=market,
                status="missing",
                value={"message": f"未找到 {market}/{category_key} 趋势数据"},
                confidence=0.0,
            )

        avg_interest = round(sum(float(r["interest_score"]) for r in rows) / len(rows), 2)
        avg_change = round(sum(float(r["change_pct"]) for r in rows) / len(rows), 2)
        keywords = [r["keyword"] for r in rows[:5]]

        return Signal(
            signal_type="trend",
            source="google_trends_csv",
            market=market,
            status="available",
            timestamp=str(date.today()),
            value={
                "category": category_key,
                "avg_interest": avg_interest,
                "avg_change_pct": avg_change,
                "keywords": keywords,
                "row_count": len(rows),
            },
            evidence_snippets=[
                f"{r['keyword']}: 热度 {r['interest_score']}, 变化 {r['change_pct']}%"
                for r in rows[:3]
            ],
            confidence=0.9,
        )

    def _read_rows(self, csv_path: Path, market: str, category: str) -> list[dict[str, str]]:
        if not csv_path.exists():
            return []
        rows: list[dict[str, str]] = []
        with csv_path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                if row.get("market", "").upper() == market.upper() and normalize_category(
                    row.get("category", "")
                ) == category:
                    rows.append(row)
        return rows
