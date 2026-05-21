"""
采购合同审查Agent - FastAPI应用入口
"""

from fastapi import FastAPI, UploadFile, File, Body
from fastapi.middleware.cors import CORSMiddleware
from typing import Annotated

# 导入审查逻辑和工具函数
from app.review import review_contract, PURCHASE_RULES
from app.utils import read_file_content
from app.logger import log_info, log_error

# ===================== FastAPI 应用初始化 =====================
app = FastAPI(title="采购合同审查Agent", version="1.0")

# 解决前端跨域问题（网页调用必备）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有域名访问
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===================== 启动事件 =====================
@app.on_event("startup")
def startup_event():
    """应用启动时的回调"""
    log_info("✓ 采购合同审查Agent服务已启动")


# ===================== 接口1：文本合同审查（前端输入文本调用） =====================
@app.post(
    "/api/review-text",
    summary="文本合同审查接口",
    description="传入合同文本，自动根据公司采购规则审查风险并返回结果",
)
def review_text(
    contract: Annotated[
        str,
        Body(
            description="需要审查的合同文本内容",
            example="""{采购合同\n合同金额：10万元...}""",
        ),
    ],
):
    """
    采购合同文本审查
    - 支持纯文本合同自动审查
    - 基于公司内置6条强制规则校验
    - 返回标准化风险点+修改建议
    """
    try:
        log_info(f"收到文本审查请求，文本长度: {len(contract)} 字符")
        result = review_contract(contract)
        log_info(f"文本审查完成")
        return {"code": 200, "msg": "审查成功", "data": result}
    except Exception as e:
        error_msg = f"文本审查接口错误: {str(e)}"
        log_error(error_msg, exc_info=True)
        return {"code": 500, "msg": "审查失败", "data": str(e)}


# ===================== 接口2：文件合同审查（前端上传文件调用） =====================
@app.post("/api/review-file")
def review_file(file: UploadFile = File(...)):
    """
    采购合同文件审查
    - 支持 PDF/DOCX 文件上传
    - 自动提取文件内容后进行审查
    - 返回标准化风险点+修改建议
    """
    try:
        log_info(f"收到文件审查请求: {file.filename}")

        content = read_file_content(file)
        if "不支持" in content:
            log_error(f"不支持的文件格式: {file.filename}")
            return {"code": 400, "msg": content, "data": ""}

        result = review_contract(content)
        log_info(f"文件审查完成: {file.filename}")
        return {"code": 200, "msg": "审查成功", "data": result}
    except Exception as e:
        error_msg = f"文件审查接口错误 ({file.filename}): {str(e)}"
        log_error(error_msg, exc_info=True)
        return {"code": 500, "msg": "审查失败", "data": str(e)}


# ===================== 根路径 =====================
@app.get("/")
def index():
    log_info("服务健康检查")
    return {"message": "采购合同审查Agent服务已启动！"}
