from __future__ import annotations

from core.models import FusionScore, ObjectContextPack, Signal


def _score_trend(signal: Signal | None) -> int:
    if not signal or signal.status != "available":
        return 40
    interest = float(signal.value.get("avg_interest", 50))
    change = float(signal.value.get("avg_change_pct", 0))
    return int(min(100, max(20, interest * 0.6 + change * 2)))


def _score_competition(review: Signal | None, price: Signal | None) -> int:
    review_score = 50
    if review and review.status == "available":
        pains = review.value.get("pain_clusters") or []
        avg_rating = float(review.value.get("avg_rating", 4.0))
        review_score = int(min(100, len(pains) * 8 + (5 - avg_rating) * 20))
    price_score = 55
    if price and price.status == "available":
        spread = float(price.value.get("price_band_high", 0)) - float(
            price.value.get("price_band_low", 0)
        )
        price_score = int(min(100, 45 + spread / 10))
    return int((review_score + price_score) / 2)


def score_object_pack(pack: ObjectContextPack) -> FusionScore:
    signal_map = {s.signal_type: s for s in pack.signals}
    trend = _score_trend(signal_map.get("trend"))
    competition = _score_competition(
        signal_map.get("competitor_review"),
        signal_map.get("competitor_price"),
    )
    supply = 60 if pack.region == "china_supply" else 0
    if pack.region != "china_supply":
        total = int(trend * 0.4 + competition * 0.6)
    else:
        total = supply
    return FusionScore(
        object_id=pack.object_id,
        market=pack.market,
        trend=trend,
        competition=competition,
        supply=supply,
        total=total,
    )
