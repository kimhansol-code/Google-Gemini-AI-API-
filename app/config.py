"""
환경변수 설정 관리
.env 파일에서 환경변수를 로드합니다.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # OpenAI API 설정
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    
    # SMTP 이메일 설정
    smtp_host: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port: int = int(os.getenv("SMTP_PORT", "587"))
    smtp_user: str = os.getenv("SMTP_USER", "")
    smtp_password: str = os.getenv("SMTP_PASSWORD", "")
    
    # ChromaDB 설정
    chroma_persist_directory: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    
    # OpenAI 모델 설정
    openai_model_name: str = "gpt-4o-mini"  # 비용 효율적인 모델
    openai_temperature: float = 0.7
    openai_max_tokens: int = 4096
    
    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """설정 싱글톤 인스턴스를 반환합니다."""
    return Settings()


# 전역 설정 객체
settings = get_settings()
