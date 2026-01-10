"""
LLM 모델 설정
LangChain의 ChatOpenAI를 사용하여 GPT 모델을 설정합니다.
"""

from langchain_openai import ChatOpenAI
from openai import OpenAI
from app.config import get_settings


def get_chat_model() -> ChatOpenAI:
    """
    ChatGPT 모델 인스턴스를 반환합니다.
    LangChain ChatOpenAI를 사용하며 stream=True로 설정됩니다.
    
    Returns:
        ChatOpenAI: GPT 모델 인스턴스
    """
    settings = get_settings()
    model = ChatOpenAI(
        model=settings.openai_model_name,
        api_key=settings.openai_api_key,
        temperature=settings.openai_temperature,
        max_tokens=settings.openai_max_tokens,
        streaming=True,
    )
    return model


def get_openai_client() -> OpenAI:
    """
    OpenAI 클라이언트를 반환합니다.
    
    Returns:
        OpenAI: OpenAI 클라이언트
    """
    settings = get_settings()
    client = OpenAI(api_key=settings.openai_api_key)
    return client


def get_vision_model() -> ChatOpenAI:
    """
    이미지 분석을 위한 GPT-4 Vision 모델을 반환합니다.
    
    Returns:
        ChatOpenAI: Vision 모델 인스턴스
    """
    settings = get_settings()
    model = ChatOpenAI(
        model="gpt-4o-mini",  # Vision 지원 모델
        api_key=settings.openai_api_key,
        temperature=0.7,
        max_tokens=4096,
    )
    return model


def get_model_with_tools(tools: list) -> ChatOpenAI:
    """
    툴이 바인딩된 모델을 반환합니다.
    
    Args:
        tools: 바인딩할 툴 리스트
        
    Returns:
        ChatOpenAI: 툴이 바인딩된 모델
    """
    model = get_chat_model()
    return model.bind_tools(tools)
