# market_analysis

阿里云百炼跨境 AI 市场洞察竞赛项目（场景三 · InsightPack / Insight Engine）。

## 仓库结构

| 目录 | 说明 |
|------|------|
| `insight_engine/` | 可运行 Demo（FastAPI + 三 Agent 流水线） |
| `handin/first_handin/` | 初赛提交稿 |
| `analysis/` | 方案与流程文档 |
| `过程记录/` | 运行记录与复盘 |

## 快速开始

```bash
git clone https://github.com/deterpunct/market_analysis.git
cd market_analysis/insight_engine
pip install -r requirements.txt
copy .env.example .env
# 填入 DASHSCOPE_API_KEY，或设置 USE_MOCK_LLM=true
uvicorn web.app:app --reload --port 8000
```

浏览器打开 http://127.0.0.1:8000

## 说明

- `reference/` 为本地参考项目，未纳入本仓库推送。
- 请勿将含 API Key 的 `.env` 提交到 Git。
