from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from core.pipeline import analyze

app = FastAPI(title="Insight Engine", version="0.1.0")

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


class AnalyzeRequest(BaseModel):
    topic: str = Field(..., min_length=4, description="研究专题")
    category: str = Field(
        default="laptop",
        description="品类：laptop / tablet / phone",
    )


class AnalyzeResponse(BaseModel):
    topic: str
    conclusion: str
    fusion_scores: list[dict]
    sub_answers: list[dict]
    playbook_markdown: str


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    return HTMLResponse((static_dir / "index.html").read_text(encoding="utf-8"))


@app.post("/api/analyze", response_model=AnalyzeResponse)
def run_analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    try:
        result = analyze(payload.topic, category_hint=payload.category)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return AnalyzeResponse(
        topic=result.topic,
        conclusion=result.conclusion,
        fusion_scores=[score.model_dump() for score in result.fusion_scores],
        sub_answers=[answer.model_dump() for answer in result.sub_answers],
        playbook_markdown=result.playbook_markdown,
    )
