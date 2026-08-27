from __future__ import annotations

from datetime import datetime

from agents.agent1_planner import Agent1Planner
from agents.agent3_analyst import Agent3Analyst
from config import settings
from core.fusion_scorer import score_object_pack
from core.models import PlaybookResult
from core.research import Agent2Researcher


def analyze(topic: str, category_hint: str | None = None) -> PlaybookResult:
    planner = Agent1Planner()
    researcher = Agent2Researcher()
    analyst = Agent3Analyst()

    plan = planner.plan(topic, category_hint=category_hint)
    foreign_objects = [obj for obj in plan.analysis_objects if obj.region == "foreign"]
    packs = researcher.research_all(foreign_objects)

    fusion_scores = [score_object_pack(pack) for pack in packs]
    sub_answers = analyst.answer_sub_questions(plan, packs, fusion_scores)
    conclusion, playbook_markdown = analyst.synthesize(
        topic=plan.topic,
        sub_answers=sub_answers,
        packs=packs,
        scores=fusion_scores,
    )

    result = PlaybookResult(
        topic=plan.topic,
        plan=plan,
        object_packs=packs,
        fusion_scores=fusion_scores,
        sub_answers=sub_answers,
        conclusion=conclusion,
        playbook_markdown=playbook_markdown,
    )

    report_path = settings.reports_dir / f"playbook_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    report_path.write_text(playbook_markdown, encoding="utf-8")
    return result
