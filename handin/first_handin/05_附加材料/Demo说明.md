# Demo 说明（附加材料）

## 代码仓库

**GitHub：** https://github.com/deterpunct/market_analysis

原型代码目录：`insight_engine/`

## 现有原型位置

已实现：

- `analyze(topic)` 流水线（规划 → CSV Adapter 调研 → 打分 → 综合）
- Trend / Review / Price 三个 CSV Adapter（**并非上限，复赛作品是agent自己分析任务对象**）
- FastAPI Web：专题输入 + 结果展示
- 样例数据：电子类 US/DE（用于验证链路，**不是产品对象上限，复赛作品会有8个国家**）

启动（本地）：

```bash
git clone https://github.com/deterpunct/market_analysis.git
cd market_analysis/insight_engine
pip install -r requirements.txt
copy .env.example .env
# 配置 .env 中 DASHSCOPE_API_KEY 或 USE_MOCK_LLM=true
uvicorn web.app:app --reload --port 8000
```
![alt text](image.png)
![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png)


## 与初赛方案的差距（如实说明，显可行性）

| 方案承诺 | 原型现状 | 复赛计划 |
|----------|----------|----------|
| 开放对象抽取 | 部分依赖品类提示 | 升级 Gate + Extract |
| 默认八国矩阵 | Demo 以 US/DE 为主 | Catalog 扩展 + 深浅数据 |
| 供应链信号 | 方案已设计 | 增加 1688/SCFI Adapter |
| Reviewer 硬规则 | Prompt 级 | 规则引擎 + Prompt |

评委可见：**创意完整、技术路线清晰、已有可运行骨架，复赛按边界迭代即可。**
