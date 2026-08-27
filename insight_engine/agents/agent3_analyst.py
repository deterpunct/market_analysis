from __future__ import annotations

import json

from config import settings
from core.llm_client import LLMClient
from core.models import (
    AnalysisPlan,
    FusionScore,
    ObjectContextPack,
    SubQuestion,
    SubQuestionAnswer,
)
from agents.prompts import (
    AGENT3_REVIEWER_SYSTEM_PROMPT,
    AGENT3_SUBQUESTION_SYSTEM_PROMPT,
    AGENT3_SYNTHESIS_SYSTEM_PROMPT,
)


class Agent3Analyst:
    def __init__(self, llm: LLMClient | None = None) -> None:
        self.llm = llm or LLMClient()

    def answer_sub_questions(
        self,
        plan: AnalysisPlan,
        packs: list[ObjectContextPack],
        scores: list[FusionScore],
    ) -> list[SubQuestionAnswer]:
        pack_map = {p.object_id: p for p in packs}
        score_map = {s.object_id: s for s in scores}
        answers: list[SubQuestionAnswer] = []

        for sq in plan.sub_questions:
            related_packs = [pack_map[oid] for oid in sq.uses_objects if oid in pack_map]
            related_scores = [score_map[oid] for oid in sq.uses_objects if oid in score_map]
            user_prompt = json.dumps(
                {
                    "sub_question": sq.model_dump(),
                    "object_packs": [p.model_dump() for p in related_packs],
                    "fusion_scores": [s.model_dump() for s in related_scores],
                },
                ensure_ascii=False,
            )
            answer = self.llm.chat(
                system=AGENT3_SUBQUESTION_SYSTEM_PROMPT,
                user=user_prompt,
                model=settings.llm_model_analyst,
            )
            evidence = []
            for pack in related_packs:
                evidence.extend(pack.summary_facts[:2])
            answers.append(
                SubQuestionAnswer(
                    sub_question_id=sq.id,
                    question=sq.question,
                    answer=answer,
                    evidence=evidence,
                )
            )
        return answers

    def synthesize(
        self,
        topic: str,
        sub_answers: list[SubQuestionAnswer],
        packs: list[ObjectContextPack],
        scores: list[FusionScore],
    ) -> tuple[str, str]:
        if self.llm.use_mock:
            playbook = self._mock_playbook(topic, sub_answers, packs, scores)
            return self._extract_conclusion(playbook), playbook

        user_prompt = json.dumps(
            {
                "topic": topic,
                "sub_answers": [a.model_dump() for a in sub_answers],
                "object_packs": [p.model_dump() for p in packs],
                "fusion_scores": [s.model_dump() for s in scores],
            },
            ensure_ascii=False,
        )
        playbook = self.llm.chat(
            system=AGENT3_SYNTHESIS_SYSTEM_PROMPT,
            user=user_prompt,
            model=settings.llm_model_analyst,
        )
        reviewed = self.llm.chat(
            system=AGENT3_REVIEWER_SYSTEM_PROMPT,
            user=playbook,
            model=settings.llm_model_fast,
        )
        conclusion = self._extract_conclusion(reviewed)
        return conclusion, reviewed

    @staticmethod
    def _extract_conclusion(markdown: str) -> str:
        for line in markdown.splitlines():
            stripped = line.strip()
            if stripped.startswith("## 结论") or stripped.startswith("结论"):
                continue
            if stripped and not stripped.startswith("#"):
                return stripped
        return markdown.splitlines()[0] if markdown else "暂无结论"

    @staticmethod
    def _mock_playbook(
        topic: str,
        sub_answers: list[SubQuestionAnswer],
        packs: list[ObjectContextPack],
        scores: list[FusionScore],
    ) -> str:
        best = max(scores, key=lambda s: s.total) if scores else None
        lines = [
            f"# Playbook · {topic}",
            "",
            "## 结论",
            (
                f"建议优先进入 {best.market} 站（机会分 {best.total}）。"
                if best
                else "数据不足，暂无法给出明确结论。"
            ),
            "",
            "## 市场对比",
        ]
        for score in scores:
            lines.append(
                f"- {score.market}: 总分 {score.total}（趋势 {score.trend} / 竞争 {score.competition}）"
            )
        lines.extend(["", "## 子问题回答"])
        for answer in sub_answers:
            lines.append(f"### {answer.question}")
            lines.append(answer.answer)
            lines.append("")
        lines.extend(["## 事实摘要"])
        for pack in packs:
            lines.append(f"### {pack.market} · {pack.category}")
            for fact in pack.summary_facts:
                lines.append(f"- {fact}")
        lines.extend(
            [
                "",
                "## 数据质量说明",
                "- 当前为样例 CSV 驱动的最小骨架 Demo",
                "- 接入百炼 API 后可替换 mock 为真实 Agent3 综合",
            ]
        )
        return "\n".join(lines)
