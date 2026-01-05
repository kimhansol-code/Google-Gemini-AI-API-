"""
Pydantic 스키마 정의
요청/응답 모델을 정의합니다.
"""

from pydantic import BaseModel, EmailStr
from typing import Optional, List


class ChatRequest(BaseModel):
    """채팅 요청 모델"""
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "데이터베이스에서 Python 관련 문서를 찾아줘"
            }
        }


class ChatResponse(BaseModel):
    """채팅 응답 모델"""
    response: str
    tool_calls: Optional[List[str]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "response": "Python 관련 문서 3건을 찾았습니다.",
                "tool_calls": ["search_database"]
            }
        }


class ImageAnalysisRequest(BaseModel):
    """이미지 분석 요청 모델 (프롬프트 옵션)"""
    prompt: Optional[str] = "이 이미지의 내용을 자세히 설명해주세요."


class ImageAnalysisResponse(BaseModel):
    """이미지 분석 응답 모델"""
    description: str
    filename: str


class DocumentAddRequest(BaseModel):
    """문서 추가 요청 모델"""
    content: str
    metadata: Optional[dict] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Python은 간결하고 읽기 쉬운 문법을 가진 프로그래밍 언어입니다.",
                "metadata": {"category": "programming", "language": "ko"}
            }
        }


class DocumentAddResponse(BaseModel):
    """문서 추가 응답 모델"""
    success: bool
    document_id: str
    message: str


class EmailRequest(BaseModel):
    """이메일 발송 요청 모델"""
    to_email: str
    subject: str
    body: str


class SearchRequest(BaseModel):
    """검색 요청 모델"""
    query: str
    n_results: Optional[int] = 5

