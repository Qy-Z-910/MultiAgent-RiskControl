# ==========================================
# 1. 基础模型定义 (上下文传递)
# ==========================================
@dataclass
class Context:
    order_id: str
    raw_doc_type: str        # "SIGNATURE_RECEIPT" (签收单) or "INVOICE" (发票)
    raw_doc_content: str     # 模拟OCR识别后的文本
    extracted_signature_match_score: float = 0.0
    risk_score: float = 0.0
    is_anomaly: bool = False
    final_action: str = "PENDING"
    token_consumed: int = 0
    reasoning_steps: List[str] = field(default_factory=list)
    agent_logs: List[str] = field(default_factory=list)

# ==========================================
# 2. Agent 核心模块定义
# ==========================================
class Agent:
    def __init__(self, name):
        self.name = name

    def log(self, context, msg):
        log_msg = f"[{self.name}] {msg}"
        context.agent_logs.append(log_msg)
        # 模拟 token 消耗: 每处理1行思考消耗10 tokens
        context.token_consumed += len(msg) // 2
        print(log_msg)

# ==========================================
# 3. 具体的Agent实现 (演示长链推理与多Agent协作)
# ==========================================

# Agent A: 多模态感知与解析
class PerceptionAgent(Agent):
    def process(self, context: Context):
        self.log(context, "启动多模态OCR解析与元数据提取...")
        time.sleep(0.5)
        
        if context.raw_doc_type == "SIGNATURE_RECEIPT":
            # 模拟OCR提取签名信息
            context.extracted_signature_match_score = 0.88  # 假设匹配度88%
            context.reasoning_steps.append("Step 1: 提取签收单签名特征，匹配度: 88%")
            self.log(context, f"解析完成，签名匹配度 {context.extracted_signature_match_score}")
        else:
            context.extracted_signature_match_score = 0.0
        return context

# Agent B: 长链推理核心 Agent (Long-chain Reasoning)
class LongChainReasoner(Agent):
    def process(self, context: Context):
        self.log(context, "开始长链推理 (Chain-of-Thought)...")
        
        # 模拟长链推理逻辑 (数个子步骤)
        sub_step_1 = "Step 2-a: 验证签收人身份与订单收货人是否一致..."
        context.reasoning_steps.append(sub_step_1)
        self.log(context, sub_step_1)
        time.sleep(0.2)
        
        sub_step_2 = "Step 2-b: 检查签收时间戳是否在订单送达时间窗 (±2小时) 内..."
        context.reasoning_steps.append(sub_step_2)
        self.log(context, sub_step_2)
        
        # 根据规则判定风险
        if context.extracted_signature_match_score < 0.7:
            context.risk_score = 9.5  # 高风险
            context.is_anomaly = True
            self.log(context, f"风险判定：签名不匹配，风险等级 9.5/10 (触发异常流程)")
        elif random.random() > 0.9:  # 随机模拟一些其他异常（如物流异常）
            context.risk_score = 7.0
            context.is_anomaly = True
            self.log(context, "风险判定：其他物流异常指标触发 (需多Agent人工复核)")
        else:
            context.risk_score = 1.2
            context.is_anomaly = False
            self.log(context, f"风险判定：通过自动化审核，风险等级 {context.risk_score}/10")
            
        context.reasoning_steps.append(f"Step 3: 最终风险评分 {context.risk_score}")
        return context

# Agent C: 协同决策群（多Agent协作）
class ArbitrationAgent(Agent):
    def arbitrate(self, context: Context):
        if context.is_anomaly:
            self.log(context, "进入多Agent协作决策层...")
            # 模拟调用外部知识库或历史案例数据库
            time.sleep(0.3)
            history_match = "匹配到15个类似'签收单签名不符'的历史案例，其中12个最终判定为：客户个人原因拒签，建议'退货退款'处理。"
            self.log(context, f"历史案例检索结果：{history_match}")
            
            # Agent之间互相传递信息
            context.reasoning_steps.append("Step 4: 多Agent协作 - 调取历史判例数据库完成交叉验证")
            return "REQUIRES_CUSTOMER_CONFIRMATION"  # 最终决策建议
        return "AUTO_PASS"

class CommunicationAgent(Agent):
    def generate_notification(self, context: Context, decision: str):
        if decision == "REQUIRES_CUSTOMER_CONFIRMATION":
            msg = f"【异常预警】订单 {context.order_id} 触发风控。自动生成沟通函：\n> 尊敬的客户，因签收底单无法匹配，请确认签收情况。如拒收，请3小时内回复拒收原因。"
            self.log(context, f"生成客户沟通信函：{msg}")
            context.final_action = "WAITING_CUSTOMER_RESPONSE"
        elif decision == "AUTO_PASS":
            context.final_action = "AUTO_FULFILL"
        return context

# Agent D: 核心系统执行 Agent
class ExecutionAgent(Agent):
    def execute(self, context: Context):
        self.log(context, f"进入执行阶段。决策：{context.final_action}")
        if context.final_action == "AUTO_FULFILL":
            self.log(context, "[✅ 执行] 对接 ERP (SAP) 系统，完成自动平账、履约放行。")
            # 模拟SAP API调用
            time.sleep(0.2) 
            context.reasoning_steps.append("Step 5: 调用SAP_ORDER_FULFILLMENT API - Success")
        elif context.final_action == "WAITING_CUSTOMER_RESPONSE":
            self.log(context, "[🔔 挂起] 对接 CRM 系统，发送触达短信/邮件，等待客户人工确认。")
            context.reasoning_steps.append("Step 5: 对接CRM触发二次确认流程")
        else:
            self.log(context, "[⛔ 异常] 无法决策，需转人工处理。")
        return context

# ==========================================
# 4. 主流程 Orchestrator (所有Agent的协调者)
# ==========================================
class MultiAgentOrchestrator:
    def __init__(self):
        self.perception = PerceptionAgent("PerceptionAgent")
        self.reasoner = LongChainReasoner("LongChainReasoner")
        self.arbitrator = ArbitrationAgent("ArbitratorAgent")
        self.communication = CommunicationAgent("CommAgent")
        self.execution = ExecutionAgent("ExecutionAgent")
    
    def run(self, input_context: Context) -> Context:
        print(f"\n{'='*60}")
        print(f"🚀 启动多Agent系统处理订单: {input_context.order_id}")
        print(f"{'='*60}\n")
        
        # 1. 多模态感知
        context = self.perception.process(input_context)
        
        # 2. 长链推理
        context = self.reasoner.process(context)
        
        # 3. 多Agent协作 (仲裁 + 沟通)
        final_decision = self.arbitrator.arbitrate(context)
        context = self.communication.generate_notification(context, final_decision)
        
        # 4. 执行
        context = self.execution.execute(context)
        
        return context

# ==========================================
# 5. 模拟运行入口
# ==========================================
if __name__ == "__main__":
    # 创建两个不同的测试用例
    test_1 = Context(
        order_id="ORD-2025-001", 
        raw_doc_type="SIGNATURE_RECEIPT", 
        raw_doc_content="[OCR] 签名: John Doe, 时间: 2025-05-20 14:30, 身份验证ID: ID-7732"
    )
    
    test_2 = Context(
        order_id="ORD-2025-002", 
        raw_doc_type="SIGNATURE_RECEIPT", 
        raw_doc_content="[OCR] 签名: Unrecognized, 时间: 2025-05-19 23:00, 身份验证ID: N/A"
    )

    # 启动Agent系统处理
    orchestrator = MultiAgentOrchestrator()
    
    result_1 = orchestrator.run(test_1)
    print(f"\n📊 最终结果 (ORD-2025-001): 动作={result_1.final_action}, 消耗Token={result_1.token_consumed}")
    print(f"💡 核心推理路径: {' -> '.join(result_1.reasoning_steps)}")
    
    print("\n")
    
    result_2 = orchestrator.run(test_2)
    print(f"\n📊 最终结果 (ORD-2025-002): 动作={result_2.final_action}, 消耗Token={result_2.token_consumed}")
    print(f"💡 核心推理路径: {' -> '.join(result_2.reasoning_steps)}")