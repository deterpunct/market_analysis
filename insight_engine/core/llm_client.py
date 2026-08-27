from __future__ import annotations

import json
import re
from typing import Any

from config import settings

try:
    import dashscope
    from dashscope import Generation
except ImportError:  # pragma: no cover
    dashscope = None
    Generation = None


class LLMClient:
    def __init__(self) -> None:
        self.use_mock = settings.use_mock_llm or not settings.dashscope_api_key
        if not self.use_mock and dashscope is not None:
            dashscope.api_key = settings.dashscope_api_key

    def chat(self, system: str, user: str, model: str, temperature: float = 0.2) -> str:
        if self.use_mock:
            return self._mock_response(system, user)
        if Generation is None:
            return self._mock_response(system, user)

        response = Generation.call(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            result_format="message",
            temperature=temperature,
        )
        if response.status_code != 200:
            raise RuntimeError(f"LLM 调用失败: {response.code} {response.message}")
        return response.output.choices[0].message.content

    def chat_json(self, system: str, user: str, model: str) -> dict[str, Any]:
        content = self.chat(system, user, model=model, temperature=0.1)
        return json.loads(self._extract_json(content))

    @staticmethod
    def _extract_json(content: str) -> str:
        content = content.strip()
        if content.startswith("```"):
            content = re.sub(r"^```(?:json)?\s*", "", content)
            content = re.sub(r"\s*```$", "", content)
        return content

    @staticmethod
    def _mock_response(system: str, user: str) -> str:
        if "规划拆解" in system or "Planner" in system:
            category = "laptop"
            for key in ("laptop", "tablet", "phone"):
                if key in user.lower():
                    category = key
            topic = user.split("研究专题：")[-1].split("\n")[0].strip()
            return json.dumps(
                {
                    "topic": topic,
                    "target_markets": ["US", "DE"],
                    "supply_market": "CN",
                    "analysis_objects": [
                        {
                            "id": "obj_us",
                            "market": "US",
                            "region": "foreign",
                            "category": category,
                            "asins": [],
                            "required_signals": [
                                "trend",
                                "competitor_review",
                                "competitor_price",
                            ],
                            "data_sources": {
                                "trend": "google_trends",
                                "competitor_review": "amazon_csv",
                                "competitor_price": "keepa",
                            },
                        },
                        {
                            "id": "obj_de",
                            "market": "DE",
                            "region": "foreign",
                            "category": category,
                            "asins": [],
                            "required_signals": [
                                "trend",
                                "competitor_review",
                                "competitor_price",
                            ],
                            "data_sources": {
                                "trend": "google_trends",
                                "competitor_review": "amazon_csv",
                                "competitor_price": "keepa",
                            },
                        },
                    ],
                    "sub_questions": [
                        {
                            "id": "sq1",
                            "question": "哪站搜索趋势更强？",
                            "uses_objects": ["obj_us", "obj_de"],
                            "focus": ["趋势对比"],
                            "required_signals": ["trend"],
                        },
                        {
                            "id": "sq2",
                            "question": "哪站用户痛点更可差异化？",
                            "uses_objects": ["obj_us", "obj_de"],
                            "focus": ["评论痛点"],
                            "required_signals": ["competitor_review"],
                        },
                        {
                            "id": "sq3",
                            "question": "哪站竞争价带更有机会？",
                            "uses_objects": ["obj_us", "obj_de"],
                            "focus": ["价带"],
                            "required_signals": ["competitor_price"],
                        },
                    ],
                },
                ensure_ascii=False,
            )
        if "子问题" in user or "SubQuestion" in user:
            return "基于现有事实包，目标市场趋势与评论痛点存在差异，需优先选择趋势更强且痛点更集中的站点。"
        return "建议优先进入趋势更强、痛点更明确且价带空隙更大的站点，并围绕续航、发热等差评主题做差异化。"
