# Demo 说明（附加材料）

## 代码仓库

**GitHub：** https://github.com/deterpunct/market_analysis

原型代码目录：`insight_engine/`

## 现有原型位置

已实现：

- `analyze(topic)` 流水线（规划 → CSV Adapter 调研 → 打分 → 综合）
- Trend / Review / Price 三个 CSV Adapter
- FastAPI Web：专题输入 + 结果展示
- 样例数据：电子类 US/DE（用于验证链路，**不是产品对象上限**）

启动（本地）：

```bash
git clone https://github.com/deterpunct/market_analysis.git
cd market_analysis/insight_engine
pip install -r requirements.txt
copy .env.example .env
# 配置 .env 中 DASHSCOPE_API_KEY 或 USE_MOCK_LLM=true
uvicorn web.app:app --reload --port 8000
```

## 建议上传的截图

1. Web 首页：输入专题界面  
2. 融合分卡片（多市场对比）  
3. 子问题「无法判断」示例（体现证据纪律）  
4. Playbook 结论页  
5. （可选）架构图 / 流程图导出 PNG  

过程记录可参考：`过程记录/记录1.md`。

## 与初赛方案的差距（如实说明，显可行性）

| 方案承诺 | 原型现状 | 复赛计划 |
|----------|----------|----------|
| 开放对象抽取 | 部分依赖品类提示 | 升级 Gate + Extract |
| 默认八国矩阵 | Demo 以 US/DE 为主 | Catalog 扩展 + 深浅数据 |
| 供应链信号 | 方案已设计 | 增加 1688/SCFI Adapter |
| Reviewer 硬规则 | Prompt 级 | 规则引擎 + Prompt |

评委可见：**创意完整、技术路线清晰、已有可运行骨架，复赛按边界迭代即可。**
