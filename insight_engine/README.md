# Insight Engine

跨境 AI 市场洞察最小可运行原型（场景三）。

**代码仓库：** https://github.com/deterpunct/market_analysis

## 目录

```
insight_engine/
├── agents/           # Agent1 规划、Agent3 综合
├── signals/          # Trend / Review / Price CSV Adapter
├── core/             # pipeline、merger、fusion_scorer
├── data/samples/     # 电脑/平板/手机 样例 CSV（US + DE）
├── web/              # FastAPI + 简单页面
├── reports/          # 运行后生成的 Playbook
├── main.py           # CLI
└── requirements.txt
```

## 快速开始

```bash
git clone https://github.com/deterpunct/market_analysis.git
cd market_analysis/insight_engine
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

编辑 `.env`：

- 有百炼 Key：填入 `DASHSCOPE_API_KEY`
- 无 Key 本地调试：设置 `USE_MOCK_LLM=true`

### CLI

```bash
python main.py "笔记本电脑应该优先进入 Amazon US 还是 DE？" --category laptop
```

### Web

```bash
uvicorn web.app:app --reload --port 8000
```

浏览器打开 `http://127.0.0.1:8000`

## 流水线

```
analyze(topic)
  → Agent1（qwen-plus）拆分析对象 + 子问题
  → Agent2 并行 Adapter 调研（Trend / Review / Price CSV）
  → FusionScorer 规则打分
  → Agent3 子问题作答 + 综合 + Reviewer
  → Playbook.md
```

## 样例品类

- `laptop` 电脑/笔记本
- `tablet` 平板
- `phone` 手机

样例数据位于 `data/samples/`，按 `us_*.csv` / `de_*.csv` 分站点。
