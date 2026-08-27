from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed

from config import settings
from core.merger import merge_object_pack
from core.models import AnalysisObject, ObjectContextPack, Signal
from signals.price_adapter import PriceAdapter
from signals.review_adapter import ReviewAdapter
from signals.trend_adapter import TrendAdapter


class Agent2Researcher:
    def __init__(self) -> None:
        samples_dir = settings.samples_dir
        self.trend_adapter = TrendAdapter(samples_dir)
        self.review_adapter = ReviewAdapter(samples_dir)
        self.price_adapter = PriceAdapter(samples_dir)

    def research_object(self, obj: AnalysisObject) -> ObjectContextPack:
        signals: list[Signal] = []
        tasks = []

        with ThreadPoolExecutor(max_workers=3) as executor:
            if "trend" in obj.required_signals:
                tasks.append(
                    executor.submit(self.trend_adapter.fetch, obj.market, obj.category)
                )
            if "competitor_review" in obj.required_signals:
                tasks.append(
                    executor.submit(
                        self.review_adapter.fetch,
                        obj.market,
                        obj.category,
                        asins=obj.asins,
                    )
                )
            if "competitor_price" in obj.required_signals:
                tasks.append(
                    executor.submit(
                        self.price_adapter.fetch,
                        obj.market,
                        obj.category,
                        asins=obj.asins,
                    )
                )

            for future in as_completed(tasks):
                signals.append(future.result())

        return merge_object_pack(obj, signals)

    def research_all(self, objects: list[AnalysisObject]) -> list[ObjectContextPack]:
        packs: list[ObjectContextPack] = []
        with ThreadPoolExecutor(max_workers=len(objects) or 1) as executor:
            futures = {executor.submit(self.research_object, obj): obj for obj in objects}
            for future in as_completed(futures):
                packs.append(future.result())
        packs.sort(key=lambda p: p.object_id)
        return packs
