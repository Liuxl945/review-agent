# 找到顶部的导入，加入这一行
from io import BytesIO

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
# PDF/Word解析
from pypdf import PdfReader
import docx
# FastAPI核心依赖
from fastapi import FastAPI, UploadFile, File, Body
from fastapi.middleware.cors import CORSMiddleware
from typing import Annotated

# 加载环境变量
load_dotenv()

# ===================== FastAPI 应用初始化 =====================
app = FastAPI(title="采购合同审查Agent", version="1.0")

# 解决前端跨域问题（网页调用必备）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # 允许所有域名访问
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===================== 大模型 + 审查规则（你已跑通的核心） =====================
llm = ChatOpenAI(
    model="deepseek-chat",
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url=os.getenv("DEEPSEEK_BASE_URL"),
    temperature=0,
)

PURCHASE_RULES = """
【公司采购合同强制审查规则】
1. 预付款：不得超过合同总金额30%，禁止100%预付
2. 质保期：不得低于12个月
3. 违约金：上限不得超过合同总金额30%
4. 交货时间：必须明确，禁止"待定"、"另行通知"
5. 发票：必须开具增值税专用发票，税率必须明确
6. 验收：必须写明验收标准和验收期限
"""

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

# 审查流水线（你刚才理解的 | 语法）
review_chain = prompt | llm | StrOutputParser()

# ===================== 工具函数：读取文件 =====================
# ===================== 工具函数：读取文件（修复版）=====================
def read_file_content(file: UploadFile):
    content = ""
    # 读取文件二进制流（修复临时文件兼容问题）
    file_bytes = file.file.read()
    file_stream = BytesIO(file_bytes)
    
    # 读取PDF
    if file.filename.endswith(".pdf"):
        reader = PdfReader(file_stream)
        for page in reader.pages:
            content += page.extract_text() or ""
    # 读取Word
    elif file.filename.endswith(".docx"):
        doc = docx.Document(file_stream)
        content = "\n".join([para.text for para in doc.paragraphs])
    else:
        return "不支持的文件格式！仅支持PDF/DOCX"
    
    # 关闭流
    file_stream.close()
    return content

# ===================== 接口1：文本合同审查（前端输入文本调用） =====================
@app.post(
    "/api/review-text",
    summary="文本合同审查接口",  # 接口简短标题
    description="传入合同文本，自动根据公司采购规则审查风险并返回结果"  # 接口详细说明
)
def review_text(
    # 参数注释：参数名 + 类型 + 中文描述
    contract: Annotated[
        str,
        Body(description="需要审查的合同文本内容", example="""{a111111：采购合同\n合同金额：10万元...}""")
    ]
):
    """
    采购合同文本审查
    - 支持纯文本合同自动审查
    - 基于公司内置6条强制规则校验
    - 返回标准化风险点+修改建议
    """
    result = review_chain.invoke({
        "RULES": PURCHASE_RULES,
        "contract": contract
    })
    return {
        "code": 200,
        "msg": "审查成功",
        "data": result
    }

# ===================== 接口2：文件合同审查（前端上传文件调用） =====================
@app.post("/api/review-file")
def review_file(file: UploadFile = File(...)):
    content = read_file_content(file)
    if "不支持" in content:
        return {"code": 400, "msg": content, "data": ""}
    
    result = review_chain.invoke({
        "RULES": PURCHASE_RULES,
        "contract": content
    })
    return {"code": 200, "msg": "审查成功", "data": result}

# ===================== 根路径 =====================
@app.get("/")
def index():
    return {"message": "采购合同审查Agent服务已启动！"}