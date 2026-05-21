"""
工具函数集合
"""

from io import BytesIO
from pypdf import PdfReader
import docx
from fastapi import UploadFile


def read_file_content(file: UploadFile) -> str:
    """
    读取上传文件内容（支持 PDF 和 DOCX）

    Args:
        file: FastAPI UploadFile对象

    Returns:
        文件内容字符串，如果格式不支持则返回错误信息
    """
    content = ""

    # 读取文件二进制流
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
