"""
Gemini 모델 설정
LangChain의 ChatGoogleGenerativeAI를 사용하여 Gemini 1.5 Pro를 설정합니다.
"""

from functools import lru_cache
from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai
from google.genai import types
from app.config import settings


@lru_cache()
def get_gemini_model() -> ChatGoogleGenerativeAI:
    """
    Gemini 1.5 Pro 모델 인스턴스를 반환합니다.
    LangChain ChatGoogleGenerativeAI를 사용하며 stream=True로 설정됩니다.
    
    Returns:
        ChatGoogleGenerativeAI: Gemini 모델 인스턴스
    """
    model = ChatGoogleGenerativeAI(
        model=settings.gemini_model_name,
        google_api_key=settings.google_api_key,
        temperature=settings.gemini_temperature,
        max_tokens=settings.gemini_max_tokens,
        streaming=True,  # 스트리밍 활성화
        convert_system_message_to_human=True,
    )
    return model


def get_gemini_client():
    """
    Google GenAI 클라이언트를 반환합니다.
    
    Returns:
        Client: Google GenAI 클라이언트
    """
    client = genai.Client(api_key=settings.google_api_key)
    return client


def get_gemini_model_for_vision():
    """
    이미지 분석을 위한 Gemini 클라이언트를 반환합니다.
    google-genai 라이브러리를 사용합니다.
    
    Returns:
        Client: Gemini Vision용 클라이언트
    """
    return get_gemini_client()


def get_gemini_model_with_tools(tools: list) -> ChatGoogleGenerativeAI:
    """
    툴이 바인딩된 Gemini 모델을 반환합니다.
    
    Args:
        tools: 바인딩할 툴 리스트
        
    Returns:
        ChatGoogleGenerativeAI: 툴이 바인딩된 모델
    """
    model = get_gemini_model()
    return model.bind_tools(tools)
