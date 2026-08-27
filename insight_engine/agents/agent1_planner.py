from __future__ import annotations

from config import settings
from core.llm_client import LLMClient
from core.models import AnalysisPlan
from agents.prompts import AGENT1_SYSTEM_PROMPT

ALLOWED_SIGNALS = {
    "trend",
    "competitor_review",
    "competitor_price",
    "supply_cost",
    "logistics",
    "social_trend",
}


class Agent1Planner:
    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def plan(self, topic: str, category_hint: str | None = None) -> AnalysisPlan:
        user_prompt = f"研究专题：{topic}"
        if category_hint:
            user_prompt += f"\n品类提示：{category_hint}（映射为 laptop/tablet/phone）"

        raw = self.llm.chat_json(
            system=AGENT1_SYSTEM_PROMPT,
            user=user_prompt,
            model=settings.llm_model_planner,
        )
        plan = AnalysisPlan.model_validate(raw)
        if category_hint:
            for obj in plan.analysis_objects:
                if obj.region == "foreign":
                    obj.category = category_hint
        self._validate_plan(plan)
        return plan

    def _validate_plan(self, plan: AnalysisPlan) -> None:
        if not plan.analysis_objects:
            raise ValueError("Agent1 未生成 analysis_objects")
        if not plan.sub_questions:
            raise ValueError("Agent1 未生成 sub_questions")
        for obj in plan.analysis_objects:
            for signal in obj.required_signals:
                if signal not in ALLOWED_SIGNALS:
                    raise ValueError(f"非法信号类型: {signal}")
            if obj.region == "foreign":
                for source in obj.data_sources.values():
                    if source in {"1688", "baidu_index", "jd_review", "taobao_review"}:
                        raise ValueError(f"海外对象禁止使用中国数据源: {source}")
