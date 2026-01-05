"""
FastAPI 애플리케이션 메인 파일
모든 라우터를 통합하고 앱을 구성합니다.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.routers import chat_router, image_router
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    애플리케이션 수명 주기 관리
    시작 시 초기화, 종료 시 정리 작업을 수행합니다.
    """
    # 시작 시 실행
    print("=== FastAPI + Gemini AI 서버를 시작합니다 ===")
    print(f"ChromaDB 경로: {settings.chroma_persist_directory}")
    
    # API 키 검증
    if not settings.google_api_key:
        print("[경고] GOOGLE_API_KEY가 설정되지 않았습니다!")
    else:
        print("[OK] Google API 키가 설정되었습니다.")
    
    yield
    
    # 종료 시 실행
    print("=== 서버를 종료합니다 ===")


# FastAPI 앱 생성
app = FastAPI(
    title="Gemini AI API",
    description="""
## Google Gemini AI 기반 API 서버

LangChain과 LangGraph를 활용한 AI 백엔드입니다.

### 주요 기능

* **AI 채팅**: LangGraph 에이전트가 사용자 질문에 답변
* **자동 툴 실행**: 데이터베이스 검색, 이메일 발송 자동 수행
* **이미지 분석**: Gemini 1.5 Pro 멀티모달 기능으로 이미지 분석

### 사용 가능한 툴

1. `search_database` - ChromaDB에서 유사 문서 검색
2. `send_email` - SMTP를 통한 이메일 발송
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS 미들웨어 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 도메인만 허용하세요
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(chat_router)
app.include_router(image_router)


@app.get("/", tags=["기본"])
async def root():
    """
    API 루트 엔드포인트
    서버 상태와 사용 가능한 엔드포인트를 반환합니다.
    """
    return {
        "message": "Gemini AI API 서버가 실행 중입니다.",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "chat": {
                "POST /chat": "AI 채팅 (자동 툴 실행)",
                "POST /db/add": "ChromaDB에 문서 추가",
                "POST /db/search": "ChromaDB에서 문서 검색",
                "GET /db/count": "저장된 문서 수 조회"
            },
            "image": {
                "POST /analyze-image": "이미지 파일 업로드 및 분석",
                "POST /analyze-image-base64": "Base64 이미지 분석"
            }
        }
    }


@app.get("/health", tags=["기본"])
async def health_check():
    """
    헬스 체크 엔드포인트
    서버 상태를 확인합니다.
    """
    return {
        "status": "healthy",
        "google_api_configured": bool(settings.google_api_key),
        "smtp_configured": bool(settings.smtp_user and settings.smtp_password)
    }


# 직접 실행 시
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

