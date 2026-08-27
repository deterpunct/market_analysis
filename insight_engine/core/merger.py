from __future__ import annotations

from core.models import AnalysisObject, ObjectContextPack, Signal


def merge_object_pack(obj: AnalysisObject, signals: list[Signal]) -> ObjectContextPack:
    available = sum(1 for s in signals if s.status == "available")
    partial = sum(1 for s in signals if s.status == "partial")
    missing = sum(1 for s in signals if s.status == "missing")

    summary_facts: list[str] = []
    for signal in signals:
        if signal.status != "available":
            continue
        if signal.signal_type == "trend":
            summary_facts.append(
                f"{signal.market} {obj.category} 搜索热度均值 {signal.value.get('avg_interest')}，"
                f"同比变化 {signal.value.get('avg_change_pct')}%"
            )
        elif signal.signal_type == "competitor_review":
            pains = signal.value.get("pain_clusters") or []
            pain_text = ", ".join(f"{p['theme']}({p['count']})" for p in pains[:3]) or "暂无明显痛点簇"
            summary_facts.append(
                f"{signal.market} {obj.category} 评论 {signal.value.get('review_count')} 条，"
                f"均分 {signal.value.get('avg_rating')}，痛点: {pain_text}"
            )
        elif signal.signal_type == "competitor_price":
            summary_facts.append(
                f"{signal.market} {obj.category} 主销价带 "
                f"{signal.value.get('price_band_low')}-{signal.value.get('price_band_high')} "
                f"{signal.value.get('currency')}"
            )

    return ObjectContextPack(
        object_id=obj.id,
        market=obj.market,
        region=obj.region,
        category=obj.category,
        signals=signals,
        summary_facts=summary_facts,
        data_quality={"available": available, "partial": partial, "missing": missing},
    )
