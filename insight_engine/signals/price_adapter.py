from __future__ import annotations

import csv
from datetime import date
from pathlib import Path
from statistics import mean

from core.models import Signal
from signals.base import BaseAdapter
from signals.trend_adapter import normalize_category


class PriceAdapter(BaseAdapter):
    signal_type = "competitor_price"

    def fetch(self, market: str, category: str, asins: list[str] | None = None, **kwargs) -> Signal:
        category_key = normalize_category(category)
        csv_path = self.samples_dir / f"{market.lower()}_prices.csv"
        rows = self._read_rows(csv_path, market, category_key, asins or [])

        if not rows:
            return Signal(
                signal_type="competitor_price",
                source="keepa_csv",
                market=market,
                status="missing",
                value={"message": f"未找到 {market}/{category_key} 价格数据"},
                confidence=0.0,
            )

        prices = [float(r["current_price"]) for r in rows]
        band_low = round(min(prices), 2)
        band_high = round(max(prices), 2)
        avg_bsr = round(mean(float(r["bsr"]) for r in rows), 0)

        return Signal(
            signal_type="competitor_price",
            source="keepa_csv",
            market=market,
            status="available",
            timestamp=str(date.today()),
            value={
                "category": category_key,
                "currency": rows[0].get("currency", "USD"),
                "price_band_low": band_low,
                "price_band_high": band_high,
                "avg_bsr": avg_bsr,
                "sku_count": len(rows),
                "products": [
                    {
                        "asin": r.get("asin"),
                        "name": r.get("product_name"),
                        "price": float(r["current_price"]),
                    }
                    for r in rows[:5]
                ],
            },
            evidence_snippets=[
                f"{r['product_name']}: {r['current_price']} {r.get('currency', 'USD')}, BSR {r['bsr']}"
                for r in rows[:3]
            ],
            confidence=0.9,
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
