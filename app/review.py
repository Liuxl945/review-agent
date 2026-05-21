"""
采购合同审查模型和链路相关逻辑
"""

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os

# 导入日志模块
from app.logger import log_prompt, log_result, log_error

# 加载环境变量
load_dotenv()

# ===================== 采购规则定义 =====================
PURCHASE_RULES = """
【公司采购合同强制审查规则】
1. 预付款：不得超过合同总金额30%，禁止100%预付
2. 质保期：不得低于12个月
3. 违约金：上限不得超过合同总金额30%
4. 交货时间：必须明确，禁止"待定"、"另行通知"
5. 发票：必须开具增值税专用发票，税率必须明确
6. 验收：必须写明验收标准和验收期限
"""

# ===================== 大模型初始化 =====================
llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    temperature=0,
)

# ===================== 审查提示词模板 =====================
prompt = PromptTemplate.from_template("""
你是专业的采购合同审查员，必须严格按照以下公司规则审查合同，禁止编造任何条款。

公司规则：
{RULES}

待审查合同内容：
{contract}

请逐条检查风险，输出格式：
1. 风险点：XXX
2. 违反规则：XXX
3. 修改建议：XXX
""")

# ===================== 审查链路 =====================
review_chain = prompt | llm | StrOutputParser()


# ===================== 审查函数 =====================
def review_contract(contract_text: str) -> str:
    """
    审查合同文本

    Args:
        contract_text: 合同文本内容

    Returns:
        审查结果
    """
    try:
        # 记录提示词
        log_prompt(contract_text, PURCHASE_RULES)

        # 执行审查
        result = review_chain.invoke(
            {"RULES": PURCHASE_RULES, "contract": contract_text}
        )

        # 记录结果
        log_result(contract_text, result)

        return result
    except Exception as e:
        error_msg = f"审查失败: {str(e)}"
        log_error(error_msg, exc_info=True)
        raise
