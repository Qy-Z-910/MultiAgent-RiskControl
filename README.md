# 企业级多模态风控 & 履约智能 Agent 系统 (Multi-Agent Risk Control System)

## 📌 项目描述
本项目是一个基于 **长链推理（Long-chain Reasoning）** 与 **多 Agent 协作（Multi-Agent Collaboration）** 构建的智能风控系统原型。它专门解决跨境贸易中复杂的非结构化单证（如海外签收底单、多语种合同）无法自动化处理的核心痛点。

## 🛠️ 核心逻辑流
1. **PerceptionAgent（多模态感知）**：模拟OCR提取签收单关键信息。
2. **LongChainReasoner（长链推理 Agent）**：分步验证签名匹配、时间窗合法性，并计算风险评分。
3. **Arbitrator & CommAgent（多 Agent 协作群）**：针对高风险场景，检索历史判例并生成客户沟通函。
4. **ExecutionAgent（执行 Agent）**：对接外部系统（SAP/ERP）完成放行或挂起操作。

## 📊 运行结果
运行脚本后，控制台会输出模拟的订单处理日志，并展示 **Token 消耗量**、**推理路径（长链步骤）** 以及 **最终决策动作**。

## 🚀 如何运行
```bash
python main.py
```

